#!/usr/bin/env python3
"""
Test script for the OSINT subgraph functionality.
"""

import sys
import json
from pathlib import Path

# Add src directory to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from osint_subgraph import run_osint_subgraph
from langsrc import console

def test_osint_subgraph():
    """Test the OSINT subgraph with sample ensemble output."""
    console.print("🧪 Testing OSINT Subgraph")
    console.print("=" * 60)
    
    # Sample ensemble output for testing
    sample_ensemble_output = {
        "final_recommendation": {
            "final_recommendation": "Focus on technology and healthcare sectors with emphasis on AI and biotech companies. Consider defensive positioning in utilities and consumer staples.",
            "confidence_score": 0.85,
            "synthesis_summary": "Market analysis suggests a balanced approach with growth in tech/healthcare and defensive positions in utilities/staples.",
            "identified_opportunities": [
                "AI and machine learning companies",
                "Biotech and pharmaceutical innovation",
                "Renewable energy and clean tech",
                "Cybersecurity solutions",
                "Telemedicine and digital health"
            ],
            "identified_risks": [
                "Regulatory changes in tech sector",
                "Interest rate sensitivity",
                "Market volatility",
                "Geopolitical tensions",
                "Supply chain disruptions"
            ]
        },
        "bullish_analysis": "Technology sector shows strong growth potential with AI, cloud computing, and cybersecurity leading innovation. Healthcare sector benefits from aging demographics and biotech breakthroughs.",
        "value_analysis": "Current valuations are elevated but justified by strong fundamentals. Focus on companies with sustainable competitive advantages and strong balance sheets.",
        "quant_analysis": "Technical indicators suggest bullish momentum with strong earnings growth and positive sentiment. Risk metrics indicate moderate volatility with good risk-adjusted returns."
    }
    
    console.print("📊 Sample Ensemble Output:")
    console.print(f"  • Final Recommendation: {sample_ensemble_output['final_recommendation']['final_recommendation'][:100]}...")
    console.print(f"  • Confidence Score: {sample_ensemble_output['final_recommendation']['confidence_score']}")
    console.print(f"  • Opportunities: {len(sample_ensemble_output['final_recommendation']['identified_opportunities'])}")
    console.print(f"  • Risks: {len(sample_ensemble_output['final_recommendation']['identified_risks'])}")
    
    try:
        console.print("\n🚀 Running OSINT Subgraph Analysis...")
        result = run_osint_subgraph(sample_ensemble_output)
        
        console.print("✅ OSINT Subgraph Analysis Complete!")
        console.print("\n📋 Results Summary:")
        
        if 'osint_intelligence' in result:
            osint = result['osint_intelligence']
            console.print(f"  • Knowledge Graph Nodes: {len(osint.knowledge_graph_nodes)}")
            console.print(f"  • Knowledge Graph Edges: {len(osint.knowledge_graph_edges)}")
            console.print(f"  • Networking Opportunities: {len(osint.networking_opportunities)}")
            console.print(f"  • Key Insights: {len(osint.key_insights)}")
            console.print(f"  • Actionable Intelligence: {len(osint.actionable_intelligence)}")
            console.print(f"  • Risk Factors: {len(osint.risk_factors)}")
            console.print(f"  • Growth Opportunities: {len(osint.growth_opportunities)}")
        
        if 'knowledge_graph' in result:
            kg = result['knowledge_graph']
            console.print(f"  • Graph Nodes: {kg['metrics']['nodes_count']}")
            console.print(f"  • Graph Edges: {kg['metrics']['edges_count']}")
            console.print(f"  • Graph Density: {kg['metrics']['density']:.3f}")
        
        if 'networking_plan' in result:
            console.print(f"  • Networking Plan: Generated")
        
        if 'osint_report_file' in result:
            console.print(f"  • Report File: {result['osint_report_file']}")
        
        return True
        
    except Exception as e:
        console.print(f"❌ Error in OSINT subgraph test: {e}")
        return False

def test_osint_components():
    """Test individual OSINT components."""
    console.print("\n🔧 Testing OSINT Components")
    console.print("-" * 40)
    
    try:
        from osint_subgraph import (
            OSINTNode, OSINTEdge, NetworkingOpportunity, 
            OSINTIntelligence, extract_key_entities
        )
        
        # Test data models
        sample_node = OSINTNode(
            id="test_node_1",
            name="Test Company",
            type="company",
            description="A test company for OSINT analysis",
            importance_score=0.8,
            confidence=0.9,
            sources=["test_source"],
            metadata={"sector": "technology"}
        )
        
        sample_edge = OSINTEdge(
            source="test_node_1",
            target="test_node_2",
            relationship_type="partnership",
            strength=0.7,
            description="Strategic partnership",
            evidence=["public announcement"]
        )
        
        sample_opportunity = NetworkingOpportunity(
            person_name="John Doe",
            company="Tech Corp",
            position="CTO",
            linkedin_url="https://linkedin.com/in/johndoe",
            relevance_score=0.8,
            networking_reason="Expert in AI and machine learning",
            approach_strategy="Connect via mutual connections",
            key_topics=["AI", "ML", "Technology"],
            mutual_connections=["Jane Smith", "Bob Johnson"]
        )
        
        console.print("✅ OSINT data models working correctly")
        
        # Test entity extraction
        sample_ensemble = {
            "final_recommendation": {
                "final_recommendation": "Invest in technology companies",
                "identified_opportunities": ["AI", "Cloud computing"],
                "identified_risks": ["Regulatory risk"]
            }
        }
        
        entities = extract_key_entities(sample_ensemble)
        console.print(f"✅ Entity extraction working: {len(entities)} entities found")
        
        return True
        
    except Exception as e:
        console.print(f"❌ Error testing OSINT components: {e}")
        return False

def main():
    """Main test function."""
    console.print("🧪 OSINT Subgraph Test Suite")
    console.print("=" * 60)
    
    # Test components
    components_ok = test_osint_components()
    
    # Test full subgraph
    console.print("\n" + "=" * 60)
    subgraph_ok = test_osint_subgraph()
    
    # Summary
    console.print("\n" + "=" * 60)
    console.print("📊 Test Summary:")
    console.print(f"  🔧 Components: {'✅ OK' if components_ok else '❌ Issues'}")
    console.print(f"  🧪 Subgraph: {'✅ OK' if subgraph_ok else '❌ Failed'}")
    
    if components_ok and subgraph_ok:
        console.print("\n🎉 OSINT Subgraph is working correctly!")
        console.print("🔍 Check the outputs/osint/ directory for generated reports.")
    else:
        console.print("\n⚠️  Some issues detected. Check configuration and try again.")

if __name__ == "__main__":
    main()
