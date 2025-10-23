"""Tool registrations for the LangGraph agent network."""

from __future__ import annotations

import os
from typing import Any, Callable, List, Optional, cast

from langchain_tavily import TavilySearch
from langgraph.runtime import get_runtime
from langsmith import traceable

from react_agent.context import Context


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


TOOLS: List[Callable[..., Any]] = [search]
