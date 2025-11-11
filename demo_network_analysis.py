#!/usr/bin/env python3
"""
Comprehensive Network Analysis Demo

This script demonstrates the complete pipeline from investment analysis
to network extraction, OSINT analysis, and deep research using structured data.
"""

import sys
from pathlib import Path

# Add src directory to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from ensemble import StockAnalysis, InvestmentSummary, FinalRecommendation
from network_extractor import NetworkExtractor
from researcher_agent import ResearcherDeepAgent
from network_schema import PersonProfile, CompanyProfile, NetworkAnalysis
from langsrc import console

def demo_network_analysis_pipeline():
    """Demonstrate the complete network analysis pipeline."""
    console.print("🚀 Network Analysis Pipeline Demo")
    console.print("=" * 60)
    
    # Step 1: Create sample investment data
    console.print("\n📈 Step 1: Creating Sample Investment Data")
    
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
    
    console.print(f"✅ Created investment summary with {len(sample_stocks)} stocks")
    console.print(f"  • Market Outlook: {investment_summary.market_outlook}")
    console.print(f"  • Sector Focus: {', '.join(investment_summary.sector_focus)}")
    
    # Step 2: Network Extraction
    console.print("\n🔍 Step 2: Network Extraction from Investment Data")
    
    try:
        network_extractor = NetworkExtractor()
        
        # Extract people search terms
        people_queries = network_extractor.extract_people_from_investment_data(investment_summary)
        console.print(f"📊 Extracted {len(people_queries)} people search terms")
        
        # Demonstrate network extraction (simplified for demo)
        console.print("🔍 Network extraction would search for:")
        for i, query in enumerate(people_queries[:5]):  # Show first 5
            console.print(f"  {i+1}. {query}")
        
        # Create sample network analysis (simulated)
        console.print("\n📊 Creating Sample Network Analysis")
        
        # Sample person profiles
        sample_people = [
            PersonProfile(
                id="person_1",
                name="Satya Nadella",
                current_role=None,  # Would be populated from search
                professional_history=[],
                education=[],
                skills=[],
                social_profiles=[],
                relevance_score=0.95,
                networking_priority="high",
                research_notes=["Microsoft CEO", "AI and cloud strategy leader"],
                opportunities=["Direct access to Microsoft strategy", "AI industry insights"],
                data_sources=["LinkedIn", "Company website", "News articles"]
            ),
            PersonProfile(
                id="person_2", 
                name="Jensen Huang",
                current_role=None,
                professional_history=[],
                education=[],
                skills=[],
                social_profiles=[],
                relevance_score=0.9,
                networking_priority="high",
                research_notes=["NVIDIA CEO", "AI hardware pioneer"],
                opportunities=["AI chip industry insights", "Data center trends"],
                data_sources=["LinkedIn", "Company website", "Industry reports"]
            )
        ]
        
        # Sample company profiles
        sample_companies = [
            CompanyProfile(
                id="company_1",
                name="Microsoft Corporation",
                ticker="MSFT",
                industry="Technology",
                size="large",
                headquarters="Redmond, WA",
                website="https://microsoft.com",
                description="Leading technology company",
                executives=["person_1"],
                board_members=[],
                key_employees=[],
                influence_score=0.95,
                strategic_importance=0.9,
                data_sources=["Company website", "SEC filings", "LinkedIn"]
            ),
            CompanyProfile(
                id="company_2",
                name="NVIDIA Corporation",
                ticker="NVDA", 
                industry="Semiconductors",
                size="large",
                headquarters="Santa Clara, CA",
                website="https://nvidia.com",
                description="AI and graphics processing leader",
                executives=["person_2"],
                board_members=[],
                key_employees=[],
                influence_score=0.9,
                strategic_importance=0.85,
                data_sources=["Company website", "SEC filings", "LinkedIn"]
            )
        ]
        
        # Create network analysis
        network_analysis = NetworkAnalysis(
            analysis_id="demo_network_analysis",
            people_profiles=sample_people,
            company_profiles=sample_companies,
            networking_opportunities=[],
            total_people=len(sample_people),
            total_companies=len(sample_companies),
            key_influencers=[p.id for p in sample_people if p.influence_score > 0.8],
            strategic_connections=[p.id for p in sample_people if p.relevance_score > 0.8],
            research_priorities=[
                "Deep dive into key influencer backgrounds",
                "Map mutual connections between target people",
                "Research company partnership opportunities"
            ],
            follow_up_actions=[
                "Connect with high-priority networking opportunities",
                "Research mutual connections for warm introductions",
                "Monitor company news and executive changes"
            ]
        )
        
        console.print(f"✅ Network Analysis Complete:")
        console.print(f"  • People Profiles: {len(sample_people)}")
        console.print(f"  • Company Profiles: {len(sample_companies)}")
        console.print(f"  • Key Influencers: {len(network_analysis.key_influencers)}")
        console.print(f"  • Strategic Connections: {len(network_analysis.strategic_connections)}")
        
    except Exception as e:
        console.print(f"❌ Error in network extraction: {e}")
        return None
    
    # Step 3: Researcher Deep Agent
    console.print("\n🤖 Step 3: Researcher Deep Agent Analysis")
    
    try:
        researcher_agent = ResearcherDeepAgent("researcher_001")
        
        # Create research context
        research_context = researcher_agent.create_research_context(network_analysis, "investment_intelligence")
        
        console.print(f"📋 Research Context Created:")
        console.print(f"  • Agent ID: {research_context.agent_id}")
        console.print(f"  • Focus Area: {research_context.focus_area}")
        console.print(f"  • Target People: {len(research_context.target_people)}")
        console.print(f"  • Target Companies: {len(research_context.target_companies)}")
        console.print(f"  • Research Depth: {research_context.research_depth}")
        console.print(f"  • Timeline: {research_context.timeline}")
        
        # Demonstrate research capabilities
        console.print("\n🔍 Research Capabilities:")
        console.print("  • Deep person research with Tavily search")
        console.print("  • Company intelligence gathering")
        console.print("  • Networking opportunity analysis")
        console.print("  • Partnership opportunity identification")
        console.print("  • Risk assessment and mitigation")
        
        # Show research objectives
        console.print("\n🎯 Research Objectives:")
        for i, objective in enumerate(research_context.research_objectives, 1):
            console.print(f"  {i}. {objective}")
        
        # Show success criteria
        console.print("\n✅ Success Criteria:")
        for i, criteria in enumerate(research_context.success_criteria, 1):
            console.print(f"  {i}. {criteria}")
        
    except Exception as e:
        console.print(f"❌ Error in researcher agent: {e}")
        return None
    
    # Step 4: Data Flow Summary
    console.print("\n📊 Step 4: Data Flow Summary")
    console.print("-" * 40)
    
    console.print("🔄 Complete Data Flow:")
    console.print("  1. Investment Analysis → Structured Investment Data")
    console.print("  2. Network Extraction → People & Company Profiles")
    console.print("  3. OSINT Analysis → Knowledge Graph")
    console.print("  4. Researcher Agent → Deep Intelligence")
    console.print("  5. Structured Reports → Actionable Intelligence")
    
    console.print("\n📋 Data Schemas:")
    console.print("  • StockAnalysis: Individual stock analysis with scoring")
    console.print("  • InvestmentSummary: Comprehensive investment summary")
    console.print("  • PersonProfile: Complete person profile with networking data")
    console.print("  • CompanyProfile: Company profile with key people")
    console.print("  • NetworkAnalysis: Complete network analysis results")
    console.print("  • ResearcherAgentContext: Research context for deep agents")
    
    console.print("\n🔧 Integration Points:")
    console.print("  • Tavily Search: Direct people and company research")
    console.print("  • LinkedIn Data: Professional networking information")
    console.print("  • Social Media: Comprehensive digital footprint")
    console.print("  • LangSmith: Complete tracing and monitoring")
    console.print("  • Structured Storage: JSON reports for researcher agents")
    
    return {
        "investment_summary": investment_summary,
        "network_analysis": network_analysis,
        "research_context": research_context
    }

def main():
    """Main demo function."""
    console.print("🌐 Comprehensive Network Analysis Demo")
    console.print("=" * 60)
    
    try:
        # Run complete pipeline demo
        result = demo_network_analysis_pipeline()
        
        if result:
            console.print("\n" + "=" * 60)
            console.print("🎉 Network Analysis Pipeline Demo Complete!")
            console.print("\n📊 Key Features Demonstrated:")
            console.print("  ✅ Structured Investment Data Models")
            console.print("  ✅ Network Extraction with Tavily Search")
            console.print("  ✅ LinkedIn and Social Media Integration")
            console.print("  ✅ Researcher Deep Agent Capabilities")
            console.print("  ✅ Comprehensive Data Schemas")
            console.print("  ✅ LangSmith Tracing and Monitoring")
            console.print("  ✅ Structured Report Generation")
            
            console.print("\n🚀 Next Steps:")
            console.print("  1. Run full ensemble analysis with network extraction")
            console.print("  2. Execute researcher deep agent missions")
            console.print("  3. Generate comprehensive intelligence reports")
            console.print("  4. Implement networking strategies")
            
        else:
            console.print("❌ Demo failed - check error messages above")
            
    except Exception as e:
        console.print(f"❌ Demo error: {e}")

if __name__ == "__main__":
    main()
