"""LLM Router for intelligent routing between simple LLM calls and full agent network.

This router analyzes incoming queries to determine the appropriate processing path:
- Simple queries → Direct LLM response (fast, efficient)
- Complex scenarios → Full PILAR agent network (comprehensive analysis)
"""

from __future__ import annotations

import re
import logging
from typing import Dict, Any, Tuple, List
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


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
    indicators: Dict[str, Any]


class LLMRouter:
    """Intelligent router that decides between simple LLM and full agent network."""
    
    def __init__(self, complexity_threshold: float = 0.4):
        """Initialize the router with configurable threshold.
        
        Args:
            complexity_threshold: Threshold above which to use agent network (0.0-1.0)
        """
        self.complexity_threshold = complexity_threshold
        
        # Patterns indicating simple queries (use simple LLM)
        self.simple_patterns = {
            "greeting": [
                r"^(hi|hello|hey|greetings)\b",
                r"^(good morning|good afternoon|good evening)\b"
            ],
            "definition": [
                r"what is (the )?pilar",
                r"define pilar",
                r"explain pilar",
                r"what does pilar mean",
                r"pilar framework definition"
            ],
            "general_question": [
                r"^(what|who|when|where|why|how) (is|are|was|were|do|does|did)\b",
                r"^(can you|could you|would you) (tell|explain|describe)\b"
            ],
            "status_check": [
                r"how are you",
                r"what can you do",
                r"what are your capabilities",
                r"help me",
                r"^help\b"
            ]
        }
        
        # Patterns indicating complex scenarios (use agent network)
        self.complex_patterns = {
            "team_dynamics": [
                r"team (is|has|experiencing|struggling|facing)",
                r"our team",
                r"my team",
                r"team dynamics",
                r"team collaboration",
                r"team communication"
            ],
            "conflict": [
                r"conflict",
                r"disagreement",
                r"tension",
                r"friction",
                r"argument",
                r"dispute"
            ],
            "organizational_issue": [
                r"organization(al)?",
                r"company culture",
                r"workplace",
                r"work environment",
                r"management",
                r"leadership"
            ],
            "multiple_stakeholders": [
                r"(manager|lead|director|ceo|executive) (and|,)",
                r"(team|group|department) (and|,)",
                r"multiple (teams|groups|departments)",
                r"cross-functional"
            ],
            "process_problem": [
                r"process (is|isn't|not|broken|failing)",
                r"workflow",
                r"procedure",
                r"system (is|isn't|not working)"
            ],
            "emotional_indicators": [
                r"frustrated",
                r"stressed",
                r"overwhelmed",
                r"burned out",
                r"demotivated",
                r"anxious",
                r"concerned",
                r"worried"
            ],
            "pilar_specific": [
                r"prospects",
                r"agency",
                r"respect",
                r"stability",
                r"involved",
                r"liked",
                r"belonging"
            ]
        }
        
        # Complexity indicators
        self.complexity_indicators = {
            "length": {
                "short": (0, 50),      # 0-50 words: likely simple
                "medium": (50, 150),   # 50-150 words: moderate
                "long": (150, 1000)    # 150+ words: likely complex
            },
            "sentence_count": {
                "single": (1, 2),      # 1-2 sentences: likely simple
                "multiple": (2, 5),    # 2-5 sentences: moderate
                "many": (5, 100)       # 5+ sentences: likely complex
            }
        }
    
    def analyze_query(self, query: str) -> RoutingAnalysis:
        """Analyze a query and determine the appropriate routing.
        
        Args:
            query: The input query to analyze
            
        Returns:
            RoutingAnalysis with decision and reasoning
        """
        query_lower = query.lower().strip()
        reasoning = []
        indicators = {}
        
        # 1. Check for simple patterns
        simple_score = 0.0
        simple_matches = []
        for category, patterns in self.simple_patterns.items():
            for pattern in patterns:
                if re.search(pattern, query_lower, re.IGNORECASE):
                    simple_score += 0.2
                    simple_matches.append(category)
                    break
        
        if simple_matches:
            reasoning.append(f"Simple query patterns detected: {', '.join(set(simple_matches))}")
            indicators["simple_patterns"] = list(set(simple_matches))
        
        # 2. Check for complex patterns
        complex_score = 0.0
        complex_matches = []
        for category, patterns in self.complex_patterns.items():
            for pattern in patterns:
                if re.search(pattern, query_lower, re.IGNORECASE):
                    complex_score += 0.15
                    complex_matches.append(category)
                    break
        
        if complex_matches:
            reasoning.append(f"Complex scenario patterns detected: {', '.join(set(complex_matches))}")
            indicators["complex_patterns"] = list(set(complex_matches))
        
        # 3. Analyze query length and structure
        word_count = len(query.split())
        sentence_count = len(re.split(r'[.!?]+', query))
        
        indicators["word_count"] = word_count
        indicators["sentence_count"] = sentence_count
        
        # Length complexity
        length_complexity = 0.0
        if word_count < 50:
            length_complexity = 0.1
            reasoning.append(f"Short query ({word_count} words) suggests simple question")
        elif word_count < 150:
            length_complexity = 0.3
            reasoning.append(f"Medium-length query ({word_count} words) suggests moderate complexity")
        else:
            length_complexity = 0.5
            reasoning.append(f"Long query ({word_count} words) suggests complex scenario")
        
        # Sentence complexity
        sentence_complexity = 0.0
        if sentence_count <= 2:
            sentence_complexity = 0.1
            reasoning.append(f"Few sentences ({sentence_count}) suggests simple query")
        elif sentence_count <= 5:
            sentence_complexity = 0.3
            reasoning.append(f"Multiple sentences ({sentence_count}) suggests moderate complexity")
        else:
            sentence_complexity = 0.5
            reasoning.append(f"Many sentences ({sentence_count}) suggests detailed scenario")
        
        # 4. Check for contextual indicators
        contextual_score = 0.0
        
        # Multiple stakeholders mentioned
        stakeholder_mentions = len(re.findall(r'\b(team|manager|lead|member|person|people|group)\b', query_lower))
        if stakeholder_mentions >= 3:
            contextual_score += 0.2
            reasoning.append(f"Multiple stakeholders mentioned ({stakeholder_mentions}) indicates complex dynamics")
            indicators["stakeholder_mentions"] = stakeholder_mentions
        
        # Temporal indicators (ongoing issues)
        temporal_patterns = [r'for (weeks|months|years)', r'ongoing', r'continuous', r'persistent', r'always', r'never']
        if any(re.search(pattern, query_lower) for pattern in temporal_patterns):
            contextual_score += 0.15
            reasoning.append("Temporal indicators suggest ongoing/systemic issues")
            indicators["temporal_indicators"] = True
        
        # Multiple issues mentioned
        issue_keywords = ['problem', 'issue', 'challenge', 'concern', 'difficulty', 'struggle']
        issue_count = sum(1 for keyword in issue_keywords if keyword in query_lower)
        if issue_count >= 2:
            contextual_score += 0.15
            reasoning.append(f"Multiple issues mentioned ({issue_count}) suggests complex scenario")
            indicators["issue_count"] = issue_count
        
        # 5. Calculate overall complexity score
        complexity_score = (
            complex_score * 0.35 +           # Complex patterns (35%)
            length_complexity * 0.20 +       # Length (20%)
            sentence_complexity * 0.15 +     # Structure (15%)
            contextual_score * 0.20 +        # Context (20%)
            (1.0 - simple_score) * 0.10      # Inverse of simple patterns (10%)
        )
        
        # Normalize to 0-1 range
        complexity_score = max(0.0, min(1.0, complexity_score))
        indicators["complexity_score"] = round(complexity_score, 3)
        
        # 6. Make routing decision
        if complexity_score >= self.complexity_threshold:
            decision = RouteDecision.AGENT_NETWORK
            confidence = complexity_score
            reasoning.append(f"Complexity score ({complexity_score:.2f}) exceeds threshold ({self.complexity_threshold})")
            reasoning.append("→ Routing to full PILAR agent network for comprehensive analysis")
        else:
            decision = RouteDecision.SIMPLE_LLM
            confidence = 1.0 - complexity_score
            reasoning.append(f"Complexity score ({complexity_score:.2f}) below threshold ({self.complexity_threshold})")
            reasoning.append("→ Routing to simple LLM for quick response")
        
        return RoutingAnalysis(
            decision=decision,
            confidence=confidence,
            reasoning=reasoning,
            complexity_score=complexity_score,
            indicators=indicators
        )
    
    def should_use_agent_network(self, query: str) -> Tuple[bool, RoutingAnalysis]:
        """Determine if the query should use the agent network.
        
        Args:
            query: The input query to analyze
            
        Returns:
            Tuple of (should_use_network, analysis)
        """
        analysis = self.analyze_query(query)
        should_use = analysis.decision == RouteDecision.AGENT_NETWORK
        
        logger.info(
            f"Routing decision: {analysis.decision.value} "
            f"(complexity: {analysis.complexity_score:.2f}, "
            f"confidence: {analysis.confidence:.2f})"
        )
        
        return should_use, analysis
    
    def get_routing_explanation(self, analysis: RoutingAnalysis) -> str:
        """Get a human-readable explanation of the routing decision.
        
        Args:
            analysis: The routing analysis result
            
        Returns:
            Human-readable explanation
        """
        explanation = f"**Routing Decision: {analysis.decision.value.upper()}**\n\n"
        explanation += f"**Complexity Score:** {analysis.complexity_score:.2f}/1.0\n"
        explanation += f"**Confidence:** {analysis.confidence:.2f}\n\n"
        explanation += "**Reasoning:**\n"
        for reason in analysis.reasoning:
            explanation += f"- {reason}\n"
        
        if analysis.indicators:
            explanation += "\n**Indicators:**\n"
            for key, value in analysis.indicators.items():
                explanation += f"- {key}: {value}\n"
        
        return explanation


# Global router instance
_router_instance = None


def get_router(complexity_threshold: float = 0.4) -> LLMRouter:
    """Get or create the global router instance.
    
    Args:
        complexity_threshold: Threshold for routing to agent network
        
    Returns:
        LLMRouter instance
    """
    global _router_instance
    if _router_instance is None:
        _router_instance = LLMRouter(complexity_threshold=complexity_threshold)
    return _router_instance


def route_query(query: str, complexity_threshold: float = 0.4) -> Tuple[bool, RoutingAnalysis]:
    """Convenience function to route a query.
    
    Args:
        query: The input query to route
        complexity_threshold: Threshold for routing to agent network
        
    Returns:
        Tuple of (should_use_agent_network, analysis)
    """
    router = get_router(complexity_threshold)
    return router.should_use_agent_network(query)
