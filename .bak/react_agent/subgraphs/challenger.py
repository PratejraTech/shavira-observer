"""Challenger subgraph: inspects agency and innovation signals."""

from __future__ import annotations

from react_agent.subgraphs.base import SubgraphReport, extract_signal, extend_results, keyword_confidence
from react_agent.tracing import traceable


@traceable(name="Challenger_Subgraph", run_type="chain", tags=["challenger"])
def run(state: dict) -> dict:
    """Detect power dynamics that influence innovation and dissent."""
    text = state.get("input_text", "")

    confidence = keyword_confidence(
        text,
        base=0.66,
        boosts=("idea", "innovation", "challenge", "experiment"),
        dampeners=("silence", "hierarchy", "approval", "risk-averse", "hesitate"),
    )

    signal = extract_signal(
        text,
        ("challenge", "push back", "innovation", "hesitate", "bias"),
        "Agency appears muted; dissent likely needs explicit invitation.",
    )

    report = SubgraphReport(
        pillar="Agency",
        insight=f"Innovation signal: {signal}",
        confidence=confidence,
    )
    return extend_results(state, report)
