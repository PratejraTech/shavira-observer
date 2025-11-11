"""Tool registrations for the LangGraph agent network."""

from __future__ import annotations

import os
from typing import Any, Callable, List, Optional, cast

from langchain_tavily import TavilySearch
from langgraph.runtime import get_runtime

from react_agent.context import Context
from react_agent.tracing import traceable
from react_agent.weaviate_client import get_weaviate_client


@traceable(name="TavilySearchTool", run_type="tool", tags=["tavily"])
async def search(query: str) -> Optional[dict[str, Any]]:
    """Search Tavily for general web results."""
    if not os.getenv("TAVILY_API_KEY"):
        raise RuntimeError(
            "TAVILY_API_KEY environment variable is required to use the Tavily search tool."
        )

    runtime = get_runtime(Context)
    wrapped = TavilySearch(max_results=runtime.context.max_search_results)
    return cast(dict[str, Any], await wrapped.ainvoke({"query": query}))


@traceable(name="WeaviateRetrievalTool", run_type="tool", tags=["weaviate", "rag"])
async def retrieve_context(query: str, max_results: int = 5, search_type: str = "hybrid") -> dict[str, Any]:
    """Retrieve relevant context from Weaviate for RAG operations.
    
    Args:
        query: The query to search for
        max_results: Maximum number of results to return
        search_type: Type of search ("bm25", "nearText", "hybrid")
        
    Returns:
        Dictionary containing retrieved context and metadata
    """
    try:
        client = get_weaviate_client()
        results = client.search(query, limit=max_results, search_type=search_type)
        
        # Format results for RAG
        context = client.get_context_for_query(query, max_context_length=2000, search_type=search_type)
        
        return {
            "query": query,
            "results": results,
            "context": context,
            "num_results": len(results),
            "search_type": search_type,
            "success": True,
        }
    except Exception as e:
        return {
            "query": query,
            "results": [],
            "context": f"Error retrieving context: {str(e)}",
            "num_results": 0,
            "search_type": search_type,
            "success": False,
            "error": str(e),
        }


@traceable(name="WeaviateHybridSearchTool", run_type="tool", tags=["weaviate", "hybrid"])
async def hybrid_search(query: str, alpha: float = 0.5, max_results: int = 5) -> dict[str, Any]:
    """Perform hybrid search combining vector similarity and keyword search.
    
    Args:
        query: The query to search for
        alpha: Weight for hybrid search (0.0 = pure keyword, 1.0 = pure vector)
        max_results: Maximum number of results to return
        
    Returns:
        Dictionary containing search results and metadata
    """
    try:
        client = get_weaviate_client()
        results = client.search(query, limit=max_results, search_type="hybrid", alpha=alpha)
        
        return {
            "query": query,
            "results": results,
            "alpha": alpha,
            "num_results": len(results),
            "success": True,
        }
    except Exception as e:
        return {
            "query": query,
            "results": [],
            "alpha": alpha,
            "num_results": 0,
            "success": False,
            "error": str(e),
        }


TOOLS: List[Callable[..., Any]] = [search, retrieve_context, hybrid_search]
