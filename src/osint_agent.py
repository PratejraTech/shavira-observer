"""
OSINT Agent for People Profiling

This module provides a specialized agent for open source intelligence gathering
and comprehensive people profiling using advanced reconnaissance techniques.
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.tools import Tool
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
import json
import time

from osint_tools import (
    SocialMediaReconTool, 
    ProfessionalIntelligenceTool, 
    DigitalFootprintTool,
    OSINTProfileBuilder,
    PersonProfile
)
from relationship_analyzer import EnhancedOSINTAnalyzer, Person, NetworkGraph
from advanced_osint_tools import (
    AdvancedOSINTOrchestrator, 
    AssociateProfiler, 
    DiscoveredPerson, 
    DiscoveredAsset,
    TheHarvesterTool,
    ShodanTool,
    CensysTool,
    WhoisTool,
    DNSReconTool
)
from report_generator import FormalReportGenerator
from llm import llm_with_tools
from models import AgentState

console = Console()


class OSINTAgent:
    """Specialized agent for OSINT and people profiling."""
    
    def __init__(self):
        self.name = "OSINT Agent"
        self.description = "Specialized in open source intelligence gathering and people profiling"
        self.tools = [
            SocialMediaReconTool(),
            ProfessionalIntelligenceTool(), 
            DigitalFootprintTool()
        ]
        self.profile_builder = OSINTProfileBuilder()
        self.enhanced_analyzer = EnhancedOSINTAnalyzer()
        self.advanced_orchestrator = AdvancedOSINTOrchestrator()
        self.report_generator = FormalReportGenerator()
        
        # Bind tools to LLM
        self.llm = llm_with_tools.bind_tools(self.tools)
    
    def analyze_target(self, target_name: str, target_email: str = None, 
                      target_username: str = None, target_domain: str = None) -> Dict[str, Any]:
        """Perform comprehensive OSINT analysis on a target."""
        
        console.print(f"\n[bold cyan]🔍 OSINT Analysis Initiated[/bold cyan]")
        console.print(f"[yellow]Target:[/yellow] {target_name}")
        if target_email:
            console.print(f"[yellow]Email:[/yellow] {target_email}")
        if target_username:
            console.print(f"[yellow]Username:[/yellow] {target_username}")
        if target_domain:
            console.print(f"[yellow]Domain:[/yellow] {target_domain}")
        
        # Build comprehensive profile
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            
            # Social Media Analysis
            task1 = progress.add_task("📱 Social Media Reconnaissance...", total=None)
            social_results = self._perform_social_media_analysis(target_name, target_email, target_username)
            progress.update(task1, description="✅ Social Media Analysis Complete")
            
            # Professional Intelligence
            task2 = progress.add_task("💼 Professional Intelligence Gathering...", total=None)
            professional_results = self._perform_professional_analysis(target_name, target_email)
            progress.update(task2, description="✅ Professional Analysis Complete")
            
            # Digital Footprint Analysis
            task3 = progress.add_task("🌐 Digital Footprint Analysis...", total=None)
            digital_results = self._perform_digital_analysis(target_name, target_email, target_domain)
            progress.update(task3, description="✅ Digital Analysis Complete")
            
            # Profile Synthesis
            task4 = progress.add_task("🧠 Profile Synthesis & Analysis...", total=None)
            profile = self.profile_builder.build_comprehensive_profile(
                target_name, target_email, target_username, target_domain
            )
            progress.update(task4, description="✅ Profile Synthesis Complete")
        
        # Generate intelligence report
        intelligence_report = self._generate_intelligence_report(profile, {
            "social": social_results,
            "professional": professional_results,
            "digital": digital_results
        })
        
        return {
            "profile": profile,
            "intelligence_report": intelligence_report,
            "analysis_summary": self._create_analysis_summary(profile),
            "risk_assessment": self._assess_risks(profile),
            "recommendations": self._generate_recommendations(profile)
        }
    
    def _perform_social_media_analysis(self, name: str, email: str = None, username: str = None) -> Dict[str, Any]:
        """Perform social media reconnaissance."""
        console.print("\n[bold blue]📱 Social Media Reconnaissance[/bold blue]")
        
        tool = SocialMediaReconTool()
        results = tool._run(name, email, username)
        
        if "error" not in results:
            # Display social media findings
            self._display_social_media_findings(results)
            return results
        else:
            console.print(f"[red]❌ Social media analysis failed: {results['error']}[/red]")
            return {"error": results["error"]}
    
    def _perform_professional_analysis(self, name: str, email: str = None) -> Dict[str, Any]:
        """Perform professional intelligence gathering."""
        console.print("\n[bold green]💼 Professional Intelligence[/bold green]")
        
        tool = ProfessionalIntelligenceTool()
        results = tool._run(name, email)
        
        if "error" not in results:
            # Display professional findings
            self._display_professional_findings(results)
            return results
        else:
            console.print(f"[red]❌ Professional analysis failed: {results['error']}[/red]")
            return {"error": results["error"]}
    
    def _perform_digital_analysis(self, name: str, email: str = None, domain: str = None) -> Dict[str, Any]:
        """Perform digital footprint analysis."""
        console.print("\n[bold magenta]🌐 Digital Footprint Analysis[/bold magenta]")
        
        tool = DigitalFootprintTool()
        results = tool._run(name, email, domain)
        
        if "error" not in results:
            # Display digital findings
            self._display_digital_findings(results)
            return results
        else:
            console.print(f"[red]❌ Digital analysis failed: {results['error']}[/red]")
            return {"error": results["error"]}
    
    def _display_social_media_findings(self, results: Dict[str, Any]):
        """Display social media findings in a formatted table."""
        if not results.get("platforms"):
            console.print("[yellow]No social media profiles found[/yellow]")
            return
        
        table = Table(title="Social Media Intelligence")
        table.add_column("Platform", style="cyan")
        table.add_column("Profile Found", style="green")
        table.add_column("Followers", style="yellow")
        table.add_column("Activity Level", style="blue")
        table.add_column("Risk Level", style="red")
        
        for platform, data in results["platforms"].items():
            if data.get("profile_found"):
                followers = data.get("followers_count", 0)
                activity = "High" if followers > 1000 else "Medium" if followers > 100 else "Low"
                risk = "High" if followers > 10000 else "Medium" if followers > 1000 else "Low"
                
                table.add_row(
                    platform.title(),
                    "✅ Yes",
                    str(followers),
                    activity,
                    risk
                )
        
        console.print(table)
    
    def _display_professional_findings(self, results: Dict[str, Any]):
        """Display professional findings."""
        if results.get("professional_summary"):
            summary = results["professional_summary"]
            console.print(f"[green]Current Position:[/green] {summary.get('current_position', 'Unknown')}")
            console.print(f"[green]Company:[/green] {summary.get('current_company', 'Unknown')}")
            console.print(f"[green]Industry:[/green] {summary.get('industry', 'Unknown')}")
            console.print(f"[green]Experience:[/green] {summary.get('years_experience', 'Unknown')} years")
        
        if results.get("career_history"):
            console.print(f"[green]Career History:[/green] {len(results['career_history'])} positions found")
        
        if results.get("education"):
            console.print(f"[green]Education:[/green] {len(results['education'])} institutions found")
    
    def _display_digital_findings(self, results: Dict[str, Any]):
        """Display digital footprint findings."""
        if results.get("domain_analysis"):
            domain = results["domain_analysis"]
            console.print(f"[magenta]Domain:[/magenta] {domain.get('domain', 'Unknown')}")
            console.print(f"[magenta]SSL Certificate:[/magenta] {domain.get('ssl_certificate', 'Unknown')}")
            console.print(f"[magenta]Privacy Protection:[/magenta] {'Enabled' if domain.get('whois_privacy') else 'Disabled'}")
        
        if results.get("digital_assets"):
            console.print(f"[magenta]Digital Assets:[/magenta] {len(results['digital_assets'])} identified")
        
        if results.get("threat_assessment"):
            threat = results["threat_assessment"]
            console.print(f"[magenta]Overall Risk:[/magenta] {threat.get('overall_risk', 'Unknown')}")
    
    def _generate_intelligence_report(self, profile: PersonProfile, analysis_data: Dict[str, Any]) -> str:
        """Generate a comprehensive intelligence report."""
        
        report = f"""
# OSINT Intelligence Report
## Target: {profile.name}
## Generated: {profile.last_updated}
## Confidence Score: {profile.confidence_score:.2f}

---

## Executive Summary

This report provides a comprehensive open source intelligence (OSINT) analysis of {profile.name}. 
The analysis includes social media reconnaissance, professional background investigation, 
and digital footprint analysis to build a complete profile.

**Key Findings:**
- Professional Role: {profile.professional_info.get('current_position', 'Unknown')}
- Company: {profile.professional_info.get('current_company', 'Unknown')}
- Industry: {profile.professional_info.get('industry', 'Unknown')}
- Social Media Presence: {len(profile.social_media)} platforms identified
- Digital Assets: {len(profile.digital_footprint)} properties found
- Risk Assessment: {profile.risk_assessment.get('overall_risk', 'Unknown')}

---

## Social Media Intelligence

### Platform Analysis
"""
        
        for platform, data in profile.social_media.items():
            if data.get("profile_found"):
                report += f"""
**{platform.title()}**
- Profile URL: {data.get('profile_url', 'N/A')}
- Followers: {data.get('followers_count', 0)}
- Activity Level: {data.get('last_active', 'Unknown')}
- Verification Status: {'Verified' if data.get('verified') else 'Unverified'}
"""
        
        report += f"""

---

## Professional Background

### Current Position
- Role: {profile.professional_info.get('current_position', 'Unknown')}
- Company: {profile.professional_info.get('current_company', 'Unknown')}
- Industry: {profile.professional_info.get('industry', 'Unknown')}
- Experience: {profile.professional_info.get('years_experience', 'Unknown')} years

### Career History
"""
        
        for i, position in enumerate(profile.employment, 1):
            report += f"""
**Position {i}**
- Role: {position.get('position', 'Unknown')}
- Company: {position.get('company', 'Unknown')}
- Duration: {position.get('duration', 'Unknown')}
- Description: {position.get('description', 'N/A')}
"""
        
        report += f"""

---

## Digital Footprint Analysis

### Digital Assets
"""
        
        for asset in profile.digital_footprint:
            if isinstance(asset, dict):
                report += f"""
- **{asset.get('type', 'Unknown')}**: {asset.get('url', asset.get('name', 'N/A'))}
  - Purpose: {asset.get('purpose', 'Unknown')}
  - Security Score: {asset.get('security_score', 'Unknown')}
"""
        
        report += f"""

---

## Risk Assessment

### Overall Risk Level: {profile.risk_assessment.get('overall_risk', 'Unknown')}

### Identified Risks
"""
        
        for risk in profile.risk_assessment.get('threat_vectors', []):
            report += f"- {risk}\n"
        
        report += f"""

### Protection Measures
"""
        
        for measure in profile.risk_assessment.get('protection_measures', []):
            report += f"- {measure}\n"
        
        report += f"""

---

## Recommendations

### Security Recommendations
"""
        
        for rec in profile.risk_assessment.get('recommendations', []):
            report += f"- {rec}\n"
        
        report += f"""

---

## Conclusion

This OSINT analysis provides a comprehensive view of {profile.name}'s digital presence, 
professional background, and potential security considerations. The analysis should be 
used responsibly and in accordance with applicable laws and regulations.

**Confidence Level:** {profile.confidence_score:.1%}
**Data Freshness:** {profile.last_updated}
**Analysis Scope:** Social Media, Professional Background, Digital Footprint

---
*This report was generated using automated OSINT tools and should be verified through additional sources.*
"""
        
        return report
    
    def _create_analysis_summary(self, profile: PersonProfile) -> Dict[str, Any]:
        """Create a summary of the analysis."""
        return {
            "target_name": profile.name,
            "confidence_score": profile.confidence_score,
            "data_sources": {
                "social_media_platforms": len(profile.social_media),
                "professional_records": len(profile.employment),
                "education_records": len(profile.education),
                "public_records": len(profile.public_records),
                "digital_assets": len(profile.digital_footprint)
            },
            "risk_level": profile.risk_assessment.get('overall_risk', 'Unknown'),
            "last_updated": profile.last_updated
        }
    
    def _assess_risks(self, profile: PersonProfile) -> Dict[str, Any]:
        """Assess potential risks based on the profile."""
        risks = {
            "low": [],
            "medium": [],
            "high": []
        }
        
        # Social media risks
        for platform, data in profile.social_media.items():
            followers = data.get('followers_count', 0)
            if followers > 10000:
                risks["high"].append(f"High follower count on {platform} increases exposure")
            elif followers > 1000:
                risks["medium"].append(f"Moderate following on {platform}")
        
        # Professional risks
        if profile.professional_info.get('leadership_level') == 'Executive':
            risks["medium"].append("Executive position increases public visibility")
        
        # Digital footprint risks
        if profile.risk_assessment.get('overall_risk') == 'High':
            risks["high"].extend(profile.risk_assessment.get('threat_vectors', []))
        
        return risks
    
    def _generate_recommendations(self, profile: PersonProfile) -> List[str]:
        """Generate actionable recommendations based on the analysis."""
        recommendations = []
        
        # Security recommendations
        if profile.risk_assessment.get('overall_risk') in ['Medium', 'High']:
            recommendations.extend([
                "Implement enhanced security monitoring",
                "Regular security audits recommended",
                "Consider professional security consultation"
            ])
        
        # Privacy recommendations
        if len(profile.social_media) > 3:
            recommendations.append("Review social media privacy settings across all platforms")
        
        # Professional recommendations
        if profile.professional_info.get('current_position'):
            recommendations.append("Maintain professional online presence consistency")
        
        return recommendations
    
    def analyze_target_with_relationships(self, target_name: str, target_email: str = None, 
                                       target_username: str = None, target_domain: str = None) -> Dict[str, Any]:
        """Perform comprehensive OSINT analysis with relationship mapping."""
        
        console.print(f"\n[bold cyan]🔍 Enhanced OSINT Analysis with Relationship Mapping[/bold cyan]")
        console.print(f"[yellow]Target:[/yellow] {target_name}")
        if target_email:
            console.print(f"[yellow]Email:[/yellow] {target_email}")
        if target_username:
            console.print(f"[yellow]Username:[/yellow] {target_username}")
        if target_domain:
            console.print(f"[yellow]Domain:[/yellow] {target_domain}")
        
        # Perform initial OSINT analysis
        initial_analysis = self.analyze_target(target_name, target_email, target_username, target_domain)
        
        # Extract key information for relationship analysis
        profile = initial_analysis["profile"]
        osint_data = {
            "email": target_email,
            "company": profile.professional_info.get('current_company'),
            "position": profile.professional_info.get('current_position'),
            "location": profile.professional_info.get('location'),
            "confidence_score": profile.confidence_score,
            "professional": {
                "career_history": profile.employment,
                "business_affiliations": profile.public_records,
                "education": profile.education
            },
            "social": {
                "platforms": profile.social_media,
                "connections": []  # Would be populated from social media analysis
            }
        }
        
        # Perform relationship analysis
        console.print("\n[bold blue]🔗 Analyzing relationships and building network...[/bold blue]")
        relationship_analysis = self.enhanced_analyzer.build_comprehensive_profile(target_name, osint_data)
        
        # Combine results
        enhanced_results = {
            "initial_analysis": initial_analysis,
            "relationship_analysis": relationship_analysis,
            "network_graph": relationship_analysis["network"],
            "relationship_report": relationship_analysis["relationship_report"],
            "network_visualization": relationship_analysis["network_visualization"],
            "network_data": relationship_analysis["network_data"],
            "analysis_timestamp": relationship_analysis["analysis_timestamp"]
        }
        
        # Display relationship network
        self._display_relationship_network(relationship_analysis["network"])
        
        # Display network statistics
        self._display_network_statistics(relationship_analysis["network"])
        
        # Display security analysis
        security_analysis = self.enhanced_analyzer.analyze_network_security_implications(relationship_analysis["network"])
        self._display_security_analysis(security_analysis)
        
        return enhanced_results
    
    def _display_relationship_network(self, network: NetworkGraph):
        """Display the relationship network in a formatted way."""
        console.print("\n[bold green]📊 Relationship Network Analysis[/bold green]")
        
        # Create summary table
        summary_table = Table(title="Network Summary")
        summary_table.add_column("Metric", style="cyan")
        summary_table.add_column("Value", style="green")
        
        summary_table.add_row("Total People", str(len(network.people)))
        summary_table.add_row("Total Relationships", str(len(network.relationships)))
        summary_table.add_row("Network Density", f"{network.network_metrics.get('network_density', 0):.2f}")
        summary_table.add_row("Avg Relationship Strength", f"{network.network_metrics.get('average_relationship_strength', 0):.2f}")
        
        console.print(summary_table)
        
        # Display relationship types
        if network.network_metrics.get('relationship_types'):
            console.print("\n[bold blue]Relationship Types:[/bold blue]")
            for rel_type, count in network.network_metrics['relationship_types'].items():
                console.print(f"  • {rel_type.title()}: {count} relationships")
        
        # Display central people
        central_people = network.get_central_people()
        if central_people:
            console.print("\n[bold yellow]Most Connected People:[/bold yellow]")
            for person, centrality in central_people[:3]:
                console.print(f"  • {person.name}: {centrality} connections")
                if person.company:
                    console.print(f"    Company: {person.company}")
    
    def _display_network_statistics(self, network: NetworkGraph):
        """Display detailed network statistics."""
        console.print("\n[bold magenta]📈 Network Statistics[/bold magenta]")
        
        stats_table = Table(title="Detailed Network Metrics")
        stats_table.add_column("Metric", style="cyan")
        stats_table.add_column("Value", style="green")
        
        metrics = network.get_network_statistics()
        for metric, value in metrics.items():
            if isinstance(value, dict):
                for sub_metric, sub_value in value.items():
                    stats_table.add_row(f"{metric} - {sub_metric}", str(sub_value))
            else:
                stats_table.add_row(metric, str(value))
        
        console.print(stats_table)
    
    def _display_security_analysis(self, security_analysis: Dict[str, Any]):
        """Display security analysis results."""
        console.print("\n[bold red]🔒 Security Analysis[/bold red]")
        
        if security_analysis.get("high_risk_connections"):
            console.print("[yellow]High-Risk Connections Identified:[/yellow]")
            for connection in security_analysis["high_risk_connections"]:
                console.print(f"  • {connection['person1']} ↔ {connection['person2']}")
                console.print(f"    Type: {connection['type']}, Strength: {connection['strength']:.2f}")
                console.print(f"    Risk Level: {connection['risk_level']}")
        
        if security_analysis.get("recommendations"):
            console.print("\n[yellow]Security Recommendations:[/yellow]")
            for rec in security_analysis["recommendations"]:
                console.print(f"  • {rec}")
    
    def find_connection_path(self, person1: str, person2: str, network: NetworkGraph) -> List[str]:
        """Find connection path between two people."""
        path = self.enhanced_analyzer.find_connection_paths(person1, person2, network)
        
        if path:
            console.print(f"\n[bold green]🔗 Connection Path: {person1} → {person2}[/bold green]")
            console.print(" → ".join(path))
        else:
            console.print(f"\n[bold red]❌ No connection path found between {person1} and {person2}[/bold red]")
        
        return path
    
    def identify_influence_clusters(self, network: NetworkGraph) -> Dict[str, List[str]]:
        """Identify influence clusters in the network."""
        clusters = self.enhanced_analyzer.identify_influence_clusters(network)
        
        if clusters:
            console.print("\n[bold blue]🏢 Influence Clusters by Organization:[/bold blue]")
            for org, people in clusters.items():
                console.print(f"  • {org}: {len(people)} people")
                for person in people[:3]:  # Show first 3 people
                    console.print(f"    - {person}")
                if len(people) > 3:
                    console.print(f"    ... and {len(people) - 3} more")
        
        return clusters
    
    def comprehensive_advanced_osint_analysis(self, target_name: str, target_domain: str, 
                                           target_email: str = None) -> Dict[str, Any]:
        """Perform comprehensive OSINT analysis using advanced tools including The Harvester."""
        
        console.print(f"\n[bold cyan]🚀 Advanced OSINT Analysis with The Harvester & Associates[/bold cyan]")
        console.print(f"[yellow]Target:[/yellow] {target_name}")
        console.print(f"[yellow]Domain:[/yellow] {target_domain}")
        if target_email:
            console.print(f"[yellow]Email:[/yellow] {target_email}")
        
        # Step 1: Run comprehensive OSINT analysis with advanced tools
        console.print("\n[bold blue]🔍 Step 1: Advanced OSINT Tool Orchestration[/bold blue]")
        advanced_results = self.advanced_orchestrator.comprehensive_osint_analysis(
            target_domain=target_domain,
            target_name=target_name
        )
        
        # Step 2: Perform traditional OSINT analysis
        console.print("\n[bold blue]🔍 Step 2: Traditional OSINT Analysis[/bold blue]")
        traditional_results = self.analyze_target(
            target_name=target_name,
            target_email=target_email,
            target_domain=target_domain
        )
        
        # Step 3: Enhanced relationship analysis with discovered people
        console.print("\n[bold blue]🔍 Step 3: Enhanced Relationship Analysis[/bold blue]")
        relationship_results = self._analyze_discovered_relationships(advanced_results, traditional_results)
        
        # Step 4: Generate comprehensive intelligence report
        console.print("\n[bold blue]🔍 Step 4: Comprehensive Intelligence Report[/bold blue]")
        intelligence_report = self._generate_advanced_intelligence_report(
            advanced_results, traditional_results, relationship_results
        )
        
        # Combine all results
        comprehensive_results = {
            "target_name": target_name,
            "target_domain": target_domain,
            "target_email": target_email,
            "analysis_timestamp": datetime.now().isoformat(),
            "advanced_osint_results": advanced_results,
            "traditional_osint_results": traditional_results,
            "relationship_analysis": relationship_results,
            "intelligence_report": intelligence_report,
            "discovered_people": advanced_results.get("discovered_people", []),
            "discovered_assets": advanced_results.get("discovered_assets", []),
            "tools_used": advanced_results.get("tools_used", [])
        }
        
        # Display results
        self._display_advanced_osint_results(comprehensive_results)
        
        return comprehensive_results
    
    def _analyze_discovered_relationships(self, advanced_results: Dict[str, Any], 
                                       traditional_results: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze relationships with discovered people."""
        console.print("[bold cyan]🔗 Analyzing relationships with discovered associates...[/bold cyan]")
        
        # Get discovered people
        discovered_people = advanced_results.get("discovered_people", [])
        
        # Create relationship network including discovered people
        relationship_network = NetworkGraph()
        
        # Add target person
        target_person = Person(
            name=advanced_results.get("target_name", "Unknown"),
            email=advanced_results.get("target_email"),
            company=advanced_results.get("target_domain")
        )
        relationship_network.add_person(target_person)
        
        # Add discovered people to network
        for discovered_person in discovered_people:
            person = Person(
                name=discovered_person.name,
                email=discovered_person.email,
                company=discovered_person.company,
                position=discovered_person.position
            )
            relationship_network.add_person(person)
            
            # Create relationship with target
            from relationship_analyzer import Relationship
            relationship = Relationship(
                person=target_person,
                related_person=person,
                relationship_type="associate",
                strength=discovered_person.confidence_score,
                context=f"Discovered through {discovered_person.discovered_from}",
                evidence=[f"OSINT discovery: {discovered_person.discovered_from}"]
            )
            relationship_network.add_relationship(relationship)
        
        # Calculate network metrics
        network_metrics = relationship_network.get_network_statistics()
        
        return {
            "network": relationship_network,
            "network_metrics": network_metrics,
            "total_people": len(relationship_network.people),
            "total_relationships": len(relationship_network.relationships),
            "central_people": relationship_network.get_central_people()
        }
    
    def _generate_advanced_intelligence_report(self, advanced_results: Dict[str, Any], 
                                            traditional_results: Dict[str, Any],
                                            relationship_results: Dict[str, Any]) -> str:
        """Generate comprehensive intelligence report."""
        
        report = f"""
# Advanced OSINT Intelligence Report
## Target: {advanced_results.get('target_name', 'Unknown')}
## Domain: {advanced_results.get('target_domain', 'Unknown')}
## Generated: {advanced_results.get('analysis_timestamp', 'Unknown')}

## Executive Summary
This comprehensive OSINT analysis utilized multiple advanced tools including The Harvester, 
Shodan, Censys, WHOIS, and DNS reconnaissance to gather intelligence on the target and 
discover associated individuals and digital assets.

### Key Findings
- **Tools Utilized**: {', '.join(advanced_results.get('tools_used', []))}
- **Discovered People**: {len(advanced_results.get('discovered_people', []))}
- **Discovered Assets**: {len(advanced_results.get('discovered_assets', []))}
- **Network Relationships**: {relationship_results.get('total_relationships', 0)}

## Advanced OSINT Results
"""
        
        # Add advanced OSINT findings
        if "harvester_results" in advanced_results:
            harvester = advanced_results["harvester_results"]
            report += f"""
### The Harvester Results
- **Emails Discovered**: {len(harvester.get('emails', []))}
- **Subdomains Found**: {len(harvester.get('hosts', []))}
- **IP Addresses**: {len(harvester.get('ips', []))}
- **URLs Discovered**: {len(harvester.get('urls', []))}
"""
        
        if "whois_results" in advanced_results:
            whois = advanced_results["whois_results"]
            report += f"""
### WHOIS Information
- **Registrar**: {whois.get('registrar', 'Unknown')}
- **Registrant**: {whois.get('registrant', {}).get('name', 'Unknown')}
- **Organization**: {whois.get('registrant', {}).get('organization', 'Unknown')}
- **Creation Date**: {whois.get('creation_date', 'Unknown')}
- **Expiration Date**: {whois.get('expiration_date', 'Unknown')}
"""
        
        # Add discovered people section
        discovered_people = advanced_results.get("discovered_people", [])
        if discovered_people:
            report += f"""
## Discovered Associates ({len(discovered_people)})
"""
            for person in discovered_people:
                report += f"""
### {person.name}
- **Email**: {person.email or 'Not found'}
- **Company**: {person.company or 'Not found'}
- **Position**: {person.position or 'Not found'}
- **Discovered From**: {person.discovered_from}
- **Confidence Score**: {person.confidence_score:.2f}
"""
        
        # Add relationship analysis
        report += f"""
## Relationship Network Analysis
- **Total People in Network**: {relationship_results.get('total_people', 0)}
- **Total Relationships**: {relationship_results.get('total_relationships', 0)}
- **Network Density**: {relationship_results.get('network_metrics', {}).get('network_density', 0):.2f}
- **Average Relationship Strength**: {relationship_results.get('network_metrics', {}).get('average_relationship_strength', 0):.2f}

## Security Implications
Based on the discovered relationships and digital assets, the following security 
considerations should be noted:

1. **High-Value Targets**: Monitor relationships with high-confidence discovered associates
2. **Digital Footprint**: {len(advanced_results.get('discovered_assets', []))} digital assets identified
3. **Network Exposure**: {relationship_results.get('total_relationships', 0)} relationships mapped
4. **Information Leakage**: Potential for information flow through discovered connections

## Recommendations
1. **Continuous Monitoring**: Implement ongoing monitoring of discovered associates
2. **Relationship Mapping**: Regular updates to relationship network analysis
3. **Asset Tracking**: Monitor changes in discovered digital assets
4. **Threat Assessment**: Regular security assessment of relationship network
"""
        
        return report
    
    def _display_advanced_osint_results(self, results: Dict[str, Any]):
        """Display advanced OSINT results in a formatted way."""
        console.print("\n[bold green]📊 Advanced OSINT Analysis Results[/bold green]")
        
        # Summary table
        summary_table = Table(title="Advanced OSINT Summary")
        summary_table.add_column("Metric", style="cyan")
        summary_table.add_column("Value", style="green")
        
        summary_table.add_row("Tools Used", str(len(results.get("tools_used", []))))
        summary_table.add_row("Discovered People", str(len(results.get("discovered_people", []))))
        summary_table.add_row("Discovered Assets", str(len(results.get("discovered_assets", []))))
        summary_table.add_row("Network Relationships", str(results.get("relationship_analysis", {}).get("total_relationships", 0)))
        
        console.print(summary_table)
        
        # Display discovered people
        discovered_people = results.get("discovered_people", [])
        if discovered_people:
            console.print("\n[bold blue]👥 Discovered Associates:[/bold blue]")
            for person in discovered_people:
                console.print(f"  • {person.name} ({person.company or 'Unknown company'})")
                console.print(f"    Email: {person.email or 'Not found'}")
                console.print(f"    Discovered from: {person.discovered_from}")
                console.print(f"    Confidence: {person.confidence_score:.2f}")
        
        # Display discovered assets
        discovered_assets = results.get("discovered_assets", [])
        if discovered_assets:
            console.print("\n[bold magenta]💎 Discovered Digital Assets:[/bold magenta]")
            asset_types = {}
            for asset in discovered_assets:
                if asset.asset_type not in asset_types:
                    asset_types[asset.asset_type] = []
                asset_types[asset.asset_type].append(asset)
            
            for asset_type, assets in asset_types.items():
                console.print(f"  • {asset_type.title()}: {len(assets)} assets")
                for asset in assets[:3]:  # Show first 3
                    console.print(f"    - {asset.value}")
                if len(assets) > 3:
                    console.print(f"    ... and {len(assets) - 3} more")
        
        # Display network analysis
        relationship_analysis = results.get("relationship_analysis", {})
        if relationship_analysis:
            console.print("\n[bold yellow]🔗 Relationship Network Analysis:[/bold yellow]")
            console.print(f"  • Total People: {relationship_analysis.get('total_people', 0)}")
            console.print(f"  • Total Relationships: {relationship_analysis.get('total_relationships', 0)}")
            
            network_metrics = relationship_analysis.get("network_metrics", {})
            if network_metrics:
                console.print(f"  • Network Density: {network_metrics.get('network_density', 0):.2f}")
                console.print(f"  • Avg Relationship Strength: {network_metrics.get('average_relationship_strength', 0):.2f}")
        
        # Display intelligence report excerpt
        intelligence_report = results.get("intelligence_report", "")
        if intelligence_report:
            console.print("\n[bold cyan]📋 Intelligence Report (Excerpt):[/bold cyan]")
            from rich.panel import Panel
            console.print(Panel(intelligence_report[:800] + "...", title="Advanced OSINT Intelligence Report", border_style="blue"))
    
    def generate_formal_report(self, osint_results: Dict[str, Any], 
                             report_type: str = "comprehensive") -> Dict[str, Any]:
        """Generate formal structured report from OSINT results."""
        
        console.print(f"\n[bold cyan]📋 Generating Formal Structured Report[/bold cyan]")
        
        # Generate comprehensive formal report
        formal_report = self.report_generator.generate_comprehensive_report(
            osint_results=osint_results,
            report_type=report_type
        )
        
        console.print(f"[green]✅ Formal report generated with multiple formats[/green]")
        console.print(f"[green]Report ID: {formal_report['metadata'].report_id}[/green]")
        console.print(f"[green]Total Findings: {formal_report['metadata'].total_findings}[/green]")
        console.print(f"[green]Confidence Score: {formal_report['metadata'].confidence_score:.2f}[/green]")
        
        return formal_report


def osint_agent_node(state: AgentState):
    """OSINT agent node for the LangGraph workflow."""
    console.print("--- OSINT AGENT: Initiating intelligence gathering... ---")
    
    # Extract target information from the last message
    last_message = state.messages[-1]
    message_content = last_message.content
    
    # Parse target information (this would be more sophisticated in a real implementation)
    target_name = "Sean Galla"  # Default for demo
    target_email = None
    target_username = None
    target_domain = "mensgroup.com"
    
    # Initialize OSINT agent
    osint_agent = OSINTAgent()
    
    # Perform comprehensive analysis
    analysis_results = osint_agent.analyze_target(
        target_name=target_name,
        target_email=target_email,
        target_username=target_username,
        target_domain=target_domain
    )
    
    # Generate response
    profile = analysis_results["profile"]
    report = analysis_results["intelligence_report"]
    
    response_content = f"""
OSINT Analysis Complete for {profile.name}

**Intelligence Summary:**
- Confidence Score: {profile.confidence_score:.2f}
- Social Media Platforms: {len(profile.social_media)}
- Professional Records: {len(profile.employment)}
- Digital Assets: {len(profile.digital_footprint)}
- Risk Level: {profile.risk_assessment.get('overall_risk', 'Unknown')}

**Key Findings:**
- Current Position: {profile.professional_info.get('current_position', 'Unknown')}
- Company: {profile.professional_info.get('current_company', 'Unknown')}
- Industry: {profile.professional_info.get('industry', 'Unknown')}

**Risk Assessment:**
{profile.risk_assessment.get('overall_risk', 'Unknown')} risk level identified.

**Recommendations:**
{chr(10).join([f"- {rec}" for rec in analysis_results.get('recommendations', [])])}

**Full Intelligence Report:**
{report[:1000]}...

*This analysis was conducted using automated OSINT tools and should be verified through additional sources.*
"""
    
    return {"messages": [AIMessage(content=response_content)]}


# Export the OSINT agent and tools
__all__ = ['OSINTAgent', 'osint_agent_node', 'osint_tools']
