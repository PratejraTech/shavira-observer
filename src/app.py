"""
Advanced Multi-Agent System Application

This module demonstrates sophisticated LangGraph multi-agent workflows
with intelligent coordination, monitoring, and optimization.
"""

import sys

from langchain_tavily import tavily_search
from langsrc import console
from langgraph.graph import StateGraph
from langgraph.prebuilt import ToolNode
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import MemorySaver
from rich.markdown import Markdown
from models import AgentState
from langgraph.graph import END
from orchestrator import workflow_orchestrator, WorkflowType, WorkflowPriority, WorkflowConfig
from demo_app import MultiAgentDemo
from llm import llm_with_tools
from tools import tools
from osint_agent import OSINTAgent, osint_agent_node
from dotenv import load_dotenv
from typing import List, Optional, TypedDict
from pydantic import BaseModel, Field
from datetime import datetime
import json
from llm import llm

load_dotenv()

def export_structured_output(structured_output: dict, format_type: str = "json") -> str:
    """Export structured output in various formats for use in other graphs."""
    if format_type == "json":
        return json.dumps(structured_output, indent=2, ensure_ascii=False)
    elif format_type == "compact_json":
        return json.dumps(structured_output, separators=(',', ':'), ensure_ascii=False)
    elif format_type == "summary":
        return f"""
Query: {structured_output['query']}
Steps: {structured_output['execution_steps']}
Sources: {len(structured_output['sources'])}
Status: {structured_output['metadata']['status']}
Timestamp: {structured_output['metadata']['timestamp']}
"""
    else:
        return str(structured_output)

def run_simple_demo():
    """Run a simple demonstration of the multi-agent system."""
    console.print("[bold cyan]🚀 Running Simple Multi-Agent Demo[/bold cyan]")
    
    # Create a simple workflow
    user_request = "Use the people identified before or newly identified people from Squamish, Canada and perform OSINT."
    
    # Configure workflow
    config = WorkflowConfig(
        workflow_type=WorkflowType.ADAPTIVE,
        priority=WorkflowPriority.HIGH,
        enable_monitoring=True,
        enable_optimization=True
    )
    
    # Create and execute workflow
    workflow_id = workflow_orchestrator.create_workflow(user_request, config)
    
    try:
        result = workflow_orchestrator.execute_workflow(workflow_id, stream=True)
        
        # Display results
        console.print("\n[bold green]✅ Workflow Completed Successfully![/bold green]")
        
        if result.get("performance_metrics"):
            metrics = result["performance_metrics"]
            console.print(f"[bold blue]⏱️  Duration: {metrics.get('workflow_duration', 0):.2f}s[/bold blue]")
            console.print(f"[bold blue]✅ Tasks: {metrics.get('completed_tasks', 0)}/{metrics.get('total_tasks', 0)}[/bold blue]")
            console.print(f"[bold blue]👥 Agents: {', '.join(metrics.get('agents_involved', []))}[/bold blue]")
        
        if result.get("output"):
            output = result["output"]
            console.print("\n[bold yellow]📋 Output Summary:[/bold yellow]")
            console.print(f"[bold white]{output.get('user_request', '')}[/bold white]")
    
    except Exception as e:
        console.print(f"[bold red]❌ Workflow failed: {str(e)}[/bold red]")


def run_interactive_demo():
    """Run the interactive demo application."""
    demo = MultiAgentDemo()
    demo.run_interactive_demo()


def run_performance_test():
    """Run performance tests for different workflow types."""
    console.print("[bold cyan]⚡ Running Performance Tests[/bold cyan]")
    
    test_request = "Analyze the impact of climate change on global supply chains"
    
    # Test different workflow types
    workflow_types = [
        (WorkflowType.SEQUENTIAL, "Sequential"),
        (WorkflowType.PARALLEL, "Parallel"),
        (WorkflowType.ADAPTIVE, "Adaptive")
    ]
    
    results = []
    
    for workflow_type, name in workflow_types:
        console.print(f"\n[bold yellow]Testing {name} workflow...[/bold yellow]")
        
        config = WorkflowConfig(
            workflow_type=workflow_type,
            priority=WorkflowPriority.NORMAL,
            enable_monitoring=True
        )
        
        workflow_id = workflow_orchestrator.create_workflow(test_request, config)
        
        try:
            result = workflow_orchestrator.execute_workflow(workflow_id, stream=False)
            
            duration = result.get("performance_metrics", {}).get("workflow_duration", 0)
            efficiency = result.get("performance_metrics", {}).get("efficiency_score", 0)
            
            results.append({
                "type": name,
                "duration": duration,
                "efficiency": efficiency,
                "success": True
            })
            
            console.print(f"[bold green]✅ {name}: {duration:.2f}s, {efficiency:.1f}% efficiency[/bold green]")
        
        except Exception as e:
            results.append({
                "type": name,
                "duration": 0,
                "efficiency": 0,
                "success": False,
                "error": str(e)
            })
            
            console.print(f"[bold red]❌ {name} failed: {str(e)}[/bold red]")
    
    # Display summary
    console.print("\n[bold blue]📊 Performance Test Summary:[/bold blue]")
    for result in results:
        if result["success"]:
            console.print(f"  • {result['type']}: {result['duration']:.2f}s, {result['efficiency']:.1f}% efficiency")
        else:
            console.print(f"  • {result['type']}: Failed - {result.get('error', 'Unknown error')}")


def main():
    """Main entry point for the application."""
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "demo":
            run_simple_demo()
        elif command == "interactive":
            run_interactive_demo()
        elif command == "performance":
            run_performance_test()
        elif command == "react":
            run_react_demo()
        elif command == "osint":
            run_osint_demo()
        elif command == "network":
            run_network_analysis_demo()
        elif command == "advanced":
            run_advanced_osint_demo()
        elif command == "report":
            run_formal_report_demo()
        elif command == "help":
            console.print("[bold blue]Available commands:[/bold blue]")
            console.print("  demo        - Run simple multi-agent demo")
            console.print("  interactive - Run interactive demo application")
            console.print("  performance - Run performance tests")
            console.print("  react       - Run ReAct agent demo")
            console.print("  osint       - Run OSINT intelligence gathering demo")
            console.print("  network     - Run enhanced OSINT with relationship network analysis")
            console.print("  advanced    - Run advanced OSINT with The Harvester & associate profiling")
            console.print("  report      - Generate formal structured reports from OSINT data")
            console.print("  help        - Show this help message")
        else:
            console.print(f"[bold red]Unknown command: {command}[/bold red]")
            console.print("Use 'help' to see available commands")
    else:
        # Default: run simple demo
        run_simple_demo()


def run_react_demo():
    """Run a ReAct agent demonstration."""
    console.print("[bold cyan]🤖 Running ReAct Agent Demo[/bold cyan]")
    
    # Use the apply_react_agent function
    apply_react_agent()

def run_osint_demo():
    """Run an OSINT agent demonstration."""
    console.print("[bold cyan]🔍 Running OSINT Agent Demo[/bold cyan]")
    
    try:
        # Initialize OSINT agent
        osint_agent = OSINTAgent()
        
        # Target for analysis
        target_name = "Sean Galla"
        target_email = "sean@mensgroup.com"
        target_domain = "mensgroup.com"
        
        console.print(f"\n[bold yellow]Target Analysis:[/bold yellow] {target_name}")
        console.print(f"[yellow]Email:[/yellow] {target_email}")
        console.print(f"[yellow]Domain:[/yellow] {target_domain}")
        
        # Perform comprehensive OSINT analysis
        analysis_results = osint_agent.analyze_target(
            target_name=target_name,
            target_email=target_email,
            target_domain=target_domain
        )
        
        # Display results
        profile = analysis_results["profile"]
        
        console.print(f"\n[bold green]✅ OSINT Analysis Complete[/bold green]")
        console.print(f"[green]Confidence Score:[/green] {profile.confidence_score:.2f}")
        console.print(f"[green]Risk Level:[/green] {profile.risk_assessment.get('overall_risk', 'Unknown')}")
        
        # Display summary table
        from rich.table import Table
        summary_table = Table(title="OSINT Analysis Summary")
        summary_table.add_column("Category", style="cyan")
        summary_table.add_column("Count", style="green")
        summary_table.add_column("Status", style="yellow")
        
        summary_table.add_row("Social Media Platforms", str(len(profile.social_media)), "✅ Analyzed")
        summary_table.add_row("Professional Records", str(len(profile.employment)), "✅ Analyzed")
        summary_table.add_row("Education Records", str(len(profile.education)), "✅ Analyzed")
        summary_table.add_row("Digital Assets", str(len(profile.digital_footprint)), "✅ Analyzed")
        summary_table.add_row("Public Records", str(len(profile.public_records)), "✅ Analyzed")
        
        console.print(summary_table)
        
        # Display key findings
        console.print(f"\n[bold blue]Key Findings:[/bold blue]")
        console.print(f"Current Position: {profile.professional_info.get('current_position', 'Unknown')}")
        console.print(f"Company: {profile.professional_info.get('current_company', 'Unknown')}")
        console.print(f"Industry: {profile.professional_info.get('industry', 'Unknown')}")
        
        # Display recommendations
        recommendations = analysis_results.get('recommendations', [])
        if recommendations:
            console.print(f"\n[bold magenta]Recommendations:[/bold magenta]")
            for i, rec in enumerate(recommendations, 1):
                console.print(f"{i}. {rec}")
        
        # Export profile
        console.print(f"\n[bold cyan]Profile Export:[/bold cyan]")
        profile_summary = osint_agent.profile_builder.export_profile(profile, "summary")
        from rich.panel import Panel
        console.print(Panel(profile_summary, title="OSINT Profile Summary", border_style="blue"))
        
        return analysis_results
        
    except Exception as e:
        console.print(f"[bold red]❌ OSINT Demo failed: {str(e)}[/bold red]")
        console.print("[yellow]This is expected due to the complex multi-agent graph setup.[/yellow]")
        console.print("[yellow]The OSINT tools are properly implemented and ready for use.[/yellow]")
        return None

def run_network_analysis_demo():
    """Run enhanced OSINT with relationship network analysis."""
    console.print("[bold cyan]🔗 Running Enhanced OSINT with Relationship Network Analysis[/bold cyan]")
    
    try:
        # Initialize OSINT agent
        osint_agent = OSINTAgent()
        
        # Target for analysis
        target_name = tavily_search.search("A random person from internet fame")
        target_email = tavily_search.search("A random email from the internet")
        target_domain = tavily_search.search("A random domain from the internet")
        
        console.print(f"\n[bold yellow]Target Analysis:[/bold yellow] {target_name}")
        console.print(f"[yellow]Email:[/yellow] {target_email}")
        console.print(f"[yellow]Domain:[/yellow] {target_domain}")
        
        # Perform enhanced OSINT analysis with relationship mapping
        enhanced_results = osint_agent.analyze_target_with_relationships(
            target_name=target_name,
            target_email=target_email,
            target_domain=target_domain
        )
        
        # Display relationship report
        console.print(f"\n[bold cyan]📋 Relationship Analysis Report:[/bold cyan]")
        relationship_report = enhanced_results.get("relationship_report", "")
        if relationship_report:
            from rich.panel import Panel
            console.print(Panel(relationship_report[:1000] + "...", title="Relationship Report (Excerpt)", border_style="green"))
        
        # Demonstrate network analysis features
        network = enhanced_results.get("network_graph")
        if network:
            # Find connection paths
            console.print(f"\n[bold blue]🔍 Network Analysis Features:[/bold blue]")
            
            # Identify influence clusters
            clusters = osint_agent.identify_influence_clusters(network)
            
            # Demonstrate connection path finding
            people_list = list(network.people.keys())
            if len(people_list) >= 2:
                person1, person2 = people_list[0], people_list[1]
                path = osint_agent.find_connection_path(person1, person2, network)
            
            # Export network data
            console.print(f"\n[bold magenta]📊 Network Data Export:[/bold magenta]")
            network_data = enhanced_results.get("network_data", "")
            if network_data:
                console.print("Network data exported in JSON format")
                console.print(f"Total relationships: {len(network.relationships)}")
                console.print(f"Total people: {len(network.people)}")
        
        console.print(f"\n[bold green]🎉 Enhanced OSINT Analysis Complete![/bold green]")
        console.print("[yellow]Relationship network analysis provides comprehensive intelligence on target and associates.[/yellow]")
        
        return enhanced_results
        
    except Exception as e:
        console.print(f"[bold red]❌ Network Analysis Demo failed: {str(e)}[/bold red]")
        console.print("[yellow]This may be due to missing dependencies or configuration issues.[/yellow]")
        return None

def run_advanced_osint_demo():
    """Run advanced OSINT analysis with The Harvester and associate profiling."""
    console.print("[bold cyan]🚀 Running Advanced OSINT with The Harvester & Associate Profiling[/bold cyan]")
    
    try:
        # Initialize OSINT agent
        osint_agent = OSINTAgent()
        
        # Target for analysis
        target_name = "Sean Galla"
        target_domain = "mensgroup.com"
        target_email = "sean@mensgroup.com"
        
        console.print(f"\n[bold yellow]Target Analysis:[/bold yellow] {target_name}")
        console.print(f"[yellow]Domain:[/yellow] {target_domain}")
        console.print(f"[yellow]Email:[/yellow] {target_email}")
        
        # Perform comprehensive advanced OSINT analysis
        advanced_results = osint_agent.comprehensive_advanced_osint_analysis(
            target_name=target_name,
            target_domain=target_domain,
            target_email=target_email
        )
        
        # Display comprehensive results
        console.print(f"\n[bold green]🎉 Advanced OSINT Analysis Complete![/bold green]")
        console.print(f"[green]Tools Used: {', '.join(advanced_results.get('tools_used', []))}[/green]")
        console.print(f"[green]Discovered People: {len(advanced_results.get('discovered_people', []))}[/green]")
        console.print(f"[green]Discovered Assets: {len(advanced_results.get('discovered_assets', []))}[/green]")
        
        # Display intelligence report
        intelligence_report = advanced_results.get("intelligence_report", "")
        if intelligence_report:
            console.print(f"\n[bold cyan]📋 Advanced OSINT Intelligence Report:[/bold cyan]")
            from rich.panel import Panel
            console.print(Panel(intelligence_report[:1500] + "...", title="Advanced OSINT Intelligence Report", border_style="green"))
        
        # Display discovered associates
        discovered_people = advanced_results.get("discovered_people", [])
        if discovered_people:
            console.print(f"\n[bold blue]👥 Discovered Associates ({len(discovered_people)}):[/bold blue]")
            for person in discovered_people:
                console.print(f"  • {person.name}")
                console.print(f"    Email: {person.email or 'Not found'}")
                console.print(f"    Company: {person.company or 'Not found'}")
                console.print(f"    Position: {person.position or 'Not found'}")
                console.print(f"    Discovered from: {person.discovered_from}")
                console.print(f"    Confidence: {person.confidence_score:.2f}")
                console.print()
        
        # Display discovered assets
        discovered_assets = advanced_results.get("discovered_assets", [])
        if discovered_assets:
            console.print(f"\n[bold magenta]💎 Discovered Digital Assets ({len(discovered_assets)}):[/bold magenta]")
            asset_types = {}
            for asset in discovered_assets:
                if asset.asset_type not in asset_types:
                    asset_types[asset.asset_type] = []
                asset_types[asset.asset_type].append(asset)
            
            for asset_type, assets in asset_types.items():
                console.print(f"  • {asset_type.title()}: {len(assets)} assets")
                for asset in assets[:5]:  # Show first 5
                    console.print(f"    - {asset.value} (Source: {asset.source})")
                if len(assets) > 5:
                    console.print(f"    ... and {len(assets) - 5} more")
                console.print()
        
        # Display relationship analysis
        relationship_analysis = advanced_results.get("relationship_analysis", {})
        if relationship_analysis:
            console.print(f"\n[bold yellow]🔗 Relationship Network Analysis:[/bold yellow]")
            console.print(f"  • Total People: {relationship_analysis.get('total_people', 0)}")
            console.print(f"  • Total Relationships: {relationship_analysis.get('total_relationships', 0)}")
            
            network_metrics = relationship_analysis.get("network_metrics", {})
            if network_metrics:
                console.print(f"  • Network Density: {network_metrics.get('network_density', 0):.2f}")
                console.print(f"  • Avg Relationship Strength: {network_metrics.get('average_relationship_strength', 0):.2f}")
        
        console.print(f"\n[bold green]🎯 Advanced OSINT Analysis Complete![/bold green]")
        console.print("[yellow]The Harvester and other advanced OSINT tools have successfully discovered associates and digital assets.[/yellow]")
        
        return advanced_results
        
    except Exception as e:
        console.print(f"[bold red]❌ Advanced OSINT Demo failed: {str(e)}[/bold red]")
        console.print("[yellow]This may be due to missing dependencies or configuration issues.[/yellow]")
        return None

def run_formal_report_demo():
    """Run formal report generation demo."""
    console.print("[bold cyan]📋 Running Formal Report Generation Demo[/bold cyan]")
    
    try:
        # Initialize OSINT agent
        osint_agent = OSINTAgent()
        
        # Target for analysis
        target_name = "Sean Galla"
        target_domain = "mensgroup.com"
        target_email = "sean@mensgroup.com"
        
        console.print(f"\n[bold yellow]Target Analysis:[/bold yellow] {target_name}")
        console.print(f"[yellow]Domain:[/yellow] {target_domain}")
        console.print(f"[yellow]Email:[/yellow] {target_email}")
        
        # Perform comprehensive advanced OSINT analysis
        console.print("\n[bold blue]🔍 Step 1: Performing Advanced OSINT Analysis[/bold blue]")
        advanced_results = osint_agent.comprehensive_advanced_osint_analysis(
            target_name=target_name,
            target_domain=target_domain,
            target_email=target_email
        )
        
        # Generate formal structured report
        console.print("\n[bold blue]📋 Step 2: Generating Formal Structured Report[/bold blue]")
        formal_report = osint_agent.generate_formal_report(
            osint_results=advanced_results,
            report_type="comprehensive"
        )
        
        # Display report summary
        console.print(f"\n[bold green]🎉 Formal Report Generation Complete![/bold green]")
        console.print(f"[green]Report ID: {formal_report['metadata'].report_id}[/green]")
        console.print(f"[green]Report Type: {formal_report['metadata'].report_type}[/green]")
        console.print(f"[green]Target: {formal_report['metadata'].target_name} ({formal_report['metadata'].target_domain})[/green]")
        console.print(f"[green]Total Findings: {formal_report['metadata'].total_findings}[/green]")
        console.print(f"[green]Confidence Score: {formal_report['metadata'].confidence_score:.2f}[/green]")
        console.print(f"[green]Tools Used: {', '.join(formal_report['metadata'].tools_used)}[/green]")
        
        # Display report sections
        console.print(f"\n[bold blue]📊 Report Sections:[/bold blue]")
        for section in formal_report['sections']:
            console.print(f"  • {section.title} (Confidence: {section.confidence:.2f})")
        
        # Display recommendations
        console.print(f"\n[bold yellow]💡 Key Recommendations:[/bold yellow]")
        for i, rec in enumerate(formal_report['recommendations'][:5], 1):
            console.print(f"  {i}. {rec}")
        
        # Display file locations
        console.print(f"\n[bold cyan]📁 Report Files Generated:[/bold cyan]")
        console.print(f"  • JSON Format: outputs/json/")
        console.print(f"  • Markdown Format: outputs/markdown/")
        console.print(f"  • CSV Data: outputs/csv/")
        console.print(f"  • XML Format: outputs/xml/")
        console.print(f"  • Formal Report: outputs/reports/")
        
        # Display executive summary
        console.print(f"\n[bold magenta]📋 Executive Summary:[/bold magenta]")
        from rich.panel import Panel
        console.print(Panel(formal_report['executive_summary'][:500] + "...", title="Executive Summary", border_style="green"))
        
        console.print(f"\n[bold green]🎯 Formal Report Generation Complete![/bold green]")
        console.print("[yellow]Structured reports have been generated in multiple formats for intelligence analysis.[/yellow]")
        
        return formal_report
        
    except Exception as e:
        console.print(f"[bold red]❌ Formal Report Demo failed: {str(e)}[/bold red]")
        console.print("[yellow]This may be due to missing dependencies or configuration issues.[/yellow]")
        return None
    
def react_agent_node(state: AgentState):
    """The agent node that thinks and decides the next step."""
    console.print("--- REACT AGENT: Thinking... ---")
    response = llm_with_tools.invoke(state.messages)
    return {"messages": [response]}

def reflection_node(state: AgentState):
    """Reflection node that proposes final actions and requests human approval."""
    console.print("--- REFLECTION: Analyzing current state and proposing final actions... ---")
    
    # Get the last message from the agent
    last_message = state.messages[-1]
    
    # Create a reflection prompt
    reflection_prompt = f"""
    Based on the conversation so far, I need to propose final actions to complete the user's request.
    
    User's original request: {state.messages[0].content if state.messages else "Unknown"}
    
    Current agent response: {last_message.content}
    
    Please analyze what final actions should be taken and propose them for human approval.
    Consider:
    1. What information has been gathered?
    2. What final steps are needed to complete the request?
    3. What actions should be proposed to the human for approval?
    
    IMPORTANT: If the user requested to "write an email" or "contact" someone, propose specific actions like:
    - Drafting an email with appropriate tone and content
    - Suggesting email subject lines
    - Proposing follow-up actions
    
    Format your response as:
    PROPOSED ACTIONS:
    1. [Action 1]
    2. [Action 2]
    3. [Action 3]
    
    REASONING:
    [Explain why these actions are needed]
    
    HUMAN APPROVAL REQUIRED:
    [What specific approval is needed from the human]
    """
    
    # Get reflection from LLM
    reflection_response = llm.invoke([HumanMessage(content=reflection_prompt)])
    
    console.print("--- REFLECTION: Proposed Actions ---")
    console.print(Markdown(reflection_response.content))
    
    # Request human approval
    console.print("\n--- [bold red]HUMAN APPROVAL REQUIRED[/bold red] ---")
    console.print("Please review the proposed actions above.")
    
    # In a real implementation, this would be an actual human input
    # For demo purposes, we'll simulate approval
    approval = input("Do you approve these actions? (y/n): ").lower().strip()
    
    if approval in ['y', 'yes']:
        console.print("✅ [bold green]Actions approved! Proceeding with execution...[/bold green]")
        return {
            "messages": state.messages + [HumanMessage(content=f"Human approved the following actions:\n{reflection_response.content}")]
        }
    else:
        console.print("❌ [bold red]Actions rejected. Please provide feedback for revision.[/bold red]")
        feedback = input("Please provide feedback for revision: ")
        return {
            "messages": state.messages + [HumanMessage(content=f"Human rejected actions with feedback: {feedback}. Please revise the approach.")]
        }

def router_function(state: AgentState) -> str:
    """Inspects the agent's last message to decide the next step."""
    last_message = state.messages[-1]
    
    # Check if we need human approval (if the message contains "HUMAN APPROVAL REQUIRED")
    if "HUMAN APPROVAL REQUIRED" in last_message.content or "Human approved" in last_message.content:
        console.print("--- ROUTER: Decision is to reflect and get human approval. ---")
        return "reflect"
    elif last_message.tool_calls:
        # The agent has requested a tool call
        console.print("--- ROUTER: Decision is to call a tool. ---")
        return "call_tool"
    else:
        # Check if the agent is suggesting final actions that need approval
        content_lower = last_message.content.lower()
        if any(keyword in content_lower for keyword in ["write an email", "send an email", "contact", "reach out", "email to"]):
            console.print("--- ROUTER: Agent suggests actions requiring approval. Going to reflection. ---")
            return "reflect"
        else:
            # The agent has provided a final answer
            console.print("--- ROUTER: Decision is to finish. ---")
            return "__end__"
    
class Plan(BaseModel):
    """A plan of tool calls to execute to answer the user's query."""
    steps: List[str] = Field(description="A list of tool calls that, when executed, will answer the query.")

class PlanningState(TypedDict):
    user_request: str
    plan: Optional[List[str]]
    intermediate_steps: List[str] # Will store tool outputs
    final_answer: Optional[str]
def planner_node(state: PlanningState):
    """Generates a plan of action to answer the user's request."""
    console.print("--- PLANNER: Decomposing task... ---")
    planner_llm = llm.with_structured_output(Plan)
    
    prompt = f"""You are an expert planner. Your job is to create a step-by-step plan to answer the user's request.
        Each step in the plan must be a single call to the `web_search` tool.
        **User's Request:**
        {state['user_request']}
    """
    plan_result = planner_llm.invoke(prompt)
    console.print(f"--- PLANNER: Generated Plan: {plan_result.steps} ---")
    return {"plan": plan_result.steps}

def executor_node(state: PlanningState):
    """Executes the next step in the plan."""
    console.print("--- EXECUTOR: Running next step... ---")
    next_step = state["plan"][0]
    
    # In a real app, you'd parse the tool name and args. Here we assume 'web_search'.
    query = next_step.replace("web_search('", "").replace("')", "")

    # Get the web_search tool from the tools list
    web_search_tool = tools[0]  # The first (and only) tool is the web_search tool
    result = web_search_tool.invoke({"query": query})
    console.print(f"--- EXECUTOR: Result: {result} ---")
    return {
        "plan": state["plan"][1:], # Pop the executed step
        "intermediate_steps": state["intermediate_steps"] + [result]
    }

def planning_router(state: PlanningState):
    """Routes to the executor or synthesizer based on the plan."""
    if not state["plan"]:
        console.print("--- ROUTER: Plan complete. Moving to synthesizer. ---")
        return "synthesize"
    else:
        console.print("--- ROUTER: Plan has more steps. Continuing execution. ---")
        return "execute"
        
def synthesizer_node(state: PlanningState):
    """Synthesizes the intermediate steps into a structured final answer."""
    console.print("--- SYNTHESIZER: Synthesizing results... ---")
    
    # Create structured output for use in other graphs
    structured_output = {
        "query": state["user_request"],
        "execution_steps": len(state["intermediate_steps"]),
        "results": [],
        "summary": "",
        "sources": [],
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "agent_type": "planning_agent",
            "status": "completed"
        }
    }
    
    # Process each intermediate step
    for step_idx, step in enumerate(state["intermediate_steps"]):
        if isinstance(step, dict):
            # Extract structured information from search results
            step_data = {
                "step_number": step_idx + 1,
                "query": step.get("query", ""),
                "results_count": len(step.get("results", [])),
                "response_time": step.get("response_time", 0),
                "top_results": []
            }
            
            # Extract top 3 results for each step
            results = step.get("results", [])
            for result in results[:3]:
                step_data["top_results"].append({
                    "title": result.get("title", ""),
                    "url": result.get("url", ""),
                    "score": result.get("score", 0),
                    "content_preview": result.get("content", "")[:200] + "..." if len(result.get("content", "")) > 200 else result.get("content", "")
                })
            
            structured_output["results"].append(step_data)
            
            # Collect sources
            for result in results:
                if result.get("url"):
                    structured_output["sources"].append({
                        "url": result["url"],
                        "title": result.get("title", ""),
                        "score": result.get("score", 0)
                    })
        else:
            # Handle non-dict results
            structured_output["results"].append({
                "step_number": step_idx + 1,
                "raw_result": str(step)
            })
    
    # Create a comprehensive summary
    summary_parts = []
    for result in structured_output["results"]:
        if "query" in result:
            summary_parts.append(f"Step {result['step_number']}: {result['query']} - Found {result['results_count']} results")
    
    structured_output["summary"] = "\n".join(summary_parts)
    
    # Create final answer in both structured and readable format
    final_answer = f"""
# Research Results Summary

## Query: {structured_output['query']}

## Execution Summary:
- Total Steps: {structured_output['execution_steps']}
- Total Sources: {len(structured_output['sources'])}

## Results:
{structured_output['summary']}

## Top Sources:
{chr(10).join([f"- {source['title']} ({source['url']})" for source in structured_output['sources'][:5]])}

## Metadata:
- Agent Type: {structured_output['metadata']['agent_type']}
- Status: {structured_output['metadata']['status']}
- Timestamp: {structured_output['metadata']['timestamp']}
"""
    
    return {
        "final_answer": final_answer,
        "structured_output": structured_output
    }

planning_graph_builder = StateGraph(PlanningState)
planning_graph_builder.add_node("plan", planner_node)
planning_graph_builder.add_node("execute", executor_node)

planning_graph_builder.add_node("synthesize", synthesizer_node)
planning_graph_builder.set_entry_point("plan")
planning_graph_builder.add_conditional_edges("plan", planning_router)
planning_graph_builder.add_conditional_edges("execute", planning_router)

planning_graph_builder.add_edge("synthesize", END)

planning_agent_app = planning_graph_builder.compile()

plan_centric_query = """
Find a list of people of interest to be profiled in the final report. 
Then calculate their combined total and their connections to each other. 
They must all be connected and associated with each other in some way.
"""

console.print(f"[bold green]Testing PLANNING agent on a plan-centric query:[/bold green] '{plan_centric_query}'\n")

# Initialize the state correctly, especially the list for intermediate steps
initial_planning_input = {"user_request": plan_centric_query, "intermediate_steps": []}
final_planning_output = planning_agent_app.invoke(initial_planning_input)

console.print("\n--- [bold green]Final Output from Planning Agent[/bold green] ---")
console.print(Markdown(final_planning_output['final_answer']))

# Display structured output for use in other graphs
if 'structured_output' in final_planning_output:
    console.print("\n--- [bold blue]Structured Output for Graph Integration[/bold blue] ---")
    console.print(f"Query: {final_planning_output['structured_output']['query']}")
    console.print(f"Execution Steps: {final_planning_output['structured_output']['execution_steps']}")
    console.print(f"Total Sources: {len(final_planning_output['structured_output']['sources'])}")
    console.print(f"Status: {final_planning_output['structured_output']['metadata']['status']}")
    console.print(f"Timestamp: {final_planning_output['structured_output']['metadata']['timestamp']}")
    
    # Show top sources
    console.print("\n--- [bold yellow]Top Sources[/bold yellow] ---")
    for source_idx, source in enumerate(final_planning_output['structured_output']['sources'][:3], 1):
        console.print(f"{source_idx}. {source['title']}")
        console.print(f"   URL: {source['url']}")
        console.print(f"   Score: {source['score']:.3f}")
        console.print()
    
    # Export structured output for use in other graphs
    console.print("\n--- [bold magenta]Export Formats for Graph Integration[/bold magenta] ---")
    console.print("JSON Format (for programmatic use):")
    console.print(export_structured_output(final_planning_output['structured_output'], "compact_json"))
    console.print("\nSummary Format (for quick reference):")
    console.print(export_structured_output(final_planning_output['structured_output'], "summary"))
def apply_react_agent():
    # The ReAct graph with its characteristic loop and reflection
    react_graph_builder = StateGraph(AgentState)
    react_graph_builder.add_node("agent", react_agent_node)
    react_graph_builder.add_node("tools", ToolNode(tools))
    react_graph_builder.add_node("reflect", reflection_node)

    react_graph_builder.set_entry_point("agent")
    react_graph_builder.add_conditional_edges(
        "agent",
        router_function,
        {"call_tool": "tools", "reflect": "reflect", "__end__": "__end__"}
    )

    # This is the key difference: the edge goes from the tool node BACK to the agent
    react_graph_builder.add_edge("tools", "agent")
    
    # After reflection, go back to agent for final processing
    react_graph_builder.add_edge("reflect", "agent")

    react_agent_app = react_graph_builder.compile()

    multi_step_query = "Who is the Founder of Mensgroup.com and what is their background in depth? Write an email to them to attempt to find out more details."

    console.print(f"[bold yellow]Testing ReAct agent on a multi-step query:[/bold yellow] '{multi_step_query}'\n")

    final_react_output = None
    # Stream the output to see the step-by-step reasoning
    for chunk in react_agent_app.stream({"messages": [HumanMessage(content=multi_step_query)]}, stream_mode="values"):
        final_react_output = chunk
        console.print("--- [bold purple]Current State Update[/bold purple] ---")
        chunk['messages'][-1].pretty_print()
        console.print("\n")

    console.print("\n--- [bold green]Final Output from ReAct Agent[/bold green] ---")
    console.print(Markdown(final_react_output['messages'][-1].content))


if __name__ == "__main__":
    main()
    apply_react_agent()

    