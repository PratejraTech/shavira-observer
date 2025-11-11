"""
Streamlit Interface for Agent Network Monitoring

This application provides a real-time dashboard for monitoring multi-agent system
interactions, OSINT analysis, and workflow orchestration.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import networkx as nx
import json
import time
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import sys
from pathlib import Path

# Add src directory to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Import our agent system components
from app import (
    run_simple_demo, run_interactive_demo, run_performance_test,
    run_react_demo, run_osint_demo,
    run_network_analysis_demo, run_advanced_osint_demo, run_formal_report_demo
)
from orchestrator import WorkflowOrchestrator, WorkflowType, WorkflowPriority
from models import MultiAgentState, AgentRole, TaskStatus
from osint_agent import OSINTAgent
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
import io
import contextlib

# Initialize Streamlit page config
st.set_page_config(
    page_title="Agent Network Monitor",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'agent_interactions' not in st.session_state:
    st.session_state.agent_interactions = []
if 'workflow_history' not in st.session_state:
    st.session_state.workflow_history = []
if 'osint_results' not in st.session_state:
    st.session_state.osint_results = {}
if 'performance_metrics' not in st.session_state:
    st.session_state.performance_metrics = {
        'total_workflows': 0,
        'successful_workflows': 0,
        'failed_workflows': 0,
        'average_execution_time': 0,
        'agent_usage_stats': {}
    }

class StreamlitConsole:
    """A console that captures output for Streamlit display."""
    
    def __init__(self):
        self.output_buffer = []
        self.console = Console(file=io.StringIO())
    
    def print(self, *args, **kwargs):
        """Capture print output."""
        output = " ".join(str(arg) for arg in args)
        self.output_buffer.append({
            'timestamp': datetime.now(),
            'message': output,
            'type': kwargs.get('type', 'info')
        })
        st.write(output)
    
    def get_output(self):
        """Get all captured output."""
        return self.output_buffer

def create_agent_interaction_tracker():
    """Create a tracker for agent interactions."""
    
    class AgentInteractionTracker:
        def __init__(self):
            self.interactions = []
            self.current_workflow = None
            self.start_time = None
        
        def start_workflow(self, workflow_type: str, user_request: str):
            """Start tracking a new workflow."""
            self.current_workflow = {
                'id': f"workflow_{len(st.session_state.workflow_history) + 1}",
                'type': workflow_type,
                'user_request': user_request,
                'start_time': datetime.now(),
                'status': 'running',
                'agent_interactions': [],
                'performance_metrics': {}
            }
            self.start_time = datetime.now()
        
        def log_agent_interaction(self, agent_name: str, action: str, details: str = ""):
            """Log an agent interaction."""
            if self.current_workflow:
                interaction = {
                    'timestamp': datetime.now(),
                    'agent': agent_name,
                    'action': action,
                    'details': details,
                    'duration': (datetime.now() - self.start_time).total_seconds() if self.start_time else 0
                }
                self.current_workflow['agent_interactions'].append(interaction)
                st.session_state.agent_interactions.append(interaction)
        
        def complete_workflow(self, success: bool, result: Any = None):
            """Complete the current workflow."""
            if self.current_workflow:
                self.current_workflow['end_time'] = datetime.now()
                self.current_workflow['status'] = 'completed' if success else 'failed'
                self.current_workflow['result'] = result
                self.current_workflow['total_duration'] = (
                    self.current_workflow['end_time'] - self.current_workflow['start_time']
                ).total_seconds()
                
                st.session_state.workflow_history.append(self.current_workflow.copy())
                self.current_workflow = None
    
    return AgentInteractionTracker()

def display_agent_network_graph():
    """Display the agent network as an interactive graph."""
    st.subheader("🤖 Agent Network Topology")
    
    # Create a network graph
    G = nx.DiGraph()
    
    # Add nodes for each agent type
    agents = [
        "Researcher", "Analyst", "Writer", "Critic", 
        "Coordinator", "OSINT Agent", "Reflection Node"
    ]
    
    for agent in agents:
        G.add_node(agent, type="agent")
    
    # Add workflow orchestrator
    G.add_node("Workflow Orchestrator", type="orchestrator")
    
    # Add edges showing the workflow
    edges = [
        ("Workflow Orchestrator", "Coordinator"),
        ("Coordinator", "Researcher"),
        ("Coordinator", "Analyst"),
        ("Coordinator", "Writer"),
        ("Coordinator", "Critic"),
        ("Coordinator", "OSINT Agent"),
        ("Researcher", "Coordinator"),
        ("Analyst", "Coordinator"),
        ("Writer", "Coordinator"),
        ("Critic", "Coordinator"),
        ("OSINT Agent", "Coordinator"),
        ("Coordinator", "Reflection Node"),
        ("Reflection Node", "Workflow Orchestrator")
    ]
    
    G.add_edges_from(edges)
    
    # Create plotly network visualization
    pos = nx.spring_layout(G, k=3, iterations=50)
    
    edge_x = []
    edge_y = []
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
    
    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=2, color='#888'),
        hoverinfo='none',
        mode='lines'
    )
    
    node_x = []
    node_y = []
    node_text = []
    node_colors = []
    
    for node in G.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        node_text.append(node)
        
        # Color nodes based on type
        if G.nodes[node].get('type') == 'orchestrator':
            node_colors.append('red')
        else:
            node_colors.append('lightblue')
    
    node_trace = go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        hoverinfo='text',
        text=node_text,
        textposition="middle center",
        marker=dict(
            size=50,
            color=node_colors,
            line=dict(width=2, color='black')
        )
    )
    
    fig = go.Figure(data=[edge_trace, node_trace],
                   layout=go.Layout(
                       title=dict(text='Agent Network Architecture', font=dict(size=16)),
                       showlegend=False,
                       hovermode='closest',
                       margin=dict(b=20,l=5,r=5,t=40),
                       annotations=[ dict(
                           text="Network shows agent coordination and workflow routing",
                           showarrow=False,
                           xref="paper", yref="paper",
                           x=0.005, y=-0.002,
                           xanchor="left", yanchor="bottom",
                           font=dict(color="gray", size=12)
                       )],
                       xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                       yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
                   ))
    
    st.plotly_chart(fig, use_container_width=True)

def display_real_time_metrics():
    """Display real-time performance metrics."""
    st.subheader("📊 Real-Time Performance Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Workflows",
            value=st.session_state.performance_metrics['total_workflows'],
            delta=None
        )
    
    with col2:
        success_rate = 0
        if st.session_state.performance_metrics['total_workflows'] > 0:
            success_rate = (
                st.session_state.performance_metrics['successful_workflows'] / 
                st.session_state.performance_metrics['total_workflows'] * 100
            )
        st.metric(
            label="Success Rate",
            value=f"{success_rate:.1f}%",
            delta=None
        )
    
    with col3:
        st.metric(
            label="Avg Execution Time",
            value=f"{st.session_state.performance_metrics['average_execution_time']:.2f}s",
            delta=None
        )
    
    with col4:
        active_agents = len(st.session_state.performance_metrics['agent_usage_stats'])
        st.metric(
            label="Active Agents",
            value=active_agents,
            delta=None
        )

def display_agent_interactions():
    """Display recent agent interactions."""
    st.subheader("🔄 Recent Agent Interactions")
    
    if not st.session_state.agent_interactions:
        st.info("No agent interactions recorded yet.")
        return
    
    # Create a DataFrame for better display
    df = pd.DataFrame(st.session_state.agent_interactions)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.sort_values('timestamp', ascending=False)
    
    # Display the most recent interactions
    st.dataframe(
        df[['timestamp', 'agent', 'action', 'details']].head(10),
        use_container_width=True
    )
    
    # Create a timeline chart
    if len(df) > 1:
        fig = px.timeline(
            df.head(20), 
            x_start='timestamp', 
            x_end='timestamp',
            y='agent',
            color='action',
            title="Agent Interaction Timeline"
        )
        st.plotly_chart(fig, use_container_width=True)

def display_workflow_history():
    """Display workflow execution history."""
    st.subheader("📋 Workflow Execution History")
    
    if not st.session_state.workflow_history:
        st.info("No workflows executed yet.")
        return
    
    # Create workflow summary
    workflow_df = pd.DataFrame([
        {
            'ID': wf['id'],
            'Type': wf['type'],
            'Status': wf['status'],
            'Duration (s)': wf.get('total_duration', 0),
            'Start Time': wf['start_time'],
            'Agent Count': len(wf.get('agent_interactions', []))
        }
        for wf in st.session_state.workflow_history
    ])
    
    st.dataframe(workflow_df, use_container_width=True)
    
    # Status distribution pie chart
    if len(workflow_df) > 0:
        status_counts = workflow_df['Status'].value_counts()
        fig = px.pie(
            values=status_counts.values,
            names=status_counts.index,
            title="Workflow Status Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

def run_agent_demo_with_tracking(demo_type: str, user_input: str = ""):
    """Run an agent demo with interaction tracking."""
    tracker = create_agent_interaction_tracker()
    
    try:
        tracker.start_workflow(demo_type, user_input)
        
        # Create a progress bar
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Track the demo execution
        if demo_type == "simple":
            status_text.text("Running Simple Multi-Agent Demo...")
            progress_bar.progress(25)
            tracker.log_agent_interaction("Coordinator", "Initialize", "Starting simple multi-agent workflow")
            
            result = run_simple_demo()
            progress_bar.progress(50)
            tracker.log_agent_interaction("Researcher", "Research", "Gathering information")
            tracker.log_agent_interaction("Analyst", "Analyze", "Processing data")
            tracker.log_agent_interaction("Writer", "Write", "Generating content")
            
            progress_bar.progress(75)
            tracker.log_agent_interaction("Critic", "Critique", "Reviewing output")
            
            progress_bar.progress(100)
            tracker.complete_workflow(True, result)
            status_text.text("✅ Simple Multi-Agent Demo Completed!")
            
        elif demo_type == "osint":
            status_text.text("Running OSINT Intelligence Demo...")
            progress_bar.progress(25)
            tracker.log_agent_interaction("OSINT Agent", "Initialize", "Starting OSINT analysis")
            
            result = run_osint_demo()
            progress_bar.progress(50)
            tracker.log_agent_interaction("OSINT Agent", "Social Media Recon", "Analyzing social media presence")
            tracker.log_agent_interaction("OSINT Agent", "Professional Intel", "Gathering professional information")
            
            progress_bar.progress(75)
            tracker.log_agent_interaction("OSINT Agent", "Digital Footprint", "Analyzing digital assets")
            
            progress_bar.progress(100)
            tracker.complete_workflow(True, result)
            status_text.text("✅ OSINT Intelligence Demo Completed!")
            
        elif demo_type == "network":
            status_text.text("Running Network Analysis Demo...")
            progress_bar.progress(25)
            tracker.log_agent_interaction("OSINT Agent", "Initialize", "Starting network analysis")
            
            result = run_network_analysis_demo()
            progress_bar.progress(50)
            tracker.log_agent_interaction("OSINT Agent", "Relationship Analysis", "Building relationship network")
            
            progress_bar.progress(75)
            tracker.log_agent_interaction("OSINT Agent", "Network Metrics", "Calculating network statistics")
            
            progress_bar.progress(100)
            tracker.complete_workflow(True, result)
            status_text.text("✅ Network Analysis Demo Completed!")
            
        elif demo_type == "advanced":
            status_text.text("Running Advanced OSINT Demo...")
            progress_bar.progress(25)
            tracker.log_agent_interaction("Advanced OSINT", "Initialize", "Starting advanced OSINT analysis")
            
            result = run_advanced_osint_demo()
            progress_bar.progress(50)
            tracker.log_agent_interaction("The Harvester", "Email Discovery", "Discovering email addresses")
            tracker.log_agent_interaction("WHOIS", "Domain Lookup", "Gathering domain information")
            tracker.log_agent_interaction("DNS Recon", "DNS Analysis", "Analyzing DNS records")
            
            progress_bar.progress(75)
            tracker.log_agent_interaction("Shodan", "Device Search", "Searching internet-connected devices")
            tracker.log_agent_interaction("Censys", "Certificate Search", "Analyzing SSL certificates")
            
            progress_bar.progress(100)
            tracker.complete_workflow(True, result)
            status_text.text("✅ Advanced OSINT Demo Completed!")
            
        elif demo_type == "report":
            status_text.text("Running Formal Report Generation Demo...")
            progress_bar.progress(25)
            tracker.log_agent_interaction("Report Generator", "Initialize", "Starting formal report generation")
            
            result = run_formal_report_demo()
            progress_bar.progress(50)
            tracker.log_agent_interaction("Report Generator", "Data Collection", "Gathering OSINT data")
            tracker.log_agent_interaction("Report Generator", "Analysis", "Processing intelligence")
            
            progress_bar.progress(75)
            tracker.log_agent_interaction("Report Generator", "Report Creation", "Generating structured reports")
            
            progress_bar.progress(100)
            tracker.complete_workflow(True, result)
            status_text.text("✅ Formal Report Generation Demo Completed!")
            
        # Update performance metrics
        st.session_state.performance_metrics['total_workflows'] += 1
        st.session_state.performance_metrics['successful_workflows'] += 1
        
        return result
        
    except Exception as e:
        tracker.log_agent_interaction("System", "Error", f"Demo failed: {str(e)}")
        tracker.complete_workflow(False, str(e))
        st.session_state.performance_metrics['total_workflows'] += 1
        st.session_state.performance_metrics['failed_workflows'] += 1
        st.error(f"Demo failed: {str(e)}")
        return None

def main():
    """Main Streamlit application."""
    
    # Header
    st.title("🤖 Agent Network Monitor")
    st.markdown("Real-time monitoring and control of the multi-agent intelligence system")
    
    # Sidebar for controls
    with st.sidebar:
        st.header("🎛️ Control Panel")
        
        # Demo selection
        demo_type = st.selectbox(
            "Select Demo Type",
            ["simple", "osint", "network", "advanced", "report"],
            help="Choose which agent demo to run"
        )
        
        # User input
        user_input = st.text_area(
            "User Request (Optional)",
            placeholder="Enter your request for the agents...",
            help="Optional input for the agent system"
        )
        
        # Run button
        if st.button("🚀 Run Demo", type="primary"):
            with st.spinner("Running agent demo..."):
                result = run_agent_demo_with_tracking(demo_type, user_input)
                if result:
                    st.success("Demo completed successfully!")
        
        # Clear data button
        if st.button("🗑️ Clear All Data"):
            st.session_state.agent_interactions = []
            st.session_state.workflow_history = []
            st.session_state.osint_results = {}
            st.session_state.performance_metrics = {
                'total_workflows': 0,
                'successful_workflows': 0,
                'failed_workflows': 0,
                'average_execution_time': 0,
                'agent_usage_stats': {}
            }
            st.success("All data cleared!")
    
    # Main content area
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🏠 Dashboard", 
        "🤖 Agent Network", 
        "📊 Metrics", 
        "🔄 Interactions", 
        "📋 Workflows"
    ])
    
    with tab1:
        st.header("📈 System Overview")
        
        # Quick stats
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Workflows", st.session_state.performance_metrics['total_workflows'])
        with col2:
            st.metric("Successful", st.session_state.performance_metrics['successful_workflows'])
        with col3:
            st.metric("Failed", st.session_state.performance_metrics['failed_workflows'])
        with col4:
            st.metric("Success Rate", 
                     f"{(st.session_state.performance_metrics['successful_workflows'] / max(1, st.session_state.performance_metrics['total_workflows']) * 100):.1f}%")
        
        # Recent activity
        st.subheader("🕐 Recent Activity")
        if st.session_state.agent_interactions:
            recent_interactions = st.session_state.agent_interactions[-5:]
            for interaction in recent_interactions:
                st.write(f"**{interaction['timestamp'].strftime('%H:%M:%S')}** - {interaction['agent']}: {interaction['action']}")
        else:
            st.info("No recent activity")
    
    with tab2:
        display_agent_network_graph()
    
    with tab3:
        display_real_time_metrics()
        
        # Agent usage statistics
        if st.session_state.agent_interactions:
            st.subheader("📈 Agent Usage Statistics")
            
            # Count agent usage
            agent_counts = {}
            for interaction in st.session_state.agent_interactions:
                agent = interaction['agent']
                agent_counts[agent] = agent_counts.get(agent, 0) + 1
            
            if agent_counts:
                # Create bar chart
                df_agents = pd.DataFrame(list(agent_counts.items()), columns=['Agent', 'Interactions'])
                fig = px.bar(df_agents, x='Agent', y='Interactions', title="Agent Interaction Count")
                st.plotly_chart(fig, use_container_width=True)
    
    with tab4:
        display_agent_interactions()
    
    with tab5:
        display_workflow_history()
    
    # Auto-refresh
    if st.checkbox("🔄 Auto-refresh (5s)", value=False):
        time.sleep(5)
        st.rerun()

if __name__ == "__main__":
    main()
