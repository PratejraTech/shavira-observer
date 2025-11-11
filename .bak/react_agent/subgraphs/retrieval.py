"""Retrieval subgraph: performs RAG operations using Weaviate for context retrieval.

This subgraph analyzes the input text to identify key concepts and queries,
then retrieves relevant context from the Weaviate knowledge base to enhance
the reasoning capabilities of other subgraphs.
"""

from __future__ import annotations

import asyncio
import re
from typing import Any, Dict, List

from react_agent.subgraphs.base import SubgraphReport, extend_results, keyword_confidence
from react_agent.tracing import traceable
from react_agent.tools import retrieve_context, hybrid_search


def extract_key_concepts(text: str) -> List[str]:
    """Extract key concepts and queries from the input text.
    
    Args:
        text: Input text to analyze
        
    Returns:
        List of key concepts and queries for retrieval
    """
    # Extract questions (sentences ending with ?)
    questions = re.findall(r'[^.!?]*\?', text)
    
    # Extract key phrases (capitalized words, technical terms)
    key_phrases = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text)
    
    # Extract quoted text
    quoted = re.findall(r'"([^"]*)"', text)
    
    # Combine and deduplicate
    concepts = []
    concepts.extend(questions)
    concepts.extend(key_phrases[:3])  # Limit key phrases
    concepts.extend(quoted)
    
    # Clean and filter concepts
    cleaned_concepts = []
    for concept in concepts:
        concept = concept.strip()
        if len(concept) > 3 and len(concept) < 100:  # Reasonable length
            cleaned_concepts.append(concept)
    
    # If no specific concepts found, use the full text
    if not cleaned_concepts:
        cleaned_concepts = [text[:200]]  # First 200 characters
    
    return cleaned_concepts[:3]  # Limit to top 3 concepts


def analyze_context_relevance(context: str, original_text: str) -> float:
    """Analyze how relevant the retrieved context is to the original text.
    
    Args:
        context: Retrieved context from Weaviate
        original_text: Original input text
        
    Returns:
        Relevance score between 0 and 1
    """
    if not context or "No relevant context found" in context:
        return 0.1
    
    # Simple relevance scoring based on keyword overlap
    original_words = set(original_text.lower().split())
    context_words = set(context.lower().split())
    
    if not original_words:
        return 0.1
    
    overlap = len(original_words.intersection(context_words))
    relevance = min(1.0, overlap / len(original_words))
    
    # Boost score if context contains key terms
    key_terms = ["pilar", "collaboration", "team", "work", "process", "model"]
    context_lower = context.lower()
    term_boosts = sum(0.1 for term in key_terms if term in context_lower)
    
    return min(1.0, relevance + term_boosts)


@traceable(name="Retrieval_Subgraph", run_type="chain", tags=["retrieval", "rag"])
async def run(state: dict) -> dict:
    """Perform retrieval operations to gather relevant context for RAG."""
    input_text = state.get("input_text", "")
    
    if not input_text:
        report = SubgraphReport(
            pillar="Context",
            insight="No input text provided for retrieval analysis.",
            confidence=0.1,
        )
        return extend_results(state, report)
    
    # Extract key concepts from the input
    concepts = extract_key_concepts(input_text)
    
    # Perform retrieval operations
    retrieval_results = []
    total_context = []
    max_results = 5
    
    for concept in concepts:
        try:
            # Try hybrid search first
            result = await hybrid_search(concept, alpha=0.6, max_results=3)
            if result.get("success") and result.get("results"):
                retrieval_results.append(result)
                total_context.append(result.get("context", ""))
            
            # Also try regular retrieval
            result = await retrieve_context(concept, max_results=3, search_type="hybrid")
            if result.get("success") and result.get("context"):
                retrieval_results.append(result)
                total_context.append(result.get("context", ""))
                
        except Exception as e:
            # Continue with other concepts if one fails
            continue
    
    # Combine all context
    combined_context = "\n\n".join([ctx for ctx in total_context if ctx and "No relevant context found" not in ctx])
    
    # Analyze relevance
    relevance_score = analyze_context_relevance(combined_context, input_text)
    
    # Calculate confidence based on retrieval success and relevance
    num_successful_retrievals = sum(1 for r in retrieval_results if r.get("success"))
    confidence = keyword_confidence(
        combined_context,
        base=0.6,
        boosts=("relevant", "context", "information", "knowledge"),
        dampeners=("error", "failed", "not found"),
    )
    
    # Adjust confidence based on retrieval success
    if num_successful_retrievals > 0:
        confidence = min(0.95, confidence + 0.2)
    
    # Generate insight based on retrieval results
    if combined_context and len(combined_context) > 100:
        insight = f"Retrieved {num_successful_retrievals} relevant context sources with {len(combined_context)} characters of knowledge base content."
        if relevance_score > 0.5:
            insight += " High relevance context found for enhanced reasoning."
        else:
            insight += " Moderate relevance context available."
    else:
        insight = f"Limited context retrieved ({num_successful_retrievals} sources). Consider refining search terms or expanding knowledge base."
        confidence = max(0.3, confidence - 0.2)
    
    # Store retrieval results in state for other subgraphs to use
    state["retrieval_context"] = combined_context
    state["retrieval_results"] = retrieval_results
    state["retrieval_concepts"] = concepts
    state["retrieval_relevance"] = relevance_score
    
    report = SubgraphReport(
        pillar="Context",
        insight=insight,
        confidence=confidence,
    )
    
    return extend_results(state, report)


# Synchronous wrapper for compatibility with existing graph structure
def run_sync(state: dict) -> dict:
    """Synchronous wrapper for the async retrieval subgraph."""
    try:
        # Try to get existing event loop
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # If we're in an async context, we need to handle this differently
            # For now, create a new thread with a new event loop
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(asyncio.run, run(state))
                return future.result()
        else:
            return loop.run_until_complete(run(state))
    except RuntimeError:
        # No event loop exists, create a new one
        return asyncio.run(run(state))
