"""LangGraph network wiring the PILAR supervisor and behavioral subgraphs."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Dict

from langchain_core.messages import HumanMessage
from langgraph.graph import END, START, StateGraph
from langgraph.runtime import Runtime
from langsmith import trace, traceable

from react_agent.context import Context
from react_agent.subgraphs import SUBGRAPH_RUNNERS
from react_agent.utils import ensure_model_environment, load_chat_model


def _initial_state_update(state: dict) -> dict:
    """Ensure the state carries an input text and container for results."""
    if "input_text" not in state:
        raise ValueError("PILAR graph requires 'input_text' in the state payload.")
    state.setdefault("subgraph_results", [])
    state.setdefault("original_weights", {})
    state.setdefault("adjusted_weights", {})
    state.setdefault("langsmith_metrics", {})
    return state


@traceable(name="PILAR_SubgraphRouter", run_type="chain", tags=["pilar"])
def subgraph_router(state: dict) -> dict:
    """A lightweight node that normalizes base state before subgraphs run."""
    return _initial_state_update(dict(state))


def _run_subgraph(state: dict, runner_name: str) -> dict:
    runner = SUBGRAPH_RUNNERS[runner_name]
    updated = runner(state)
    return _initial_state_update({**state, **updated})


@traceable(name="Prospector_Node", run_type="chain", tags=["prospector"])
def prospector_node(state: dict) -> dict:
    return _run_subgraph(state, "prospector")


@traceable(name="Connector_Node", run_type="chain", tags=["connector"])
def connector_node(state: dict) -> dict:
    return _run_subgraph(state, "connector")


@traceable(name="Challenger_Node", run_type="chain", tags=["challenger"])
def challenger_node(state: dict) -> dict:
    return _run_subgraph(state, "challenger")


@traceable(name="Analyst_Node", run_type="chain", tags=["analyst"])
def analyst_node(state: dict) -> dict:
    return _run_subgraph(state, "analyst")


@traceable(name="Realist_Node", run_type="chain", tags=["realist"])
def realist_node(state: dict) -> dict:
    return _run_subgraph(state, "realist")


def _default_synthesis(results: list[dict[str, Any]]) -> str:
    lines = [
        "- ({pillar}) {insight} (confidence {confidence:.2f})".format(**res)
        for res in results
    ]
    empathy = "Empathy Summary:\n" + (
        "Team relationships are warm but candor is limited."
        if any("muted" in res["insight"].lower() for res in results)
        else "Team connects well and voices concerns openly."
    )
    clarity = "Clarity Summary:\n" + (
        "Decision hygiene needs reinforcement to unblock clarity."
        if any("processes" in res["insight"].lower() for res in results)
        else "Roles and expectations are widely understood."
    )
    action = "Actionable Recommendations:\n" + "\n".join(
        [
            "1. Host a rotating 'challenge the plan' retro to surface dissent.",
            "2. Document evaluation criteria so junior voices can contribute safely.",
            "3. Agree on rest cadences to prevent fatigue spikes.",
        ]
    )
    return "\n".join([empathy, clarity, action, "", "Raw Signals:", *lines])


def _derive_metrics(weights: Dict[str, float]) -> Dict[str, float]:
    in_like = weights.get("Involved/Liked", 0.75)
    analyst = weights.get("Respect", 0.75)
    challenger = weights.get("Agency", 0.72)
    empathy = min(1.0, max(0.0, 0.25 + in_like * 0.65))
    clarity = min(1.0, max(0.0, 0.25 + analyst * 0.65))
    actionability = min(1.0, max(0.0, 0.25 + challenger * 0.65))
    return {
        "empathy": round(empathy, 3),
        "clarity": round(clarity, 3),
        "actionability": round(actionability, 3),
    }


def _adjust_weights(weights: Dict[str, float], metrics: Dict[str, float]) -> Dict[str, float]:
    updated = dict(weights)
    if metrics["empathy"] < 0.7:
        updated["Involved/Liked"] = min(1.2, updated.get("Involved/Liked", 0.7) + 0.08)
    if metrics["clarity"] < 0.7:
        updated["Respect"] = min(1.2, updated.get("Respect", 0.7) + 0.08)
    if metrics["actionability"] < 0.7:
        updated["Agency"] = min(1.2, updated.get("Agency", 0.7) + 0.08)
    return {pillar: round(value, 3) for pillar, value in updated.items()}


@traceable(name="Supervisor_Agent", run_type="chain", tags=["supervisor"])
async def supervisor_node(state: dict, runtime: Runtime[Context]) -> dict:
    """Coordinate subgraph outputs, synthesize guidance, and adjust weights."""
    state = _initial_state_update(state)
    results = state.get("subgraph_results", [])
    if not results:
        raise ValueError("Supervisor requires subgraph results to synthesize insights.")

    weights = {entry["pillar"]: entry["confidence"] for entry in results}
    metrics = _derive_metrics(weights)
    adjusted = _adjust_weights(weights, metrics)

    context = runtime.context if (runtime and runtime.context) else Context()

    model_response: str | None = None
    model_error: str | None = None
    try:
        ensure_model_environment(context.model)
        model = load_chat_model(context.model, temperature=0.4)
        prompt = _build_supervisor_prompt(results, weights)
        async with trace(
            name="Supervisor_Synthesis",
            run_type="llm",
            inputs={"prompt": prompt, "weights": weights},
            tags=["supervisor", "synthesis"],
        ) as run:
            try:
                response = await model.ainvoke([HumanMessage(content=prompt)])
                model_response = getattr(response, "content", str(response))
                run.end(outputs={"response": model_response})
            except Exception as exc:  # pragma: no cover - external dependency
                model_error = str(exc)
                run.end(error=model_error)
    except RuntimeError as credential_error:
        model_error = str(credential_error)

    if model_response is None:
        model_response = _default_synthesis(results)

    async with trace(
        name="Supervisor_Evaluation",
        run_type="evaluation",
        inputs={"weights": weights, "metrics": metrics},
        tags=["supervisor", "evaluation"],
    ) as eval_run:
        eval_run.metadata["metrics"] = metrics
        eval_run.metadata["adjusted_weights"] = adjusted
        eval_run.end(outputs={"metrics": metrics})

    supervisor_summary = {
        "supervisor_synthesis": model_response,
        "original_weights": {pillar: round(weight, 3) for pillar, weight in weights.items()},
        "adjusted_weights": adjusted,
        "langsmith_metrics": metrics,
        "timestamp": datetime.now(tz=UTC).isoformat(),
    }

    if model_error:
        supervisor_summary["model_error"] = model_error

    return supervisor_summary


def _build_supervisor_prompt(
    results: list[dict[str, Any]], weights: Dict[str, float]
) -> str:
    insights = "\n".join(
        f"- ({entry['pillar']}) [{weights[entry['pillar']]:.2f}] {entry['insight']}"
        for entry in results
    )
    return (
        "You are the PILAR Supervisor Agent.\n"
        "Generate a concise but human-centered synthesis from the weighted insights below.\n\n"
        f"{insights}\n\n"
        "Return the response in exactly three sections labeled:\n"
        "1. Empathy Summary\n"
        "2. Clarity Summary\n"
        "3. Actionable Recommendations\n"
    )


graph_builder = StateGraph(dict)
graph_builder.add_node("router", subgraph_router)

graph_builder.add_node("prospector", prospector_node)
graph_builder.add_node("connector", connector_node)
graph_builder.add_node("challenger", challenger_node)
graph_builder.add_node("analyst", analyst_node)
graph_builder.add_node("realist", realist_node)

graph_builder.add_node("supervisor", supervisor_node)
graph_builder.add_edge("router", "prospector")
graph_builder.add_edge("prospector", "connector")
graph_builder.add_edge("connector", "challenger")
graph_builder.add_edge("challenger", "analyst")
graph_builder.add_edge("analyst", "realist")
graph_builder.add_edge("realist", "supervisor")
graph_builder.add_edge("supervisor", END)
graph_builder.add_edge(START, "router")

graph = graph_builder.compile()
