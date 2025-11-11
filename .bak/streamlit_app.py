"""Streamlit chat interface for running the COMPILAR agent interactively."""

from __future__ import annotations

import asyncio
import os
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime
from dotenv import load_dotenv

import streamlit as st
from react_agent.prompts import SYSTEM_PROMPT
from react_agent import graph
from react_agent.context import Context
from react_agent.memory import LongTermMemory

load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('agent_responses.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

st.set_page_config(page_title="COMPILAR Agent Chat", page_icon="🧠", layout="wide")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages: List[Dict[str, Any]] = []

if "conversation_context" not in st.session_state:
    st.session_state.conversation_context: str = ""

if "memory" not in st.session_state:
    st.session_state.memory = LongTermMemory()

if "OPENAI_API_KEY" not in st.session_state:
    st.session_state.OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


def _format_confidence(value: Any) -> str:
    """Return a confidence value formatted to two decimals when possible."""
    try:
        return f"{float(value):.2f}"
    except (TypeError, ValueError):
        return "N/A"


def render_agent_flow(result: Dict[str, Any]) -> None:
    """Render a conversational breakdown of the agent's analysis process."""
    subgraph_results: List[Dict[str, Any]] = list(result.get("subgraph_results") or [])
    
    # Enhanced flow steps with more natural descriptions
    flow_steps = [
        {
            "title": "🔄 Understanding Your Situation",
            "description": "I'm processing your input and gathering relevant context from our knowledge base.",
            "report_index": None,
            "expect_report": False,
        },
        {
            "title": "💬 Reading the Room",
            "description": "I'm assessing the conversation context and continuity to understand where you're coming from.",
            "report_index": 0,
            "expect_report": True,
        },
        {
            "title": "🎯 Exploring Goals & Vision",
            "description": "I'm looking at your team's direction and motivation to understand what you're working toward.",
            "report_index": 1,
            "expect_report": True,
        },
        {
            "title": "🤝 Checking Team Dynamics",
            "description": "I'm examining relationships and how well your team connects and collaborates.",
            "report_index": 2,
            "expect_report": True,
        },
        {
            "title": "⚡ Listening for Different Voices",
            "description": "I'm looking for signs of healthy disagreement and whether all perspectives are being heard.",
            "report_index": 3,
            "expect_report": True,
        },
        {
            "title": "📊 Analyzing Decision Making",
            "description": "I'm examining how decisions are made and whether processes are clear and fair.",
            "report_index": 4,
            "expect_report": True,
        },
        {
            "title": "⚖️ Grounding in Reality",
            "description": "I'm checking how practical and sustainable your current approach is.",
            "report_index": 5,
            "expect_report": True,
        },
        {
            "title": "🧠 Synthesizing Insights",
            "description": "I'm bringing everything together to give you thoughtful, actionable advice.",
            "report_index": None,
            "expect_report": False,
        },
    ]

    # Show data complexity and context information
    data_complexity = result.get("data_complexity_score", 0.0)
    context_analysis = result.get("context_analysis", {})
    data_sources_count = result.get("data_sources_count", 0)
    
    st.markdown("### 🔍 How I Analyzed Your Situation")
    
    # Data sources summary
    if data_sources_count > 0:
        st.info(f"📚 I analyzed {data_sources_count} sources of information to understand your situation")
    
    # Context summary
    conversation_type = context_analysis.get("conversation_type", "initial")
    if conversation_type == "follow_up":
        st.info("🔄 I can see this builds on our previous conversation - I'm considering that context")
    
    # Complexity indicator
    if data_complexity > 0.5:
        st.info("🧠 This is a complex situation - I'm taking extra care to consider all the nuances")
    elif data_complexity > 0.2:
        st.info("📋 I'm analyzing multiple aspects of your team dynamics")
    
    st.divider()

    # Show analysis steps
    for idx, step in enumerate(flow_steps, start=1):
        st.markdown(f"**{step['title']}**")
        st.caption(step["description"])

        report: Optional[Dict[str, Any]] = None
        report_index = step["report_index"]
        if isinstance(report_index, int) and report_index < len(subgraph_results):
            report = subgraph_results[report_index]

        if report:
            pillar = report.get("pillar", "Unknown")
            insight = report.get("insight", "_No insight recorded._")
            confidence = _format_confidence(report.get("confidence"))
            
            # Show data sources if available
            data_sources = report.get("data_sources", [])
            source_info = ""
            if data_sources:
                source_types = ", ".join(data_sources)
                source_info = f" (based on: {source_types})"
            
            # Show enhanced insights with natural language
            st.markdown(f"💡 **What I found**: {insight}{source_info}")
            
            # Show confidence in a more natural way
            confidence_float = float(confidence) if confidence != "N/A" else 0.0
            if confidence_float > 0.8:
                confidence_text = "high confidence"
            elif confidence_float > 0.6:
                confidence_text = "moderate confidence"
            else:
                confidence_text = "emerging patterns"
            
            st.caption(f"📊 Analysis confidence: {confidence_text}")
            
        elif step["expect_report"]:
            st.warning("⚠️ I couldn't capture specific insights for this aspect.")

        if step["title"] == "🧠 Synthesizing Insights":
            supervisor_summary = (result.get("supervisor_synthesis") or "").strip()
            if supervisor_summary:
                st.markdown("🎯 **My advice**: Ready to share my thoughts and recommendations")
            else:
                st.markdown("⚠️ I couldn't generate a complete synthesis.")

        if idx < len(flow_steps):
            st.divider()


async def _ainvoke_agent_streaming(input_text: str, model: str, conversation_history: str, status_placeholder):
    """Execute the agent graph asynchronously with conversation context and stream updates."""
    # Build context-aware input by including conversation history
    contextual_input = input_text
    if conversation_history:
        contextual_input = f"Previous conversation context:\n{conversation_history}\n\nCurrent query: {input_text}"
    
    # Context uses SYSTEM_PROMPT by default, enabling the full agent network
    selected_context = Context(model=model)
    
    # Stream execution through the graph with conversational updates
    flow_steps = [
        "🔄 I'm processing your input and gathering relevant context...",
        "💬 I'm reading the room to understand where you're coming from...",
        "🎯 I'm exploring your team's goals and vision...",
        "🤝 I'm checking your team dynamics and relationships...",
        "⚡ I'm listening for different voices and perspectives...",
        "📊 I'm analyzing how decisions are made in your team...",
        "⚖️ I'm grounding this in your current reality...",
        "🧠 I'm bringing everything together to give you thoughtful advice...",
    ]
    
    result = None
    i = 0
    async for event in graph.astream({"input_text": contextual_input, "model": model}, context=selected_context):
        if i < len(flow_steps):
            status_placeholder.info(flow_steps[i])
            logger.info(f"Agent Step {i+1}: {flow_steps[i]} - Event: {str(event)[:200]}...")
        result = event
        i += 1
    
    # Return the final result
    if result and isinstance(result, dict):
        # Extract the actual result from the last event
        for key in result:
            if isinstance(result[key], dict) and "supervisor_synthesis" in result[key]:
                return result[key]
        return result
    return result


async def _ainvoke_agent(input_text: str, model: str, conversation_history: str) -> Dict[str, Any]:
    """Execute the agent graph asynchronously with conversation context."""
    # Build context-aware input by including conversation history
    contextual_input = input_text
    if conversation_history:
        contextual_input = f"Previous conversation context:\n{conversation_history}\n\nCurrent query: {input_text}"
    
    # Context uses SYSTEM_PROMPT by default, enabling the full agent network
    selected_context = Context(model=model)
    
    logger.info(f"Starting agent execution for input: {input_text[:100]}...")
    result = await graph.ainvoke({"input_text": contextual_input, "model": model}, context=selected_context)
    logger.info(f"Agent execution completed - Result: {str(result)[:500]}...")
    
    return result


def build_conversation_context(messages: List[Dict[str, Any]], memory: LongTermMemory, max_messages: int = 5) -> str:
    """Build enhanced conversation context with long-term memory in a natural way."""
    memory_context = memory.get_context_summary()
    recent_messages = messages[-max_messages:] if len(messages) > max_messages else messages
    context_parts = []
    
    if memory_context:
        context_parts.append(f"Historical context: {memory_context}")
    
    # Build conversation history in a more natural way
    conversation_history = []
    for msg in recent_messages:
        if msg["role"] == "user":
            conversation_history.append(f"Previous: {msg['content']}")
        elif msg["role"] == "assistant":
            synthesis = msg.get("result", {}).get("supervisor_synthesis", msg["content"])
            # Truncate to first sentence or 150 chars for context
            first_sentence = synthesis.split('.')[0] if '.' in synthesis else synthesis
            if len(first_sentence) > 150:
                first_sentence = first_sentence[:150] + "..."
            conversation_history.append(f"Previous: {first_sentence}")
    
    if conversation_history:
        context_parts.append("Previous conversation context:")
        context_parts.extend(conversation_history)
    
    return "\n".join(context_parts)


# Sidebar
with st.sidebar:
    st.header("⚙️ My Settings")
    default_model = "openai/gpt-5-mini"
    model_name = st.text_input("AI Model", value=default_model, help="The AI model I'll use to analyze your team dynamics")
    show_technical = st.toggle("Show my analysis details", value=False, help="See how I process your input and what data sources I use")
    
    st.divider()
    
    st.header("💬 Our Conversation")
    message_count = len(st.session_state.messages)
    if message_count == 0:
        st.caption("No messages yet - let's start talking!")
    elif message_count == 1:
        st.caption("1 message - getting started!")
    else:
        st.caption(f"{message_count} messages - building our conversation")
    
    if st.button("🗑️ Start Fresh", use_container_width=True, help="Clear our conversation and start over"):
        st.session_state.messages = []
        st.session_state.conversation_context = ""
        st.rerun()
    
    st.divider()
    st.header("🧠 What I Remember")
    memory_stats = st.session_state.memory.insights_summary
    if memory_stats:
        st.caption("I'm learning from our conversations:")
        for metric, data in memory_stats.items():
            st.metric(metric.title(), f"{data['avg']:.2f}", f"{len(data['trend'])} insights")
    else:
        st.caption("I'm ready to learn from our conversations")
    
    if st.button("💾 Save Our Chat", use_container_width=True, help="Download our conversation as a text file"):
        chat_export = "\n\n".join([
            f"{'You' if msg['role'] == 'user' else 'Me'}: {msg['content']}"
            for msg in st.session_state.messages
        ])
        st.download_button(
            label="Download Chat",
            data=chat_export,
            file_name=f"our_conversation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain"
        )

# Main chat interface
st.title("💬 Hi! I'm your Team Dynamics Advisor")
st.caption("I'm here to help you understand and improve your team's collaboration. Tell me about your team situation, and I'll give you thoughtful, practical advice based on the PILAR framework.")

# Display chat messages
chat_container = st.container()
with chat_container:
    for idx, message in enumerate(st.session_state.messages):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            # Show technical details for assistant messages if enabled
            if message["role"] == "assistant" and show_technical and "result" in message:
                result = message["result"]
                
                with st.expander("📊 My Analysis Quality", expanded=False):
                    metrics = result.get("langsmith_metrics", {})
                    if metrics:
                        st.caption("Here's how confident I was in different aspects of my analysis:")
                        metric_cols = st.columns(len(metrics))
                        for i, (metric_name, metric_value) in enumerate(metrics.items()):
                            metric_cols[i].metric(metric_name.title(), f"{float(metric_value):.2f}")
                    else:
                        st.info("No quality metrics available for this analysis")
                
                with st.expander("⚖️ How I Weighted Your Team's Pillars", expanded=False):
                    original_weights = result.get("original_weights", {})
                    adjusted_weights = result.get("adjusted_weights", {})
                    
                    if original_weights or adjusted_weights:
                        weights_cols = st.columns(2)
                        weights_cols[0].markdown("**My Initial Assessment**")
                        weights_cols[0].table(
                            [
                                {"Pillar": pillar, "Focus": f"{float(weight):.2f}"}
                                for pillar, weight in original_weights.items()
                            ]
                        )
                        weights_cols[1].markdown("**After Considering Context**")
                        weights_cols[1].table(
                            [
                                {"Pillar": pillar, "Focus": f"{float(weight):.2f}"}
                                for pillar, weight in adjusted_weights.items()
                            ]
                        )
                    else:
                        st.info("No pillar weighting data available")
                
                with st.expander("🔄 How I Analyzed Your Situation", expanded=False):
                    render_agent_flow(result)

# Chat input
if prompt := st.chat_input("Describe your complex team scenario... (e.g., 'Our team has multiple issues: communication breakdowns, unclear roles, and low morale. We need a comprehensive solution.')"):
    # Add user message to chat
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Generate assistant response
    with st.chat_message("assistant"):
        # Create a placeholder for streaming status updates
        status_placeholder = st.empty()
        
        try:
            # Build enhanced conversation context with memory
            conversation_context = build_conversation_context(
                st.session_state.messages[:-1], 
                st.session_state.memory
            )
            
            # Get model
            selected_model = model_name.strip() or default_model
            
            # Invoke agent with context and streaming
            result_future = _ainvoke_agent_streaming(prompt, selected_model, conversation_context, status_placeholder)
            result_payload = asyncio.run(result_future)
            
            # Clear the status placeholder
            status_placeholder.empty()
            
            # Extract synthesis
            synthesis = result_payload.get("supervisor_synthesis", "I'm sorry, I couldn't generate a response. Could you please try rephrasing your question?")
            
            # Display synthesis with enhanced formatting
            st.markdown(synthesis)
            
            # Show data sources and context if available
            data_sources_count = result_payload.get("data_sources_count", 0)
            context_analysis = result_payload.get("context_analysis", {})
            
            if data_sources_count > 0 or context_analysis:
                with st.expander("🔍 What I considered", expanded=False):
                    if data_sources_count > 0:
                        st.info(f"📚 I analyzed {data_sources_count} sources of information to understand your situation")
                    
                    conversation_type = context_analysis.get("conversation_type", "initial")
                    if conversation_type == "follow_up":
                        st.info("🔄 I considered our previous conversation context")
                    
                    data_complexity = result_payload.get("data_complexity_score", 0.0)
                    if data_complexity > 0.5:
                        st.info("🧠 This was a complex situation - I took extra care to consider all nuances")
            
            # Store in memory and session
            metrics = result_payload.get("langsmith_metrics", {})
            weights = result_payload.get("adjusted_weights", {})
            
            st.session_state.memory.add_conversation(
                prompt, synthesis, metrics, weights
            )
            
            st.session_state.messages.append({
                "role": "assistant",
                "content": synthesis,
                "result": result_payload,
                "model": selected_model,
                "timestamp": result_payload.get("timestamp", datetime.now().isoformat())
            })
            
            # Update conversation context
            st.session_state.conversation_context = build_conversation_context(
                st.session_state.messages, st.session_state.memory
            )
            
            # Show technical details if enabled
            if show_technical:
                with st.expander("📊 My Analysis Quality", expanded=False):
                    metrics = result_payload.get("langsmith_metrics", {})
                    if metrics:
                        st.caption("Here's how confident I am in different aspects of my analysis:")
                        metric_cols = st.columns(len(metrics))
                        for i, (metric_name, metric_value) in enumerate(metrics.items()):
                            metric_cols[i].metric(metric_name.title(), f"{float(metric_value):.2f}")
                    else:
                        st.info("No quality metrics available for this analysis")
                
                with st.expander("⚖️ How I Weighted Your Team's Pillars", expanded=False):
                    original_weights = result_payload.get("original_weights", {})
                    adjusted_weights = result_payload.get("adjusted_weights", {})
                    
                    if original_weights or adjusted_weights:
                        weights_cols = st.columns(2)
                        weights_cols[0].markdown("**My Initial Assessment**")
                        weights_cols[0].table(
                            [
                                {"Pillar": pillar, "Focus": f"{float(weight):.2f}"}
                                for pillar, weight in original_weights.items()
                            ]
                        )
                        weights_cols[1].markdown("**After Considering Context**")
                        weights_cols[1].table(
                            [
                                {"Pillar": pillar, "Focus": f"{float(weight):.2f}"}
                                for pillar, weight in adjusted_weights.items()
                            ]
                        )
                    else:
                        st.info("No pillar weighting data available")
                
                with st.expander("🔄 How I Analyzed Your Situation", expanded=False):
                    render_agent_flow(result_payload)
            
            if result_payload.get("model_error"):
                st.warning(f"⚠️ I had some technical difficulties, but I've done my best to help you based on what I could process.")
            
        except Exception as exc:
            error_msg = f"I'm sorry, I encountered an error while processing your request: {exc}. Please try rephrasing your question or ask me something else."
            st.error(error_msg)
            st.session_state.messages.append({
                "role": "assistant",
                "content": error_msg,
                "error": True
            })

# Show welcome message if no messages
if not st.session_state.messages:
    st.markdown("## 👋 Welcome! I'm here to help with your team dynamics.")
    
    st.markdown("""
    I'm your expert team dynamics advisor, specializing in complex organizational challenges using the PILAR framework. 
    I excel at analyzing intricate team scenarios and delivering actionable insights that drive real improvement.
    
    **🎯 My Expertise - The PILAR Framework:**
    - **Prospects**: Vision alignment, goal clarity, motivation, and future direction
    - **Involved/Liked**: Relationships, belonging, psychological safety, and team cohesion
    - **Agency**: Autonomy, empowerment, creativity, and individual influence
    - **Respect**: Fairness, competence recognition, clear processes, and equitable treatment
    - **Stability**: Sustainability, work-life balance, resilience, and systemic health
    
    **🔍 What I Specialize In:**
    - **Complex Multi-layered Issues**: Teams with interconnected problems across multiple dimensions
    - **Systemic Analysis**: Root cause identification and comprehensive solution development
    - **Strategic Planning**: Long-term transformation with immediate actionable steps
    - **Evidence-Based Insights**: Combining your input with research-backed methodologies
    
    **💬 How to Engage:**
    - Describe your most challenging team dynamics scenario
    - Share multiple interconnected issues you're facing
    - Include stakeholder perspectives and organizational context
    - Ask for comprehensive analysis and strategic recommendations
    
    **🔄 My Approach:**
    I provide comprehensive analysis including situation assessment, strategic recommendations, tactical guidance, and actionable insights. Each response builds on previous context for increasingly personalized and transformative advice.
    
    Ready to tackle your most complex team challenges? Let's dive deep!
    """)
    
    # Example prompts for complex scenarios
    st.markdown("### 💡 Example complex scenarios you can explore:")
    example_prompts = [
        "Our engineering team is experiencing high turnover, communication breakdowns, and missed deadlines. Leadership is frustrated, junior developers feel unsupported, and senior developers are burned out. We need a comprehensive approach to fix our team dynamics.",
        "We're a distributed team across 5 time zones with cultural differences. Some team members dominate meetings while others never speak up. Decision-making is slow and inconsistent. How can we create a more inclusive and effective collaboration model?",
        "Our product team is struggling with conflicting priorities, unclear ownership, and lack of alignment with company goals. Some team members are disengaged while others are overworked. We need a systematic approach to rebuild our team culture and processes.",
        "We're a startup that's grown from 5 to 25 people in 6 months. Our original team culture is breaking down, new hires feel disconnected, and we're losing the collaborative spirit that made us successful. How can we scale our team dynamics effectively?"
    ]
    
    for prompt in example_prompts:
        if st.button(f"💬 {prompt}", key=f"example_{prompt}", use_container_width=True):
            st.session_state.messages.append({"role": "user", "content": prompt})
            st.rerun()
