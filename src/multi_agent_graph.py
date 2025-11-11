"""
Advanced Multi-Agent Graph Implementation

This module implements sophisticated multi-agent workflows with dynamic routing,
parallel processing, and intelligent coordination.
"""

import uuid
from typing import Dict, List, Any, Optional, Literal
from datetime import datetime
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage, AIMessage

from models import MultiAgentState, AgentRole, TaskStatus, AgentState
from agents import researcher, analyst, writer, critic, coordinator
from tools import tools
from osint_agent import osint_agent_node
from langsrc import console
from rich.markdown import Markdown
from typing import TypedDict
from langchain_core.prompts import ChatPromptTemplate
from llm import llm
from tools import search_tool

# A helper factory to create our specialist nodes cleanly
def create_specialist_node(persona: str, output_key: str):
    """Factory function to create a specialist agent node."""
    system_prompt = persona + "\n\nYou have access to a web search tool. Your output MUST be a concise report section, focusing only on your area of expertise."
    
    prompt = ChatPromptTemplate.from_messages([("system", system_prompt), ("human", "{user_request}")])
    agent = prompt | llm.bind_tools([search_tool])
    def specialist_node(state: AgentState):
        console.print(f"--- CALLING {output_key.replace('_report','').upper()} ANALYST ---")
        result = agent.invoke({"user_request": state.messages[0].content if state.messages else "No request provided"})
        return {"messages": [result]}
    return specialist_node

# Create the specialist nodes
news_analyst_node = create_specialist_node("You are an expert News Analyst...", "news_report")
technical_analyst_node = create_specialist_node("You are an expert Technical Analyst...", "technical_report")
financial_analyst_node = create_specialist_node("You are an expert Financial Analyst...", "financial_report")
def report_writer_node(state: AgentState):
    """The manager agent that synthesizes the specialist reports."""
    console.print("--- CALLING REPORT WRITER ---")
    
    # Extract content from messages
    messages_content = []
    for msg in state.messages:
        if hasattr(msg, 'content'):
            messages_content.append(msg.content)
    
    combined_content = "\n\n".join(messages_content)
    
    prompt = f"""You are an expert financial editor. Your task is to combine the following specialist reports into a single, professional, and cohesive market analysis report.
    
    Combined Reports: {combined_content}
    """
    final_report = llm.invoke(prompt).content
    return {"messages": [AIMessage(content=final_report)]}


class MultiAgentGraph:
    """Advanced multi-agent graph with sophisticated coordination."""
    
    def __init__(self):
        self.graph_builder = StateGraph(MultiAgentState)
        self._setup_graph()
        self.app = self.graph_builder.compile()

    # Note: Parallel processing handled by agents internally
    
    def _setup_graph(self):
        """Setup the multi-agent graph with all nodes and edges."""
        
        # Add specialized agent nodes
        self.graph_builder.add_node("researcher", researcher.research_node)
        self.graph_builder.add_node("analyst", analyst.analyze_node)
        self.graph_builder.add_node("writer", writer.write_node)
        self.graph_builder.add_node("critic", critic.critique_node)
        self.graph_builder.add_node("osint", osint_agent_node)
        self.graph_builder.add_node("coordinator", coordinator.coordinate_node)
        self.graph_builder.add_node("finalizer", self.finalizer_node)

        # Set entry point
        self.graph_builder.set_entry_point("coordinator")

        # Add conditional edges for dynamic routing
        self.graph_builder.add_conditional_edges(
            "coordinator",
            self._route_from_coordinator,
            {
                "research": "researcher",
                "analysis": "analyst", 
                "writing": "writer",
                "critique": "critic",
                "osint": "osint",
                "finalize": "finalizer",
                "end": END
            }
        )

        # Add edges for sequential processing
        self.graph_builder.add_edge("researcher", "coordinator")
        self.graph_builder.add_edge("analyst", "coordinator")
        self.graph_builder.add_edge("writer", "coordinator")
        self.graph_builder.add_edge("critic", "coordinator")
        self.graph_builder.add_edge("osint", "coordinator")
        self.graph_builder.add_edge("finalizer", END)
    
    def _route_from_coordinator(self, state: MultiAgentState) -> str:
        """Dynamic routing logic based on current workflow state."""
        console.print(f"[bold blue]🔄 Coordinator routing to: {state.current_phase}[/bold blue]")
        
        # Check if we have all required data for finalization
        if (state.research_data and state.analysis_results and 
            state.draft_content and state.critique_feedback):
            return "finalize"
        
        # Route based on current phase
        phase_routing = {
            "research": "research",
            "analysis": "analysis", 
            "writing": "writing",
            "critique": "critique",
            "osint": "osint"
        }
        
        return phase_routing.get(state.current_phase, "research")
    
    def finalizer_node(self, state: MultiAgentState) -> Dict[str, Any]:
        """Finalize the workflow and create the output."""
        console.print("[bold green]🎯 Finalizing workflow...[/bold green]")
        
        # Create final output by combining all agent results
        final_output = {
            "user_request": state.user_request,
            "research_data": state.research_data,
            "analysis_results": state.analysis_results,
            "draft_content": state.draft_content,
            "critique_feedback": state.critique_feedback,
            "final_content": state.final_content,
            "workflow_metadata": {
                "total_tasks": len(state.tasks),
                "completed_tasks": len([t for t in state.tasks if t.status == TaskStatus.COMPLETED]),
                "workflow_phase": state.current_phase,
                "agents_involved": list(state.active_agents)
            }
        }
        
        return {"final_output": final_output}


# Separate graph for testing (outside the class)
multi_agent_graph_builder = StateGraph(AgentState)

# Add all the nodes
multi_agent_graph_builder.add_node("news_analyst", news_analyst_node)
multi_agent_graph_builder.add_node("technical_analyst", technical_analyst_node)
multi_agent_graph_builder.add_node("financial_analyst", financial_analyst_node)
multi_agent_graph_builder.add_node("report_writer", report_writer_node)
# Define the workflow sequence
multi_agent_graph_builder.set_entry_point("news_analyst")
multi_agent_graph_builder.add_edge("news_analyst", "technical_analyst")
multi_agent_graph_builder.add_edge("technical_analyst", "financial_analyst")
multi_agent_graph_builder.add_edge("financial_analyst", "report_writer")
multi_agent_graph_builder.add_edge("report_writer", END)
multi_agent_app = multi_agent_graph_builder.compile()

# Commented out to prevent execution at import time
# multi_agent_query = "Create a brief but comprehensive market analysis report for NVIDIA (NVDA)."
# console.print(f"[bold green]Testing MULTI-AGENT TEAM on the same task:[/bold green]\n'{multi_agent_query}'\n")
# final_multi_agent_output = multi_agent_app.invoke({"user_request": multi_agent_query})
# console.print("\n--- [bold green]Final Report from Multi-Agent Team[/bold green] ---")
# # Extract the final report from messages
# if 'messages' in final_multi_agent_output and final_multi_agent_output['messages']:
#     final_report = final_multi_agent_output['messages'][-1].content
#     console.print(Markdown(final_report))
# else:
#     console.print("No final report generated")


class ParallelMultiAgentGraph:
    """Parallel multi-agent graph for concurrent processing."""
    
    def __init__(self):
        self.graph_builder = StateGraph(MultiAgentState)
        self._setup_parallel_graph()
        self.app = self.graph_builder.compile()
    
    def _setup_parallel_graph(self):
        """Setup parallel processing graph."""
        # Add all agent nodes
        self.graph_builder.add_node("researcher", researcher.research_node)
        self.graph_builder.add_node("analyst", analyst.analyze_node)
        self.graph_builder.add_node("writer", writer.write_node)
        self.graph_builder.add_node("critic", critic.critique_node)
        self.graph_builder.add_node("osint", osint_agent_node)
        self.graph_builder.add_node("coordinator", coordinator.coordinate_node)
        self.graph_builder.add_node("finalizer", self.finalizer_node)
        
        # Set entry point
        self.graph_builder.set_entry_point("coordinator")
        
        # Add conditional edges for parallel routing
        self.graph_builder.add_conditional_edges(
            "coordinator",
            self._route_parallel,
            {
                "research": "researcher",
                "analysis": "analyst",
                "writing": "writer", 
                "critique": "critic",
                "osint": "osint",
                "finalize": "finalizer",
                "end": END
            }
        )
        
        # All agents route back to coordinator
        self.graph_builder.add_edge("researcher", "coordinator")
        self.graph_builder.add_edge("analyst", "coordinator")
        self.graph_builder.add_edge("writer", "coordinator")
        self.graph_builder.add_edge("critic", "coordinator")
        self.graph_builder.add_edge("osint", "coordinator")
        self.graph_builder.add_edge("finalizer", END)
    
    def _route_parallel(self, state: MultiAgentState) -> str:
        """Route for parallel processing."""
        # Implement parallel routing logic
        return "research"
    
    def finalizer_node(self, state: MultiAgentState) -> Dict[str, Any]:
        """Finalize parallel workflow."""
        console.print("[bold green]🎯 Finalizing parallel workflow...[/bold green]")
        
        final_output = {
            "user_request": state.user_request,
            "workflow_type": "parallel",
            "results": {
                "research": state.research_data,
                "analysis": state.analysis_results,
                "writing": state.draft_content,
                "critique": state.critique_feedback
            },
            "metadata": {
                "total_tasks": len(state.tasks),
                "completed_tasks": len([t for t in state.tasks if t.status == TaskStatus.COMPLETED]),
                "workflow_phase": state.current_phase,
                "agents_involved": list(state.active_agents)
            }
        }
        
        return {"final_output": final_output}


def create_workflow(user_request: str) -> MultiAgentState:
    """Create a new multi-agent workflow."""
    workflow_id = str(uuid.uuid4())
    
    initial_state = MultiAgentState(
        user_request=user_request,
        current_phase="research",
        workflow_id=workflow_id,
        active_agents=[AgentRole.COORDINATOR]
    )
    
    console.print(f"[bold cyan]🚀 Created workflow {workflow_id} for: {user_request}[/bold cyan]")
    return initial_state

def execute_workflow(self, user_request: str, stream: bool = True) -> Dict[str, Any]:
    """Execute a complete multi-agent workflow."""
    initial_state = self.create_workflow(user_request)
    
    if stream:
        return self._stream_workflow(initial_state)
    else:
        return self._execute_workflow_sync(initial_state)

def _stream_workflow(self, initial_state: MultiAgentState):
    """Execute workflow with streaming output."""
    console.print("[bold yellow]📡 Streaming workflow execution...[/bold yellow]")
    
    final_state = None
    for state_update in self.app.stream(initial_state, stream_mode="values"):
        final_state = state_update
        self._display_state_update(state_update)
    
    return final_state

def _execute_workflow_sync(self, initial_state: MultiAgentState):
    """Execute workflow synchronously."""
    console.print("[bold yellow]⚡ Executing workflow synchronously...[/bold yellow]")
    
    final_state = self.app.invoke(initial_state)
    self._display_final_state(final_state)
    
    return final_state

def _display_state_update(self, state: MultiAgentState):
    """Display workflow state updates."""
    if state.current_phase:
        console.print(f"[bold magenta]📊 Current Phase: {state.current_phase}[/bold magenta]")
    
    if state.active_agents:
        agents_str = ", ".join([agent.value for agent in state.active_agents])
        console.print(f"[bold cyan]👥 Active Agents: {agents_str}[/bold cyan]")
    
    tasks = state.get("tasks", []) if isinstance(state, dict) else state.tasks
    if tasks:
        if isinstance(tasks[0], dict) if tasks else True:
            completed = len([t for t in tasks if t.get("status") == TaskStatus.COMPLETED])
        else:
            completed = len([t for t in tasks if t.status == TaskStatus.COMPLETED])
        total = len(tasks)
        console.print(f"[bold green]✅ Tasks: {completed}/{total} completed[/bold green]")

def _display_final_state(self, state: MultiAgentState):
    """Display final workflow state."""
    console.print("\n[bold green]🎉 Workflow Completed![/bold green]")
    
    if state.final_output:
        console.print("\n[bold blue]📋 Final Output:[/bold blue]")
        console.print(state.final_output.get("user_request", ""))
        
        metrics = state.final_output.get("workflow_metrics", {})
        console.print(f"\n[bold yellow]📊 Workflow Metrics:[/bold yellow]")
        console.print(f"  • Total Tasks: {metrics.get('total_tasks', 0)}")
        console.print(f"  • Completed Tasks: {metrics.get('completed_tasks', 0)}")
        console.print(f"  • Duration: {metrics.get('workflow_duration', 0):.2f}s")
        console.print(f"  • Agents: {', '.join(metrics.get('agents_involved', []))}")


class ParallelMultiAgentGraph(MultiAgentGraph):
    """Enhanced multi-agent graph with parallel processing capabilities."""

    def __init__(self):
        super().__init__()
        self._setup_parallel_processing()

    def _setup_parallel_processing(self):
        """Setup parallel processing capabilities."""
        # Add parallel research nodes
        self.graph_builder.add_node("parallel_researcher_1", researcher.research_node)
        self.graph_builder.add_node("parallel_researcher_2", researcher.research_node)
        
        # Add parallel analysis nodes
        self.graph_builder.add_node("parallel_analyst_1", analyst.analyze_node)
        self.graph_builder.add_node("parallel_analyst_2", analyst.analyze_node)
        
        # Add parallel writing nodes
        self.graph_builder.add_node("parallel_writer_1", writer.write_node)
        self.graph_builder.add_node("parallel_writer_2", writer.write_node)

    def execute_parallel_workflow(self, user_request: str) -> Dict[str, Any]:
        """Execute workflow with parallel processing."""
        console.print("[bold purple]🚀 Executing parallel multi-agent workflow...[/bold purple]")
        
        initial_state = self.create_workflow(user_request)
        
        # Execute parallel research
        research_state = self.app.invoke(initial_state)
        
        # Execute parallel analysis
        analysis_state = self.app.invoke(research_state)
        
        # Execute parallel writing
        writing_state = self.app.invoke(analysis_state)
        
        # Finalize
        final_state = self.app.invoke(writing_state)
        
        return final_state


# Initialize graph instances (commented out to prevent execution at import time)
# multi_agent_graph = MultiAgentGraph()
# parallel_multi_agent_graph = ParallelMultiAgentGraph()
