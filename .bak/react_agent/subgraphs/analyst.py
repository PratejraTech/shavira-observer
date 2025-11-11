"""Analyst subgraph: evaluates fairness, clarity, and logic cues."""

from __future__ import annotations

from react_agent.subgraphs.base import SubgraphReport, extract_signal, extend_results, keyword_confidence
from react_agent.tracing import traceable


@traceable(name="Analyst_Subgraph", run_type="chain", tags=["analyst"])
def run(state: dict) -> dict:
    """Check for clarity, role fairness, and decision hygiene."""
    text = state.get("input_text", "")

    confidence = keyword_confidence(
        text,
        base=0.7,
        boosts=("clarity", "evidence", "balanced", "analysis"),
        dampeners=("unclear", "imbalance", "unfair", "bias", "ambiguous"),
    )

    signal = extract_signal(
        text,
        ("clarity", "process", "imbalance", "recognition", "logic"),
        "Processes appear uneven; codify decision criteria to reduce friction.",
    )

    report = SubgraphReport(
        pillar="Respect",
        insight=f"Operational clarity: {signal}",
        confidence=confidence,
    )
    return extend_results(state, report)
