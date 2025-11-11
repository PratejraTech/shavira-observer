#!/usr/bin/env python3
"""
Standalone OSINT Demo

This script demonstrates the OSINT tools without depending on the complex
multi-agent graph system.
"""

import sys
import os
from pathlib import Path

# Add src directory to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from osint_agent import OSINTAgent
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()


def main():
    """Run the OSINT demonstration."""
    console.print("[bold cyan]🔍 OSINT Intelligence Gathering Demo[/bold cyan]")
    console.print("[yellow]This demo showcases 3 key OSINT and reconnaissance tools:[/yellow]")
    console.print("1. 📱 Social Media Reconnaissance")
    console.print("2. 💼 Professional Intelligence")
    console.print("3. 🌐 Digital Footprint Analysis")
    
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
        console.print(Panel(profile_summary, title="OSINT Profile Summary", border_style="blue"))
        
        # Display intelligence report
        console.print(f"\n[bold cyan]Intelligence Report:[/bold cyan]")
        intelligence_report = analysis_results.get("intelligence_report", "")
        if intelligence_report:
            console.print(Panel(intelligence_report[:1000] + "...", title="Intelligence Report (Excerpt)", border_style="green"))
        
        console.print(f"\n[bold green]🎉 OSINT Demo completed successfully![/bold green]")
        console.print("[yellow]The 3 OSINT tools are now integrated into the agent network.[/yellow]")
        
        return analysis_results
        
    except Exception as e:
        console.print(f"[bold red]❌ OSINT Demo failed: {str(e)}[/bold red]")
        console.print("[yellow]This may be due to missing dependencies or configuration issues.[/yellow]")
        return None


if __name__ == "__main__":
    main()
