"""
OSINT Subgraph for Investment Intelligence Analysis

This subgraph takes ensemble investment analysis and performs OSINT operations
to build knowledge graphs, identify networking opportunities, and provide actionable
intelligence for investment decisions.
"""

import os
import json
from typing import Dict, List, Any, Optional, TypedDict
from datetime import datetime
from pathlib import Path
import networkx as nx
from pydantic import BaseModel, Field
from dotenv import load_dotenv

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableConfig
from langchain_core.tracers import LangChainTracer
from langsmith import Client

from llm import llm
from tools import search_tool
from langsrc import console
# from report_generator import EnsembleReportGenerator  # Unused import
from network_extractor import NetworkExtractor

load_dotenv()

# LangSmith Configuration for OSINT subgraph
LANGCHAIN_API_KEY = os.getenv("LANGCHAIN_API_KEY")
langsmith_client = Client() if LANGCHAIN_API_KEY else None
osint_tracer = LangChainTracer(
    project_name="osint-investment-intelligence",
    client=langsmith_client
) if LANGCHAIN_API_KEY else None

class OSINTNode(BaseModel):
    """Represents a node in the OSINT knowledge graph."""
    id: str = Field(description="Unique identifier for the node")
    name: str = Field(description="Name or title of the entity")
    type: str = Field(description="Type of entity (person, company, industry, etc.)")
    description: str = Field(description="Brief description of the entity")
    importance_score: float = Field(description="Importance score (0-1)", ge=0, le=1)
    confidence: float = Field(description="Confidence in the information (0-1)", ge=0, le=1)
    sources: List[str] = Field(description="Sources of information", default_factory=list)

class OSINTEdge(BaseModel):
    """Represents a relationship in the OSINT knowledge graph."""
    source: str = Field(description="Source node ID")
    target: str = Field(description="Target node ID")
    relationship_type: str = Field(description="Type of relationship")
    strength: float = Field(description="Relationship strength (0-1)", ge=0, le=1)
    description: str = Field(description="Description of the relationship")
    evidence: List[str] = Field(description="Evidence supporting the relationship", default_factory=list)

class NetworkingOpportunity(BaseModel):
    """Represents a networking opportunity identified through OSINT."""
    person_name: str = Field(description="Name of the person to network with")
    company: str = Field(description="Current company or organization")
    position: str = Field(description="Current position or role")
    relevance_score: float = Field(description="Relevance to investment thesis (0-1)", ge=0, le=1)
    networking_reason: str = Field(description="Reason why this person is valuable to network with")
    approach_strategy: str = Field(description="Recommended approach for networking")

class OSINTIntelligence(BaseModel):
    """Comprehensive OSINT intelligence report."""
    knowledge_graph_nodes: List[OSINTNode] = Field(description="Nodes in the knowledge graph", default_factory=list)
    knowledge_graph_edges: List[OSINTEdge] = Field(description="Edges in the knowledge graph", default_factory=list)
    networking_opportunities: List[NetworkingOpportunity] = Field(description="Identified networking opportunities", default_factory=list)
    key_insights: List[str] = Field(description="Key insights from OSINT analysis", default_factory=list)
    actionable_intelligence: List[str] = Field(description="Actionable intelligence recommendations", default_factory=list)
    risk_factors: List[str] = Field(description="Risk factors identified through OSINT", default_factory=list)
    growth_opportunities: List[str] = Field(description="Growth opportunities identified", default_factory=list)

class OSINTSubgraphState(TypedDict):
    """State for the OSINT subgraph."""
    ensemble_output: Dict[str, Any]
    investment_recommendation: Optional[Any]
    osint_intelligence: Optional[OSINTIntelligence]
    knowledge_graph: Optional[Dict[str, Any]]
    networking_plan: Optional[Dict[str, Any]]

def extract_key_entities(ensemble_output: Dict[str, Any]) -> List[str]:
    """Extract key entities from ensemble output for OSINT analysis."""
    entities = []
    
    # Extract from final recommendation
    if 'final_recommendation' in ensemble_output:
        final_rec = ensemble_output['final_recommendation']
        if hasattr(final_rec, 'final_recommendation'):
            entities.append(final_rec.final_recommendation)
        if hasattr(final_rec, 'identified_opportunities'):
            entities.extend(final_rec.identified_opportunities)
        if hasattr(final_rec, 'identified_risks'):
            entities.extend(final_rec.identified_risks)
    
    # Extract from investment summary if available
    if 'investment_summary' in ensemble_output and ensemble_output['investment_summary']:
        investment_summary = ensemble_output['investment_summary']
        if hasattr(investment_summary, 'market_outlook'):
            entities.append(investment_summary.market_outlook)
        if hasattr(investment_summary, 'sector_focus'):
            entities.extend(investment_summary.sector_focus)
    
    # Extract from top stocks analysis if available
    if 'top_stocks_analysis' in ensemble_output and ensemble_output['top_stocks_analysis']:
        for stock in ensemble_output['top_stocks_analysis']:
            if hasattr(stock, 'company_name'):
                entities.append(stock.company_name)
            if hasattr(stock, 'ticker'):
                entities.append(stock.ticker)
    
    # Extract from individual analyses
    for analysis_type in ['bullish_analysis', 'value_analysis', 'quant_analysis']:
        if analysis_type in ensemble_output and ensemble_output[analysis_type]:
            entities.append(ensemble_output[analysis_type])
    
    return entities

def create_osint_analyzer_node():
    """Create the OSINT analyzer node."""
    
    def osint_analyzer_node(state: OSINTSubgraphState) -> Dict[str, Any]:
        console.print("🔍 Starting OSINT Intelligence Analysis")
        
        # Extract key entities from ensemble output
        entities = extract_key_entities(state['ensemble_output'])
        entities_text = "\n".join(entities[:5])  # Limit to first 5 entities
        
        # Extract structured investment data for enhanced OSINT analysis
        investment_summary = state['ensemble_output'].get('investment_summary')
        top_stocks = state['ensemble_output'].get('top_stocks_analysis', [])
        
        # Create enhanced context for OSINT analysis
        structured_context = ""
        if investment_summary:
            structured_context += "\nInvestment Summary:\n"
            structured_context += f"Market Outlook: {getattr(investment_summary, 'market_outlook', 'N/A')}\n"
            structured_context += f"Sector Focus: {', '.join(getattr(investment_summary, 'sector_focus', []))}\n"
            structured_context += f"Risk Tolerance: {getattr(investment_summary, 'risk_tolerance', 'N/A')}\n"
            structured_context += f"Time Horizon: {getattr(investment_summary, 'time_horizon', 'N/A')}\n"
        
        if top_stocks:
            structured_context += "\nTop Stocks Analysis:\n"
            for stock in top_stocks[:5]:  # Limit to top 5 stocks
                if hasattr(stock, 'company_name') and hasattr(stock, 'ticker'):
                    structured_context += f"- {stock.company_name} ({stock.ticker})\n"
                    if hasattr(stock, 'overall_score'):
                        structured_context += f"  Overall Score: {stock.overall_score}/10\n"
                    if hasattr(stock, 'investment_rationale'):
                        structured_context += f"  Rationale: {stock.investment_rationale[:100]}...\n"
        
        # Create OSINT analysis prompt
        osint_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an OSINT (Open Source Intelligence) analyst specializing in investment intelligence. 
            Your task is to analyze investment recommendations and build a comprehensive knowledge graph of key entities, 
            relationships, and networking opportunities.
            
            Focus on:
            1. Key companies, executives, and industry leaders mentioned
            2. Industry trends and market dynamics
            3. Networking opportunities for investment insights
            4. Risk factors and growth opportunities
            5. Social media and professional network analysis
            
            Provide structured intelligence that can be used for networking, due diligence, and investment decisions."""),
            ("human", f"""Analyze the following investment analysis and provide comprehensive OSINT intelligence:

            Investment Analysis Context:
            {entities_text}
            
            {structured_context}
            
            Please provide in JSON for compatibility with knowledge graph:
            1. Knowledge graph nodes (key entities with importance scores)
            2. Knowledge graph edges (relationships between entities)
            3. Networking opportunities (specific people to connect with)
            4. Key insights and actionable intelligence
            5. Risk factors and growth opportunities identified through OSINT""")
        ])
        
        # Create LangSmith configuration
        config = RunnableConfig(
            tags=["osint-analyzer", "investment-intelligence", "knowledge-graph"],
            metadata={
                "analysis_type": "osint_investment_intelligence",
                "entities_count": len(entities),
                "ensemble_available": bool(state.get('ensemble_output'))
            },
            callbacks=[osint_tracer] if osint_tracer else []
        )
        
        try:
            # Get structured OSINT intelligence
            osint_llm = llm.with_structured_output(OSINTIntelligence)
            chain = osint_prompt | osint_llm
            osint_analysis_result = chain.invoke({"entities_text": entities_text}, config=config)
            
            # Log to LangSmith
            if langsmith_client:
                langsmith_client.create_run(
                    name="osint_intelligence_analysis",
                    run_type="chain",
                    inputs={"entities": entities_text},
                    outputs={"intelligence": osint_analysis_result.dict()},
                    tags=["osint-analyzer", "investment-intelligence"]
                )
            
            return {"osint_intelligence": osint_analysis_result}
            
        except Exception as e:
            console.print(f"❌ Error in OSINT analysis: {e}")
            if langsmith_client:
                langsmith_client.create_run(
                    name="osint_analysis_error",
                    run_type="chain",
                    inputs={"entities": entities_text},
                    outputs={"error": str(e)},
                    tags=["osint-analyzer", "error"]
                )
            raise e
    
    return osint_analyzer_node

def create_networking_advisor_node():
    """Create the networking advisor node."""
    
    def networking_advisor_node(state: OSINTSubgraphState) -> Dict[str, Any]:
        console.print("🤝 Generating Networking Strategy and Recommendations")
        
        osint_intelligence = state.get('osint_intelligence')
        if not osint_intelligence:
            console.print("⚠️  No OSINT intelligence available for networking analysis")
            return {}
        
        # Create networking strategy prompt
        networking_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a networking strategy advisor specializing in investment intelligence gathering.
            Your task is to create actionable networking plans based on OSINT analysis.
            
            Focus on:
            1. LinkedIn and social media networking strategies
            2. Industry events and conferences to attend
            3. Key people to connect with and why
            4. Conversation starters and relationship building
            5. Long-term networking relationship development
            6. Information gathering techniques and approaches"""),
            ("human", f"""Based on the following OSINT intelligence, create a comprehensive networking strategy:

            OSINT Intelligence:
            - Key Entities: {[node.name for node in osint_intelligence.knowledge_graph_nodes]}
            - Networking Opportunities: {[opp.person_name for opp in osint_intelligence.networking_opportunities]}
            - Key Insights: {osint_intelligence.key_insights}
            
            Provide:
            1. Specific networking action plan
            2. LinkedIn connection strategies
            3. Industry event recommendations
            4. Relationship building timeline
            5. Information gathering techniques""")
        ])
        
        # Create LangSmith configuration
        config = RunnableConfig(
            tags=["networking-advisor", "linkedin-strategy", "relationship-building"],
            metadata={
                "networking_opportunities_count": len(osint_intelligence.networking_opportunities),
                "key_entities_count": len(osint_intelligence.knowledge_graph_nodes)
            },
            callbacks=[osint_tracer] if osint_tracer else []
        )
        
        try:
            # Generate networking strategy
            networking_llm = llm.bind_tools([search_tool])
            chain = networking_prompt | networking_llm
            networking_result = chain.invoke({
                "osint_intelligence": osint_intelligence.dict()
            }, config=config)
            
            # Log to LangSmith
            if langsmith_client:
                langsmith_client.create_run(
                    name="networking_strategy_generation",
                    run_type="chain",
                    inputs={"osint_intelligence": osint_intelligence.dict()},
                    outputs={"networking_strategy": networking_result.content},
                    tags=["networking-advisor", "linkedin-strategy"]
                )
            
            return {"networking_plan": networking_result.content}
            
        except Exception as e:
            console.print(f"❌ Error in networking strategy: {e}")
            if langsmith_client:
                langsmith_client.create_run(
                    name="networking_strategy_error",
                    run_type="chain",
                    inputs={"osint_intelligence": osint_intelligence.dict()},
                    outputs={"error": str(e)},
                    tags=["networking-advisor", "error"]
                )
            raise e
    
    return networking_advisor_node

def create_knowledge_graph_builder_node():
    """Create the knowledge graph builder node."""
    
    def knowledge_graph_builder_node(state: OSINTSubgraphState) -> Dict[str, Any]:
        console.print("🕸️  Building Knowledge Graph from OSINT Intelligence")
        
        osint_intelligence = state.get('osint_intelligence')
        if not osint_intelligence:
            console.print("⚠️  No OSINT intelligence available for knowledge graph")
            return {}
        
        try:
            # Create NetworkX graph
            G = nx.DiGraph()
            
            # Add nodes
            for node in osint_intelligence.knowledge_graph_nodes:
                G.add_node(
                    node.id,
                    name=node.name,
                    type=node.type,
                    description=node.description,
                    importance_score=node.importance_score,
                    confidence=node.confidence,
                    sources=node.sources
                )
            
            # Add edges
            for edge in osint_intelligence.knowledge_graph_edges:
                G.add_edge(
                    edge.source,
                    edge.target,
                    relationship_type=edge.relationship_type,
                    strength=edge.strength,
                    description=edge.description,
                    evidence=edge.evidence
                )
            
            # Calculate graph metrics
            graph_metrics = {
                "nodes_count": G.number_of_nodes(),
                "edges_count": G.number_of_edges(),
                "density": nx.density(G),
                "average_clustering": nx.average_clustering(G.to_undirected()) if G.number_of_nodes() > 0 else 0,
                "centrality_measures": {}
            }
            
            # Calculate centrality measures for top nodes
            if G.number_of_nodes() > 0:
                degree_centrality = nx.degree_centrality(G)
                betweenness_centrality = nx.betweenness_centrality(G)
                closeness_centrality = nx.closeness_centrality(G)
                
                # Get top 5 most central nodes
                top_degree = sorted(degree_centrality.items(), key=lambda x: x[1], reverse=True)[:5]
                top_betweenness = sorted(betweenness_centrality.items(), key=lambda x: x[1], reverse=True)[:5]
                top_closeness = sorted(closeness_centrality.items(), key=lambda x: x[1], reverse=True)[:5]
                
                graph_metrics["centrality_measures"] = {
                    "degree_centrality": top_degree,
                    "betweenness_centrality": top_betweenness,
                    "closeness_centrality": top_closeness
                }
            
            # Create graph visualization data
            graph_data = {
                "nodes": [
                    {
                        "id": node.id,
                        "name": node.name,
                        "type": node.type,
                        "importance_score": node.importance_score,
                        "confidence": node.confidence
                    }
                    for node in osint_intelligence.knowledge_graph_nodes
                ],
                "edges": [
                    {
                        "source": edge.source,
                        "target": edge.target,
                        "relationship_type": edge.relationship_type,
                        "strength": edge.strength
                    }
                    for edge in osint_intelligence.knowledge_graph_edges
                ],
                "metrics": graph_metrics
            }
            
            # Log to LangSmith
            if langsmith_client:
                langsmith_client.create_run(
                    name="knowledge_graph_construction",
                    run_type="chain",
                    inputs={"osint_intelligence": osint_intelligence.dict()},
                    outputs={"graph_metrics": graph_metrics},
                    tags=["knowledge-graph", "network-analysis"]
                )
            
            return {"knowledge_graph": graph_data}
            
        except Exception as e:
            console.print(f"❌ Error building knowledge graph: {e}")
            if langsmith_client:
                langsmith_client.create_run(
                    name="knowledge_graph_error",
                    run_type="chain",
                    inputs={"osint_intelligence": osint_intelligence.dict()},
                    outputs={"error": str(e)},
                    tags=["knowledge-graph", "error"]
                )
            raise e
    
    return knowledge_graph_builder_node

def network_extraction_node(state: OSINTSubgraphState) -> Dict[str, Any]:
    """Extract network data from investment summary using Tavily search."""
    console.print("🔍 Extracting Network Data from Investment Analysis")
    
    try:
        # Get investment summary from ensemble output
        investment_summary = state["ensemble_output"].get("investment_summary")
        
        if not investment_summary:
            console.print("⚠️  No investment summary available for network extraction")
            return {"network_analysis": None, "network_report_path": "N/A"}
        
        # Initialize network extractor
        network_extractor = NetworkExtractor()
        
        # Extract network from investment data
        network_analysis = network_extractor.extract_network_from_investment_data(investment_summary)
        
        # Save network analysis
        network_report_path = network_extractor.save_network_analysis(network_analysis)
        
        console.print(f"✅ Network extraction complete: {len(network_analysis.people_profiles)} people, {len(network_analysis.company_profiles)} companies")
        
        return {
            "network_analysis": network_analysis,
            "network_report_path": network_report_path
        }
        
    except (ValueError, KeyError, AttributeError) as e:
        console.print(f"❌ Error in network extraction: {e}")
        if langsmith_client:
            langsmith_client.create_run(
                name="network_extraction_error",
                run_type="chain",
                inputs={"ensemble_output": state["ensemble_output"]},
                outputs={"error": str(e)},
                tags=["network-extraction", "error"]
            )
        return {"network_analysis": None, "network_report_path": "N/A"}

def create_osint_report_generator_node():
    """Create the OSINT report generator node."""
    
    def osint_report_generator_node(state: OSINTSubgraphState) -> Dict[str, Any]:
        console.print("📊 Generating OSINT Intelligence Report")
        
        # Collect all data
        osint_intelligence = state.get('osint_intelligence')
        knowledge_graph = state.get('knowledge_graph')
        networking_plan = state.get('networking_plan')
        
        if not osint_intelligence:
            console.print("⚠️  No OSINT intelligence available for report generation")
            return {}
        
        try:
            # Create comprehensive OSINT report
            report_data = {
                "timestamp": datetime.now().isoformat(),
                "osint_intelligence": osint_intelligence.dict() if osint_intelligence else {},
                "knowledge_graph": knowledge_graph if knowledge_graph else {},
                "networking_plan": networking_plan if networking_plan else "",
                "summary": {
                    "total_entities": len(osint_intelligence.knowledge_graph_nodes) if osint_intelligence else 0,
                    "total_relationships": len(osint_intelligence.knowledge_graph_edges) if osint_intelligence else 0,
                    "networking_opportunities": len(osint_intelligence.networking_opportunities) if osint_intelligence else 0,
                    "key_insights_count": len(osint_intelligence.key_insights) if osint_intelligence else 0
                }
            }
            
            # Save report to outputs directory
            outputs_dir = Path("outputs")
            osint_dir = outputs_dir / "osint"
            osint_dir.mkdir(parents=True, exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_file = osint_dir / f"osint_intelligence_report_{timestamp}.json"
            
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, indent=2, ensure_ascii=False)
            
            console.print(f"✅ OSINT Intelligence Report saved: {report_file}")
            
            # Log to LangSmith
            if langsmith_client:
                langsmith_client.create_run(
                    name="osint_report_generation",
                    run_type="chain",
                    inputs={"report_data": report_data},
                    outputs={"report_file": str(report_file)},
                    tags=["osint-report", "intelligence-analysis"]
                )
            
            return {"osint_report_file": str(report_file)}
            
        except Exception as e:
            console.print(f"❌ Error generating OSINT report: {e}")
            if langsmith_client:
                langsmith_client.create_run(
                    name="osint_report_error",
                    run_type="chain",
                    inputs={"osint_intelligence": osint_intelligence.dict() if osint_intelligence else {}},
                    outputs={"error": str(e)},
                    tags=["osint-report", "error"]
                )
            raise e
    
    return osint_report_generator_node

# Create the OSINT subgraph
def create_osint_subgraph():
    """Create the OSINT subgraph for investment intelligence analysis."""
    from langgraph.graph import StateGraph, END
    
    # Create the subgraph
    subgraph = StateGraph(OSINTSubgraphState)
    
    # Add nodes
    subgraph.add_node("osint_analyzer", create_osint_analyzer_node())
    subgraph.add_node("networking_advisor", create_networking_advisor_node())
    subgraph.add_node("knowledge_graph_builder", create_knowledge_graph_builder_node())
    subgraph.add_node("network_extraction", network_extraction_node)
    subgraph.add_node("osint_report_generator", create_osint_report_generator_node())
    
    # Set entry point
    subgraph.set_entry_point("osint_analyzer")
    
    # Add edges
    subgraph.add_edge("osint_analyzer", "networking_advisor")
    subgraph.add_edge("osint_analyzer", "knowledge_graph_builder")
    subgraph.add_edge("networking_advisor", "network_extraction")
    subgraph.add_edge("knowledge_graph_builder", "network_extraction")
    subgraph.add_edge("network_extraction", "osint_report_generator")
    subgraph.add_edge("osint_report_generator", END)
    
    return subgraph.compile()

# Main function to run OSINT subgraph
def run_osint_subgraph(ensemble_output: Dict[str, Any]) -> Dict[str, Any]:
    """Run the OSINT subgraph on ensemble output."""
    console.print("🚀 Starting OSINT Subgraph Analysis")
    console.print("=" * 60)
    
    # Create and run the subgraph
    osint_subgraph = create_osint_subgraph()
    
    # Prepare initial state
    initial_state = {
        "ensemble_output": ensemble_output,
        "investment_recommendation": ensemble_output.get('final_recommendation'),
        "osint_intelligence": None,
        "knowledge_graph": None,
        "networking_plan": None
    }
    
    # Run the subgraph
    osint_result = osint_subgraph.invoke(initial_state)
    
    console.print("✅ OSINT Subgraph Analysis Complete")
    return osint_result

if __name__ == "__main__":
    # Example usage
    sample_ensemble_output = {
        "final_recommendation": {
            "final_recommendation": "Sample investment recommendation",
            "confidence_score": 0.8,
            "synthesis_summary": "Sample synthesis",
            "identified_opportunities": ["Tech growth", "Healthcare innovation"],
            "identified_risks": ["Market volatility", "Regulatory changes"]
        },
        "bullish_analysis": "Sample bullish analysis",
        "value_analysis": "Sample value analysis",
        "quant_analysis": "Sample quant analysis"
    }
    
    osint_result = run_osint_subgraph(sample_ensemble_output)
    console.print(f"OSINT Analysis Result: {osint_result}")
