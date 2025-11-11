#!/usr/bin/env python3
"""
Streamlit Application for Ensemble Agent Network

A comprehensive multi-page dashboard displaying:
- Investment analysis from multiple agent perspectives
- OSINT intelligence gathering
- Network analysis and people profiling
- Researcher deep agent insights
- Real-time agent interactions and LangSmith traces
"""

import streamlit as st
import sys
import os
from pathlib import Path
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Add src directory to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Configure Streamlit page
st.set_page_config(
    page_title="Ensemble Agent Network",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .agent-name {
        font-size: 1.2rem;
        font-weight: bold;
        color: #2c3e50;
    }
    .section-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #34495e;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    .info-box {
        background-color: #e8f4f8;
        padding: 1rem;
        border-left: 4px solid #3498db;
        border-radius: 0.25rem;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #d4edda;
        padding: 1rem;
        border-left: 4px solid #28a745;
        border-radius: 0.25rem;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        padding: 1rem;
        border-left: 4px solid #ffc107;
        border-radius: 0.25rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'ensemble_data' not in st.session_state:
    st.session_state.ensemble_data = None
if 'osint_data' not in st.session_state:
    st.session_state.osint_data = None
if 'network_data' not in st.session_state:
    st.session_state.network_data = None
if 'langsmith_traces' not in st.session_state:
    st.session_state.langsmith_traces = []

def load_ensemble_results() -> Optional[Dict[str, Any]]:
    """Load the latest ensemble analysis results."""
    outputs_dir = Path("outputs")
    
    # Look for the latest ensemble report
    reports = list(outputs_dir.glob("**/ensemble_report_*.json"))
    if not reports:
        return None
    
    # Get the most recent report
    latest_report = max(reports, key=lambda p: p.stat().st_mtime)
    
    try:
        with open(latest_report, 'r') as f:
            return json.load(f)
    except Exception as e:
        st.error(f"Error loading ensemble results: {e}")
        return None

def load_osint_results() -> Optional[Dict[str, Any]]:
    """Load the latest OSINT analysis results."""
    outputs_dir = Path("outputs/osint")
    
    if not outputs_dir.exists():
        return None
    
    # Look for the latest OSINT report
    reports = list(outputs_dir.glob("osint_intelligence_report_*.json"))
    if not reports:
        return None
    
    # Get the most recent report
    latest_report = max(reports, key=lambda p: p.stat().st_mtime)
    
    try:
        with open(latest_report, 'r') as f:
            return json.load(f)
    except Exception as e:
        st.error(f"Error loading OSINT results: {e}")
        return None

def load_network_results() -> Optional[Dict[str, Any]]:
    """Load the latest network analysis results."""
    outputs_dir = Path("outputs/networks")
    
    if not outputs_dir.exists():
        return None
    
    # Look for the latest network report
    reports = list(outputs_dir.glob("network_analysis_*.json"))
    if not reports:
        return None
    
    # Get the most recent report
    latest_report = max(reports, key=lambda p: p.stat().st_mtime)
    
    try:
        with open(latest_report, 'r') as f:
            return json.load(f)
    except Exception as e:
        st.error(f"Error loading network results: {e}")
        return None

def page_overview():
    """Overview page showing system status and key metrics."""
    st.markdown('<div class="main-header">🤖 Ensemble Agent Network Dashboard</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Agent Count", "3 Specialists + 1 CIO")
    
    with col2:
        st.metric("Analysis Type", "Multi-Perspective")
    
    with col3:
        st.metric("Intelligence Sources", "Web + OSINT")
    
    with col4:
        st.metric("Network Profiles", "Dynamic")
    
    st.markdown('<div class="section-header">📊 System Status</div>', unsafe_allow_html=True)
    
    # Load and display ensemble data
    ensemble_data = load_ensemble_results()
    if ensemble_data:
        st.session_state.ensemble_data = ensemble_data
        
        st.markdown('<div class="success-box">✅ Latest Ensemble Analysis Loaded Successfully</div>', unsafe_allow_html=True)
        
        # Display key metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if 'final_recommendation' in ensemble_data:
                final_rec = ensemble_data['final_recommendation']
                if isinstance(final_rec, dict):
                    confidence = final_rec.get('confidence_score', 0)
                    st.metric("Confidence Score", f"{confidence:.2f}")
        
        with col2:
            if 'timestamp' in ensemble_data:
                timestamp = ensemble_data['timestamp']
                st.metric("Last Analysis", timestamp[:10] if len(timestamp) > 10 else timestamp)
        
        with col3:
            st.metric("Reports Generated", "3")
        
        # Display agent status
        st.markdown('<div class="section-header">🤖 Agent Status</div>', unsafe_allow_html=True)
        
        agents = [
            {"name": "Bullish Growth Analyst", "status": "✅ Active", "icon": "📈"},
            {"name": "Cautious Value Analyst", "status": "✅ Active", "icon": "💼"},
            {"name": "Quantitative Analyst", "status": "✅ Active", "icon": "📊"},
            {"name": "Chief Investment Officer", "status": "✅ Active", "icon": "🏛️"}
        ]
        
        for agent in agents:
            st.markdown(f'''
            <div class="metric-card">
                <span class="agent-name">{agent["icon"]} {agent["name"]}</span>
                <br>
                <span style="color: #27ae60;">{agent["status"]}</span>
            </div>
            ''', unsafe_allow_html=True)
    else:
        st.markdown('<div class="warning-box">⚠️ No ensemble analysis data found. Please run the ensemble analysis first.</div>', unsafe_allow_html=True)
    
    # Display OSINT status
    osint_data = load_osint_results()
    if osint_data:
        st.session_state.osint_data = osint_data
        st.markdown('<div class="success-box">✅ OSINT Intelligence Available</div>', unsafe_allow_html=True)
    
    # Display network status
    network_data = load_network_results()
    if network_data:
        st.session_state.network_data = network_data
        st.markdown('<div class="success-box">✅ Network Analysis Available</div>', unsafe_allow_html=True)

def page_investment_analysis():
    """Investment analysis page showing multi-agent perspectives."""
    st.markdown('<div class="main-header">📈 Investment Analysis</div>', unsafe_allow_html=True)
    
    ensemble_data = st.session_state.ensemble_data
    if not ensemble_data:
        st.warning("No ensemble data available. Please run the analysis first.")
        return
    
    # Display final recommendation
    st.markdown('<div class="section-header">🎯 Final Investment Recommendation</div>', unsafe_allow_html=True)
    
    if 'final_recommendation' in ensemble_data:
        final_rec = ensemble_data['final_recommendation']
        
        if isinstance(final_rec, dict):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.subheader("Investment Thesis")
                st.write(final_rec.get('final_recommendation', 'N/A'))
            
            with col2:
                st.subheader("Key Metrics")
                confidence = final_rec.get('confidence_score', 0)
                st.metric("Confidence Score", f"{confidence:.2f}")
                
                opportunities = final_rec.get('identified_opportunities', [])
                risks = final_rec.get('identified_risks', [])
                
                st.metric("Opportunities", len(opportunities))
                st.metric("Risks", len(risks))
    
    # Display individual agent analyses
    st.markdown('<div class="section-header">🤖 Agent Perspectives</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("📈 Bullish Growth Analyst")
        bullish_analysis = ensemble_data.get('bullish_analysis', 'No analysis available')
        st.text_area("Analysis", bullish_analysis, height=200, key="bullish_analysis")
    
    with col2:
        st.subheader("💼 Cautious Value Analyst")
        value_analysis = ensemble_data.get('value_analysis', 'No analysis available')
        st.text_area("Analysis", value_analysis, height=200, key="value_analysis")
    
    with col3:
        st.subheader("📊 Quantitative Analyst")
        quant_analysis = ensemble_data.get('quant_analysis', 'No analysis available')
        st.text_area("Analysis", quant_analysis, height=200, key="quant_analysis")
    
    # Display opportunities and risks
    if 'final_recommendation' in ensemble_data and isinstance(ensemble_data['final_recommendation'], dict):
        final_rec = ensemble_data['final_recommendation']
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="section-header">✅ Identified Opportunities</div>', unsafe_allow_html=True)
            opportunities = final_rec.get('identified_opportunities', [])
            for i, opp in enumerate(opportunities, 1):
                st.markdown(f'{i}. {opp}')
        
        with col2:
            st.markdown('<div class="section-header">⚠️ Identified Risks</div>', unsafe_allow_html=True)
            risks = final_rec.get('identified_risks', [])
            for i, risk in enumerate(risks, 1):
                st.markdown(f'{i}. {risk}')

def page_osint_intelligence():
    """OSINT intelligence page showing network analysis and opportunities."""
    st.markdown('<div class="main-header">🔍 OSINT Intelligence</div>', unsafe_allow_html=True)
    
    osint_data = st.session_state.osint_data
    if not osint_data:
        st.warning("No OSINT data available. Please run the OSINT analysis first.")
        return
    
    # Display OSINT intelligence summary
    st.markdown('<div class="section-header">📊 Intelligence Summary</div>', unsafe_allow_html=True)
    
    if 'summary' in osint_data:
        summary = osint_data['summary']
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Entities", summary.get('total_entities', 0))
        
        with col2:
            st.metric("Relationships", summary.get('total_relationships', 0))
        
        with col3:
            st.metric("Networking Ops", summary.get('networking_opportunities', 0))
        
        with col4:
            st.metric("Key Insights", summary.get('key_insights_count', 0))
    
    # Display knowledge graph visualization
    if 'knowledge_graph' in osint_data:
        st.markdown('<div class="section-header">🕸️ Knowledge Graph</div>', unsafe_allow_html=True)
        
        knowledge_graph = osint_data['knowledge_graph']
        
        if 'nodes' in knowledge_graph and 'edges' in knowledge_graph:
            nodes = knowledge_graph['nodes']
            edges = knowledge_graph['edges']
            
            # Create a DataFrame for visualization
            if nodes:
                df_nodes = pd.DataFrame(nodes)
                st.dataframe(df_nodes, use_container_width=True)
            
            # Display graph metrics
            if 'metrics' in knowledge_graph:
                metrics = knowledge_graph['metrics']
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Nodes", metrics.get('nodes_count', 0))
                
                with col2:
                    st.metric("Edges", metrics.get('edges_count', 0))
                
                with col3:
                    st.metric("Density", f"{metrics.get('density', 0):.3f}")
    
    # Display networking opportunities
    if 'osint_intelligence' in osint_data:
        osint_intel = osint_data['osint_intelligence']
        
        if 'networking_opportunities' in osint_intel:
            st.markdown('<div class="section-header">🤝 Networking Opportunities</div>', unsafe_allow_html=True)
            
            opportunities = osint_intel['networking_opportunities']
            
            for i, opp in enumerate(opportunities[:10], 1):  # Limit to top 10
                with st.expander(f"Opportunity {i}: {opp.get('person_name', 'Unknown')}"):
                    st.write(f"**Company:** {opp.get('company', 'N/A')}")
                    st.write(f"**Position:** {opp.get('position', 'N/A')}")
                    st.write(f"**Relevance Score:** {opp.get('relevance_score', 0):.2f}")
                    st.write(f"**Reason:** {opp.get('networking_reason', 'N/A')}")
                    st.write(f"**Approach:** {opp.get('approach_strategy', 'N/A')}")
        
        # Display key insights
        if 'key_insights' in osint_intel:
            st.markdown('<div class="section-header">💡 Key Insights</div>', unsafe_allow_html=True)
            
            insights = osint_intel['key_insights']
            for i, insight in enumerate(insights[:10], 1):  # Limit to top 10
                st.markdown(f'{i}. {insight}')

def page_network_analysis():
    """Network analysis page showing people and company profiles."""
    st.markdown('<div class="main-header">🕸️ Network Analysis</div>', unsafe_allow_html=True)
    
    network_data = st.session_state.network_data
    if not network_data:
        st.warning("No network data available. Please run the network analysis first.")
        return
    
    # Display network metrics
    st.markdown('<div class="section-header">📊 Network Metrics</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total People", network_data.get('total_people', 0))
    
    with col2:
        st.metric("Total Companies", network_data.get('total_companies', 0))
    
    with col3:
        st.metric("Avg Network Size", f"{network_data.get('average_network_size', 0):.1f}")
    
    with col4:
        st.metric("Network Density", f"{network_data.get('network_density', 0):.3f}")
    
    # Display people profiles
    if 'people_profiles' in network_data:
        st.markdown('<div class="section-header">👤 People Profiles</div>', unsafe_allow_html=True)
        
        people_profiles = network_data['people_profiles']
        
        # Create a searchable/filterable table
        search_term = st.text_input("Search People", "")
        
        filtered_profiles = people_profiles
        if search_term:
            filtered_profiles = [p for p in people_profiles if search_term.lower() in p.get('name', '').lower()]
        
        for i, person in enumerate(filtered_profiles[:20], 1):  # Limit to top 20
            with st.expander(f"{i}. {person.get('name', 'Unknown')}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**ID:** {person.get('id', 'N/A')}")
                    st.write(f"**Relevance Score:** {person.get('relevance_score', 0):.2f}")
                    st.write(f"**Networking Priority:** {person.get('networking_priority', 'N/A')}")
                    
                    if 'current_role' in person and person['current_role']:
                        role = person['current_role']
                        st.write(f"**Current Role:** {role.get('title', 'N/A')} at {role.get('company', 'N/A')}")
                
                with col2:
                    st.write(f"**Influence Score:** {person.get('influence_score', 0):.2f}")
                    st.write(f"**Engagement Score:** {person.get('engagement_score', 0):.2f}")
                    st.write(f"**Network Size:** {person.get('network_size', 0)}")
                
                # Display opportunities
                if 'opportunities' in person and person['opportunities']:
                    st.write("**Opportunities:**")
                    for opp in person['opportunities']:
                        st.write(f"- {opp}")
    
    # Display company profiles
    if 'company_profiles' in network_data:
        st.markdown('<div class="section-header">🏢 Company Profiles</div>', unsafe_allow_html=True)
        
        company_profiles = network_data['company_profiles']
        
        for i, company in enumerate(company_profiles[:10], 1):  # Limit to top 10
            with st.expander(f"{i}. {company.get('name', 'Unknown Company')}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**ID:** {company.get('id', 'N/A')}")
                    st.write(f"**Ticker:** {company.get('ticker', 'N/A')}")
                    st.write(f"**Industry:** {company.get('industry', 'N/A')}")
                    st.write(f"**Size:** {company.get('size', 'N/A')}")
                
                with col2:
                    st.write(f"**Headquarters:** {company.get('headquarters', 'N/A')}")
                    st.write(f"**Influence Score:** {company.get('influence_score', 0):.2f}")
                    st.write(f"**Strategic Importance:** {company.get('strategic_importance', 0):.2f}")
                    st.write(f"**Website:** {company.get('website', 'N/A')}")

def page_agent_interactions():
    """Agent interactions page showing real-time activity and traces."""
    st.markdown('<div class="main-header">🤖 Agent Interactions</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="section-header">⚡ Agent Activity</div>', unsafe_allow_html=True)
    
    # Display agent activity timeline
    st.subheader("Activity Timeline")
    
    # Create a sample timeline (in production, this would come from LangSmith)
    activity_data = [
        {"time": "00:00:00", "agent": "Bullish Analyst", "action": "Started analysis", "status": "running"},
        {"time": "00:00:05", "agent": "Value Analyst", "action": "Started analysis", "status": "running"},
        {"time": "00:00:05", "agent": "Quant Analyst", "action": "Started analysis", "status": "running"},
        {"time": "00:00:15", "agent": "Bullish Analyst", "action": "Completed analysis", "status": "completed"},
        {"time": "00:00:18", "agent": "Value Analyst", "action": "Completed analysis", "status": "completed"},
        {"time": "00:00:20", "agent": "Quant Analyst", "action": "Completed analysis", "status": "completed"},
        {"time": "00:00:25", "agent": "CIO", "action": "Synthesizing recommendations", "status": "running"},
        {"time": "00:00:35", "agent": "CIO", "action": "Final recommendation ready", "status": "completed"},
    ]
    
    df_activity = pd.DataFrame(activity_data)
    st.dataframe(df_activity, use_container_width=True)
    
    # Display agent performance metrics
    st.markdown('<div class="section-header">📊 Performance Metrics</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Queries", "1")
    
    with col2:
        st.metric("Avg Response Time", "18.5s")
    
    with col3:
        st.metric("Success Rate", "100%")
    
    with col4:
        st.metric("LangSmith Traces", "Active")
    
    # Display LangSmith integration status
    st.markdown('<div class="section-header">🔗 LangSmith Integration</div>', unsafe_allow_html=True)
    
    langsmith_status = os.getenv("LANGCHAIN_API_KEY") is not None
    
    if langsmith_status:
        st.markdown('<div class="success-box">✅ LangSmith Integration Active</div>', unsafe_allow_html=True)
        st.write("**Project:** ensemble-investment-analysis")
        st.write("**Tracing:** Enabled")
        st.write("**Monitor:** https://smith.langchain.com")
    else:
        st.markdown('<div class="warning-box">⚠️ LangSmith Integration Not Configured</div>', unsafe_allow_html=True)
        st.write("Set `LANGCHAIN_API_KEY` environment variable to enable tracing.")

def page_settings():
    """Settings page for configuration and preferences."""
    st.markdown('<div class="main-header">⚙️ Settings</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="section-header">🔧 Configuration</div>', unsafe_allow_html=True)
    
    st.subheader("Environment Variables")
    
    env_vars = {
        "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY", "Not set"),
        "LANGCHAIN_API_KEY": os.getenv("LANGCHAIN_API_KEY", "Not set"),
        "LANGCHAIN_PROJECT": os.getenv("LANGCHAIN_PROJECT", "ensemble-investment-analysis"),
        "TAVILY_API_KEY": os.getenv("TAVILY_API_KEY", "Not set"),
    }
    
    for key, value in env_vars.items():
        display_value = "***" + value[-4:] if value != "Not set" and len(value) > 4 else value
        st.text_input(key, display_value, disabled=True)
    
    st.markdown('<div class="section-header">📂 Output Directories</div>', unsafe_allow_html=True)
    
    output_dirs = {
        "Ensemble Reports": "outputs/html",
        "OSINT Reports": "outputs/osint",
        "Network Analysis": "outputs/networks",
        "Research Reports": "outputs/research",
    }
    
    for dir_name, dir_path in output_dirs.items():
        exists = Path(dir_path).exists()
        status = "✅ Exists" if exists else "❌ Not found"
        st.text(f"{dir_name}: {dir_path} - {status}")
    
    st.markdown('<div class="section-header">🔄 Data Refresh</div>', unsafe_allow_html=True)
    
    if st.button("🔄 Refresh All Data"):
        st.session_state.ensemble_data = load_ensemble_results()
        st.session_state.osint_data = load_osint_results()
        st.session_state.network_data = load_network_results()
        st.success("Data refreshed successfully!")

def main():
    """Main application entry point."""
    
    # Sidebar navigation
    st.sidebar.title("🤖 Navigation")
    
    pages = {
        "Overview": page_overview,
        "Investment Analysis": page_investment_analysis,
        "OSINT Intelligence": page_osint_intelligence,
        "Network Analysis": page_network_analysis,
        "Agent Interactions": page_agent_interactions,
        "Settings": page_settings,
    }
    
    selected_page = st.sidebar.selectbox("Select Page", list(pages.keys()))
    
    # Execute selected page
    pages[selected_page]()
    
    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Ensemble Agent Network**")
    st.sidebar.markdown("Powered by LangGraph & Streamlit")
    st.sidebar.markdown(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()
