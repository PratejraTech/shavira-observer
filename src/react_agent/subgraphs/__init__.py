"""Convenience exports for PILAR subgraph runners."""

from __future__ import annotations

from typing import Callable, Dict

from react_agent.subgraphs.analyst import run as analyst_subgraph
from react_agent.subgraphs.challenger import run as challenger_subgraph
from react_agent.subgraphs.connector import run as connector_subgraph
from react_agent.subgraphs.prospector import run as prospector_subgraph
from react_agent.subgraphs.realist import run as realist_subgraph

SUBGRAPH_RUNNERS: Dict[str, Callable[[dict], dict]] = {
    "prospector": prospector_subgraph,
    "connector": connector_subgraph,
    "challenger": challenger_subgraph,
    "analyst": analyst_subgraph,
    "realist": realist_subgraph,
}

__all__ = ["SUBGRAPH_RUNNERS"]
