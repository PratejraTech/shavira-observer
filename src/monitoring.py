"""
Advanced Monitoring and Observability System

This module provides comprehensive monitoring, logging, and analytics
for multi-agent workflows.
"""

import json
import time
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from collections import defaultdict, deque
import threading
from contextlib import contextmanager

from models import MultiAgentState, AgentRole, Task, TaskStatus, AgentMessage
from langsrc import console


@dataclass
class PerformanceMetrics:
    """Performance metrics for agent operations."""
    agent_role: AgentRole
    operation_name: str
    start_time: datetime
    end_time: Optional[datetime] = None
    duration: Optional[float] = None
    success: bool = True
    error_message: Optional[str] = None
    input_size: int = 0
    output_size: int = 0
    token_count: int = 0
    cost_estimate: float = 0.0


@dataclass
class WorkflowMetrics:
    """Comprehensive workflow metrics."""
    workflow_id: str
    start_time: datetime
    end_time: Optional[datetime] = None
    total_duration: Optional[float] = None
    total_tasks: int = 0
    completed_tasks: int = 0
    failed_tasks: int = 0
    agents_involved: List[AgentRole] = None
    total_tokens: int = 0
    total_cost: float = 0.0
    efficiency_score: float = 0.0


class AgentMonitor:
    """Advanced monitoring system for multi-agent workflows."""
    
    def __init__(self, max_history: int = 1000):
        self.max_history = max_history
        self.performance_history: deque = deque(maxlen=max_history)
        self.workflow_history: Dict[str, WorkflowMetrics] = {}
        self.agent_stats: Dict[AgentRole, Dict[str, Any]] = defaultdict(lambda: {
            "total_operations": 0,
            "successful_operations": 0,
            "failed_operations": 0,
            "average_duration": 0.0,
            "total_tokens": 0,
            "total_cost": 0.0
        })
        self.lock = threading.Lock()
    
    @contextmanager
    def monitor_operation(self, agent_role: AgentRole, operation_name: str, 
                         input_data: Any = None, output_data: Any = None):
        """Context manager for monitoring agent operations."""
        start_time = datetime.now()
        metrics = PerformanceMetrics(
            agent_role=agent_role,
            operation_name=operation_name,
            start_time=start_time,
            input_size=len(str(input_data)) if input_data else 0,
            output_size=len(str(output_data)) if output_data else 0
        )
        
        try:
            yield metrics
            metrics.success = True
        except Exception as e:
            metrics.success = False
            metrics.error_message = str(e)
            raise
        finally:
            metrics.end_time = datetime.now()
            metrics.duration = (metrics.end_time - start_time).total_seconds()
            self._record_metrics(metrics)
    
    def _record_metrics(self, metrics: PerformanceMetrics):
        """Record performance metrics."""
        with self.lock:
            self.performance_history.append(metrics)
            self._update_agent_stats(metrics)
    
    def _update_agent_stats(self, metrics: PerformanceMetrics):
        """Update agent statistics."""
        agent_role = metrics.agent_role
        stats = self.agent_stats[agent_role]
        
        stats["total_operations"] += 1
        if metrics.success:
            stats["successful_operations"] += 1
        else:
            stats["failed_operations"] += 1
        
        # Update average duration
        total_ops = stats["total_operations"]
        current_avg = stats["average_duration"]
        new_duration = metrics.duration or 0
        stats["average_duration"] = ((current_avg * (total_ops - 1)) + new_duration) / total_ops
        
        # Update token and cost estimates
        stats["total_tokens"] += metrics.token_count
        stats["total_cost"] += metrics.cost_estimate
    
    def start_workflow_monitoring(self, workflow_id: str, user_request: str) -> WorkflowMetrics:
        """Start monitoring a workflow."""
        metrics = WorkflowMetrics(
            workflow_id=workflow_id,
            start_time=datetime.now(),
            agents_involved=[]
        )
        
        with self.lock:
            self.workflow_history[workflow_id] = metrics
        
        console.print(f"[bold green]📊 Started monitoring workflow: {workflow_id}[/bold green]")
        return metrics
    
    def end_workflow_monitoring(self, workflow_id: str, final_state: MultiAgentState):
        """End monitoring a workflow."""
        with self.lock:
            if workflow_id in self.workflow_history:
                metrics = self.workflow_history[workflow_id]
                metrics.end_time = datetime.now()
                metrics.total_duration = (metrics.end_time - metrics.start_time).total_seconds()
                
                # Update workflow metrics from final state
                if isinstance(final_state, dict):
                    tasks = final_state.get("tasks", [])
                    if tasks and isinstance(tasks[0], dict):
                        metrics.total_tasks = len(tasks)
                        metrics.completed_tasks = len([t for t in tasks if t.get("status") == TaskStatus.COMPLETED])
                        metrics.failed_tasks = len([t for t in tasks if t.get("status") == TaskStatus.FAILED])
                        metrics.agents_involved = list(set([t.get("assigned_agent") for t in tasks if t.get("assigned_agent")]))
                    else:
                        metrics.total_tasks = 0
                        metrics.completed_tasks = 0
                        metrics.failed_tasks = 0
                        metrics.agents_involved = []
                else:
                    metrics.total_tasks = len(final_state.tasks)
                    metrics.completed_tasks = len([t for t in final_state.tasks if t.status == TaskStatus.COMPLETED])
                    metrics.failed_tasks = len([t for t in final_state.tasks if t.status == TaskStatus.FAILED])
                    metrics.agents_involved = list(set([t.assigned_agent for t in final_state.tasks]))
                
                # Calculate efficiency score
                metrics.efficiency_score = self._calculate_efficiency_score(metrics)
                
                console.print(f"[bold green]📊 Completed monitoring workflow: {workflow_id}[/bold green]")
                console.print(f"[bold blue]⏱️  Duration: {metrics.total_duration:.2f}s[/bold blue]")
                console.print(f"[bold blue]✅ Tasks: {metrics.completed_tasks}/{metrics.total_tasks}[/bold blue]")
                console.print(f"[bold blue]🎯 Efficiency: {metrics.efficiency_score:.2f}[/bold blue]")
    
    def _calculate_efficiency_score(self, metrics: WorkflowMetrics) -> float:
        """Calculate workflow efficiency score."""
        if metrics.total_tasks == 0:
            return 0.0
        
        completion_rate = metrics.completed_tasks / metrics.total_tasks
        time_efficiency = 1.0 / (1.0 + metrics.total_duration / 60.0)  # Penalize long durations
        
        return (completion_rate * 0.7 + time_efficiency * 0.3) * 100
    
    def get_agent_performance_report(self, agent_role: AgentRole) -> Dict[str, Any]:
        """Get performance report for a specific agent."""
        stats = self.agent_stats[agent_role]
        
        return {
            "agent_role": agent_role.value,
            "total_operations": stats["total_operations"],
            "success_rate": stats["successful_operations"] / max(stats["total_operations"], 1),
            "average_duration": stats["average_duration"],
            "total_tokens": stats["total_tokens"],
            "total_cost": stats["total_cost"]
        }
    
    def get_workflow_analytics(self, workflow_id: str) -> Dict[str, Any]:
        """Get analytics for a specific workflow."""
        if workflow_id not in self.workflow_history:
            return {"error": "Workflow not found"}
        
        metrics = self.workflow_history[workflow_id]
        
        return {
            "workflow_id": workflow_id,
            "duration": metrics.total_duration,
            "task_completion_rate": metrics.completed_tasks / max(metrics.total_tasks, 1),
            "efficiency_score": metrics.efficiency_score,
            "agents_involved": [agent.value for agent in metrics.agents_involved],
            "total_tokens": metrics.total_tokens,
            "total_cost": metrics.total_cost
        }
    
    def get_system_overview(self) -> Dict[str, Any]:
        """Get system-wide performance overview."""
        total_workflows = len(self.workflow_history)
        completed_workflows = len([w for w in self.workflow_history.values() if w.end_time])
        
        total_operations = sum(stats["total_operations"] for stats in self.agent_stats.values())
        total_successful = sum(stats["successful_operations"] for stats in self.agent_stats.values())
        
        return {
            "total_workflows": total_workflows,
            "completed_workflows": completed_workflows,
            "total_operations": total_operations,
            "overall_success_rate": total_successful / max(total_operations, 1),
            "agent_performance": {
                agent.value: self.get_agent_performance_report(agent) 
                for agent in self.agent_stats.keys()
            }
        }
    
    def export_metrics(self, filepath: str):
        """Export metrics to JSON file."""
        export_data = {
            "system_overview": self.get_system_overview(),
            "workflow_history": {
                wf_id: {
                    "workflow_id": metrics.workflow_id,
                    "start_time": metrics.start_time.isoformat(),
                    "end_time": metrics.end_time.isoformat() if metrics.end_time else None,
                    "total_duration": metrics.total_duration,
                    "total_tasks": metrics.total_tasks,
                    "completed_tasks": metrics.completed_tasks,
                    "efficiency_score": metrics.efficiency_score
                }
                for wf_id, metrics in self.workflow_history.items()
            },
            "performance_history": [
                {
                    "agent_role": metrics.agent_role.value,
                    "operation_name": metrics.operation_name,
                    "start_time": metrics.start_time.isoformat(),
                    "duration": metrics.duration,
                    "success": metrics.success,
                    "error_message": metrics.error_message
                }
                for metrics in self.performance_history
            ]
        }
        
        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        console.print(f"[bold green]📊 Metrics exported to: {filepath}[/bold green]")


class RealTimeDashboard:
    """Real-time dashboard for monitoring multi-agent workflows."""
    
    def __init__(self, monitor: AgentMonitor):
        self.monitor = monitor
        self.running = False
        self.update_interval = 5.0  # seconds
    
    def start(self):
        """Start the real-time dashboard."""
        self.running = True
        console.print("[bold green]📊 Real-time dashboard started[/bold green]")
        
        while self.running:
            self._display_dashboard()
            time.sleep(self.update_interval)
    
    def stop(self):
        """Stop the real-time dashboard."""
        self.running = False
        console.print("[bold red]📊 Real-time dashboard stopped[/bold red]")
    
    def _display_dashboard(self):
        """Display the current dashboard."""
        console.clear()
        console.print("[bold blue]🤖 Multi-Agent System Dashboard[/bold blue]")
        console.print("=" * 50)
        
        # System overview
        overview = self.monitor.get_system_overview()
        console.print(f"[bold yellow]📈 System Overview:[/bold yellow]")
        console.print(f"  • Total Workflows: {overview['total_workflows']}")
        console.print(f"  • Completed Workflows: {overview['completed_workflows']}")
        console.print(f"  • Total Operations: {overview['total_operations']}")
        console.print(f"  • Success Rate: {overview['overall_success_rate']:.2%}")
        
        # Agent performance
        console.print(f"\n[bold yellow]👥 Agent Performance:[/bold yellow]")
        for agent_role, performance in overview['agent_performance'].items():
            console.print(f"  • {agent_role}:")
            console.print(f"    - Operations: {performance['total_operations']}")
            console.print(f"    - Success Rate: {performance['success_rate']:.2%}")
            console.print(f"    - Avg Duration: {performance['average_duration']:.2f}s")
        
        console.print(f"\n[bold cyan]⏰ Last Updated: {datetime.now().strftime('%H:%M:%S')}[/bold cyan]")


# Global monitor instance
agent_monitor = AgentMonitor()
