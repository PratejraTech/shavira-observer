"""
Relationship Analysis and Network Mapping Tools

This module provides advanced relationship analysis capabilities for OSINT,
including network mapping, connection analysis, and relationship graph generation.
"""

import json
import networkx as nx
from typing import Dict, List, Any, Optional, Set, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict
import re
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.tree import Tree

console = Console()


@dataclass
class Person:
    """Represents a person in the relationship network."""
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    position: Optional[str] = None
    location: Optional[str] = None
    social_media: Dict[str, str] = field(default_factory=dict)
    relationships: List['Relationship'] = field(default_factory=list)
    confidence_score: float = 0.0
    last_updated: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def add_relationship(self, relationship: 'Relationship'):
        """Add a relationship to this person."""
        self.relationships.append(relationship)
    
    def get_relationship_strength(self, other_person: 'Person') -> float:
        """Calculate relationship strength with another person."""
        total_strength = 0.0
        count = 0
        
        for rel in self.relationships:
            if rel.related_person == other_person:
                total_strength += rel.strength
                count += 1
        
        return total_strength / count if count > 0 else 0.0


@dataclass
class Relationship:
    """Represents a relationship between two people."""
    person: Person
    related_person: Person
    relationship_type: str  # 'colleague', 'family', 'friend', 'business', 'social'
    strength: float  # 0.0 to 1.0
    context: str = ""
    evidence: List[str] = field(default_factory=list)
    discovered_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def add_evidence(self, evidence_text: str):
        """Add evidence for this relationship."""
        self.evidence.append(evidence_text)


@dataclass
class NetworkGraph:
    """Represents the complete relationship network."""
    people: Dict[str, Person] = field(default_factory=dict)
    relationships: List[Relationship] = field(default_factory=list)
    network_metrics: Dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def add_person(self, person: Person):
        """Add a person to the network."""
        self.people[person.name] = person
    
    def add_relationship(self, relationship: Relationship):
        """Add a relationship to the network."""
        self.relationships.append(relationship)
        relationship.person.add_relationship(relationship)
        relationship.related_person.add_relationship(relationship)
    
    def get_central_people(self, top_n: int = 5) -> List[Tuple[Person, float]]:
        """Get the most central people in the network."""
        # Calculate centrality metrics
        centrality_scores = {}
        
        for person_name, person in self.people.items():
            # Simple centrality: number of relationships
            centrality = len(person.relationships)
            centrality_scores[person_name] = centrality
        
        # Sort by centrality
        sorted_people = sorted(
            centrality_scores.items(), 
            key=lambda x: x[1], 
            reverse=True
        )
        
        return [(self.people[name], score) for name, score in sorted_people[:top_n]]
    
    def find_shortest_path(self, person1: str, person2: str) -> List[str]:
        """Find shortest path between two people."""
        # Create NetworkX graph
        G = nx.Graph()
        
        # Add nodes
        for person_name in self.people.keys():
            G.add_node(person_name)
        
        # Add edges
        for rel in self.relationships:
            G.add_edge(rel.person.name, rel.related_person.name)
        
        try:
            path = nx.shortest_path(G, person1, person2)
            return path
        except nx.NetworkXNoPath:
            return []
    
    def get_network_statistics(self) -> Dict[str, Any]:
        """Get comprehensive network statistics."""
        total_people = len(self.people)
        total_relationships = len(self.relationships)
        
        # Relationship type distribution
        rel_types = defaultdict(int)
        for rel in self.relationships:
            rel_types[rel.relationship_type] += 1
        
        # Average relationship strength
        avg_strength = sum(rel.strength for rel in self.relationships) / len(self.relationships) if self.relationships else 0
        
        # Network density
        max_possible_edges = total_people * (total_people - 1) / 2
        network_density = total_relationships / max_possible_edges if max_possible_edges > 0 else 0
        
        return {
            "total_people": total_people,
            "total_relationships": total_relationships,
            "relationship_types": dict(rel_types),
            "average_relationship_strength": avg_strength,
            "network_density": network_density,
            "central_people": len(self.get_central_people())
        }


class RelationshipAnalyzer:
    """Advanced relationship analysis and network mapping."""
    
    def __init__(self):
        self.network = NetworkGraph()
        self.analysis_cache = {}
    
    def analyze_relationships(self, initial_person: Person, osint_data: Dict[str, Any]) -> NetworkGraph:
        """Analyze relationships starting from initial OSINT data."""
        console.print(f"[bold cyan]🔍 Analyzing relationships for: {initial_person.name}[/bold cyan]")
        
        # Add initial person to network
        self.network.add_person(initial_person)
        
        # Extract relationship information from OSINT data
        relationships = self._extract_relationships_from_osint(initial_person, osint_data)
        
        # Add discovered people and relationships
        for rel in relationships:
            self.network.add_person(rel.related_person)
            self.network.add_relationship(rel)
        
        # Perform deeper analysis
        self._perform_deep_relationship_analysis(initial_person)
        
        # Calculate network metrics
        self.network.network_metrics = self.network.get_network_statistics()
        
        return self.network
    
    def _extract_relationships_from_osint(self, person: Person, osint_data: Dict[str, Any]) -> List[Relationship]:
        """Extract relationship information from OSINT data."""
        relationships = []
        
        # Extract from professional data
        if "professional" in osint_data:
            prof_data = osint_data["professional"]
            
            # Extract colleagues from career history
            if "career_history" in prof_data:
                for position in prof_data["career_history"]:
                    company = position.get("company", "")
                    if company:
                        # Create colleague relationship
                        colleague = Person(
                            name=f"Colleague at {company}",
                            company=company,
                            position=position.get("position", "Unknown")
                        )
                        
                        rel = Relationship(
                            person=person,
                            related_person=colleague,
                            relationship_type="colleague",
                            strength=0.7,
                            context=f"Worked together at {company}",
                            evidence=[f"Career history: {position.get('description', '')}"]
                        )
                        relationships.append(rel)
            
            # Extract business affiliations
            if "business_affiliations" in prof_data:
                for affiliation in prof_data["business_affiliations"]:
                    if affiliation.get("type") == "Company":
                        partner = Person(
                            name=f"Business Partner at {affiliation.get('organization', '')}",
                            company=affiliation.get("organization", ""),
                            position=affiliation.get("role", "Partner")
                        )
                        
                        rel = Relationship(
                            person=person,
                            related_person=partner,
                            relationship_type="business",
                            strength=0.8,
                            context=f"Business partnership at {affiliation.get('organization', '')}",
                            evidence=[f"Business affiliation: {affiliation.get('role', '')}"]
                        )
                        relationships.append(rel)
        
        # Extract from social media data
        if "social" in osint_data:
            social_data = osint_data["social"]
            
            # Extract connections from social media
            if "connections" in social_data:
                for connection in social_data["connections"]:
                    if isinstance(connection, dict):
                        friend = Person(
                            name=connection.get("name", "Unknown"),
                            social_media={"platform": connection.get("platform", "Unknown")}
                        )
                        
                        rel = Relationship(
                            person=person,
                            related_person=friend,
                            relationship_type="social",
                            strength=0.5,
                            context=f"Social media connection on {connection.get('platform', 'Unknown')}",
                            evidence=[f"Social connection: {connection.get('platform', 'Unknown')}"]
                        )
                        relationships.append(rel)
        
        return relationships
    
    def _perform_deep_relationship_analysis(self, target_person: Person):
        """Perform deeper analysis to discover additional relationships."""
        console.print("[bold blue]🔍 Performing deep relationship analysis...[/bold blue]")
        
        # Analyze each discovered person for additional connections
        for person_name, person in list(self.network.people.items()):
            if person_name != target_person.name:
                self._analyze_person_connections(person)
    
    def _analyze_person_connections(self, person: Person):
        """Analyze connections for a specific person."""
        # Simulate finding additional connections
        # In a real implementation, this would use additional OSINT tools
        
        # Find potential family connections
        if person.company:
            # Look for people with same last name at same company
            family_member = Person(
                name=f"Family member of {person.name}",
                company=person.company,
                position="Family"
            )
            
            rel = Relationship(
                person=person,
                related_person=family_member,
                relationship_type="family",
                strength=0.9,
                context=f"Potential family connection at {person.company}",
                evidence=["Same company, potential family relationship"]
            )
            
            if family_member.name not in self.network.people:
                self.network.add_person(family_member)
            self.network.add_relationship(rel)
    
    def generate_relationship_report(self, network: NetworkGraph) -> str:
        """Generate a comprehensive relationship report."""
        report = f"""
# Relationship Network Analysis Report
## Generated: {network.created_at}

## Network Overview
- **Total People**: {network.network_metrics.get('total_people', 0)}
- **Total Relationships**: {network.network_metrics.get('total_relationships', 0)}
- **Network Density**: {network.network_metrics.get('network_density', 0):.2f}
- **Average Relationship Strength**: {network.network_metrics.get('average_relationship_strength', 0):.2f}

## Relationship Types
"""
        
        for rel_type, count in network.network_metrics.get('relationship_types', {}).items():
            report += f"- **{rel_type.title()}**: {count} relationships\n"
        
        report += "\n## Central People in Network\n"
        
        central_people = network.get_central_people()
        for person, centrality in central_people:
            report += f"- **{person.name}**: {centrality} connections\n"
            if person.company:
                report += f"  - Company: {person.company}\n"
            if person.position:
                report += f"  - Position: {person.position}\n"
        
        report += "\n## Detailed Relationships\n"
        
        for rel in network.relationships:
            report += f"\n### {rel.person.name} ↔ {rel.related_person.name}\n"
            report += f"- **Type**: {rel.relationship_type.title()}\n"
            report += f"- **Strength**: {rel.strength:.2f}\n"
            report += f"- **Context**: {rel.context}\n"
            if rel.evidence:
                report += f"- **Evidence**: {', '.join(rel.evidence)}\n"
        
        return report
    
    def visualize_network(self, network: NetworkGraph) -> str:
        """Generate a text-based network visualization."""
        console.print("[bold green]📊 Network Visualization[/bold green]")
        
        # Create a tree structure
        tree = Tree("🌐 Relationship Network")
        
        # Group people by relationship type
        rel_groups = defaultdict(list)
        for rel in network.relationships:
            rel_groups[rel.relationship_type].append(rel)
        
        for rel_type, relationships in rel_groups.items():
            rel_branch = tree.add(f"🔗 {rel_type.title()} ({len(relationships)})")
            
            for rel in relationships[:5]:  # Show top 5 relationships
                rel_branch.add(f"{rel.person.name} ↔ {rel.related_person.name} (strength: {rel.strength:.2f})")
        
        console.print(tree)
        
        return str(tree)
    
    def export_network_data(self, network: NetworkGraph, format: str = "json") -> str:
        """Export network data in various formats."""
        if format == "json":
            data = {
                "people": {
                    name: {
                        "name": person.name,
                        "email": person.email,
                        "company": person.company,
                        "position": person.position,
                        "location": person.location,
                        "social_media": person.social_media,
                        "confidence_score": person.confidence_score
                    }
                    for name, person in network.people.items()
                },
                "relationships": [
                    {
                        "person1": rel.person.name,
                        "person2": rel.related_person.name,
                        "type": rel.relationship_type,
                        "strength": rel.strength,
                        "context": rel.context,
                        "evidence": rel.evidence
                    }
                    for rel in network.relationships
                ],
                "network_metrics": network.network_metrics,
                "created_at": network.created_at
            }
            return json.dumps(data, indent=2, ensure_ascii=False)
        
        elif format == "graphml":
            # Create NetworkX graph
            G = nx.Graph()
            
            # Add nodes
            for person_name, person in network.people.items():
                G.add_node(person_name, 
                          company=person.company,
                          position=person.position,
                          email=person.email)
            
            # Add edges
            for rel in network.relationships:
                G.add_edge(rel.person.name, rel.related_person.name,
                          relationship_type=rel.relationship_type,
                          strength=rel.strength)
            
            # Export as GraphML
            return nx.write_graphml(G, "network.graphml")
        
        else:
            return str(network)


class EnhancedOSINTAnalyzer:
    """Enhanced OSINT analyzer with relationship mapping capabilities."""
    
    def __init__(self):
        self.relationship_analyzer = RelationshipAnalyzer()
        self.network_graphs = {}
    
    def build_comprehensive_profile(self, target_name: str, osint_data: Dict[str, Any]) -> Dict[str, Any]:
        """Build a comprehensive profile with relationship mapping."""
        console.print(f"[bold cyan]🔍 Building comprehensive profile for: {target_name}[/bold cyan]")
        
        # Create initial person object
        target_person = Person(
            name=target_name,
            email=osint_data.get("email"),
            company=osint_data.get("company"),
            position=osint_data.get("position"),
            location=osint_data.get("location"),
            confidence_score=osint_data.get("confidence_score", 0.0)
        )
        
        # Analyze relationships
        network = self.relationship_analyzer.analyze_relationships(target_person, osint_data)
        
        # Generate reports
        relationship_report = self.relationship_analyzer.generate_relationship_report(network)
        network_visualization = self.relationship_analyzer.visualize_network(network)
        
        # Export network data
        network_json = self.relationship_analyzer.export_network_data(network, "json")
        
        return {
            "target_person": target_person,
            "network": network,
            "relationship_report": relationship_report,
            "network_visualization": network_visualization,
            "network_data": network_json,
            "analysis_timestamp": datetime.now().isoformat()
        }
    
    def find_connection_paths(self, person1: str, person2: str, network: NetworkGraph) -> List[str]:
        """Find connection paths between two people."""
        return network.find_shortest_path(person1, person2)
    
    def identify_influence_clusters(self, network: NetworkGraph) -> Dict[str, List[str]]:
        """Identify clusters of influence in the network."""
        clusters = defaultdict(list)
        
        # Group people by company
        for person_name, person in network.people.items():
            if person.company:
                clusters[person.company].append(person_name)
        
        return dict(clusters)
    
    def analyze_network_security_implications(self, network: NetworkGraph) -> Dict[str, Any]:
        """Analyze security implications of the relationship network."""
        security_analysis = {
            "high_risk_connections": [],
            "potential_attack_vectors": [],
            "information_flow_risks": [],
            "recommendations": []
        }
        
        # Identify high-risk relationship types
        for rel in network.relationships:
            if rel.relationship_type in ["family", "business"] and rel.strength > 0.8:
                security_analysis["high_risk_connections"].append({
                    "person1": rel.person.name,
                    "person2": rel.related_person.name,
                    "type": rel.relationship_type,
                    "strength": rel.strength,
                    "risk_level": "High"
                })
        
        # Generate recommendations
        if security_analysis["high_risk_connections"]:
            security_analysis["recommendations"].append(
                "Monitor high-strength family and business relationships for potential security risks"
            )
        
        return security_analysis


# Export the main classes
__all__ = ['Person', 'Relationship', 'NetworkGraph', 'RelationshipAnalyzer', 'EnhancedOSINTAnalyzer']
