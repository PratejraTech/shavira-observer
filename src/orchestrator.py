"""
Advanced Workflow Orchestrator

This module provides intelligent orchestration of multi-agent workflows
with sophisticated coordination, error handling, and optimization.
"""

import uuid
import asyncio
from typing import Dict, List, Any, Optional, Callable, Union
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum
import json

from models import MultiAgentState, AgentRole, Task, TaskStatus, AgentMessage
from multi_agent_graph import MultiAgentGraph, ParallelMultiAgentGraph
from monitoring import AgentMonitor, agent_monitor
from langsrc import console


class WorkflowType(str, Enum):
    """Types of workflows supported by the orchestrator."""
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    ADAPTIVE = "adaptive"
    COLLABORATIVE = "collaborative"


class WorkflowPriority(str, Enum):
    """Workflow priority levels."""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class WorkflowConfig:
    """Configuration for workflow execution."""
    workflow_type: WorkflowType = WorkflowType.ADAPTIVE
    priority: WorkflowPriority = WorkflowPriority.NORMAL
    max_duration: Optional[timedelta] = None
    retry_attempts: int = 3
    parallel_agents: int = 2
    enable_monitoring: bool = True
    enable_optimization: bool = True
    custom_agents: List[AgentRole] = None


class WorkflowOrchestrator:
    """Advanced orchestrator for multi-agent workflows."""
    
    def __init__(self):
        self.graph = MultiAgentGraph()
        self.parallel_graph = ParallelMultiAgentGraph()
        self.monitor = agent_monitor
        self.active_workflows: Dict[str, MultiAgentState] = {}
        self.workflow_queue: List[Dict[str, Any]] = []
        self.performance_cache: Dict[str, Any] = {}
    
    def create_workflow(self, user_request: str, config: Optional[WorkflowConfig] = None) -> str:
        """Create a new workflow with the given configuration."""
        if config is None:
            config = WorkflowConfig()
        
        workflow_id = str(uuid.uuid4())
        
        # Initialize workflow state
        initial_state = MultiAgentState(
            user_request=user_request,
            current_phase="research",
            workflow_id=workflow_id,
            active_agents=[AgentRole.COORDINATOR]
        )
        
        # Store workflow configuration
        workflow_info = {
            "workflow_id": workflow_id,
            "config": config,
            "created_at": datetime.now(),
            "status": "created"
        }
        
        self.workflow_queue.append(workflow_info)
        self.active_workflows[workflow_id] = initial_state
        
        # Start monitoring if enabled
        if config.enable_monitoring:
            self.monitor.start_workflow_monitoring(workflow_id, user_request)
        
        console.print(f"[bold cyan]🚀 Created workflow {workflow_id}[/bold cyan]")
        console.print(f"[bold blue]📋 Type: {config.workflow_type.value}[/bold blue]")
        console.print(f"[bold blue]⚡ Priority: {config.priority.value}[/bold blue]")
        
        return workflow_id
    
    def execute_workflow(self, workflow_id: str, stream: bool = True) -> Dict[str, Any]:
        """Execute a workflow with intelligent routing."""
        if workflow_id not in self.active_workflows:
            raise ValueError(f"Workflow {workflow_id} not found")
        
        state = self.active_workflows[workflow_id]
        workflow_info = next((w for w in self.workflow_queue if w["workflow_id"] == workflow_id), None)
        
        if not workflow_info:
            raise ValueError(f"Workflow configuration for {workflow_id} not found")
        
        config = workflow_info["config"]
        
        # Select appropriate graph based on workflow type
        if config.workflow_type == WorkflowType.PARALLEL:
            graph = self.parallel_graph
        else:
            graph = self.graph
        
        console.print(f"[bold yellow]⚡ Executing workflow {workflow_id} with {config.workflow_type.value} processing[/bold yellow]")
        
        try:
            if stream:
                return self._execute_streaming_workflow(state, graph, config)
            else:
                return self._execute_synchronous_workflow(state, graph, config)
        
        except Exception as e:
            console.print(f"[bold red]❌ Workflow {workflow_id} failed: {str(e)}[/bold red]")
            if config.enable_monitoring:
                self.monitor.end_workflow_monitoring(workflow_id, state)
            raise
    
    def _execute_streaming_workflow(self, state: MultiAgentState, graph, config: WorkflowConfig) -> Dict[str, Any]:
        """Execute workflow with streaming output."""
        console.print("[bold yellow]📡 Streaming workflow execution...[/bold yellow]")
        
        final_state = None
        start_time = datetime.now()
        
        for state_update in graph.app.stream(state, stream_mode="values"):
            final_state = state_update
            self._display_workflow_progress(state_update, config)
            
            # Check for timeout
            if config.max_duration and (datetime.now() - start_time) > config.max_duration:
                console.print(f"[bold red]⏰ Workflow timeout after {config.max_duration}[/bold red]")
                break
        
        return self._finalize_workflow(final_state, config)
    
    def _execute_synchronous_workflow(self, state: MultiAgentState, graph, config: WorkflowConfig) -> Dict[str, Any]:
        """Execute workflow synchronously."""
        console.print("[bold yellow]⚡ Executing workflow synchronously...[/bold yellow]")
        
        start_time = datetime.now()
        final_state = graph.app.invoke(state)
        
        return self._finalize_workflow(final_state, config)
    
    def _display_workflow_progress(self, state, config: WorkflowConfig):
        """Display workflow progress with rich formatting."""
        # Handle both dictionary and Pydantic model inputs
        if isinstance(state, dict):
            current_phase = state.get("current_phase")
            active_agents = state.get("active_agents", [])
            tasks = state.get("tasks", [])
            agent_messages = state.get("agent_messages", [])
        else:
            current_phase = state.current_phase
            active_agents = state.active_agents
            tasks = state.tasks
            agent_messages = state.agent_messages
        
        if current_phase:
            console.print(f"[bold magenta]📊 Phase: {current_phase}[/bold magenta]")
        
        if active_agents:
            if isinstance(active_agents[0], str):
                agents_str = ", ".join(active_agents)
            else:
                agents_str = ", ".join([agent.value for agent in active_agents])
            console.print(f"[bold cyan]👥 Active: {agents_str}[/bold cyan]")
        
        if tasks:
            if tasks and isinstance(tasks[0], dict):
                completed = len([t for t in tasks if t.get("status") == TaskStatus.COMPLETED])
            else:
                completed = len([t for t in tasks if t.status == TaskStatus.COMPLETED])
            total = len(tasks)
            console.print(f"[bold green]✅ Tasks: {completed}/{total}[/bold green]")
        
        # Display agent messages
        if agent_messages:
            latest_message = agent_messages[-1]
            if isinstance(latest_message, dict):
                sender = latest_message.get("sender", "unknown")
                content = latest_message.get("content", "")
                if hasattr(sender, 'value'):
                    sender = sender.value
            else:
                sender = latest_message.sender.value
                content = latest_message.content
            console.print(f"[bold blue]💬 {sender}: {content[:100]}...[/bold blue]")
    
    def _finalize_workflow(self, final_state, config: WorkflowConfig) -> Dict[str, Any]:
        """Finalize workflow execution."""
        if config.enable_monitoring:
            if isinstance(final_state, dict):
                workflow_id = final_state.get("workflow_id", "unknown")
            else:
                workflow_id = final_state.workflow_id
            self.monitor.end_workflow_monitoring(workflow_id, final_state)
        
        # Update workflow status
        if isinstance(final_state, dict):
            workflow_id = final_state.get("workflow_id", "unknown")
        else:
            workflow_id = final_state.workflow_id
        workflow_info = next((w for w in self.workflow_queue if w["workflow_id"] == workflow_id), None)
        if workflow_info:
            workflow_info["status"] = "completed"
            workflow_info["completed_at"] = datetime.now()
        
        # Cache performance data
        self._cache_performance_data(final_state)
        
        if isinstance(final_state, dict):
            workflow_id = final_state.get("workflow_id", "unknown")
            performance_metrics = final_state.get("performance_metrics", {})
            output = final_state.get("final_output")
        else:
            workflow_id = final_state.workflow_id
            performance_metrics = final_state.performance_metrics
            output = final_state.final_output
        
        console.print(f"[bold green]🎉 Workflow {workflow_id} completed![/bold green]")
        
        return {
            "workflow_id": workflow_id,
            "final_state": final_state,
            "performance_metrics": performance_metrics,
            "output": output
        }
    
    def _cache_performance_data(self, state):
        """Cache performance data for optimization."""
        if isinstance(state, dict):
            workflow_id = state.get("workflow_id", "unknown")
            start_time = state.get("start_time", datetime.now())
            tasks = state.get("tasks", [])
        else:
            workflow_id = state.workflow_id
            start_time = state.start_time
            tasks = state.tasks
        
        if isinstance(tasks[0], dict) if tasks else True:
            completed_tasks = len([t for t in tasks if t.get("status") == TaskStatus.COMPLETED])
            agents_used = list(set([t.get("assigned_agent") for t in tasks if t.get("assigned_agent")]))
        else:
            completed_tasks = len([t for t in tasks if t.status == TaskStatus.COMPLETED])
            agents_used = list(set([t.assigned_agent for t in tasks]))
        
        self.performance_cache[workflow_id] = {
            "duration": (datetime.now() - start_time).total_seconds(),
            "tasks_completed": completed_tasks,
            "agents_used": agents_used,
            "efficiency_score": self._calculate_efficiency_score(state)
        }
    
    def _calculate_efficiency_score(self, state) -> float:
        """Calculate workflow efficiency score."""
        if isinstance(state, dict):
            tasks = state.get("tasks", [])
            start_time = state.get("start_time", datetime.now())
        else:
            tasks = state.tasks
            start_time = state.start_time
        
        if not tasks:
            return 0.0
        
        if isinstance(tasks[0], dict) if tasks else True:
            completed_tasks = len([t for t in tasks if t.get("status") == TaskStatus.COMPLETED])
        else:
            completed_tasks = len([t for t in tasks if t.status == TaskStatus.COMPLETED])
        
        total_tasks = len(tasks)
        completion_rate = completed_tasks / total_tasks
        
        duration = (datetime.now() - start_time).total_seconds()
        time_efficiency = 1.0 / (1.0 + duration / 60.0)  # Penalize long durations
        
        return (completion_rate * 0.7 + time_efficiency * 0.3) * 100
    
    def execute_batch_workflows(self, requests: List[str], config: Optional[WorkflowConfig] = None) -> List[Dict[str, Any]]:
        """Execute multiple workflows in batch."""
        console.print(f"[bold cyan]🚀 Executing batch of {len(requests)} workflows[/bold cyan]")
        
        workflow_ids = []
        for request in requests:
            workflow_id = self.create_workflow(request, config)
            workflow_ids.append(workflow_id)
        
        results = []
        for workflow_id in workflow_ids:
            try:
                result = self.execute_workflow(workflow_id, stream=False)
                results.append(result)
            except Exception as e:
                console.print(f"[bold red]❌ Batch workflow {workflow_id} failed: {str(e)}[/bold red]")
                results.append({"workflow_id": workflow_id, "error": str(e)})
        
        return results
    
    def optimize_workflow(self, workflow_id: str) -> Dict[str, Any]:
        """Optimize workflow based on performance data."""
        if workflow_id not in self.performance_cache:
            return {"error": "No performance data available"}
        
        performance_data = self.performance_cache[workflow_id]
        
        # Generate optimization recommendations
        recommendations = []
        
        if performance_data["duration"] > 300:  # 5 minutes
            recommendations.append("Consider parallel processing for faster execution")
        
        if performance_data["efficiency_score"] < 70:
            recommendations.append("Review agent coordination and task dependencies")
        
        if len(performance_data["agents_used"]) < 3:
            recommendations.append("Consider involving more specialized agents")
        
        return {
            "workflow_id": workflow_id,
            "current_performance": performance_data,
            "recommendations": recommendations,
            "optimization_score": self._calculate_optimization_score(performance_data)
        }
    
    def _calculate_optimization_score(self, performance_data: Dict[str, Any]) -> float:
        """Calculate optimization potential score."""
        duration_score = max(0, 100 - performance_data["duration"] / 10)
        efficiency_score = performance_data["efficiency_score"]
        agent_diversity_score = min(100, len(performance_data["agents_used"]) * 25)
        
        return (duration_score * 0.4 + efficiency_score * 0.4 + agent_diversity_score * 0.2)
    
    def get_workflow_status(self, workflow_id: str) -> Dict[str, Any]:
        """Get current status of a workflow."""
        if workflow_id not in self.active_workflows:
            return {"error": "Workflow not found"}
        
        state = self.active_workflows[workflow_id]
        workflow_info = next((w for w in self.workflow_queue if w["workflow_id"] == workflow_id), None)
        
        return {
            "workflow_id": workflow_id,
            "status": workflow_info["status"] if workflow_info else "unknown",
            "current_phase": state.current_phase,
            "active_agents": [agent.value for agent in state.active_agents],
            "tasks_completed": len([t for t in (state.get("tasks", []) if isinstance(state, dict) else state.tasks) if t.status == TaskStatus.COMPLETED]),
            "total_tasks": len(state.get("tasks", []) if isinstance(state, dict) else state.tasks),
            "duration": (datetime.now() - state.start_time).total_seconds()
        }
    
    def get_system_analytics(self) -> Dict[str, Any]:
        """Get comprehensive system analytics."""
        return {
            "active_workflows": len(self.active_workflows),
            "queued_workflows": len(self.workflow_queue),
            "performance_cache_size": len(self.performance_cache),
            "monitor_analytics": self.monitor.get_system_overview(),
            "average_efficiency": self._calculate_average_efficiency()
        }
    
    def _calculate_average_efficiency(self) -> float:
        """Calculate average efficiency across all workflows."""
        if not self.performance_cache:
            return 0.0
        
        efficiency_scores = [data["efficiency_score"] for data in self.performance_cache.values()]
        return sum(efficiency_scores) / len(efficiency_scores)
    
    def export_workflow_data(self, filepath: str):
        """Export comprehensive workflow data."""
        export_data = {
            "system_analytics": self.get_system_analytics(),
            "active_workflows": {
                wf_id: self.get_workflow_status(wf_id)
                for wf_id in self.active_workflows.keys()
            },
            "performance_cache": self.performance_cache,
            "workflow_queue": self.workflow_queue
        }
        
        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2, default=str)
        
        console.print(f"[bold green]📊 Workflow data exported to: {filepath}[/bold green]")


# Global orchestrator instance
workflow_orchestrator = WorkflowOrchestrator()
