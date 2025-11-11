"""
Report generator for ensemble investment analysis.
Generates structured reports in multiple formats using Jinja2 templates.
"""

import os
from datetime import datetime
from typing import Dict, Any, Optional
from jinja2 import Environment, FileSystemLoader, select_autoescape
from pathlib import Path

class EnsembleReportGenerator:
    """Generates structured reports from ensemble analysis results."""
    
    def __init__(self, template_dir: str = "templates"):
        """Initialize the report generator with template directory."""
        self.template_dir = Path(template_dir)
        self.template_dir.mkdir(exist_ok=True)
        
        # Setup Jinja2 environment
        self.env = Environment(
            loader=FileSystemLoader(str(self.template_dir)),
            autoescape=select_autoescape(['html', 'xml'])
        )
        
        # Create outputs directory
        self.outputs_dir = Path("outputs")
        self.outputs_dir.mkdir(exist_ok=True)
        (self.outputs_dir / "reports").mkdir(exist_ok=True)
        (self.outputs_dir / "html").mkdir(exist_ok=True)
        (self.outputs_dir / "markdown").mkdir(exist_ok=True)
    
    def generate_report(self, 
                      ensemble_result: Dict[str, Any], 
                      output_formats: list = ["html", "markdown"]) -> Dict[str, str]:
        """
        Generate structured reports from ensemble analysis results.
        
        Args:
            ensemble_result: The result from ensemble_agent.invoke()
            output_formats: List of formats to generate ("html", "markdown")
            
        Returns:
            Dictionary mapping format names to file paths
        """
        # Extract data from ensemble result
        query = ensemble_result.get("query", "Investment Analysis")
        final_rec = ensemble_result.get("final_recommendation")
        
        if not final_rec:
            raise ValueError("No final recommendation found in ensemble result")
        
        # Prepare template data
        template_data = {
            "report_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "query": query,
            "final_recommendation": final_rec.final_recommendation,
            "confidence_score": round(final_rec.confidence_score * 100, 1),
            "synthesis_summary": final_rec.synthesis_summary,
            "identified_opportunities": final_rec.identified_opportunities,
            "identified_risks": final_rec.identified_risks,
            "bullish_analysis": ensemble_result.get("bullish_analysis", ""),
            "value_analysis": ensemble_result.get("value_analysis", ""),
            "quant_analysis": ensemble_result.get("quant_analysis", "")
        }
        
        generated_files = {}
        
        # Generate HTML report
        if "html" in output_formats:
            html_file = self._generate_html_report(template_data)
            generated_files["html"] = html_file
        
        # Generate Markdown report
        if "markdown" in output_formats:
            md_file = self._generate_markdown_report(template_data)
            generated_files["markdown"] = md_file
        
        return generated_files
    
    def _generate_html_report(self, template_data: Dict[str, Any]) -> str:
        """Generate HTML report."""
        template = self.env.get_template("ensemble_report.html")
        html_content = template.render(**template_data)
        
        # Save HTML file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"ensemble_report_{timestamp}.html"
        filepath = self.outputs_dir / "html" / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return str(filepath)
    
    def _generate_markdown_report(self, template_data: Dict[str, Any]) -> str:
        """Generate Markdown report."""
        template = self.env.get_template("ensemble_report.md")
        md_content = template.render(**template_data)
        
        # Save Markdown file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"ensemble_report_{timestamp}.md"
        filepath = self.outputs_dir / "markdown" / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        return str(filepath)
    
    def generate_summary_report(self, ensemble_result: Dict[str, Any]) -> str:
        """Generate a concise summary report."""
        final_rec = ensemble_result.get("final_recommendation")
        if not final_rec:
            return "No recommendation available"
        
        summary = f"""
INVESTMENT COMMITTEE SUMMARY
============================

Query: {ensemble_result.get('query', 'N/A')}
Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

RECOMMENDATION: {final_rec.final_recommendation}

Confidence: {final_rec.confidence_score:.1f}%

KEY OPPORTUNITIES:
{chr(10).join(f"• {opp}" for opp in final_rec.identified_opportunities)}

KEY RISKS:
{chr(10).join(f"• {risk}" for risk in final_rec.identified_risks)}

SYNTHESIS:
{final_rec.synthesis_summary}
        """.strip()
        
        return summary