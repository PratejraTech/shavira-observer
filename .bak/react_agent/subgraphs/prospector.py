"""Prospector subgraph: evaluates goal alignment and success signals."""

from __future__ import annotations

from react_agent.subgraphs.base import SubgraphReport, extract_signal, extend_results, keyword_confidence
from react_agent.tracing import traceable


@traceable(name="Prospector_Subgraph", run_type="chain", tags=["prospector"])
def run(state: dict) -> dict:
    """Assess optimism and goal clarity in the scenario."""
    text = state.get("input_text", "")

    confidence = keyword_confidence(
        text,
        base=0.72,
        boosts=("goal", "success", "delivery", "launch"),
        dampeners=("risk", "delay", "blocked", "uncertain"),
    )

    signal = extract_signal(
        text,
        ("goal", "deliver", "success", "deadline"),
        "Momentum appears positive but needs anchoring in measurable targets.",
    )

    report = SubgraphReport(
        pillar="Prospects",
        insight=f"Momentum assessment: {signal}",
        confidence=confidence,
    )
    return extend_results(state, report)
