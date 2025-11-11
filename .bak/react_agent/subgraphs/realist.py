"""Realist subgraph: balances systemic stability and pacing."""

from __future__ import annotations

from react_agent.subgraphs.base import SubgraphReport, extract_signal, extend_results, keyword_confidence
from react_agent.tracing import traceable


@traceable(name="Realist_Subgraph", run_type="chain", tags=["realist"])
def run(state: dict) -> dict:
    """Monitor fatigue, cadence, and long-term balance."""
    text = state.get("input_text", "")

    confidence = keyword_confidence(
        text,
        base=0.72,
        boosts=("balance", "fatigue", "sustain", "stability"),
        dampeners=("overload", "firefight", "chaos", "burnout"),
    )

    signal = extract_signal(
        text,
        ("fatigue", "burnout", "balance", "cadence", "stability"),
        "Team needs rebalanced cadence to maintain delivery without attrition.",
    )

    report = SubgraphReport(
        pillar="System Balance",
        insight=f"Stability outlook: {signal}",
        confidence=confidence,
    )
    return extend_results(state, report)
