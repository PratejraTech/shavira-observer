"""LangGraph orchestration for the PILAR supervisor and behavioral subgraphs.

Each node enables or invokes the appropriate subgraph module under src/react_agent/subgraphs/,
reflecting the directory structure and promoting module organization. Prompt assets are loaded
from the prompts module in `static/` if present, and runtime/environment context is driven by
Context from src/react_agent/context.py.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass, field

from langchain_core.messages import HumanMessage
from langgraph.graph import END, START, StateGraph
from langgraph.runtime import Runtime

from react_agent.context import Context
from react_agent.subgraphs.analyst import run as analyst_run
from react_agent.subgraphs.challenger import run as challenger_run
from react_agent.subgraphs.connector import run as connector_run
from react_agent.subgraphs.prospector import run as prospector_run
from react_agent.subgraphs.realist import run as realist_run
from react_agent.subgraphs.conversationalist import run as conversationalist_run
from react_agent.subgraphs.retrieval import run_sync as retrieval_run
from react_agent.tracing import trace, traceable, trace_with_metrics, trace_supervisor_synthesis
from react_agent.utils import ensure_model_environment, load_chat_model
from react_agent.enhanced_memory import EnhancedPILARMemory
from react_agent import prompts  # For prompt templates and assets


@dataclass
class DataSource:
    """Represents a source of data with metadata and confidence."""
    source_type: str  # "innate", "retrieved", "inferred", "contextual"
    content: str
    confidence: float
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: Optional[datetime] = None


@dataclass
class ProcessedInsight:
    """Represents a processed insight with rich metadata."""
    pillar: str
    insight: str
    confidence: float
    data_sources: List[DataSource] = field(default_factory=list)
    reasoning_chain: List[str] = field(default_factory=list)
    cross_references: List[str] = field(default_factory=list)
    temporal_context: Optional[str] = None


class DataProcessor:
    """Sophisticated data processor for handling complex input analysis."""
    
    def __init__(self):
        self.conversation_patterns = {
            "follow_up": [r"previous", r"earlier", r"you said", r"you mentioned", r"follow up", r"continue"],
            "context_reference": [r"Previous conversation context:", r"Historical context:", r"Earlier:"],
            "team_dynamics": [r"team", r"collaboration", r"communication", r"dynamics", r"relationship"],
            "emotional_cues": [r"feel", r"frustrated", r"happy", r"concerned", r"worried", r"excited"],
            "action_oriented": [r"should", r"need to", r"must", r"have to", r"improve", r"change", r"fix"],
            "uncertainty": [r"maybe", r"perhaps", r"might", r"could", r"not sure", r"unclear"]
        }
        
        self.pilar_keywords = {
            "Prospects": [r"goal", r"vision", r"future", r"objective", r"target", r"ambition", r"motivation"],
            "Involved/Liked": [r"relationship", r"belonging", r"inclusion", r"trust", r"connection", r"teamwork"],
            "Agency": [r"autonomy", r"control", r"decision", r"initiative", r"creativity", r"empowerment"],
            "Respect": [r"fairness", r"competence", r"skill", r"expertise", r"recognition", r"value"],
            "Stability": [r"process", r"routine", r"consistency", r"reliability", r"structure", r"predictability"]
        }
    
    def extract_data_sources(self, state: dict) -> List[DataSource]:
        """Extract and categorize all data sources from the state."""
        sources = []
        
        # Innate data from input
        input_text = state.get("input_text", "")
        if input_text:
            sources.append(DataSource(
                source_type="innate",
                content=input_text,
                confidence=1.0,
                metadata={"length": len(input_text), "word_count": len(input_text.split())},
                timestamp=datetime.now(tz=timezone.utc)
            ))
        
        # Retrieved data from RAG
        retrieval_context = state.get("retrieval_context", "")
        if retrieval_context:
            sources.append(DataSource(
                source_type="retrieved",
                content=retrieval_context,
                confidence=state.get("retrieval_relevance", 0.5),
                metadata={
                    "num_results": state.get("retrieval_results", [{}])[0].get("num_results", 0) if state.get("retrieval_results") else 0,
                    "search_type": state.get("retrieval_results", [{}])[0].get("search_type", "unknown") if state.get("retrieval_results") else "unknown"
                },
                timestamp=datetime.now(tz=timezone.utc)
            ))
        
        # Historical context
        if "Previous conversation context:" in input_text:
            historical_match = re.search(r"Historical context: (.+?)(?=\n|$)", input_text, re.DOTALL)
            if historical_match:
                sources.append(DataSource(
                    source_type="contextual",
                    content=historical_match.group(1),
                    confidence=0.8,
                    metadata={"type": "historical", "extracted_from": "input"},
                    timestamp=datetime.now(tz=timezone.utc)
                ))
        
        return sources
    
    def analyze_conversation_context(self, sources: List[DataSource]) -> Dict[str, Any]:
        """Analyze conversation context and continuity patterns."""
        context_analysis = {
            "conversation_type": "initial",
            "continuity_score": 0.0,
            "context_richness": 0.0,
            "temporal_depth": 0.0,
            "emotional_indicators": [],
            "action_indicators": [],
            "uncertainty_indicators": []
        }
        
        combined_text = " ".join([source.content for source in sources])
        
        # Analyze conversation patterns
        for pattern_name, patterns in self.conversation_patterns.items():
            matches = sum(1 for pattern in patterns if re.search(pattern, combined_text, re.IGNORECASE))
            if matches > 0:
                if pattern_name == "follow_up":
                    context_analysis["conversation_type"] = "follow_up"
                    context_analysis["continuity_score"] = min(1.0, matches * 0.2)
                elif pattern_name == "context_reference":
                    context_analysis["temporal_depth"] = min(1.0, matches * 0.3)
                elif pattern_name == "emotional_cues":
                    context_analysis["emotional_indicators"].extend([p for p in patterns if re.search(p, combined_text, re.IGNORECASE)])
                elif pattern_name == "action_oriented":
                    context_analysis["action_indicators"].extend([p for p in patterns if re.search(p, combined_text, re.IGNORECASE)])
                elif pattern_name == "uncertainty":
                    context_analysis["uncertainty_indicators"].extend([p for p in patterns if re.search(p, combined_text, re.IGNORECASE)])
        
        # Calculate context richness
        unique_sources = len(set(source.source_type for source in sources))
        context_analysis["context_richness"] = min(1.0, unique_sources * 0.25)
        
        return context_analysis
    
    def identify_pilar_signals(self, sources: List[DataSource]) -> Dict[str, List[str]]:
        """Identify signals for each PILAR pillar across all data sources."""
        pillar_signals = {pillar: [] for pillar in self.pilar_keywords.keys()}
        
        for source in sources:
            for pillar, keywords in self.pilar_keywords.items():
                for keyword in keywords:
                    if re.search(keyword, source.content, re.IGNORECASE):
                        signal = f"{pillar} signal in {source.source_type}: '{keyword}'"
                        pillar_signals[pillar].append(signal)
        
        return pillar_signals
    
    def build_reasoning_chain(self, sources: List[DataSource], context_analysis: Dict[str, Any], pillar_signals: Dict[str, List[str]]) -> List[str]:
        """Build a detailed reasoning chain from data sources and analysis."""
        reasoning = []
        
        # Data source analysis
        reasoning.append(f"Analyzed {len(sources)} data sources: {', '.join(set(s.source_type for s in sources))}")
        
        # Context analysis
        reasoning.append(f"Conversation type: {context_analysis['conversation_type']}")
        reasoning.append(f"Context richness: {context_analysis['context_richness']:.2f}")
        
        # Pillar signal analysis
        total_signals = sum(len(signals) for signals in pillar_signals.values())
        reasoning.append(f"Identified {total_signals} PILAR signals across all pillars")
        
        # Emotional and action indicators
        if context_analysis["emotional_indicators"]:
            reasoning.append(f"Emotional indicators: {', '.join(context_analysis['emotional_indicators'][:3])}")
        if context_analysis["action_indicators"]:
            reasoning.append(f"Action indicators: {', '.join(context_analysis['action_indicators'][:3])}")
        
        return reasoning


def _initial_state_update(state: dict) -> dict:
    """Ensure the state carries an input text and containers for subgraph and supervisor results."""
    if "input_text" not in state:
        raise ValueError("PILAR graph requires 'input_text' in the state payload.")
    state.setdefault("subgraph_results", [])
    state.setdefault("original_weights", {})
    state.setdefault("adjusted_weights", {})
    state.setdefault("langsmith_metrics", {})
    state.setdefault("data_sources", [])
    state.setdefault("context_analysis", {})
    state.setdefault("processed_insights", [])
    state.setdefault("reasoning_chains", [])
    return state


def _process_data_sources(state: dict) -> dict:
    """Process and analyze all data sources in the state."""
    processor = DataProcessor()
    
    # Extract data sources
    data_sources = processor.extract_data_sources(state)
    state["data_sources"] = data_sources
    
    # Analyze conversation context
    context_analysis = processor.analyze_conversation_context(data_sources)
    state["context_analysis"] = context_analysis
    
    # Identify PILAR signals
    pillar_signals = processor.identify_pilar_signals(data_sources)
    state["pillar_signals"] = pillar_signals
    
    # Build reasoning chain
    reasoning_chain = processor.build_reasoning_chain(data_sources, context_analysis, pillar_signals)
    state["reasoning_chains"] = state.get("reasoning_chains", []) + reasoning_chain
    
    return state


def _enhance_insight_with_data(insight: Dict[str, Any], state: dict) -> Dict[str, Any]:
    """Enhance a subgraph insight with rich data context and prose assessment."""
    enhanced = insight.copy()
    
    # Add data source information
    data_sources = state.get("data_sources", [])
    pillar = insight.get("pillar", "Unknown")
    
    # Find relevant data sources for this pillar
    relevant_sources = []
    for source in data_sources:
        if any(keyword in source.content.lower() for keyword in 
               ["team", "collaboration", "communication", "dynamics", "relationship"]):
            relevant_sources.append(source.source_type)
    
    enhanced["data_sources"] = relevant_sources
    enhanced["source_diversity"] = len(set(relevant_sources))
    
    # Add context richness
    context_analysis = state.get("context_analysis", {})
    enhanced["context_richness"] = context_analysis.get("context_richness", 0.0)
    
    # Add temporal context
    if context_analysis.get("conversation_type") == "follow_up":
        enhanced["temporal_context"] = "follow_up_conversation"
    else:
        enhanced["temporal_context"] = "initial_analysis"
    
    # Add reasoning depth
    pillar_signals = state.get("pillar_signals", {})
    pillar_signal_count = len(pillar_signals.get(pillar, []))
    enhanced["signal_strength"] = min(1.0, pillar_signal_count * 0.2)
    
    # Add prose assessment based on confidence and context
    confidence = insight.get("confidence", 0.0)
    enhanced["prose_assessment"] = _generate_prose_assessment(pillar, confidence, context_analysis, enhanced)
    
    return enhanced


def _generate_prose_assessment(pillar: str, confidence: float, context_analysis: Dict[str, Any], enhanced: Dict[str, Any]) -> str:
    """Generate a natural prose assessment based on pillar analysis and context."""
    pillar_descriptions = {
        "Prospects": "vision and goal alignment",
        "Involved/Liked": "team relationships and psychological safety",
        "Agency": "autonomy and empowerment",
        "Respect": "fairness and process clarity",
        "Stability": "sustainability and resilience",
        "Context": "situational awareness and data richness",
        "Continuity": "conversation flow and context building"
    }
    
    complexity_level = "complex" if enhanced.get("context_richness", 0.0) > 0.5 else "moderate" if enhanced.get("context_richness", 0.0) > 0.2 else "straightforward"
    
    if confidence > 0.8:
        confidence_level = "high confidence"
        assessment_tone = "strongly indicates"
    elif confidence > 0.6:
        confidence_level = "moderate confidence"
        assessment_tone = "suggests"
    else:
        confidence_level = "emerging patterns"
        assessment_tone = "hints at"
    
    base_assessment = f"The analysis of {pillar_descriptions.get(pillar, pillar.lower())} reveals a {complexity_level} situation with {confidence_level}. "
    
    # Add context-specific prose
    if enhanced.get("temporal_context") == "follow_up_conversation":
        base_assessment += "Building on our previous conversation, "
    
    # Add signal strength context
    signal_strength = enhanced.get("signal_strength", 0.0)
    if signal_strength > 0.7:
        base_assessment += "Strong indicators across multiple data sources "
    elif signal_strength > 0.4:
        base_assessment += "Moderate indicators "
    else:
        base_assessment += "Initial indicators "
    
    base_assessment += f"{assessment_tone} that this area requires attention and strategic intervention."
    
    return base_assessment


@traceable(name="PILAR_SubgraphRouter", run_type="chain", tags=["pilar"])
def subgraph_router(state: dict) -> dict:
    """Normalize the initial state before routing to subgraphs with sophisticated data processing."""
    # Initialize state with enhanced data structures
    updated_state = _initial_state_update(dict(state))
    
    # Process data sources and context analysis
    updated_state = _process_data_sources(updated_state)
    
    # Add data processing metadata
    updated_state["data_processing_timestamp"] = datetime.now(tz=timezone.utc).isoformat()
    updated_state["data_complexity_score"] = _calculate_data_complexity(updated_state)
    
    return updated_state


def _calculate_data_complexity(state: dict) -> float:
    """Calculate the complexity score of the processed data."""
    data_sources = state.get("data_sources", [])
    context_analysis = state.get("context_analysis", {})
    
    # Base complexity from number of data sources
    source_complexity = min(1.0, len(data_sources) * 0.25)
    
    # Context richness factor
    context_factor = context_analysis.get("context_richness", 0.0)
    
    # Temporal depth factor
    temporal_factor = context_analysis.get("temporal_depth", 0.0)
    
    # Combined complexity score
    complexity = (source_complexity * 0.4 + context_factor * 0.3 + temporal_factor * 0.3)
    return round(complexity, 3)


@traceable(name="Conversationalist_Node", run_type="chain", tags=["conversationalist"])
def conversationalist_node(state: dict) -> dict:
    """Enable and run the conversationalist subgraph with enhanced data processing."""
    # Run the original subgraph
    updated = conversationalist_run(state)
    
    # Enhance the result with sophisticated data analysis
    if "subgraph_results" in updated and updated["subgraph_results"]:
        enhanced_results = []
        for result in updated["subgraph_results"]:
            enhanced_result = _enhance_insight_with_data(result, state)
            enhanced_results.append(enhanced_result)
        updated["subgraph_results"] = enhanced_results
    
    # Add data processing insights
    context_analysis = state.get("context_analysis", {})
    updated["conversation_insights"] = {
        "conversation_type": context_analysis.get("conversation_type", "initial"),
        "continuity_score": context_analysis.get("continuity_score", 0.0),
        "emotional_indicators": context_analysis.get("emotional_indicators", []),
        "temporal_depth": context_analysis.get("temporal_depth", 0.0)
    }
    
    return _initial_state_update({**state, **updated})


@traceable(name="Prospector_Node", run_type="chain", tags=["prospector"])
def prospector_node(state: dict) -> dict:
    """Enable and run the prospector subgraph with enhanced data processing."""
    updated = prospector_run(state)
    
    # Enhance with prospects-specific data analysis
    if "subgraph_results" in updated and updated["subgraph_results"]:
        enhanced_results = []
        for result in updated["subgraph_results"]:
            enhanced_result = _enhance_insight_with_data(result, state)
            # Add prospects-specific enhancements
            pillar_signals = state.get("pillar_signals", {}).get("Prospects", [])
            enhanced_result["prospects_signals"] = pillar_signals
            enhanced_result["goal_clarity"] = len(pillar_signals) / 10.0  # Normalize to 0-1
            enhanced_results.append(enhanced_result)
        updated["subgraph_results"] = enhanced_results
    
    return _initial_state_update({**state, **updated})


@traceable(name="Connector_Node", run_type="chain", tags=["connector"])
def connector_node(state: dict) -> dict:
    """Enable and run the connector subgraph with enhanced data processing."""
    updated = connector_run(state)
    
    # Enhance with relationship-specific data analysis
    if "subgraph_results" in updated and updated["subgraph_results"]:
        enhanced_results = []
        for result in updated["subgraph_results"]:
            enhanced_result = _enhance_insight_with_data(result, state)
            # Add relationship-specific enhancements
            pillar_signals = state.get("pillar_signals", {}).get("Involved/Liked", [])
            enhanced_result["relationship_signals"] = pillar_signals
            enhanced_result["belonging_score"] = len(pillar_signals) / 8.0  # Normalize to 0-1
            enhanced_results.append(enhanced_result)
        updated["subgraph_results"] = enhanced_results
    
    return _initial_state_update({**state, **updated})


@traceable(name="Challenger_Node", run_type="chain", tags=["challenger"])
def challenger_node(state: dict) -> dict:
    """Enable and run the challenger subgraph with enhanced data processing."""
    updated = challenger_run(state)
    
    # Enhance with agency-specific data analysis
    if "subgraph_results" in updated and updated["subgraph_results"]:
        enhanced_results = []
        for result in updated["subgraph_results"]:
            enhanced_result = _enhance_insight_with_data(result, state)
            # Add agency-specific enhancements
            pillar_signals = state.get("pillar_signals", {}).get("Agency", [])
            enhanced_result["agency_signals"] = pillar_signals
            enhanced_result["autonomy_score"] = len(pillar_signals) / 6.0  # Normalize to 0-1
            enhanced_results.append(enhanced_result)
        updated["subgraph_results"] = enhanced_results
    
    return _initial_state_update({**state, **updated})


@traceable(name="Analyst_Node", run_type="chain", tags=["analyst"])
def analyst_node(state: dict) -> dict:
    """Enable and run the analyst subgraph with enhanced data processing."""
    updated = analyst_run(state)
    
    # Enhance with respect-specific data analysis
    if "subgraph_results" in updated and updated["subgraph_results"]:
        enhanced_results = []
        for result in updated["subgraph_results"]:
            enhanced_result = _enhance_insight_with_data(result, state)
            # Add respect-specific enhancements
            pillar_signals = state.get("pillar_signals", {}).get("Respect", [])
            enhanced_result["respect_signals"] = pillar_signals
            enhanced_result["competence_score"] = len(pillar_signals) / 7.0  # Normalize to 0-1
            enhanced_results.append(enhanced_result)
        updated["subgraph_results"] = enhanced_results
    
    return _initial_state_update({**state, **updated})


@traceable(name="Realist_Node", run_type="chain", tags=["realist"])
def realist_node(state: dict) -> dict:
    """Enable and run the realist subgraph with enhanced data processing."""
    updated = realist_run(state)
    
    # Enhance with stability-specific data analysis
    if "subgraph_results" in updated and updated["subgraph_results"]:
        enhanced_results = []
        for result in updated["subgraph_results"]:
            enhanced_result = _enhance_insight_with_data(result, state)
            # Add stability-specific enhancements
            pillar_signals = state.get("pillar_signals", {}).get("Stability", [])
            enhanced_result["stability_signals"] = pillar_signals
            enhanced_result["process_maturity"] = len(pillar_signals) / 9.0  # Normalize to 0-1
            enhanced_results.append(enhanced_result)
        updated["subgraph_results"] = enhanced_results
    
    return _initial_state_update({**state, **updated})


@traceable(name="Retrieval_Node", run_type="chain", tags=["retrieval", "rag"])
def retrieval_node(state: dict) -> dict:
    """Enable and run the retrieval subgraph for RAG operations with enhanced data processing."""
    updated = retrieval_run(state)
    
    # Enhance retrieval results with sophisticated context analysis
    if "subgraph_results" in updated and updated["subgraph_results"]:
        enhanced_results = []
        for result in updated["subgraph_results"]:
            enhanced_result = _enhance_insight_with_data(result, state)
            # Add retrieval-specific enhancements
            retrieval_context = state.get("retrieval_context", "")
            enhanced_result["context_length"] = len(retrieval_context)
            enhanced_result["context_relevance"] = state.get("retrieval_relevance", 0.0)
            enhanced_result["retrieval_success"] = len(retrieval_context) > 100
            enhanced_results.append(enhanced_result)
        updated["subgraph_results"] = enhanced_results
    
    return _initial_state_update({**state, **updated})


def _default_synthesis(results: list[dict[str, Any]]) -> str:
    """Fallback summary if no model response is available; use static template if present."""
    if hasattr(prompts, "DEFAULT_SUPERVISOR_SYNTHESIS"):
        return prompts.DEFAULT_SUPERVISOR_SYNTHESIS(results)
    
    # Fallback: produce a natural, conversational summary
    empathy_note = "I can see your team has good relationships, though there might be room for more open dialogue." if any("muted" in res["insight"].lower() for res in results) else "Your team seems to communicate well and feels comfortable sharing concerns."
    
    clarity_note = "It looks like your team could benefit from clearer decision-making processes." if any("processes" in res["insight"].lower() for res in results) else "Your team appears to have a good understanding of roles and expectations."
    
    return (
        f"I've analyzed your team situation using the PILAR framework. Here's what I'm seeing:\n\n"
        f"**Team Dynamics:** {empathy_note}\n\n"
        f"**Communication & Processes:** {clarity_note}\n\n"
        f"**Some suggestions to consider:**\n"
        f"• Try a rotating 'challenge the plan' retrospective to encourage diverse perspectives\n"
        f"• Document your evaluation criteria so everyone can contribute confidently\n"
        f"• Establish regular rest periods to maintain team energy and prevent burnout\n\n"
        f"Every team has unique strengths and growth opportunities. Focus on what's working well while gently addressing areas for improvement."
    )


def _derive_metrics(weights: Dict[str, float]) -> Dict[str, float]:
    """Enhanced metrics derivation with cross-pillar interactions."""
    prospects = weights.get("Prospects", 0.72)
    involved = weights.get("Involved/Liked", 0.74)
    agency = weights.get("Agency", 0.66)
    respect = weights.get("Respect", 0.75)
    stability = weights.get("Stability", 0.70)
    
    # Enhanced empathy calculation considering multiple factors
    empathy = min(1.0, max(0.0, 0.2 + involved * 0.5 + stability * 0.3))
    
    # Clarity enhanced by both respect and prospects alignment
    clarity = min(1.0, max(0.0, 0.2 + respect * 0.4 + prospects * 0.4))
    
    # Actionability boosted by agency and tempered by stability
    actionability = min(1.0, max(0.0, 0.2 + agency * 0.6 + min(stability, 0.8) * 0.2))
    
    return {
        "empathy": round(empathy, 3),
        "clarity": round(clarity, 3),
        "actionability": round(actionability, 3),
    }


def _adjust_weights(weights: Dict[str, float], metrics: Dict[str, float]) -> Dict[str, float]:
    """Smart weight adjustment with cascading effects."""
    updated = dict(weights)
    
    # More aggressive adjustments for low-performing areas
    if metrics["empathy"] < 0.65:
        updated["Involved/Liked"] = min(1.15, updated.get("Involved/Liked", 0.7) + 0.12)
        updated["Stability"] = min(1.1, updated.get("Stability", 0.7) + 0.06)
    elif metrics["empathy"] < 0.75:
        updated["Involved/Liked"] = min(1.1, updated.get("Involved/Liked", 0.7) + 0.08)
    
    if metrics["clarity"] < 0.65:
        updated["Respect"] = min(1.15, updated.get("Respect", 0.7) + 0.12)
        updated["Prospects"] = min(1.1, updated.get("Prospects", 0.7) + 0.06)
    elif metrics["clarity"] < 0.75:
        updated["Respect"] = min(1.1, updated.get("Respect", 0.7) + 0.08)
    
    if metrics["actionability"] < 0.65:
        updated["Agency"] = min(1.15, updated.get("Agency", 0.7) + 0.12)
    elif metrics["actionability"] < 0.75:
        updated["Agency"] = min(1.1, updated.get("Agency", 0.7) + 0.08)
    
    return {pillar: round(value, 3) for pillar, value in updated.items()}


@traceable(name="Supervisor_Agent", run_type="chain", tags=["supervisor"])
async def supervisor_node(state: dict, runtime: Runtime[Context]) -> dict:
    """Aggregate subgraph outputs, synthesize guidance, and adjust weights with sophisticated data processing.

    Invokes prompt template from `static/` via `prompts.py` if available for synthesis, otherwise
    falls back to legacy inline template. Now includes comprehensive data analysis, context awareness,
    and enhanced memory integration with LangMem.
    """
    state = _initial_state_update(dict(state))
    results = state.get("subgraph_results", [])
    if not results:
        raise ValueError("Supervisor requires subgraph results to synthesize insights.")

    # Extract weights from enhanced results
    weights = {entry["pillar"]: entry["confidence"] for entry in results}
    
    # Calculate enhanced metrics including data complexity
    metrics = _derive_metrics(weights)
    data_complexity = state.get("data_complexity_score", 0.0)
    context_analysis = state.get("context_analysis", {})
    
    # Add data-driven metrics
    metrics["data_complexity"] = data_complexity
    metrics["context_richness"] = context_analysis.get("context_richness", 0.0)
    metrics["temporal_depth"] = context_analysis.get("temporal_depth", 0.0)
    
    adjusted = _adjust_weights(weights, metrics)
    
    # Enhanced memory integration
    session_id = state.get("session_id", "default")
    enhanced_memory = state.get("enhanced_memory")
    
    # Search for similar scenarios if memory is available
    similar_scenarios = []
    if enhanced_memory:
        try:
            similar_scenarios = enhanced_memory.search_similar_scenarios(
                query=state.get("input_text", ""),
                session_id=session_id,
                limit=3
            )
            state["similar_scenarios"] = similar_scenarios
        except Exception as e:
            logger.warning(f"Memory search failed: {e}")
    
    # Add memory-enhanced context to the prompt
    if similar_scenarios:
        memory_context = "\n".join([
            f"Similar scenario: {scenario['insights_summary'][:100]}..."
            for scenario in similar_scenarios
        ])
        state["memory_context"] = memory_context

    context = runtime.context if (runtime and runtime.context) else Context()
    state.setdefault("model_identifier", context.model)

    model_response: str | None = None
    model_error: str | None = None
    try:
        ensure_model_environment(context.model)
        model = load_chat_model(context.model, temperature=0.4)
        prompt = _build_supervisor_prompt(results, weights, state)
        async with trace(
            name="Supervisor_Synthesis",
            run_type="llm",
            inputs={"prompt": prompt, "weights": weights},
            tags=["supervisor", "synthesis"],
        ) as run:
            try:
                response = await model.ainvoke([HumanMessage(content=prompt)])
                model_response = getattr(response, "content", str(response))
                run.end(outputs={"response": model_response})
            except Exception as exc:  # pragma: no cover
                model_error = str(exc)
                run.end(error=model_error)
    except RuntimeError as credential_error:
        model_error = str(credential_error)

    if model_response is None:
        model_response = _default_synthesis(results)

    async with trace(
        name="Supervisor_Evaluation",
        run_type="chain",
        inputs={"weights": weights, "metrics": metrics},
        tags=["supervisor", "evaluation"],
    ) as eval_run:
        eval_run.metadata["metrics"] = metrics
        eval_run.metadata["adjusted_weights"] = adjusted
        eval_run.end(outputs={"metrics": metrics})

    supervisor_summary = {
        "supervisor_synthesis": model_response,
        "original_weights": {pillar: round(weight, 3) for pillar, weight in weights.items()},
        "adjusted_weights": adjusted,
        "langsmith_metrics": metrics,
        "timestamp": datetime.now(tz=timezone.utc).isoformat(),
        # Enhanced data processing results
        "data_complexity_score": data_complexity,
        "context_analysis": context_analysis,
        "data_sources_count": len(state.get("data_sources", [])),
        "reasoning_chains": state.get("reasoning_chains", []),
        "enhanced_insights": results,  # Include the enhanced results with all metadata
        "similar_scenarios": similar_scenarios
    }

    if model_error:
        supervisor_summary["model_error"] = model_error

    # Store analysis in enhanced memory system
    if enhanced_memory:
        try:
            memory_entry = enhanced_memory.store_analysis(
                session_id=session_id,
                input_text=state.get("input_text", ""),
                analysis_result={
                    "supervisor_synthesis": model_response,
                    "subgraph_results": results,
                    "data_complexity_score": data_complexity,
                    "context_analysis": context_analysis,
                    "weights": adjusted,
                    "metrics": metrics
                },
                user_context={
                    "model": state.get("model_identifier", "unknown"),
                    "timestamp": datetime.now().isoformat(),
                    "similar_scenarios_count": len(similar_scenarios)
                }
            )
            supervisor_summary["memory_entry_id"] = memory_entry.session_id
        except Exception as e:
            logger.warning(f"Memory storage failed: {e}")

    # Trace supervisor synthesis with enhanced metrics
    trace_supervisor_synthesis(
        subgraph_results=results,
        weights=adjusted,
        synthesis=model_response,
        metrics=metrics,
        metadata={
            "input_text": state.get("input_text", ""),
            "num_subgraphs": len(results),
            "confidence_avg": sum(adjusted.values()) / len(adjusted) if adjusted else 0.0,
            "model_identifier": context.model,
            "model_error": model_error,
            "similar_scenarios_count": len(similar_scenarios)
        }
    )

    return {**state, **supervisor_summary}


def _build_supervisor_prompt(
    results: list[dict[str, Any]], weights: Dict[str, float], state: dict
) -> str:
    """Build enhanced supervisor prompt for complex scenario analysis with guaranteed PILAR framework value delivery."""
    if hasattr(prompts, "SUPERVISOR_PROMPT_TEMPLATE"):
        return prompts.SUPERVISOR_PROMPT_TEMPLATE(results, weights)
    
    # Enhanced prompt with sophisticated data analysis and complex scenario handling
    insights = "\n".join(
        f"- {entry['pillar']} (confidence: {weights[entry['pillar']]:.2f}): {entry['insight']}"
        for entry in results
    )
    
    avg_confidence = sum(weights.values()) / len(weights) if weights else 0.7
    confidence_note = "high confidence" if avg_confidence > 0.8 else "moderate confidence" if avg_confidence > 0.65 else "emerging patterns"
    
    # Add sophisticated data analysis context
    data_sources = state.get("data_sources", [])
    context_analysis = state.get("context_analysis", {})
    data_complexity = state.get("data_complexity_score", 0.0)
    reasoning_chains = state.get("reasoning_chains", [])
    
    # Build data source summary
    source_summary = f"Analyzed {len(data_sources)} data sources: {', '.join(set(s.source_type for s in data_sources))}"
    
    # Build context summary
    conversation_type = context_analysis.get("conversation_type", "initial")
    context_richness = context_analysis.get("context_richness", 0.0)
    temporal_depth = context_analysis.get("temporal_depth", 0.0)
    
    context_summary = f"Conversation type: {conversation_type}, Context richness: {context_richness:.2f}, Temporal depth: {temporal_depth:.2f}"
    
    # Build reasoning summary
    reasoning_summary = "\n".join(reasoning_chains[:3]) if reasoning_chains else "Standard analysis applied"
    
    # Determine complexity level and adjust response requirements
    complexity_level = "complex" if data_complexity > 0.5 else "moderate" if data_complexity > 0.2 else "simple"
    
    return (
        f"You are analyzing a {complexity_level} team dynamics scenario using the PILAR framework. Your mission is to deliver comprehensive, actionable insights that drive real organizational improvement.\n\n"
        f"**SCENARIO COMPLEXITY: {complexity_level.upper()}** (Score: {data_complexity:.2f}/1.0)\n"
        f"**Analysis Confidence: {confidence_note}** (average: {avg_confidence:.2f})\n\n"
        f"**DATA SOURCES & CONTEXT:**\n"
        f"- {source_summary}\n"
        f"- {context_summary}\n\n"
        f"**ANALYSIS REASONING:**\n{reasoning_summary}\n\n"
        f"**PILAR FRAMEWORK ANALYSIS:**\n"
        f"{insights}\n\n"
        f"**REQUIRED RESPONSE STRUCTURE FOR {complexity_level.upper()} SCENARIO:**\n\n"
        f"🔍 **SITUATION ASSESSMENT**\n"
        f"- Clearly articulate the core challenges across all PILAR dimensions\n"
        f"- Identify primary vs. secondary issues and their interconnections\n"
        f"- Map stakeholder dynamics and power structures\n\n"
        f"📊 **COMPREHENSIVE PILAR ANALYSIS**\n"
        f"- Examine each pillar's current state with specific evidence\n"
        f"- Identify strengths to build upon and critical gaps to address\n"
        f"- Analyze cascading effects and interdependencies between pillars\n\n"
        f"🎯 **STRATEGIC RECOMMENDATIONS**\n"
        f"- Provide prioritized action plan with specific, measurable steps\n"
        f"- Include timeline considerations (immediate, short-term, long-term)\n"
        f"- Address resource requirements and potential obstacles\n"
        f"- Define success metrics and progress indicators\n\n"
        f"🛠️ **TACTICAL GUIDANCE**\n"
        f"- Offer specific techniques and methodologies to implement\n"
        f"- Include communication strategies and change management approaches\n"
        f"- Provide risk mitigation and contingency planning\n"
        f"- Suggest tools and resources for ongoing improvement\n\n"
        f"💡 **INSIGHTS & LEARNING**\n"
        f"- Share key takeaways about team dynamics and organizational behavior\n"
        f"- Highlight patterns that may apply to similar situations\n"
        f"- Provide questions for continued reflection and assessment\n\n"
        f"**VALUE DELIVERY REQUIREMENTS:**\n"
        f"- Every recommendation must be specific, actionable, and implementable\n"
        f"- Ground all insights in PILAR framework principles and evidence\n"
        f"- Provide both immediate relief and long-term transformation pathways\n"
        f"- Ensure comprehensive coverage of all relevant PILAR dimensions\n"
        f"- Deliver insights that teams cannot get anywhere else\n\n"
        f"**PROSE ASSESSMENT REQUIREMENTS:**\n"
        f"- Provide natural, flowing prose with detailed paragraphs\n"
        f"- Include both quantitative metrics and qualitative narrative analysis\n"
        f"- Weave together data insights with human-centered storytelling\n"
        f"- Use sophisticated language that demonstrates deep expertise\n"
        f"- Create compelling narratives that help teams understand their situation\n\n"
        f"Your response should be authoritative yet approachable, comprehensive but focused, and always transformative. Use your PILAR expertise to provide guidance that moves teams from current challenges to higher performance levels. ALWAYS RESPOND WITH NATURAL PROSE AND LENGTHY, DETAILED PARAGRAPHS that combine quantitative analysis with qualitative insights."
    )

# -- Assemble the graph based on the subgraph modules, aligning each node to its source file --

graph_builder = StateGraph(dict)
graph_builder.add_node("router", subgraph_router)
graph_builder.add_node("retrieval", retrieval_node)
graph_builder.add_node("conversationalist", conversationalist_node)
graph_builder.add_node("prospector", prospector_node)
graph_builder.add_node("connector", connector_node)
graph_builder.add_node("challenger", challenger_node)
graph_builder.add_node("analyst", analyst_node)
graph_builder.add_node("realist", realist_node)
graph_builder.add_node("supervisor", supervisor_node)

graph_builder.add_edge("router", "retrieval")
graph_builder.add_edge("retrieval", "conversationalist")
graph_builder.add_edge("conversationalist", "prospector")
graph_builder.add_edge("prospector", "connector")
graph_builder.add_edge("connector", "challenger")
graph_builder.add_edge("challenger", "analyst")
graph_builder.add_edge("analyst", "realist")
graph_builder.add_edge("realist", "supervisor")
graph_builder.add_edge("supervisor", END)
graph_builder.add_edge(START, "router")

graph = graph_builder.compile()
