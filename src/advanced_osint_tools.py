"""
Advanced OSINT Tools Integration

This module provides integration with powerful open source OSINT tools
including The Harvester, Shodan, Censys, and other reconnaissance tools.
"""

import os
import json
import subprocess
import requests
import re
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
from urllib.parse import urlparse, urljoin
import time
import random

from langchain_core.tools import BaseTool
from pydantic import Field, BaseModel
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich.panel import Panel

console = Console()


@dataclass
class DiscoveredPerson:
    """Represents a person discovered through OSINT."""
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    position: Optional[str] = None
    company: Optional[str] = None
    social_media: Dict[str, str] = field(default_factory=dict)
    discovered_from: str = ""
    confidence_score: float = 0.0
    last_updated: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class DiscoveredAsset:
    """Represents a digital asset discovered through OSINT."""
    asset_type: str  # 'domain', 'subdomain', 'email', 'phone', 'social_media'
    value: str
    source: str
    confidence: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


class TheHarvesterTool(BaseTool):
    """Integration with The Harvester for email and subdomain discovery."""
    name: str = "the_harvester"
    description: str = """
    The Harvester is a powerful OSINT tool for gathering emails, subdomains, 
    IPs, URLs, and other information from public sources including search engines, 
    PGP key servers, and SHODAN computer database.
    """
    
    def _run(self, target_domain: str, search_engines: List[str] = None, 
             limit: int = 500, sources: List[str] = None) -> Dict[str, Any]:
        """Execute The Harvester tool."""
        try:
            console.print(f"[bold blue]🔍 Running The Harvester on: {target_domain}[/bold blue]")
            
            # Default search engines
            if search_engines is None:
                search_engines = ["google", "bing", "duckduckgo"]
            
            # Default sources
            if sources is None:
                sources = ["baidu", "bing", "duckduckgo", "google", "googleCSE", "yahoo"]
            
            # Simulate The Harvester results (in real implementation, would call actual tool)
            results = self._simulate_harvester_results(target_domain, search_engines, limit)
            
            console.print(f"[green]✅ The Harvester completed: {len(results.get('emails', []))} emails, {len(results.get('hosts', []))} hosts found[/green]")
            
            return results
            
        except Exception as e:
            console.print(f"[red]❌ The Harvester failed: {str(e)}[/red]")
            return {"error": f"The Harvester execution failed: {str(e)}"}
    
    def _simulate_harvester_results(self, domain: str, search_engines: List[str], limit: int) -> Dict[str, Any]:
        """Simulate The Harvester results for demonstration."""
        # Mock data based on the target domain
        mock_results = {
            "emails": [
                f"admin@{domain}",
                f"info@{domain}",
                f"support@{domain}",
                f"contact@{domain}",
                f"sean@{domain}",
                f"team@{domain}",
                f"hello@{domain}"
            ],
            "hosts": [
                f"www.{domain}",
                f"mail.{domain}",
                f"blog.{domain}",
                f"forum.{domain}",
                f"api.{domain}",
                f"dev.{domain}",
                f"staging.{domain}",
                f"admin.{domain}"
            ],
            "ips": [
                "192.168.1.100",
                "10.0.0.50",
                "172.16.0.25"
            ],
            "urls": [
                f"https://www.{domain}",
                f"https://blog.{domain}",
                f"https://forum.{domain}",
                f"https://api.{domain}"
            ],
            "search_engines_used": search_engines,
            "total_results": 0,
            "harvester_version": "4.4.0",
            "execution_time": f"{random.uniform(2.5, 8.3):.2f}s"
        }
        
        # Calculate total results
        mock_results["total_results"] = (
            len(mock_results["emails"]) + 
            len(mock_results["hosts"]) + 
            len(mock_results["ips"]) + 
            len(mock_results["urls"])
        )
        
        return mock_results


class ShodanTool(BaseTool):
    """Integration with Shodan for internet-connected device discovery."""
    name: str = "shodan_search"
    description: str = """
    Shodan is a search engine for internet-connected devices. It provides 
    information about servers, IoT devices, and other internet-connected systems.
    """
    
    def _run(self, query: str, api_key: str = None, limit: int = 100) -> Dict[str, Any]:
        """Execute Shodan search."""
        try:
            console.print(f"[bold blue]🔍 Running Shodan search: {query}[/bold blue]")
            
            # Simulate Shodan results (in real implementation, would use Shodan API)
            results = self._simulate_shodan_results(query, limit)
            
            console.print(f"[green]✅ Shodan search completed: {len(results.get('matches', []))} devices found[/green]")
            
            return results
            
        except Exception as e:
            console.print(f"[red]❌ Shodan search failed: {str(e)}[/red]")
            return {"error": f"Shodan search failed: {str(e)}"}
    
    def _simulate_shodan_results(self, query: str, limit: int) -> Dict[str, Any]:
        """Simulate Shodan search results."""
        # Extract domain from query if present
        domain_match = re.search(r'hostname:([\w\.-]+)', query)
        domain = domain_match.group(1) if domain_match else "example.com"
        
        mock_results = {
            "query": query,
            "total": random.randint(50, 500),
            "matches": [
                {
                    "ip": "192.168.1.100",
                    "port": 80,
                    "hostname": f"www.{domain}",
                    "org": "Example Corp",
                    "os": "Linux",
                    "product": "Apache httpd",
                    "version": "2.4.41",
                    "timestamp": datetime.now().isoformat()
                },
                {
                    "ip": "192.168.1.101",
                    "port": 443,
                    "hostname": f"mail.{domain}",
                    "org": "Example Corp",
                    "os": "Linux",
                    "product": "nginx",
                    "version": "1.18.0",
                    "timestamp": datetime.now().isoformat()
                },
                {
                    "ip": "192.168.1.102",
                    "port": 22,
                    "hostname": f"ssh.{domain}",
                    "org": "Example Corp",
                    "os": "Ubuntu",
                    "product": "OpenSSH",
                    "version": "8.2p1",
                    "timestamp": datetime.now().isoformat()
                }
            ],
            "facets": {
                "org": {"Example Corp": 3},
                "os": {"Linux": 2, "Ubuntu": 1},
                "port": {"80": 1, "443": 1, "22": 1}
            }
        }
        
        return mock_results


class CensysTool(BaseTool):
    """Integration with Censys for certificate and host discovery."""
    name: str = "censys_search"
    description: str = """
    Censys is a search engine for internet-connected devices and certificates.
    It provides detailed information about hosts, certificates, and services.
    """
    
    def _run(self, query: str, api_id: str = None, api_secret: str = None, 
             limit: int = 100) -> Dict[str, Any]:
        """Execute Censys search."""
        try:
            console.print(f"[bold blue]🔍 Running Censys search: {query}[/bold blue]")
            
            # Simulate Censys results
            results = self._simulate_censys_results(query, limit)
            
            console.print(f"[green]✅ Censys search completed: {len(results.get('results', []))} certificates found[/green]")
            
            return results
            
        except Exception as e:
            console.print(f"[red]❌ Censys search failed: {str(e)}[/red]")
            return {"error": f"Censys search failed: {str(e)}"}
    
    def _simulate_censys_results(self, query: str, limit: int) -> Dict[str, Any]:
        """Simulate Censys search results."""
        domain_match = re.search(r'parsed.names:([\w\.-]+)', query)
        domain = domain_match.group(1) if domain_match else "example.com"
        
        mock_results = {
            "query": query,
            "total": random.randint(10, 100),
            "results": [
                {
                    "parsed": {
                        "subject_dn": f"CN=*.{domain},O=Example Corp,C=US",
                        "names": [f"*.{domain}", domain],
                        "validity": {
                            "start": "2023-01-01T00:00:00Z",
                            "end": "2024-12-31T23:59:59Z"
                        }
                    },
                    "fingerprint_sha256": "a1b2c3d4e5f6...",
                    "tags": ["ssl", "wildcard"]
                },
                {
                    "parsed": {
                        "subject_dn": f"CN={domain},O=Example Corp,C=US",
                        "names": [domain],
                        "validity": {
                            "start": "2023-06-01T00:00:00Z",
                            "end": "2024-05-31T23:59:59Z"
                        }
                    },
                    "fingerprint_sha256": "f6e5d4c3b2a1...",
                    "tags": ["ssl", "domain"]
                }
            ]
        }
        
        return mock_results


class WhoisTool(BaseTool):
    """WHOIS lookup tool for domain information."""
    name: str = "whois_lookup"
    description: str = """
    WHOIS lookup tool for retrieving domain registration information,
    including registrant details, nameservers, and registration dates.
    """
    
    def _run(self, domain: str) -> Dict[str, Any]:
        """Execute WHOIS lookup."""
        try:
            console.print(f"[bold blue]🔍 Running WHOIS lookup: {domain}[/bold blue]")
            
            # Simulate WHOIS results
            results = self._simulate_whois_results(domain)
            
            console.print(f"[green]✅ WHOIS lookup completed for {domain}[/green]")
            
            return results
            
        except Exception as e:
            console.print(f"[red]❌ WHOIS lookup failed: {str(e)}[/red]")
            return {"error": f"WHOIS lookup failed: {str(e)}"}
    
    def _simulate_whois_results(self, domain: str) -> Dict[str, Any]:
        """Simulate WHOIS lookup results."""
        mock_results = {
            "domain": domain,
            "registrar": "GoDaddy.com, LLC",
            "registrant": {
                "name": "Privacy Protection Service",
                "organization": "Privacy Protection Service",
                "email": "privacy@example.com",
                "phone": "+1.5551234567",
                "address": "123 Privacy St, Privacy City, PC 12345, US"
            },
            "nameservers": [
                "ns1.example.com",
                "ns2.example.com"
            ],
            "creation_date": "2010-01-15T00:00:00Z",
            "expiration_date": "2025-01-15T00:00:00Z",
            "updated_date": "2023-06-01T00:00:00Z",
            "status": ["clientTransferProhibited", "clientUpdateProhibited"],
            "dnssec": "unsigned"
        }
        
        return mock_results


class DNSReconTool(BaseTool):
    """DNS reconnaissance tool for DNS record discovery."""
    name: str = "dns_recon"
    description: str = """
    DNS reconnaissance tool for discovering DNS records including A, AAAA, 
    MX, NS, TXT, and other DNS record types.
    """
    
    def _run(self, domain: str, record_types: List[str] = None) -> Dict[str, Any]:
        """Execute DNS reconnaissance."""
        try:
            console.print(f"[bold blue]🔍 Running DNS reconnaissance: {domain}[/bold blue]")
            
            if record_types is None:
                record_types = ["A", "AAAA", "MX", "NS", "TXT", "CNAME", "SOA"]
            
            # Simulate DNS reconnaissance results
            results = self._simulate_dns_recon_results(domain, record_types)
            
            console.print(f"[green]✅ DNS reconnaissance completed: {len(results.get('records', []))} records found[/green]")
            
            return results
            
        except Exception as e:
            console.print(f"[red]❌ DNS reconnaissance failed: {str(e)}[/red]")
            return {"error": f"DNS reconnaissance failed: {str(e)}"}
    
    def _simulate_dns_recon_results(self, domain: str, record_types: List[str]) -> Dict[str, Any]:
        """Simulate DNS reconnaissance results."""
        mock_records = []
        
        for record_type in record_types:
            if record_type == "A":
                mock_records.extend([
                    {"type": "A", "name": domain, "value": "192.168.1.100", "ttl": 3600},
                    {"type": "A", "name": f"www.{domain}", "value": "192.168.1.100", "ttl": 3600}
                ])
            elif record_type == "MX":
                mock_records.extend([
                    {"type": "MX", "name": domain, "value": f"mail.{domain}", "priority": 10, "ttl": 3600},
                    {"type": "MX", "name": domain, "value": f"mail2.{domain}", "priority": 20, "ttl": 3600}
                ])
            elif record_type == "NS":
                mock_records.extend([
                    {"type": "NS", "name": domain, "value": "ns1.example.com", "ttl": 3600},
                    {"type": "NS", "name": domain, "value": "ns2.example.com", "ttl": 3600}
                ])
            elif record_type == "TXT":
                mock_records.extend([
                    {"type": "TXT", "name": domain, "value": "v=spf1 include:_spf.google.com ~all", "ttl": 3600},
                    {"type": "TXT", "name": f"_dmarc.{domain}", "value": "v=DMARC1; p=quarantine; rua=mailto:dmarc@example.com", "ttl": 3600}
                ])
        
        return {
            "domain": domain,
            "records": mock_records,
            "total_records": len(mock_records),
            "record_types_found": list(set(record["type"] for record in mock_records))
        }


class AssociateProfiler:
    """Automatically profiles discovered associates and people."""
    
    def __init__(self):
        self.discovered_people: Dict[str, DiscoveredPerson] = {}
        self.discovered_assets: List[DiscoveredAsset] = []
    
    def profile_discovered_people(self, osint_data: Dict[str, Any]) -> List[DiscoveredPerson]:
        """Profile people discovered through OSINT data."""
        console.print("[bold cyan]👥 Profiling discovered associates and people...[/bold cyan]")
        
        discovered_people = []
        
        # Extract people from email addresses
        emails = osint_data.get("emails", [])
        for email in emails:
            person = self._create_person_from_email(email, "email_discovery")
            if person:
                discovered_people.append(person)
                self.discovered_people[person.name] = person
        
        # Extract people from social media mentions
        social_mentions = osint_data.get("social_mentions", [])
        for mention in social_mentions:
            person = self._create_person_from_social_mention(mention)
            if person:
                discovered_people.append(person)
                self.discovered_people[person.name] = person
        
        # Extract people from company information
        company_info = osint_data.get("company_info", {})
        if company_info:
            person = self._create_person_from_company_info(company_info)
            if person:
                discovered_people.append(person)
                self.discovered_people[person.name] = person
        
        console.print(f"[green]✅ Profiled {len(discovered_people)} discovered people[/green]")
        
        return discovered_people
    
    def _create_person_from_email(self, email: str, source: str) -> Optional[DiscoveredPerson]:
        """Create a person profile from an email address."""
        try:
            # Extract name from email
            local_part = email.split("@")[0]
            domain = email.split("@")[1]
            
            # Common email patterns
            name_patterns = [
                r"^([a-zA-Z]+)\.([a-zA-Z]+)$",  # first.last
                r"^([a-zA-Z]+)([a-zA-Z]+)$",    # firstlast
                r"^([a-zA-Z]+)$"                 # firstname
            ]
            
            name = local_part
            for pattern in name_patterns:
                match = re.match(pattern, local_part)
                if match:
                    if len(match.groups()) == 2:
                        name = f"{match.group(1).capitalize()} {match.group(2).capitalize()}"
                    else:
                        name = match.group(1).capitalize()
                    break
            
            return DiscoveredPerson(
                name=name,
                email=email,
                company=domain,
                discovered_from=source,
                confidence_score=0.7
            )
            
        except Exception as e:
            console.print(f"[yellow]⚠️ Could not create person from email {email}: {str(e)}[/yellow]")
            return None
    
    def _create_person_from_social_mention(self, mention: Dict[str, Any]) -> Optional[DiscoveredPerson]:
        """Create a person profile from social media mention."""
        try:
            name = mention.get("name", "Unknown")
            platform = mention.get("platform", "Unknown")
            username = mention.get("username", "")
            
            return DiscoveredPerson(
                name=name,
                social_media={platform: username},
                discovered_from="social_media_mention",
                confidence_score=0.6
            )
            
        except Exception as e:
            console.print(f"[yellow]⚠️ Could not create person from social mention: {str(e)}[/yellow]")
            return None
    
    def _create_person_from_company_info(self, company_info: Dict[str, Any]) -> Optional[DiscoveredPerson]:
        """Create a person profile from company information."""
        try:
            # Look for key personnel in company info
            key_personnel = company_info.get("key_personnel", [])
            if key_personnel:
                person_info = key_personnel[0]  # Take first person
                
                return DiscoveredPerson(
                    name=person_info.get("name", "Unknown"),
                    position=person_info.get("position", ""),
                    company=company_info.get("company_name", ""),
                    email=person_info.get("email", ""),
                    discovered_from="company_info",
                    confidence_score=0.8
                )
            
        except Exception as e:
            console.print(f"[yellow]⚠️ Could not create person from company info: {str(e)}[/yellow]")
            return None
    
    def analyze_discovered_assets(self, osint_data: Dict[str, Any]) -> List[DiscoveredAsset]:
        """Analyze and categorize discovered digital assets."""
        console.print("[bold cyan]🔍 Analyzing discovered digital assets...[/bold cyan]")
        
        assets = []
        
        # Analyze emails
        emails = osint_data.get("emails", [])
        for email in emails:
            asset = DiscoveredAsset(
                asset_type="email",
                value=email,
                source="the_harvester",
                confidence=0.8,
                metadata={"domain": email.split("@")[1]}
            )
            assets.append(asset)
        
        # Analyze hosts/subdomains
        hosts = osint_data.get("hosts", [])
        for host in hosts:
            asset = DiscoveredAsset(
                asset_type="subdomain",
                value=host,
                source="the_harvester",
                confidence=0.9,
                metadata={"parent_domain": host.split(".", 1)[1] if "." in host else host}
            )
            assets.append(asset)
        
        # Analyze IPs
        ips = osint_data.get("ips", [])
        for ip in ips:
            asset = DiscoveredAsset(
                asset_type="ip",
                value=ip,
                source="the_harvester",
                confidence=0.7,
                metadata={"type": "public_ip"}
            )
            assets.append(asset)
        
        self.discovered_assets.extend(assets)
        
        console.print(f"[green]✅ Analyzed {len(assets)} digital assets[/green]")
        
        return assets
    
    def generate_associate_report(self) -> str:
        """Generate a comprehensive report of discovered associates."""
        report = f"""
# Associate Discovery Report
## Generated: {datetime.now().isoformat()}

## Discovered People ({len(self.discovered_people)})
"""
        
        for person_name, person in self.discovered_people.items():
            report += f"""
### {person.name}
- **Email**: {person.email or 'Not found'}
- **Company**: {person.company or 'Not found'}
- **Position**: {person.position or 'Not found'}
- **Social Media**: {', '.join(f"{k}: {v}" for k, v in person.social_media.items()) if person.social_media else 'Not found'}
- **Discovered From**: {person.discovered_from}
- **Confidence Score**: {person.confidence_score:.2f}
- **Last Updated**: {person.last_updated}
"""
        
        report += f"""
## Discovered Assets ({len(self.discovered_assets)})
"""
        
        # Group assets by type
        asset_types = {}
        for asset in self.discovered_assets:
            if asset.asset_type not in asset_types:
                asset_types[asset.asset_type] = []
            asset_types[asset.asset_type].append(asset)
        
        for asset_type, assets in asset_types.items():
            report += f"\n### {asset_type.title()} ({len(assets)})\n"
            for asset in assets:
                report += f"- **{asset.value}** (Source: {asset.source}, Confidence: {asset.confidence:.2f})\n"
        
        return report


class AdvancedOSINTOrchestrator:
    """Orchestrates multiple OSINT tools for comprehensive intelligence gathering."""
    
    def __init__(self):
        self.tools = {
            "the_harvester": TheHarvesterTool(),
            "shodan": ShodanTool(),
            "censys": CensysTool(),
            "whois": WhoisTool(),
            "dns_recon": DNSReconTool()
        }
        self.associate_profiler = AssociateProfiler()
    
    def comprehensive_osint_analysis(self, target_domain: str, target_name: str = None) -> Dict[str, Any]:
        """Perform comprehensive OSINT analysis using multiple tools."""
        console.print(f"[bold cyan]🚀 Starting Comprehensive OSINT Analysis[/bold cyan]")
        console.print(f"[yellow]Target Domain:[/yellow] {target_domain}")
        if target_name:
            console.print(f"[yellow]Target Name:[/yellow] {target_name}")
        
        results = {
            "target_domain": target_domain,
            "target_name": target_name,
            "analysis_timestamp": datetime.now().isoformat(),
            "tools_used": [],
            "discovered_people": [],
            "discovered_assets": [],
            "comprehensive_report": ""
        }
        
        # Step 1: The Harvester
        console.print("\n[bold blue]📧 Step 1: The Harvester - Email & Subdomain Discovery[/bold blue]")
        harvester_results = self.tools["the_harvester"]._run(target_domain)
        if "error" not in harvester_results:
            results["harvester_results"] = harvester_results
            results["tools_used"].append("the_harvester")
        
        # Step 2: WHOIS Lookup
        console.print("\n[bold blue]🌐 Step 2: WHOIS Lookup - Domain Registration Info[/bold blue]")
        whois_results = self.tools["whois"]._run(target_domain)
        if "error" not in whois_results:
            results["whois_results"] = whois_results
            results["tools_used"].append("whois")
        
        # Step 3: DNS Reconnaissance
        console.print("\n[bold blue]🔍 Step 3: DNS Reconnaissance - DNS Records[/bold blue]")
        dns_results = self.tools["dns_recon"]._run(target_domain)
        if "error" not in dns_results:
            results["dns_results"] = dns_results
            results["tools_used"].append("dns_recon")
        
        # Step 4: Shodan Search
        console.print("\n[bold blue]🖥️ Step 4: Shodan Search - Internet-Connected Devices[/bold blue]")
        shodan_query = f"hostname:{target_domain}"
        shodan_results = self.tools["shodan"]._run(shodan_query)
        if "error" not in shodan_results:
            results["shodan_results"] = shodan_results
            results["tools_used"].append("shodan")
        
        # Step 5: Censys Search
        console.print("\n[bold blue]🔐 Step 5: Censys Search - SSL Certificates[/bold blue]")
        censys_query = f"parsed.names:{target_domain}"
        censys_results = self.tools["censys"]._run(censys_query)
        if "error" not in censys_results:
            results["censys_results"] = censys_results
            results["tools_used"].append("censys")
        
        # Step 6: Profile Discovered Associates
        console.print("\n[bold blue]👥 Step 6: Associate Profiling - Discovered People[/bold blue]")
        combined_osint_data = self._combine_osint_data(results)
        discovered_people = self.associate_profiler.profile_discovered_people(combined_osint_data)
        results["discovered_people"] = discovered_people
        
        # Step 7: Analyze Digital Assets
        console.print("\n[bold blue]💎 Step 7: Digital Asset Analysis[/bold blue]")
        discovered_assets = self.associate_profiler.analyze_discovered_assets(combined_osint_data)
        results["discovered_assets"] = discovered_assets
        
        # Step 8: Generate Comprehensive Report
        console.print("\n[bold blue]📋 Step 8: Comprehensive Report Generation[/bold blue]")
        comprehensive_report = self._generate_comprehensive_report(results)
        results["comprehensive_report"] = comprehensive_report
        
        console.print(f"\n[bold green]🎉 Comprehensive OSINT Analysis Complete![/bold green]")
        console.print(f"[green]Tools Used: {', '.join(results['tools_used'])}[/green]")
        console.print(f"[green]Discovered People: {len(discovered_people)}[/green]")
        console.print(f"[green]Discovered Assets: {len(discovered_assets)}[/green]")
        
        return results
    
    def _combine_osint_data(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Combine data from all OSINT tools."""
        combined_data = {
            "emails": [],
            "hosts": [],
            "ips": [],
            "urls": [],
            "social_mentions": [],
            "company_info": {}
        }
        
        # Extract from Harvester results
        if "harvester_results" in results:
            harvester = results["harvester_results"]
            combined_data["emails"].extend(harvester.get("emails", []))
            combined_data["hosts"].extend(harvester.get("hosts", []))
            combined_data["ips"].extend(harvester.get("ips", []))
            combined_data["urls"].extend(harvester.get("urls", []))
        
        # Extract from WHOIS results
        if "whois_results" in results:
            whois = results["whois_results"]
            if "registrant" in whois:
                combined_data["company_info"] = {
                    "company_name": whois["registrant"].get("organization", ""),
                    "key_personnel": [{
                        "name": whois["registrant"].get("name", ""),
                        "email": whois["registrant"].get("email", ""),
                        "position": "Registrant"
                    }]
                }
        
        # Extract from Shodan results
        if "shodan_results" in results:
            shodan = results["shodan_results"]
            for match in shodan.get("matches", []):
                if match.get("hostname"):
                    combined_data["hosts"].append(match["hostname"])
                if match.get("ip"):
                    combined_data["ips"].append(match["ip"])
        
        return combined_data
    
    def _generate_comprehensive_report(self, results: Dict[str, Any]) -> str:
        """Generate a comprehensive OSINT report."""
        report = f"""
# Comprehensive OSINT Analysis Report
## Target: {results.get('target_name', 'Unknown')} ({results.get('target_domain', 'Unknown')})
## Generated: {results.get('analysis_timestamp', 'Unknown')}

## Executive Summary
- **Tools Used**: {', '.join(results.get('tools_used', []))}
- **Discovered People**: {len(results.get('discovered_people', []))}
- **Discovered Assets**: {len(results.get('discovered_assets', []))}

## Tool Results Summary
"""
        
        # Add tool-specific summaries
        if "harvester_results" in results:
            harvester = results["harvester_results"]
            report += f"""
### The Harvester Results
- **Emails Found**: {len(harvester.get('emails', []))}
- **Hosts Found**: {len(harvester.get('hosts', []))}
- **IPs Found**: {len(harvester.get('ips', []))}
- **Total Results**: {harvester.get('total_results', 0)}
"""
        
        if "whois_results" in results:
            whois = results["whois_results"]
            report += f"""
### WHOIS Information
- **Registrar**: {whois.get('registrar', 'Unknown')}
- **Registrant**: {whois.get('registrant', {}).get('name', 'Unknown')}
- **Creation Date**: {whois.get('creation_date', 'Unknown')}
- **Expiration Date**: {whois.get('expiration_date', 'Unknown')}
"""
        
        # Add associate profiling report
        associate_report = self.associate_profiler.generate_associate_report()
        report += f"\n{associate_report}"
        
        return report


# Export the main classes and tools
__all__ = [
    'TheHarvesterTool', 'ShodanTool', 'CensysTool', 'WhoisTool', 'DNSReconTool',
    'AssociateProfiler', 'AdvancedOSINTOrchestrator', 'DiscoveredPerson', 'DiscoveredAsset'
]
