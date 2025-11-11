"""
Sophisticated Multi-Agent System Demo Application

This module provides a comprehensive demonstration of advanced multi-agent
workflows with various scenarios and use cases.
"""

import asyncio
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.prompt import Prompt, Confirm
from rich.layout import Layout
from rich.live import Live

from orchestrator import WorkflowType, WorkflowPriority, WorkflowConfig
from orchestrator import WorkflowOrchestrator, workflow_orchestrator
from monitoring import RealTimeDashboard, agent_monitor
from langsrc import console


class MultiAgentDemo:
    """Comprehensive demo application for sophisticated multi-agent systems."""
    
    def __init__(self):
        self.orchestrator = workflow_orchestrator
        self.console = Console()
        self.demo_scenarios = self._initialize_demo_scenarios()
    
    def _initialize_demo_scenarios(self) -> Dict[str, Dict[str, Any]]:
        """Initialize demo scenarios with different complexity levels."""
        return {
            "simple_research": {
                "name": "Simple Research Task",
                "description": "Basic research and analysis workflow",
                "request": "Research the latest developments in artificial intelligence and machine learning",
                "config": WorkflowConfig(
                    workflow_type=WorkflowType.SEQUENTIAL,
                    priority=WorkflowPriority.NORMAL,
                    enable_monitoring=True
                )
            },
            "complex_analysis": {
                "name": "Complex Analysis Task",
                "description": "Multi-phase analysis with parallel processing",
                "request": "Analyze the impact of climate change on global supply chains and provide strategic recommendations",
                "config": WorkflowConfig(
                    workflow_type=WorkflowType.PARALLEL,
                    priority=WorkflowPriority.HIGH,
                    parallel_agents=3,
                    enable_monitoring=True,
                    enable_optimization=True
                )
            },
            "collaborative_writing": {
                "name": "Collaborative Writing Task",
                "description": "Multi-agent collaborative content creation",
                "request": "Create a comprehensive technical report on quantum computing applications in finance",
                "config": WorkflowConfig(
                    workflow_type=WorkflowType.COLLABORATIVE,
                    priority=WorkflowPriority.HIGH,
                    enable_monitoring=True
                )
            },
            "adaptive_workflow": {
                "name": "Adaptive Workflow",
                "description": "Intelligent workflow that adapts based on requirements",
                "request": "Develop a comprehensive business strategy for a tech startup entering the AI market",
                "config": WorkflowConfig(
                    workflow_type=WorkflowType.ADAPTIVE,
                    priority=WorkflowPriority.CRITICAL,
                    enable_monitoring=True,
                    enable_optimization=True
                )
            }
        }
    
    def run_interactive_demo(self):
        """Run an interactive demo with user selection."""
        self.console.print(Panel.fit(
            "[bold blue]🤖 Sophisticated Multi-Agent System Demo[/bold blue]\n"
            "Advanced LangGraph workflows with intelligent coordination",
            title="Welcome",
            border_style="blue"
        ))
        
        while True:
            self._display_main_menu()
            choice = Prompt.ask("Select an option", choices=["1", "2", "3", "4", "5", "6", "7", "8", "q"])
            
            if choice == "q":
                self.console.print("[bold red]👋 Goodbye![/bold red]")
                break
            elif choice == "1":
                self._run_single_scenario()
            elif choice == "2":
                self._run_batch_scenarios()
            elif choice == "3":
                self._run_custom_workflow()
            elif choice == "4":
                self._show_system_analytics()
            elif choice == "5":
                self._run_performance_comparison()
            elif choice == "6":
                self._run_real_time_dashboard()
            elif choice == "7":
                self._export_workflow_data()
            elif choice == "8":
                self._show_optimization_recommendations()
    
    def _display_main_menu(self):
        """Display the main menu."""
        self.console.print("\n[bold yellow]📋 Main Menu[/bold yellow]")
        self.console.print("1. 🚀 Run Single Scenario")
        self.console.print("2. 📦 Run Batch Scenarios")
        self.console.print("3. ⚙️  Run Custom Workflow")
        self.console.print("4. 📊 Show System Analytics")
        self.console.print("5. ⚡ Performance Comparison")
        self.console.print("6. 📡 Real-time Dashboard")
        self.console.print("7. 💾 Export Workflow Data")
        self.console.print("8. 🎯 Optimization Recommendations")
        self.console.print("q. 🚪 Quit")
    
    def _run_single_scenario(self):
        """Run a single scenario demo."""
        self.console.print("\n[bold cyan]🚀 Single Scenario Demo[/bold cyan]")
        
        # Display available scenarios
        table = Table(title="Available Scenarios")
        table.add_column("ID", style="cyan")
        table.add_column("Name", style="green")
        table.add_column("Description", style="yellow")
        
        for i, (scenario_id, scenario) in enumerate(self.demo_scenarios.items(), 1):
            table.add_row(str(i), scenario["name"], scenario["description"])
        
        self.console.print(table)
        
        # Get user selection
        choice = Prompt.ask("Select a scenario (1-4)", choices=["1", "2", "3", "4"])
        scenario_ids = list(self.demo_scenarios.keys())
        selected_scenario = self.demo_scenarios[scenario_ids[int(choice) - 1]]
        
        # Run the scenario
        self._execute_scenario(selected_scenario)
    
    def _run_batch_scenarios(self):
        """Run multiple scenarios in batch."""
        self.console.print("\n[bold cyan]📦 Batch Scenarios Demo[/bold cyan]")
        
        # Select scenarios to run
        selected_scenarios = []
        for scenario_id, scenario in self.demo_scenarios.items():
            if Confirm.ask(f"Run '{scenario['name']}'?"):
                selected_scenarios.append(scenario)
        
        if not selected_scenarios:
            self.console.print("[bold red]No scenarios selected[/bold red]")
            return
        
        # Execute batch
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=self.console
        ) as progress:
            task = progress.add_task("Executing batch scenarios...", total=len(selected_scenarios))
            
            results = []
            for scenario in selected_scenarios:
                progress.update(task, description=f"Running: {scenario['name']}")
                result = self._execute_scenario(scenario, show_progress=False)
                results.append(result)
                progress.advance(task)
        
        # Display batch results
        self._display_batch_results(results)
    
    def _run_custom_workflow(self):
        """Run a custom workflow with user input."""
        self.console.print("\n[bold cyan]⚙️ Custom Workflow Demo[/bold cyan]")
        
        # Get user input
        user_request = Prompt.ask("Enter your request")
        
        # Get workflow configuration
        workflow_type = Prompt.ask(
            "Select workflow type",
            choices=["sequential", "parallel", "adaptive", "collaborative"],
            default="adaptive"
        )
        
        priority = Prompt.ask(
            "Select priority",
            choices=["low", "normal", "high", "critical"],
            default="normal"
        )
        
        enable_monitoring = Confirm.ask("Enable monitoring?", default=True)
        enable_optimization = Confirm.ask("Enable optimization?", default=True)
        
        # Create custom configuration
        config = WorkflowConfig(
            workflow_type=WorkflowType(workflow_type),
            priority=WorkflowPriority(priority),
            enable_monitoring=enable_monitoring,
            enable_optimization=enable_optimization
        )
        
        # Execute custom workflow
        self._execute_custom_workflow(user_request, config)
    
    def _execute_scenario(self, scenario: Dict[str, Any], show_progress: bool = True) -> Dict[str, Any]:
        """Execute a demo scenario."""
        if show_progress:
            self.console.print(f"\n[bold green]🎯 Executing: {scenario['name']}[/bold green]")
            self.console.print(f"[bold blue]📝 Request: {scenario['request']}[/bold blue]")
        
        # Create and execute workflow
        workflow_id = self.orchestrator.create_workflow(
            scenario["request"],
            scenario["config"]
        )
        
        try:
            result = self.orchestrator.execute_workflow(workflow_id, stream=show_progress)
            
            if show_progress:
                self._display_workflow_result(result)
            
            return result
        
        except Exception as e:
            self.console.print(f"[bold red]❌ Scenario failed: {str(e)}[/bold red]")
            return {"error": str(e)}
    
    def _execute_custom_workflow(self, user_request: str, config: WorkflowConfig):
        """Execute a custom workflow."""
        self.console.print(f"\n[bold green]🎯 Executing Custom Workflow[/bold green]")
        self.console.print(f"[bold blue]📝 Request: {user_request}[/bold blue]")
        self.console.print(f"[bold blue]⚙️ Type: {config.workflow_type.value}[/bold blue]")
        self.console.print(f"[bold blue]⚡ Priority: {config.priority.value}[/bold blue]")
        
        # Create and execute workflow
        workflow_id = self.orchestrator.create_workflow(user_request, config)
        
        try:
            result = self.orchestrator.execute_workflow(workflow_id, stream=True)
            self._display_workflow_result(result)
        
        except Exception as e:
            self.console.print(f"[bold red]❌ Custom workflow failed: {str(e)}[/bold red]")
    
    def _display_workflow_result(self, result: Dict[str, Any]):
        """Display workflow execution result."""
        if "error" in result:
            self.console.print(f"[bold red]❌ Workflow failed: {result['error']}[/bold red]")
            return
        
        self.console.print("\n[bold green]✅ Workflow Completed Successfully![/bold green]")
        
        # Display key metrics
        if "performance_metrics" in result:
            metrics = result["performance_metrics"]
            self.console.print(f"[bold blue]⏱️  Duration: {metrics.get('workflow_duration', 0):.2f}s[/bold blue]")
            self.console.print(f"[bold blue]✅ Tasks: {metrics.get('completed_tasks', 0)}/{metrics.get('total_tasks', 0)}[/bold blue]")
            self.console.print(f"[bold blue]👥 Agents: {', '.join(metrics.get('agents_involved', []))}[/bold blue]")
        
        # Display output summary
        if "output" in result and result["output"]:
            output = result["output"]
            self.console.print(f"\n[bold yellow]📋 Output Summary:[/bold yellow]")
            self.console.print(f"[bold white]{output.get('user_request', '')}[/bold white]")
    
    def _display_batch_results(self, results: List[Dict[str, Any]]):
        """Display batch execution results."""
        self.console.print("\n[bold green]📊 Batch Results Summary[/bold green]")
        
        table = Table(title="Batch Execution Results")
        table.add_column("Workflow ID", style="cyan")
        table.add_column("Status", style="green")
        table.add_column("Duration", style="yellow")
        table.add_column("Tasks", style="blue")
        
        for result in results:
            if "error" in result:
                table.add_row(
                    result.get("workflow_id", "unknown"),
                    "❌ Failed",
                    "N/A",
                    "N/A"
                )
            else:
                metrics = result.get("performance_metrics", {})
                table.add_row(
                    result.get("workflow_id", "unknown"),
                    "✅ Success",
                    f"{metrics.get('workflow_duration', 0):.2f}s",
                    f"{metrics.get('completed_tasks', 0)}/{metrics.get('total_tasks', 0)}"
                )
        
        self.console.print(table)
    
    def _show_system_analytics(self):
        """Display system analytics."""
        self.console.print("\n[bold cyan]📊 System Analytics[/bold cyan]")
        
        analytics = self.orchestrator.get_system_analytics()
        
        # Display overview
        self.console.print(f"[bold blue]Active Workflows: {analytics['active_workflows']}[/bold blue]")
        self.console.print(f"[bold blue]Queued Workflows: {analytics['queued_workflows']}[/bold blue]")
        self.console.print(f"[bold blue]Performance Cache: {analytics['performance_cache_size']}[/bold blue]")
        self.console.print(f"[bold blue]Average Efficiency: {analytics['average_efficiency']:.2f}%[/bold blue]")
        
        # Display monitor analytics
        if "monitor_analytics" in analytics:
            monitor_data = analytics["monitor_analytics"]
            self.console.print(f"\n[bold yellow]📈 Monitor Analytics:[/bold yellow]")
            self.console.print(f"  • Total Workflows: {monitor_data.get('total_workflows', 0)}")
            self.console.print(f"  • Completed Workflows: {monitor_data.get('completed_workflows', 0)}")
            self.console.print(f"  • Total Operations: {monitor_data.get('total_operations', 0)}")
            self.console.print(f"  • Success Rate: {monitor_data.get('overall_success_rate', 0):.2%}")
    
    def _run_performance_comparison(self):
        """Run performance comparison between different workflow types."""
        self.console.print("\n[bold cyan]⚡ Performance Comparison[/bold cyan]")
        
        test_request = "Analyze the benefits and challenges of remote work"
        
        # Test different workflow types
        workflow_types = [
            WorkflowType.SEQUENTIAL,
            WorkflowType.PARALLEL,
            WorkflowType.ADAPTIVE
        ]
        
        results = []
        
        for workflow_type in workflow_types:
            self.console.print(f"\n[bold yellow]Testing {workflow_type.value} workflow...[/bold yellow]")
            
            config = WorkflowConfig(
                workflow_type=workflow_type,
                priority=WorkflowPriority.NORMAL,
                enable_monitoring=True
            )
            
            workflow_id = self.orchestrator.create_workflow(test_request, config)
            
            try:
                result = self.orchestrator.execute_workflow(workflow_id, stream=False)
                results.append({
                    "workflow_type": workflow_type.value,
                    "duration": result.get("performance_metrics", {}).get("workflow_duration", 0),
                    "efficiency": result.get("performance_metrics", {}).get("efficiency_score", 0),
                    "success": True
                })
            except Exception as e:
                results.append({
                    "workflow_type": workflow_type.value,
                    "duration": 0,
                    "efficiency": 0,
                    "success": False,
                    "error": str(e)
                })
        
        # Display comparison results
        self._display_performance_comparison(results)
    
    def _display_performance_comparison(self, results: List[Dict[str, Any]]):
        """Display performance comparison results."""
        table = Table(title="Performance Comparison Results")
        table.add_column("Workflow Type", style="cyan")
        table.add_column("Duration (s)", style="green")
        table.add_column("Efficiency (%)", style="yellow")
        table.add_column("Status", style="blue")
        
        for result in results:
            status = "✅ Success" if result["success"] else "❌ Failed"
            table.add_row(
                result["workflow_type"],
                f"{result['duration']:.2f}",
                f"{result['efficiency']:.1f}",
                status
            )
        
        self.console.print(table)
    
    def _run_real_time_dashboard(self):
        """Run real-time dashboard."""
        self.console.print("\n[bold cyan]📡 Real-time Dashboard[/bold cyan]")
        self.console.print("[bold yellow]Press Ctrl+C to stop the dashboard[/bold yellow]")
        
        dashboard = RealTimeDashboard(agent_monitor)
        
        try:
            dashboard.start()
        except KeyboardInterrupt:
            dashboard.stop()
    
    def _export_workflow_data(self):
        """Export workflow data."""
        self.console.print("\n[bold cyan]💾 Export Workflow Data[/bold cyan]")
        
        filepath = Prompt.ask("Enter filepath for export", default="workflow_data.json")
        
        try:
            self.orchestrator.export_workflow_data(filepath)
            self.console.print(f"[bold green]✅ Data exported to {filepath}[/bold green]")
        except Exception as e:
            self.console.print(f"[bold red]❌ Export failed: {str(e)}[/bold red]")
    
    def _show_optimization_recommendations(self):
        """Show optimization recommendations."""
        self.console.print("\n[bold cyan]🎯 Optimization Recommendations[/bold cyan]")
        
        # Get workflow IDs with performance data
        workflow_ids = list(self.orchestrator.performance_cache.keys())
        
        if not workflow_ids:
            self.console.print("[bold yellow]No performance data available for optimization[/bold yellow]")
            return
        
        # Show recommendations for each workflow
        for workflow_id in workflow_ids:
            recommendations = self.orchestrator.optimize_workflow(workflow_id)
            
            self.console.print(f"\n[bold blue]Workflow: {workflow_id}[/bold blue]")
            self.console.print(f"[bold green]Optimization Score: {recommendations.get('optimization_score', 0):.1f}%[/bold green]")
            
            if "recommendations" in recommendations:
                for rec in recommendations["recommendations"]:
                    self.console.print(f"  • {rec}")


def main():
    """Main entry point for the demo application."""
    demo = MultiAgentDemo()
    demo.run_interactive_demo()


if __name__ == "__main__":
    main()
