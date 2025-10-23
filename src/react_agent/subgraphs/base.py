"""Shared helpers for PILAR subgraph reasoning."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class SubgraphReport:
    """Standard structure produced by each behavioral subgraph."""

    pillar: str
    insight: str
    confidence: float

    def as_dict(self) -> dict[str, object]:
        return {
            "pillar": self.pillar,
            "insight": self.insight,
            "confidence": round(self.confidence, 3),
        }


def extend_results(state: dict, report: SubgraphReport) -> dict:
    """Append the report to the state's subgraph results list."""
    results = [*state.get("subgraph_results", [])]
    results.append(report.as_dict())
    return {"subgraph_results": results}


def keyword_confidence(
    text: str,
    *,
    base: float,
    boosts: Iterable[str] = (),
    dampeners: Iterable[str] = (),
    min_confidence: float = 0.45,
    max_confidence: float = 0.95,
) -> float:
    """Compute a lightweight confidence score from keyword matches."""
    score = base
    lowered = text.lower()
    for term in boosts:
        if term in lowered:
            score += 0.04
    for term in dampeners:
        if term in lowered:
            score -= 0.05
    return max(min_confidence, min(max_confidence, round(score, 3)))


def extract_signal(text: str, keywords: Iterable[str], fallback: str) -> str:
    """Return a short clause referencing the first keyword match, else fallback."""
    lowered = text.lower()
    for term in keywords:
        if term in lowered:
            return f"Signals referencing '{term}' detected."
    return fallback
