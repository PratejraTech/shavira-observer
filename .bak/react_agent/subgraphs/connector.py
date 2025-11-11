"""Connector subgraph: surfaces relational and empathy signals."""

from __future__ import annotations

from react_agent.subgraphs.base import SubgraphReport, extract_signal, extend_results, keyword_confidence
from react_agent.tracing import traceable


@traceable(name="Connector_Subgraph", run_type="chain", tags=["connector"])
def run(state: dict) -> dict:
    """Evaluate relational dynamics and psychological safety."""
    text = state.get("input_text", "")

    confidence = keyword_confidence(
        text,
        base=0.74,
        boosts=("empathy", "support", "team", "collaboration"),
        dampeners=("tension", "conflict", "silo", "hesitate", "suppressed"),
    )

    signal = extract_signal(
        text,
        ("empathy", "support", "hesitate", "voice", "feedback"),
        "Interpersonal trust is high but disagreement appears muted.",
    )

    report = SubgraphReport(
        pillar="Involved/Liked",
        insight=f"Relational pulse: {signal}",
        confidence=confidence,
    )
    return extend_results(state, report)
