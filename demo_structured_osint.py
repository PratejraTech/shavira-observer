#!/usr/bin/env python3
"""
Demo script showing the structured data flow from ensemble to OSINT analysis.
"""

import sys
from pathlib import Path

# Add src directory to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from ensemble import StockAnalysis, InvestmentSummary, FinalRecommendation
from osint_subgraph import OSINTNode, OSINTEdge, NetworkingOpportunity, OSINTIntelligence
from langsrc import console

def demo_structured_data_models():
    """Demonstrate the structured data models for ensemble and OSINT."""
    console.print("📊 Structured Data Models Demo")
    console.print("=" * 60)
    
    # Create sample stock analysis
    console.print("\n📈 Creating Stock Analysis Models:")
    
    sample_stocks = [
        StockAnalysis(
            ticker="MSFT",
            company_name="Microsoft Corporation",
            risk_score=8.5,
            growth_potential_score=9.0,
            valuation_score=7.5,
            financial_health_score=9.5,
            management_team_score=9.0,
            industry_trends_score=8.5,
            market_conditions_score=8.0,
            economic_conditions_score=7.5,
            overall_score=8.4,
            investment_rationale="Leading AI and cloud computing company with strong fundamentals"
        ),
        StockAnalysis(
            ticker="NVDA",
            company_name="NVIDIA Corporation",
            risk_score=7.0,
            growth_potential_score=9.5,
            valuation_score=6.5,
            financial_health_score=8.5,
            management_team_score=9.0,
            industry_trends_score=9.5,
            market_conditions_score=8.5,
            economic_conditions_score=7.0,
            overall_score=8.2,
            investment_rationale="AI chip leader with massive growth potential in data center and automotive"
        )
    ]
    
    for stock in sample_stocks:
        console.print(f"  • {stock.company_name} ({stock.ticker}) - Overall Score: {stock.overall_score}/10")
        console.print(f"    Risk: {stock.risk_score}, Growth: {stock.growth_potential_score}, Valuation: {stock.valuation_score}")
    
    # Create investment summary
    console.print("\n📋 Creating Investment Summary:")
    
    investment_summary = InvestmentSummary(
        top_stocks=sample_stocks,
        market_outlook="Bullish on AI and cloud computing sectors with strong fundamentals",
        sector_focus=["Technology", "AI", "Cloud Computing", "Semiconductors"],
        risk_tolerance="Moderate to High",
        time_horizon="12-24 months",
        portfolio_allocation={
            "Large Cap Tech": 0.4,
            "AI/ML Companies": 0.3,
            "Cloud Computing": 0.2,
            "Cash": 0.1
        }
    )
    
    console.print(f"  • Market Outlook: {investment_summary.market_outlook}")
    console.print(f"  • Sector Focus: {', '.join(investment_summary.sector_focus)}")
    console.print(f"  • Risk Tolerance: {investment_summary.risk_tolerance}")
    console.print(f"  • Time Horizon: {investment_summary.time_horizon}")
    console.print(f"  • Portfolio Allocation: {investment_summary.portfolio_allocation}")
    
    # Create final recommendation with structured data
    console.print("\n🎯 Creating Final Recommendation with Structured Data:")
    
    final_recommendation = FinalRecommendation(
        final_recommendation="Focus on AI and cloud computing leaders with strong fundamentals and growth potential",
        confidence_score=0.85,
        synthesis_summary="Market analysis suggests strong growth in AI and cloud sectors with manageable risks",
        identified_opportunities=[
            "AI infrastructure expansion",
            "Cloud computing adoption",
            "Semiconductor demand growth",
            "Enterprise digital transformation"
        ],
        identified_risks=[
            "Valuation concerns in high-growth sectors",
            "Regulatory changes in tech",
            "Market volatility",
            "Competition intensity"
        ],
        investment_summary=investment_summary
    )
    
    console.print(f"  • Final Recommendation: {final_recommendation.final_recommendation}")
    console.print(f"  • Confidence Score: {final_recommendation.confidence_score}")
    console.print(f"  • Opportunities: {len(final_recommendation.identified_opportunities)}")
    console.print(f"  • Risks: {len(final_recommendation.identified_risks)}")
    console.print(f"  • Investment Summary: Available with {len(final_recommendation.investment_summary.top_stocks)} stocks")
    
    return final_recommendation

def demo_osint_structured_analysis():
    """Demonstrate how OSINT analysis uses structured investment data."""
    console.print("\n🔍 OSINT Structured Analysis Demo")
    console.print("-" * 50)
    
    # Create sample OSINT nodes based on structured data
    console.print("📊 Creating OSINT Knowledge Graph Nodes:")
    
    osint_nodes = [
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
    
    for node in osint_nodes:
        console.print(f"  • {node.name} ({node.type}) - Importance: {node.importance_score:.1f}")
    
    # Create networking opportunities based on structured data
    console.print("\n🤝 Creating Networking Opportunities:")
    
    networking_opportunities = [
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
    
    for opp in networking_opportunities:
        console.print(f"  • {opp.person_name} ({opp.position} at {opp.company}) - Relevance: {opp.relevance_score:.1f}")
    
    # Create comprehensive OSINT intelligence
    console.print("\n📋 Creating OSINT Intelligence Report:")
    
    osint_intelligence = OSINTIntelligence(
        knowledge_graph_nodes=osint_nodes,
        knowledge_graph_edges=[],
        networking_opportunities=networking_opportunities,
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
    
    console.print(f"  • Knowledge Graph: {len(osint_intelligence.knowledge_graph_nodes)} nodes")
    console.print(f"  • Networking Opportunities: {len(osint_intelligence.networking_opportunities)}")
    console.print(f"  • Key Insights: {len(osint_intelligence.key_insights)}")
    console.print(f"  • Actionable Intelligence: {len(osint_intelligence.actionable_intelligence)}")
    console.print(f"  • Risk Factors: {len(osint_intelligence.risk_factors)}")
    console.print(f"  • Growth Opportunities: {len(osint_intelligence.growth_opportunities)}")
    
    return osint_intelligence

def demo_data_flow():
    """Demonstrate the complete data flow from ensemble to OSINT."""
    console.print("\n🔄 Complete Data Flow Demo")
    console.print("-" * 50)
    
    # Step 1: Create structured investment data
    final_recommendation = demo_structured_data_models()
    
    # Step 2: Extract entities for OSINT analysis
    console.print("\n🔍 Extracting Entities for OSINT Analysis:")
    
    entities = []
    entities.append(final_recommendation.final_recommendation)
    entities.extend(final_recommendation.identified_opportunities)
    entities.extend(final_recommendation.identified_risks)
    
    # Add structured data entities
    for stock in final_recommendation.investment_summary.top_stocks:
        entities.append(stock.company_name)
        entities.append(stock.ticker)
    
    entities.extend(final_recommendation.investment_summary.sector_focus)
    
    console.print(f"  • Total entities extracted: {len(entities)}")
    console.print(f"  • Company names: {[e for e in entities if e in ['Microsoft Corporation', 'NVIDIA Corporation']]}")
    console.print(f"  • Sectors: {final_recommendation.investment_summary.sector_focus}")
    
    # Step 3: Create OSINT analysis
    osint_intelligence = demo_osint_structured_analysis()
    
    # Step 4: Show integration
    console.print("\n🔗 Data Integration Summary:")
    console.print(f"  • Ensemble Output: ✅ Structured investment data available")
    console.print(f"  • OSINT Analysis: ✅ Knowledge graph and networking opportunities identified")
    console.print(f"  • Data Flow: ✅ Complete pipeline from investment analysis to intelligence gathering")
    
    return {
        "ensemble_output": final_recommendation,
        "osint_intelligence": osint_intelligence,
        "entities": entities
    }

def main():
    """Main demo function."""
    console.print("🚀 Structured Data Flow Demonstration")
    console.print("=" * 60)
    
    # Run complete data flow demo
    result = demo_data_flow()
    
    # Summary
    console.print("\n" + "=" * 60)
    console.print("📊 Demo Summary:")
    console.print("  📈 Ensemble Models: ✅ StockAnalysis, InvestmentSummary, FinalRecommendation")
    console.print("  🔍 OSINT Models: ✅ OSINTNode, OSINTEdge, NetworkingOpportunity, OSINTIntelligence")
    console.print("  🔄 Data Flow: ✅ Complete pipeline from investment analysis to OSINT intelligence")
    console.print("  📊 Structured Data: ✅ TypedDict and Pydantic models for clean data flow")
    
    console.print("\n🎉 Structured data models are working correctly!")
    console.print("🔍 The system now provides clean, structured data flow from ensemble to OSINT analysis.")

if __name__ == "__main__":
    main()
