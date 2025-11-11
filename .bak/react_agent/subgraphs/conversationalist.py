"""Conversationalist subgraph: handles follow-up conversations and context continuity."""

from __future__ import annotations

from react_agent.subgraphs.base import SubgraphReport, extend_results, keyword_confidence
from react_agent.tracing import traceable


@traceable(name="Conversationalist_Subgraph", run_type="chain", tags=["conversationalist"])
def run(state: dict) -> dict:
    """Assess conversation continuity and context-aware insights."""
    text = state.get("input_text", "")
    
    # Check for conversation indicators
    conversation_keywords = (
        "previous", "earlier", "you said", "you mentioned", "follow up",
        "continue", "also", "additionally", "furthermore", "what about",
        "how about", "can you", "tell me more", "elaborate", "explain"
    )
    
    # Check if this is a follow-up conversation
    is_followup = any(keyword in text.lower() for keyword in conversation_keywords)
    
    # Check for context references
    has_context = "Previous conversation context:" in text
    
    if is_followup or has_context:
        confidence = keyword_confidence(
            text,
            base=0.78,
            boosts=("previous", "earlier", "continue", "follow", "more"),
            dampeners=("new", "different", "unrelated"),
            min_confidence=0.65,
            max_confidence=0.92,
        )
        
        insight = "Conversation continuity detected. Building on previous context for deeper analysis."
    else:
        confidence = keyword_confidence(
            text,
            base=0.70,
            boosts=("team", "scenario", "situation", "dynamics"),
            dampeners=(),
            min_confidence=0.60,
            max_confidence=0.85,
        )
        
        insight = "Initial query detected. Establishing baseline context for team dynamics analysis."
    
    report = SubgraphReport(
        pillar="Continuity",
        insight=insight,
        confidence=confidence,
    )
    return extend_results(state, report)
