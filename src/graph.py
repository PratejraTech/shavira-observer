from typing import Optional
from langgraph.graph import StateGraph, END

from node import refiner_node, generator_node, critic_node
from pydantic import TypedDict, Annotated
from langchain_core.messages import AnyMessage
from langgraph.prebuilt import add_messages

class ReflectionState(TypedDict):
    """Represents the state of our reflection graph."""
    user_request: str
    draft: Optional[dict]
    critique: Optional[dict]
    refined_code: Optional[dict]
    
class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    
graph_builder = StateGraph(ReflectionState)

graph_builder.add_node("generator", generator_node)
graph_builder.add_node("critic", critic_node)
graph_builder.add_node("refiner", refiner_node)

graph_builder.set_entry_point("generator")
graph_builder.add_edge("generator", "critic")
graph_builder.add_edge("critic", "refiner")
graph_builder.add_edge("refiner", END)

reflection_app = graph_builder.compile()