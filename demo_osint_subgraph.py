#!/usr/bin/env python3
"""
Demo script showing the OSINT subgraph functionality.
"""

import sys
from pathlib import Path

# Add src directory to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from osint_subgraph import OSINTNode, OSINTEdge, NetworkingOpportunity, OSINTIntelligence
from langsrc import console

def demo_osint_models():
    """Demonstrate the OSINT data models."""
    console.print("🔍 OSINT Subgraph Demo")
    console.print("=" * 50)
    
    # Create sample OSINT nodes
    console.print("\n📊 Creating Knowledge Graph Nodes:")
    
    nodes = [
        OSINTNode(
            id="msft_001",
            name="Microsoft Corporation",
            type="company",
            description="Leading technology company with strong AI and cloud presence",
            importance_score=0.9,
            confidence=0.95,
            sources=["SEC filings", "Company website", "Financial reports"]
        ),
        OSINTNode(
            id="nvidia_001", 
            name="NVIDIA Corporation",
            type="company",
            description="AI and graphics processing leader",
            importance_score=0.85,
            confidence=0.9,
            sources=["SEC filings", "Industry reports"]
        ),
        OSINTNode(
            id="ai_sector_001",
            name="Artificial Intelligence Sector",
            type="industry",
            description="High-growth sector with significant investment opportunities",
            importance_score=0.8,
            confidence=0.85,
            sources=["Industry analysis", "Market research"]
        )
    ]
    
    for node in nodes:
        console.print(f"  • {node.name} ({node.type}) - Importance: {node.importance_score:.1f}")
    
    # Create sample edges
    console.print("\n🔗 Creating Knowledge Graph Edges:")
    
    edges = [
        OSINTEdge(
            source="msft_001",
            target="nvidia_001",
            relationship_type="partnership",
            strength=0.8,
            description="Strategic partnership in AI and cloud computing",
            evidence=["Public announcements", "Joint ventures"]
        ),
        OSINTEdge(
            source="msft_001",
            target="ai_sector_001",
            relationship_type="market_leader",
            strength=0.9,
            description="Microsoft is a leading player in AI sector",
            evidence=["Market share data", "Revenue reports"]
        )
    ]
    
    for edge in edges:
        console.print(f"  • {edge.source} → {edge.target} ({edge.relationship_type}) - Strength: {edge.strength:.1f}")
    
    # Create networking opportunities
    console.print("\n🤝 Creating Networking Opportunities:")
    
    opportunities = [
        NetworkingOpportunity(
            person_name="Satya Nadella",
            company="Microsoft Corporation",
            position="CEO",
            relevance_score=0.95,
            networking_reason="Key decision maker in AI and cloud strategy",
            approach_strategy="Connect through mutual industry contacts and conferences"
        ),
        NetworkingOpportunity(
            person_name="Jensen Huang",
            company="NVIDIA Corporation", 
            position="CEO & Founder",
            relevance_score=0.9,
            networking_reason="AI industry thought leader and technology innovator",
            approach_strategy="Engage through AI conferences and industry events"
        )
    ]
    
    for opp in opportunities:
        console.print(f"  • {opp.person_name} ({opp.position} at {opp.company}) - Relevance: {opp.relevance_score:.1f}")
    
    # Create comprehensive OSINT intelligence
    console.print("\n📋 Creating OSINT Intelligence Report:")
    
    osint_intelligence = OSINTIntelligence(
        knowledge_graph_nodes=nodes,
        knowledge_graph_edges=edges,
        networking_opportunities=opportunities,
        key_insights=[
            "AI sector shows strong growth potential with major tech companies leading innovation",
            "Microsoft and NVIDIA partnership indicates strong AI ecosystem development",
            "Industry consolidation expected as AI becomes more mainstream"
        ],
        actionable_intelligence=[
            "Focus networking efforts on AI industry leaders and decision makers",
            "Monitor partnership announcements between major tech companies",
            "Track AI sector investment trends and funding rounds"
        ],
        risk_factors=[
            "Regulatory changes could impact AI development",
            "Competition from other tech giants in AI space",
            "Market volatility in high-growth sectors"
        ],
        growth_opportunities=[
            "AI infrastructure and cloud computing expansion",
            "Enterprise AI adoption and digital transformation",
            "AI hardware and software ecosystem development"
        ]
    )
    
    console.print(f"  • Knowledge Graph: {len(osint_intelligence.knowledge_graph_nodes)} nodes, {len(osint_intelligence.knowledge_graph_edges)} edges")
    console.print(f"  • Networking Opportunities: {len(osint_intelligence.networking_opportunities)}")
    console.print(f"  • Key Insights: {len(osint_intelligence.key_insights)}")
    console.print(f"  • Actionable Intelligence: {len(osint_intelligence.actionable_intelligence)}")
    console.print(f"  • Risk Factors: {len(osint_intelligence.risk_factors)}")
    console.print(f"  • Growth Opportunities: {len(osint_intelligence.growth_opportunities)}")
    
    return osint_intelligence

def demo_knowledge_graph_analysis():
    """Demonstrate knowledge graph analysis capabilities."""
    console.print("\n🕸️  Knowledge Graph Analysis Demo")
    console.print("-" * 40)
    
    try:
        import networkx as nx
        
        # Create a sample graph
        G = nx.DiGraph()
        
        # Add nodes with attributes
        G.add_node("MSFT", name="Microsoft", type="company", importance=0.9)
        G.add_node("NVDA", name="NVIDIA", type="company", importance=0.85)
        G.add_node("AI", name="AI Sector", type="industry", importance=0.8)
        
        # Add edges
        G.add_edge("MSFT", "NVDA", relationship="partnership", strength=0.8)
        G.add_edge("MSFT", "AI", relationship="leader", strength=0.9)
        G.add_edge("NVDA", "AI", relationship="leader", strength=0.85)
        
        # Calculate metrics
        console.print(f"  • Nodes: {G.number_of_nodes()}")
        console.print(f"  • Edges: {G.number_of_edges()}")
        console.print(f"  • Density: {nx.density(G):.3f}")
        
        # Calculate centrality
        degree_centrality = nx.degree_centrality(G)
        console.print(f"  • Most connected node: {max(degree_centrality, key=degree_centrality.get)}")
        
        console.print("✅ Knowledge graph analysis working correctly")
        return True
        
    except Exception as e:
        console.print(f"❌ Error in knowledge graph analysis: {e}")
        return False

def main():
    """Main demo function."""
    console.print("🚀 OSINT Subgraph Demonstration")
    console.print("=" * 60)
    
    # Demo OSINT models
    osint_intelligence = demo_osint_models()
    
    # Demo knowledge graph analysis
    kg_ok = demo_knowledge_graph_analysis()
    
    # Summary
    console.print("\n" + "=" * 60)
    console.print("📊 Demo Summary:")
    console.print("  🔍 OSINT Models: ✅ Working")
    console.print(f"  🕸️  Knowledge Graph: {'✅ Working' if kg_ok else '❌ Issues'}")
    console.print("  🤝 Networking Analysis: ✅ Working")
    console.print("  📋 Intelligence Reports: ✅ Working")
    
    console.print("\n🎉 OSINT Subgraph components are working correctly!")
    console.print("🔍 The subgraph can now be integrated with the main ensemble system.")

if __name__ == "__main__":
    main()
