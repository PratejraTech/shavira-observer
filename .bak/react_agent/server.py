"""Production-ready FastAPI server for the PILAR System on Google Cloud Run."""

from __future__ import annotations

import logging
import os
from datetime import datetime
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from .context import Context
from .graph import graph
from .enhanced_memory import EnhancedPILARMemory
from .llm_router import route_query, RouteDecision
from .utils import load_chat_model
from langchain_core.messages import HumanMessage

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
LOGGER = logging.getLogger("pilar.server")

# Initialize enhanced memory system
enhanced_memory = EnhancedPILARMemory()

# Initialize FastAPI app with production settings
app = FastAPI(
    title="PILAR Team Dynamics Advisor API",
    description="Expert team dynamics analysis using the PILAR framework with comprehensive scenario assessment",
    version="1.0.0",
    docs_url="/docs" if os.getenv("ENVIRONMENT") != "production" else None,
    redoc_url="/redoc" if os.getenv("ENVIRONMENT") != "production" else None,
)

# Add security middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"] if os.getenv("ENVIRONMENT") != "production" else ["*.run.app", "localhost"]
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if os.getenv("ENVIRONMENT") != "production" else ["https://*.run.app"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


class AnalysisRequest(BaseModel):
    """Schema for team dynamics analysis requests."""

    scenario: str = Field(..., min_length=10, description="Complex team dynamics scenario to analyze")
    model: str = Field(default="openai/gpt-4o-mini", description="AI model to use for analysis")
    include_technical_details: bool = Field(default=False, description="Include technical analysis details")
    conversation_context: str | None = Field(default=None, description="Previous conversation context")
    session_id: str | None = Field(default=None, description="Session ID for memory continuity")
    use_memory: bool = Field(default=True, description="Enable memory-enhanced analysis")


class AnalysisResponse(BaseModel):
    """Schema for team dynamics analysis responses."""

    synthesis: str = Field(..., description="Comprehensive analysis and recommendations")
    insights: list[dict[str, Any]] = Field(..., description="Detailed insights from each PILAR dimension")
    metrics: dict[str, float] = Field(..., description="Analysis quality metrics")
    data_complexity: float = Field(..., description="Scenario complexity score")
    confidence: float = Field(..., description="Overall analysis confidence")
    similar_scenarios: list[dict[str, Any]] = Field(default=[], description="Similar scenarios from memory")
    memory_context: str | None = Field(default=None, description="Memory-enhanced context")


class HealthResponse(BaseModel):
    """Schema for health check responses."""

    status: str
    version: str
    environment: str


@app.get("/", response_model=dict[str, str])
async def root():
    """Root endpoint with API information."""
    return {
        "message": "PILAR Team Dynamics Advisor API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Comprehensive health check endpoint."""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        environment=os.getenv("ENVIRONMENT", "development")
    )


@app.post("/api/run")
async def run_agent(request: Request):
    """Run the PILAR agent workflow with intelligent routing - frontend compatibility endpoint.
    
    This endpoint uses an LLM router to intelligently decide between:
    - Simple LLM call for straightforward questions (fast, efficient)
    - Full PILAR agent network for complex team dynamics scenarios (comprehensive)
    """
    try:
        body = await request.json()
        prompt = body.get("prompt", "")
        model = body.get("model", "openai/gpt-4o-mini")
        system_prompt = body.get("system_prompt")
        complexity_threshold = body.get("complexity_threshold", 0.4)  # Configurable threshold
        
        if not prompt:
            raise HTTPException(status_code=400, detail="Prompt is required")
        
        LOGGER.info(f"Running agent with prompt: {prompt[:100]}...")
        
        # Use LLM router to determine processing path
        should_use_network, routing_analysis = route_query(prompt, complexity_threshold)
        
        LOGGER.info(
            f"Routing decision: {routing_analysis.decision.value} "
            f"(complexity: {routing_analysis.complexity_score:.2f})"
        )
        
        # Generate session ID
        session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Create context
        context = Context(model=model)
        if system_prompt:
            context.system_prompt = system_prompt
        
        result = {}
        
        if should_use_network:
            # Complex scenario - use full PILAR agent network
            LOGGER.info("Using full PILAR agent network for comprehensive analysis")
            
            # Prepare graph input with enhanced memory
            graph_input = {
                "input_text": prompt,
                "model": model,
                "session_id": session_id,
                "enhanced_memory": enhanced_memory
            }
            
            # Execute the PILAR graph
            result = await graph.ainvoke(graph_input, context=context)
            result["routing_decision"] = "agent_network"
            result["routing_analysis"] = {
                "complexity_score": routing_analysis.complexity_score,
                "confidence": routing_analysis.confidence,
                "reasoning": routing_analysis.reasoning,
                "indicators": routing_analysis.indicators
            }
            
        else:
            # Simple query - use direct LLM call
            LOGGER.info("Using simple LLM call for quick response")
            
            try:
                # Load the model
                llm = load_chat_model(model, temperature=0.7)
                
                # Build simple prompt
                if system_prompt:
                    full_prompt = f"{system_prompt}\n\nUser: {prompt}"
                else:
                    full_prompt = f"You are a helpful team dynamics advisor with expertise in the PILAR framework (Prospects, Involved/Liked, Agency, Respect, Stability). Provide clear, concise, and helpful responses.\n\nUser: {prompt}"
                
                # Get LLM response
                response = await llm.ainvoke([HumanMessage(content=full_prompt)])
                llm_response = getattr(response, "content", str(response))
                
                # Format result to match expected structure
                result = {
                    "supervisor_synthesis": llm_response,
                    "routing_decision": "simple_llm",
                    "routing_analysis": {
                        "complexity_score": routing_analysis.complexity_score,
                        "confidence": routing_analysis.confidence,
                        "reasoning": routing_analysis.reasoning,
                        "indicators": routing_analysis.indicators
                    },
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "model": model,
                    "session_id": session_id
                }
                
                # Store simple response in memory too
                if enhanced_memory:
                    try:
                        enhanced_memory.store_analysis(
                            session_id=session_id,
                            input_text=prompt,
                            analysis_result={
                                "supervisor_synthesis": llm_response,
                                "routing_decision": "simple_llm",
                                "complexity_score": routing_analysis.complexity_score
                            },
                            user_context={
                                "model": model,
                                "timestamp": datetime.now().isoformat(),
                                "routing": "simple_llm"
                            }
                        )
                    except Exception as e:
                        LOGGER.warning(f"Memory storage failed for simple query: {e}")
                
            except Exception as llm_error:
                LOGGER.error(f"Simple LLM call failed: {llm_error}")
                # Fallback to agent network if simple LLM fails
                LOGGER.info("Falling back to agent network due to LLM error")
                graph_input = {
                    "input_text": prompt,
                    "model": model,
                    "session_id": session_id,
                    "enhanced_memory": enhanced_memory
                }
                result = await graph.ainvoke(graph_input, context=context)
                result["routing_decision"] = "agent_network_fallback"
                result["routing_note"] = f"Fell back to agent network due to: {str(llm_error)}"
        
        # Return result in the format expected by frontend
        return {"result": result}
        
    except Exception as exc:
        LOGGER.exception("Agent run failed")
        raise HTTPException(status_code=500, detail=f"Agent run failed: {str(exc)}") from exc


@app.post("/api/routing/analyze")
async def analyze_routing(request: Request):
    """Analyze a query and return routing decision without executing.
    
    Useful for understanding how the router will handle a query before processing.
    """
    try:
        body = await request.json()
        query = body.get("query", "")
        complexity_threshold = body.get("complexity_threshold", 0.4)
        
        if not query:
            raise HTTPException(status_code=400, detail="Query is required")
        
        # Get routing analysis
        should_use_network, routing_analysis = route_query(query, complexity_threshold)
        
        return {
            "status": "success",
            "query": query[:100] + "..." if len(query) > 100 else query,
            "decision": routing_analysis.decision.value,
            "will_use_agent_network": should_use_network,
            "complexity_score": routing_analysis.complexity_score,
            "confidence": routing_analysis.confidence,
            "reasoning": routing_analysis.reasoning,
            "indicators": routing_analysis.indicators,
            "threshold": complexity_threshold
        }
        
    except Exception as exc:
        LOGGER.exception("Routing analysis failed")
        raise HTTPException(status_code=500, detail=f"Routing analysis failed: {str(exc)}")


@app.post("/api/analyze", response_model=AnalysisResponse)
async def analyze_team_dynamics(request: AnalysisRequest) -> AnalysisResponse:
    """Analyze complex team dynamics scenarios using the PILAR framework with enhanced memory."""
    LOGGER.info(f"Analyzing team dynamics scenario: {request.scenario[:100]}...")
    
    try:
        # Generate session ID if not provided
        session_id = request.session_id or f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Build context-aware input with memory enhancement
        contextual_input = request.scenario
        similar_scenarios = []
        memory_context = None
        
        if request.use_memory and enhanced_memory:
            # Search for similar scenarios
            similar_scenarios = enhanced_memory.search_similar_scenarios(
                query=request.scenario,
                session_id=session_id,
                limit=3
            )
            
            # Build memory context
            if similar_scenarios:
                memory_context = "Similar scenarios found:\n"
                for scenario in similar_scenarios:
                    memory_context += f"- {scenario['insights_summary'][:100]}...\n"
        
        # Combine all context
        if request.conversation_context:
            contextual_input = f"Previous conversation context:\n{request.conversation_context}\n\n"
        if memory_context:
            contextual_input += f"Memory context:\n{memory_context}\n\n"
        contextual_input += f"Current scenario: {request.scenario}"
        
        # Create context
        context = Context(model=request.model)
        
        # Prepare enhanced state with memory
        graph_input = {
            "input_text": contextual_input, 
            "model": request.model,
            "session_id": session_id,
            "enhanced_memory": enhanced_memory if request.use_memory else None
        }
        
        # Execute the PILAR analysis
        result = await graph.ainvoke(graph_input, context=context)
        
        # Extract results
        synthesis = result.get("supervisor_synthesis", "Analysis completed successfully.")
        insights = result.get("subgraph_results", [])
        metrics = result.get("langsmith_metrics", {})
        data_complexity = result.get("data_complexity_score", 0.0)
        similar_scenarios_result = result.get("similar_scenarios", [])
        
        # Calculate overall confidence
        confidence_scores = [insight.get("confidence", 0.0) for insight in insights]
        overall_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.0
        
        LOGGER.info(f"Analysis completed successfully. Confidence: {overall_confidence:.3f}")
        
        return AnalysisResponse(
            synthesis=synthesis,
            insights=insights,
            metrics=metrics,
            data_complexity=data_complexity,
            confidence=overall_confidence,
            similar_scenarios=similar_scenarios_result,
            memory_context=memory_context
        )
        
    except Exception as exc:
        LOGGER.exception("Team dynamics analysis failed")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(exc)}") from exc


@app.get("/api/memory/summary")
async def get_memory_summary():
    """Get a summary of stored memories and patterns."""
    try:
        summary = enhanced_memory.get_memory_summary()
        return {"status": "success", "summary": summary}
    except Exception as exc:
        LOGGER.exception("Failed to get memory summary")
        raise HTTPException(status_code=500, detail=f"Memory summary failed: {str(exc)}")


@app.get("/api/memory/patterns/{pillar}")
async def get_pilar_patterns(pillar: str, min_confidence: float = 0.6):
    """Get patterns for a specific PILAR pillar."""
    try:
        patterns = enhanced_memory.get_pilar_patterns(pillar, min_confidence)
        return {"status": "success", "pillar": pillar, "patterns": patterns}
    except Exception as exc:
        LOGGER.exception(f"Failed to get patterns for pillar {pillar}")
        raise HTTPException(status_code=500, detail=f"Pattern retrieval failed: {str(exc)}")


@app.get("/api/memory/session/{session_id}")
async def get_session_memories(session_id: str, max_entries: int = 10):
    """Get memories for a specific session."""
    try:
        memories = enhanced_memory.get_session_context(session_id, max_entries)
        return {"status": "success", "session_id": session_id, "memories": [mem.dict() for mem in memories]}
    except Exception as exc:
        LOGGER.exception(f"Failed to get memories for session {session_id}")
        raise HTTPException(status_code=500, detail=f"Session memory retrieval failed: {str(exc)}")


@app.delete("/api/memory/session/{session_id}")
async def clear_session_memories(session_id: str):
    """Clear memories for a specific session."""
    try:
        enhanced_memory.clear_session(session_id)
        return {"status": "success", "message": f"Cleared memories for session {session_id}"}
    except Exception as exc:
        LOGGER.exception(f"Failed to clear memories for session {session_id}")
        raise HTTPException(status_code=500, detail=f"Session memory clearing failed: {str(exc)}")


@app.post("/api/memory/search")
async def search_memories(query: str, session_id: str = None, limit: int = 5):
    """Search memories using semantic search."""
    try:
        results = enhanced_memory.search_similar_scenarios(query, session_id, limit)
        return {"status": "success", "query": query, "results": results}
    except Exception as exc:
        LOGGER.exception(f"Failed to search memories with query: {query}")
        raise HTTPException(status_code=500, detail=f"Memory search failed: {str(exc)}")


@app.get("/api/memory/learning-progression")
async def get_learning_progression():
    """Get learning progression metrics showing how the system improves over time."""
    try:
        summary = enhanced_memory.get_memory_summary()
        learning_progression = summary.get("learning_progression", {})
        
        return {
            "status": "success",
            "learning_progression": learning_progression,
            "total_analyses": summary.get("total_analyses", 0),
            "langmem_enabled": summary.get("langmem_enabled", False)
        }
    except Exception as exc:
        LOGGER.exception("Failed to get learning progression")
        raise HTTPException(status_code=500, detail=f"Learning progression retrieval failed: {str(exc)}")


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for production error handling."""
    LOGGER.exception(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": "An unexpected error occurred during analysis",
            "request_id": getattr(request.state, "request_id", None)
        }
    )
