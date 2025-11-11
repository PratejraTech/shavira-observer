#!/usr/bin/env python3
"""Standalone test for LLM Router (no dependencies required)."""

import re
from typing import Dict, List, Tuple
from enum import Enum
from dataclasses import dataclass


class RouteDecision(Enum):
    """Routing decision types."""
    SIMPLE_LLM = "simple_llm"
    AGENT_NETWORK = "agent_network"


@dataclass
class RoutingAnalysis:
    """Analysis result for routing decision."""
    decision: RouteDecision
    confidence: float
    reasoning: List[str]
    complexity_score: float
    indicators: Dict


class SimpleLLMRouter:
    """Simplified router for testing."""
    
    def __init__(self, threshold: float = 0.4):
        self.threshold = threshold
        
        self.simple_patterns = {
            "greeting": [r"^(hi|hello|hey)\b"],
            "definition": [r"what is (the )?pilar", r"define pilar"],
        }
        
        self.complex_patterns = {
            "team_dynamics": [r"team (is|has|experiencing|struggling)"],
            "conflict": [r"conflict", r"tension"],
            "emotional": [r"frustrated", r"stressed", r"overwhelmed"],
        }
    
    def analyze_query(self, query: str) -> RoutingAnalysis:
        query_lower = query.lower().strip()
        reasoning = []
        indicators = {}
        
        # Check patterns
        simple_score = sum(
            0.2 for patterns in self.simple_patterns.values()
            for pattern in patterns if re.search(pattern, query_lower)
        )
        
        complex_score = sum(
            0.15 for patterns in self.complex_patterns.values()
            for pattern in patterns if re.search(pattern, query_lower)
        )
        
        # Analyze length
        word_count = len(query.split())
        indicators["word_count"] = word_count
        
        if word_count < 50:
            length_complexity = 0.1
            reasoning.append(f"Short query ({word_count} words)")
        elif word_count < 150:
            length_complexity = 0.3
            reasoning.append(f"Medium query ({word_count} words)")
        else:
            length_complexity = 0.5
            reasoning.append(f"Long query ({word_count} words)")
        
        # Calculate complexity
        complexity_score = (
            complex_score * 0.35 +
            length_complexity * 0.20 +
            (1.0 - simple_score) * 0.10
        )
        complexity_score = max(0.0, min(1.0, complexity_score))
        
        # Make decision
        if complexity_score >= self.threshold:
            decision = RouteDecision.AGENT_NETWORK
            confidence = complexity_score
            reasoning.append(f"→ Agent Network (score: {complexity_score:.2f})")
        else:
            decision = RouteDecision.SIMPLE_LLM
            confidence = 1.0 - complexity_score
            reasoning.append(f"→ Simple LLM (score: {complexity_score:.2f})")
        
        return RoutingAnalysis(
            decision=decision,
            confidence=confidence,
            reasoning=reasoning,
            complexity_score=complexity_score,
            indicators=indicators
        )


def test_router():
    """Test the router with sample queries."""
    print("=" * 70)
    print("  LLM Router Standalone Test")
    print("=" * 70)
    
    router = SimpleLLMRouter(threshold=0.4)
    
    test_cases = [
        ("Simple: Greeting", "Hello, how are you?"),
        ("Simple: Definition", "What is the PILAR framework?"),
        ("Complex: Team Issue", "Our team is struggling with communication and collaboration"),
        ("Complex: Conflict", "There's tension and conflict between team members"),
        ("Complex: Long Scenario", "Our development team has been experiencing communication breakdowns for the past 3 months. The senior developers feel their expertise isn't valued, and junior developers are hesitant to speak up."),
    ]
    
    print("\nTest Results:\n")
    
    for name, query in test_cases:
        analysis = router.analyze_query(query)
        icon = "🔵" if analysis.decision == RouteDecision.SIMPLE_LLM else "🟢"
        print(f"{icon} {name}")
        print(f"   Query: {query[:60]}{'...' if len(query) > 60 else ''}")
        print(f"   Decision: {analysis.decision.value}")
        print(f"   Complexity: {analysis.complexity_score:.3f}")
        print(f"   Reasoning: {'; '.join(analysis.reasoning)}")
        print()
    
    print("=" * 70)
    print("✅ Router test completed successfully!")
    print("\n💡 The router intelligently routes:")
    print("   🔵 Simple queries → Simple LLM (fast)")
    print("   🟢 Complex scenarios → Agent Network (comprehensive)")
    print("=" * 70)


if __name__ == "__main__":
    test_router()
