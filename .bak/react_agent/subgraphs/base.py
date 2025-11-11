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
    """Compute enhanced confidence score with context weighting."""
    score = base
    lowered = text.lower()
    text_length = len(text.split())
    
    # Enhanced scoring with context sensitivity
    boost_count = sum(1 for term in boosts if term in lowered)
    dampener_count = sum(1 for term in dampeners if term in lowered)
    
    # Scale adjustments based on text richness
    length_factor = min(1.2, max(0.8, text_length / 50))
    
    score += boost_count * 0.06 * length_factor
    score -= dampener_count * 0.08 * length_factor
    
    # Bonus for multiple positive signals
    if boost_count >= 2:
        score += 0.03
    
    return max(min_confidence, min(max_confidence, round(score, 3)))


def extract_signal(text: str, keywords: Iterable[str], fallback: str) -> str:
    """Extract contextual insights with improved signal detection."""
    lowered = text.lower()
    matches = [term for term in keywords if term in lowered]
    
    if len(matches) >= 2:
        return f"Multiple indicators ({', '.join(matches[:2])}) suggest active engagement."
    elif matches:
        # Extract surrounding context for richer insights
        sentences = text.split('.')
        for sentence in sentences:
            if matches[0] in sentence.lower():
                context = sentence.strip()[:80]
                return f"Context around '{matches[0]}': {context}..."
        return f"Strong signal detected: '{matches[0]}' indicates focused attention."
    return fallback
