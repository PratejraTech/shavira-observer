"""Enhanced memory management system using LangMem for PILAR system."""

from __future__ import annotations

import json
import logging
import os
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Union

# from langmem import Client as LangMemClient  # Temporarily disabled due to compatibility issues
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class PILARMemoryEntry(BaseModel):
    """Enhanced memory entry for PILAR system with rich metadata."""
    
    session_id: str
    timestamp: datetime
    input_text: str
    analysis_result: Dict[str, Any]
    pilars_analysis: Dict[str, float] = Field(default_factory=dict)
    complexity_score: float = 0.0
    confidence_scores: Dict[str, float] = Field(default_factory=dict)
    user_context: Dict[str, Any] = Field(default_factory=dict)
    conversation_flow: List[str] = Field(default_factory=list)
    insights_summary: str = ""
    action_items: List[str] = Field(default_factory=list)
    memory_id: Optional[str] = None  # LangMem memory ID for tracking


class EnhancedPILARMemory:
    """Enhanced memory management system for PILAR with semantic search capabilities using LangMem."""
    
    def __init__(self, memory_store: Optional[Any] = None, user_id: str = "pilar_system"):
        """Initialize enhanced PILAR memory system with LangMem.
        
        Args:
            memory_store: Optional custom memory store (for testing)
            user_id: User ID for LangMem thread management
        """
        # Initialize LangMem client (temporarily disabled due to compatibility issues)
        if memory_store is None:
            try:
                # For now, use enhanced in-memory fallback
                self.langmem_client = None
                self.use_langmem = False
                logger.info("Using enhanced in-memory fallback (LangMem compatibility issue)")
            except Exception as e:
                logger.warning(f"Failed to initialize memory system: {e}")
                self.langmem_client = None
                self.use_langmem = False
        else:
            self.langmem_client = memory_store
            self.use_langmem = True
        
        # In-memory session tracking
        self.session_memories: Dict[str, List[PILARMemoryEntry]] = {}
        self.cross_session_insights: Dict[str, Any] = {}
        self.user_id = user_id
        self.thread_ids: Dict[str, str] = {}  # Map session_id to LangMem thread_id
        
        # Learning metrics over time
        self.learning_metrics: Dict[str, Any] = {
            "total_analyses": 0,
            "pattern_evolution": {},
            "confidence_trends": [],
            "recommendation_refinements": []
        }
        
        logger.info(f"Enhanced PILAR memory system initialized (LangMem: {self.use_langmem})")
    
    def store_analysis(
        self,
        session_id: str,
        input_text: str,
        analysis_result: Dict[str, Any],
        user_context: Optional[Dict[str, Any]] = None
    ) -> PILARMemoryEntry:
        """Store a complete PILAR analysis with enhanced metadata using LangMem."""
        
        # Extract PILAR-specific data
        pilars_analysis = {}
        confidence_scores = {}
        insights_summary = ""
        action_items = []
        
        subgraph_results = analysis_result.get("subgraph_results", [])
        for result in subgraph_results:
            pillar = result.get("pillar", "Unknown")
            confidence = result.get("confidence", 0.0)
            insight = result.get("insight", "")
            
            pilars_analysis[pillar] = confidence
            confidence_scores[pillar] = confidence
            
            if insight:
                insights_summary += f"{pillar}: {insight}\n"
        
        # Extract action items from synthesis
        synthesis = analysis_result.get("supervisor_synthesis", "")
        if "•" in synthesis or "-" in synthesis:
            lines = synthesis.split("\n")
            for line in lines:
                if line.strip().startswith(("•", "-")):
                    action_items.append(line.strip())
        
        # Store in LangMem if available
        memory_id = None
        if self.use_langmem and self.langmem_client:
            try:
                # Get or create thread for this session
                if session_id not in self.thread_ids:
                    # Create a new thread for this session
                    thread_id = f"pilar_session_{session_id}"
                    self.thread_ids[session_id] = thread_id
                else:
                    thread_id = self.thread_ids[session_id]
                
                # Prepare memory content with rich context
                memory_content = f"""
PILAR Analysis Memory:
Scenario: {input_text}

Analysis Summary: {insights_summary}

PILAR Scores:
{json.dumps(pilars_analysis, indent=2)}

Complexity Score: {analysis_result.get('data_complexity_score', 0.0):.3f}

Key Insights:
{synthesis[:500]}...

Action Items:
{chr(10).join(action_items[:5])}
"""
                
                # Store in LangMem with metadata
                memory_response = self.langmem_client.add(
                    content=memory_content,
                    user_id=self.user_id,
                    thread_id=thread_id,
                    metadata={
                        "session_id": session_id,
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "pilars_analysis": pilars_analysis,
                        "complexity_score": analysis_result.get("data_complexity_score", 0.0),
                        "avg_confidence": sum(pilars_analysis.values()) / len(pilars_analysis) if pilars_analysis else 0.0,
                        "action_items_count": len(action_items),
                        "analysis_type": "pilar_framework"
                    }
                )
                
                memory_id = memory_response.get("id") if isinstance(memory_response, dict) else str(memory_response)
                logger.info(f"Stored analysis in LangMem with ID: {memory_id}")
                
            except Exception as e:
                logger.warning(f"Failed to store in LangMem: {e}")
        
        # Create memory entry
        memory_entry = PILARMemoryEntry(
            session_id=session_id,
            timestamp=datetime.now(timezone.utc),
            input_text=input_text,
            analysis_result=analysis_result,
            pilars_analysis=pilars_analysis,
            complexity_score=analysis_result.get("data_complexity_score", 0.0),
            confidence_scores=confidence_scores,
            user_context=user_context or {},
            insights_summary=insights_summary,
            action_items=action_items,
            memory_id=memory_id
        )
        
        # Store in session memory (in-memory tracking)
        if session_id not in self.session_memories:
            self.session_memories[session_id] = []
        self.session_memories[session_id].append(memory_entry)
        
        # Update cross-session insights and learning metrics
        self._update_cross_session_insights(memory_entry)
        self._update_learning_metrics(memory_entry)
        
        logger.info(f"Stored PILAR analysis for session {session_id} (LangMem ID: {memory_id})")
        return memory_entry
    
    def get_session_context(self, session_id: str, max_entries: int = 10) -> List[PILARMemoryEntry]:
        """Get recent context for a session."""
        if session_id not in self.session_memories:
            return []
        
        return self.session_memories[session_id][-max_entries:]
    
    def search_similar_scenarios(
        self, 
        query: str, 
        session_id: Optional[str] = None,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Search for similar scenarios using LangMem semantic search."""
        
        formatted_results = []
        
        if self.use_langmem and self.langmem_client:
            try:
                # Use LangMem's semantic search
                search_results = self.langmem_client.search(
                    query=query,
                    user_id=self.user_id,
                    limit=limit * 2  # Get more results to filter
                )
                
                # Process and format results
                for result in search_results:
                    # Extract metadata
                    metadata = result.get("metadata", {})
                    result_session_id = metadata.get("session_id", "")
                    
                    # Filter out current session if specified
                    if session_id and result_session_id == session_id:
                        continue
                    
                    formatted_results.append({
                        "content": result.get("content", ""),
                        "metadata": metadata,
                        "similarity": result.get("score", 0.0),
                        "timestamp": metadata.get("timestamp"),
                        "pilars_analysis": metadata.get("pilars_analysis", {}),
                        "insights_summary": self._extract_insights_from_content(result.get("content", "")),
                        "action_items": [],
                        "memory_id": result.get("id")
                    })
                    
                    if len(formatted_results) >= limit:
                        break
                
                logger.info(f"Found {len(formatted_results)} similar scenarios using LangMem")
                
            except Exception as e:
                logger.warning(f"LangMem search failed: {e}. Falling back to in-memory search.")
                formatted_results = self._fallback_search(query, session_id, limit)
        else:
            # Fallback to in-memory search
            formatted_results = self._fallback_search(query, session_id, limit)
        
        return formatted_results
    
    def _extract_insights_from_content(self, content: str) -> str:
        """Extract insights summary from memory content."""
        if "Analysis Summary:" in content:
            parts = content.split("Analysis Summary:")
            if len(parts) > 1:
                summary_part = parts[1].split("PILAR Scores:")[0]
                return summary_part.strip()
        return ""
    
    def _fallback_search(
        self, 
        query: str, 
        session_id: Optional[str] = None,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Fallback keyword-based search when LangMem is unavailable."""
        query_words = set(query.lower().split())
        results = []
        
        for sess_id, memories in self.session_memories.items():
            # Skip current session if specified
            if session_id and sess_id == session_id:
                continue
            
            for memory in memories:
                content_words = set(memory.input_text.lower().split())
                insights_words = set(memory.insights_summary.lower().split())
                all_words = content_words.union(insights_words)
                
                # Calculate Jaccard similarity
                intersection = len(query_words.intersection(all_words))
                union = len(query_words.union(all_words))
                similarity = intersection / union if union > 0 else 0.0
                
                if similarity > 0.1:  # Lower threshold for fallback
                    results.append({
                        "content": memory.input_text,
                        "metadata": {
                            "session_id": memory.session_id,
                            "timestamp": memory.timestamp.isoformat(),
                            "pilars_analysis": memory.pilars_analysis,
                            "complexity_score": memory.complexity_score
                        },
                        "similarity": similarity,
                        "timestamp": memory.timestamp.isoformat(),
                        "pilars_analysis": memory.pilars_analysis,
                        "insights_summary": memory.insights_summary,
                        "action_items": memory.action_items
                    })
        
        # Sort by similarity and return top results
        results.sort(key=lambda x: x["similarity"], reverse=True)
        return results[:limit]
    
    def get_pilar_patterns(self, pillar: str, min_confidence: float = 0.6) -> List[Dict[str, Any]]:
        """Get patterns for a specific PILAR pillar."""
        patterns = []
        
        for session_id, memories in self.session_memories.items():
            for memory in memories:
                pillar_confidence = memory.pilars_analysis.get(pillar, 0.0)
                if pillar_confidence >= min_confidence:
                    patterns.append({
                        "session_id": session_id,
                        "timestamp": memory.timestamp,
                        "input_text": memory.input_text,
                        "confidence": pillar_confidence,
                        "insights": memory.insights_summary,
                        "context": memory.user_context
                    })
        
        # Sort by confidence
        patterns.sort(key=lambda x: x["confidence"], reverse=True)
        
        logger.info(f"Found {len(patterns)} patterns for PILAR pillar: {pillar}")
        return patterns
    
    def get_complexity_insights(self, complexity_range: tuple = (0.0, 1.0)) -> Dict[str, Any]:
        """Get insights about scenario complexity patterns."""
        low_complexity = []
        medium_complexity = []
        high_complexity = []
        
        for session_id, memories in self.session_memories.items():
            for memory in memories:
                complexity = memory.complexity_score
                if complexity < 0.3:
                    low_complexity.append(memory)
                elif complexity < 0.7:
                    medium_complexity.append(memory)
                else:
                    high_complexity.append(memory)
        
        return {
            "low_complexity": {
                "count": len(low_complexity),
                "avg_pilars": self._calculate_avg_pilars(low_complexity),
                "common_patterns": self._extract_common_patterns(low_complexity)
            },
            "medium_complexity": {
                "count": len(medium_complexity),
                "avg_pilars": self._calculate_avg_pilars(medium_complexity),
                "common_patterns": self._extract_common_patterns(medium_complexity)
            },
            "high_complexity": {
                "count": len(high_complexity),
                "avg_pilars": self._calculate_avg_pilars(high_complexity),
                "common_patterns": self._extract_common_patterns(high_complexity)
            }
        }
    
    def _update_cross_session_insights(self, memory_entry: PILARMemoryEntry):
        """Update cross-session insights and patterns."""
        # Update PILAR pillar averages
        for pillar, confidence in memory_entry.pilars_analysis.items():
            if pillar not in self.cross_session_insights:
                self.cross_session_insights[pillar] = {
                    "total_confidence": 0.0,
                    "count": 0,
                    "high_confidence_examples": []
                }
            
            insights = self.cross_session_insights[pillar]
            insights["total_confidence"] += confidence
            insights["count"] += 1
            
            # Store high-confidence examples
            if confidence > 0.8:
                insights["high_confidence_examples"].append({
                    "session_id": memory_entry.session_id,
                    "timestamp": memory_entry.timestamp,
                    "confidence": confidence,
                    "insight": memory_entry.insights_summary
                })
    
    def _update_learning_metrics(self, memory_entry: PILARMemoryEntry):
        """Update learning metrics to track sophistication over time."""
        self.learning_metrics["total_analyses"] += 1
        
        # Track confidence trends
        avg_confidence = sum(memory_entry.pilars_analysis.values()) / len(memory_entry.pilars_analysis) if memory_entry.pilars_analysis else 0.0
        self.learning_metrics["confidence_trends"].append({
            "timestamp": memory_entry.timestamp.isoformat(),
            "avg_confidence": avg_confidence,
            "complexity_score": memory_entry.complexity_score,
            "session_id": memory_entry.session_id
        })
        
        # Track pattern evolution for each pillar
        for pillar, confidence in memory_entry.pilars_analysis.items():
            if pillar not in self.learning_metrics["pattern_evolution"]:
                self.learning_metrics["pattern_evolution"][pillar] = {
                    "occurrences": 0,
                    "avg_confidence": 0.0,
                    "trend": []
                }
            
            pattern = self.learning_metrics["pattern_evolution"][pillar]
            pattern["occurrences"] += 1
            pattern["trend"].append({
                "timestamp": memory_entry.timestamp.isoformat(),
                "confidence": confidence
            })
            
            # Update rolling average
            pattern["avg_confidence"] = (
                (pattern["avg_confidence"] * (pattern["occurrences"] - 1) + confidence) 
                / pattern["occurrences"]
            )
        
        # Track recommendation refinements (how recommendations improve over time)
        if len(memory_entry.action_items) > 0:
            self.learning_metrics["recommendation_refinements"].append({
                "timestamp": memory_entry.timestamp.isoformat(),
                "action_items_count": len(memory_entry.action_items),
                "complexity_score": memory_entry.complexity_score,
                "avg_confidence": avg_confidence
            })
        
        logger.debug(f"Updated learning metrics: {self.learning_metrics['total_analyses']} total analyses")
    
    def _calculate_avg_pilars(self, memories: List[PILARMemoryEntry]) -> Dict[str, float]:
        """Calculate average PILAR scores for a set of memories."""
        pillar_totals = {}
        pillar_counts = {}
        
        for memory in memories:
            for pillar, confidence in memory.pilars_analysis.items():
                pillar_totals[pillar] = pillar_totals.get(pillar, 0.0) + confidence
                pillar_counts[pillar] = pillar_counts.get(pillar, 0) + 1
        
        return {
            pillar: total / pillar_counts[pillar]
            for pillar, total in pillar_totals.items() 
            if pillar_counts[pillar] > 0
        }
    
    def _extract_common_patterns(self, memories: List[PILARMemoryEntry]) -> List[str]:
        """Extract common patterns from a set of memories."""
        # Simple pattern extraction - could be enhanced with NLP
        common_terms = {}
        
        for memory in memories:
            words = memory.input_text.lower().split()
            for word in words:
                if len(word) > 4:  # Only consider longer words
                    common_terms[word] = common_terms.get(word, 0) + 1
        
        # Return most common terms
        sorted_terms = sorted(common_terms.items(), key=lambda x: x[1], reverse=True)
        return [term for term, count in sorted_terms[:10] if count > 1]
    
    def get_memory_summary(self) -> Dict[str, Any]:
        """Get a comprehensive summary of stored memories with learning metrics."""
        total_sessions = len(self.session_memories)
        total_memories = sum(len(memories) for memories in self.session_memories.values())
        
        # Calculate overall PILAR averages
        all_pilars = {}
        for memories in self.session_memories.values():
            for memory in memories:
                for pillar, confidence in memory.pilars_analysis.items():
                    if pillar not in all_pilars:
                        all_pilars[pillar] = []
                    all_pilars[pillar].append(confidence)
        
        avg_pilars = {
            pillar: sum(confidences) / len(confidences)
            for pillar, confidences in all_pilars.items()
        }
        
        # Calculate learning progression
        learning_progression = self._calculate_learning_progression()
        
        return {
            "total_sessions": total_sessions,
            "total_memories": total_memories,
            "average_pilars": avg_pilars,
            "complexity_insights": self.get_complexity_insights(),
            "cross_session_insights": self.cross_session_insights,
            "learning_metrics": self.learning_metrics,
            "learning_progression": learning_progression,
            "langmem_enabled": self.use_langmem,
            "total_analyses": self.learning_metrics["total_analyses"]
        }
    
    def _calculate_learning_progression(self) -> Dict[str, Any]:
        """Calculate how the system's sophistication has improved over time."""
        confidence_trends = self.learning_metrics.get("confidence_trends", [])
        
        if len(confidence_trends) < 2:
            return {
                "status": "insufficient_data",
                "message": "Need at least 2 analyses to calculate progression"
            }
        
        # Calculate trend in confidence over time
        recent_confidences = [t["avg_confidence"] for t in confidence_trends[-5:]]
        early_confidences = [t["avg_confidence"] for t in confidence_trends[:5]]
        
        recent_avg = sum(recent_confidences) / len(recent_confidences)
        early_avg = sum(early_confidences) / len(early_confidences)
        improvement = recent_avg - early_avg
        
        # Calculate complexity handling improvement
        recent_complexity = [t["complexity_score"] for t in confidence_trends[-5:]]
        early_complexity = [t["complexity_score"] for t in confidence_trends[:5]]
        
        complexity_improvement = sum(recent_complexity) / len(recent_complexity) - sum(early_complexity) / len(early_complexity)
        
        return {
            "status": "tracking",
            "confidence_improvement": round(improvement, 3),
            "confidence_trend": "improving" if improvement > 0.05 else "stable" if improvement > -0.05 else "declining",
            "recent_avg_confidence": round(recent_avg, 3),
            "early_avg_confidence": round(early_avg, 3),
            "complexity_handling_improvement": round(complexity_improvement, 3),
            "total_analyses": len(confidence_trends),
            "pattern_evolution": {
                pillar: {
                    "occurrences": data["occurrences"],
                    "avg_confidence": round(data["avg_confidence"], 3)
                }
                for pillar, data in self.learning_metrics.get("pattern_evolution", {}).items()
            }
        }
    
    def export_memories(self, session_id: Optional[str] = None) -> Dict[str, Any]:
        """Export memories for backup or analysis."""
        if session_id:
            memories = self.session_memories.get(session_id, [])
        else:
            memories = []
            for session_memories in self.session_memories.values():
                memories.extend(session_memories)
        
        return {
            "export_timestamp": datetime.now(timezone.utc).isoformat(),
            "memories": [memory.dict() for memory in memories],
            "summary": self.get_memory_summary()
        }
    
    def clear_session(self, session_id: str):
        """Clear all memories for a specific session."""
        if session_id in self.session_memories:
            del self.session_memories[session_id]
            logger.info(f"Cleared memories for session {session_id}")
    
    def clear_all_memories(self):
        """Clear all stored memories including LangMem."""
        self.session_memories.clear()
        self.cross_session_insights.clear()
        self.thread_ids.clear()
        
        # Reset learning metrics
        self.learning_metrics = {
            "total_analyses": 0,
            "pattern_evolution": {},
            "confidence_trends": [],
            "recommendation_refinements": []
        }
        
        logger.info("Cleared all in-memory data. Note: LangMem memories persist in the backend.")
