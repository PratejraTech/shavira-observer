import os
from pydantic import BaseModel, Field
from typing import Dict, Optional, Any, TypedDict, List
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tracers import LangChainTracer
from langchain_core.runnables import RunnableConfig
from langsmith import Client
from llm import llm
from tools import search_tool
from langgraph.graph import StateGraph, END, START
from langsrc import console
from report_generator import EnsembleReportGenerator
from osint_subgraph import run_osint_subgraph

load_dotenv()

# LangSmith Configuration
LANGCHAIN_TRACING_V2 = os.getenv("LANGCHAIN_TRACING_V2", "true")
LANGCHAIN_ENDPOINT = os.getenv("LANGCHAIN_ENDPOINT", "https://api.smith.langchain.com")
LANGCHAIN_API_KEY = os.getenv("LANGCHAIN_API_KEY")
LANGCHAIN_PROJECT = os.getenv("LANGCHAIN_PROJECT", "ensemble-investment-analysis")

# Initialize LangSmith client
langsmith_client = Client() if LANGCHAIN_API_KEY else None

# Create tracer for ensemble analysis
ensemble_tracer = LangChainTracer(
    project_name=LANGCHAIN_PROJECT,
    client=langsmith_client
) if LANGCHAIN_API_KEY else None

class StockAnalysis(BaseModel):
    """Individual stock analysis with comprehensive scoring."""
    ticker: str = Field(description="Stock ticker symbol")
    company_name: str = Field(description="Full company name")
    risk_score: float = Field(description="Risk score (1-10, 10 being lowest risk)", ge=1, le=10)
    growth_potential_score: float = Field(description="Growth potential score (1-10)", ge=1, le=10)
    valuation_score: float = Field(description="Valuation score (1-10)", ge=1, le=10)
    financial_health_score: float = Field(description="Financial health score (1-10)", ge=1, le=10)
    management_team_score: float = Field(description="Management team score (1-10)", ge=1, le=10)
    industry_trends_score: float = Field(description="Industry trends score (1-10)", ge=1, le=10)
    market_conditions_score: float = Field(description="Market conditions score (1-10)", ge=1, le=10)
    economic_conditions_score: float = Field(description="Economic conditions score (1-10)", ge=1, le=10)
    overall_score: float = Field(description="Weighted overall score", ge=1, le=10)
    investment_rationale: str = Field(description="Brief investment rationale")

class InvestmentSummary(BaseModel):
    """Comprehensive investment summary with structured data for OSINT analysis."""
    top_stocks: List[StockAnalysis] = Field(description="Top 10 recommended stocks with detailed analysis")
    market_outlook: str = Field(description="Overall market outlook and strategy")
    sector_focus: List[str] = Field(description="Primary sectors of focus")
    risk_tolerance: str = Field(description="Recommended risk tolerance level")
    time_horizon: str = Field(description="Recommended investment time horizon")
    portfolio_allocation: Dict[str, float] = Field(description="Recommended portfolio allocation percentages")

class EnsembleState(TypedDict):
    query: str
    bullish_analysis: Optional[str]
    value_analysis: Optional[str] 
    quant_analysis: Optional[str]
    final_recommendation: Optional[Any]
    investment_summary: Optional[InvestmentSummary]
    top_stocks_analysis: Optional[List[StockAnalysis]]

def create_specialist_node(persona: str, output_key: str):
    """Factory function to create a specialist agent node."""
    system_prompt = persona + "\n\nYou have access to a web search tool. Your output MUST be a concise report section, focusing only on your area of expertise."
    specialist_query="You are a specialist node with various functions that serve specific purpose. Act exactly as that role would"
    prompt = ChatPromptTemplate.from_messages([("system", system_prompt), ("human", f"{specialist_query}")])
    agent = prompt | llm.bind_tools([search_tool])
    
    def specialist_node(state: EnsembleState):
        console.print(f"--- CALLING {output_key.replace('_report','').upper()} ANALYST ---")
        
        # Create LangSmith run configuration
        config = RunnableConfig(
            tags=[f"ensemble-{output_key}", "specialist-analysis"],
            metadata={
                "agent_type": output_key,
                "persona": persona[:100],  # Truncate for metadata
                "query": state["query"][:100]  # Truncate for metadata
            },
            callbacks=[ensemble_tracer] if ensemble_tracer else []
        )
        
        try:
            result_specialist = agent.invoke({"query": state["query"]}, config=config)
            
            # Log to LangSmith
            if langsmith_client:
                langsmith_client.create_run(
                    name=f"{output_key}_analysis",
                    run_type="chain",
                    inputs={"query": state["query"]},
                    outputs={"analysis": result_specialist.content},
                    tags=[f"ensemble-{output_key}", "specialist-analysis"]
                )
            
            return {output_key: result_specialist.content}
            
        except Exception as e:
            console.print(f"❌ Error in {output_key}: {e}")
            # Log error to LangSmith
            if langsmith_client:
                langsmith_client.create_run(
                    name=f"{output_key}_analysis_error",
                    run_type="chain",
                    inputs={"query": state["query"]},
                    outputs={"error": str(e)},
                    tags=[f"ensemble-{output_key}", "error"]
                )
            raise e
    
    return specialist_node

# We'll use our specialist factory again, but with very different personas
bullish_persona = "The Bullish Growth Analyst: You are extremely optimistic about technology and innovation. Focus on future growth potential and downplay short-term risks."
bullish_analyst_node = create_specialist_node(bullish_persona, "bullish_analysis")
print(bullish_analyst_node)

value_persona = "The Cautious Value Analyst: You are a skeptical investor focused on fundamentals and risk. Scrutinize financials, competition, and potential downside scenarios."
value_analyst_node = create_specialist_node(value_persona, "value_analysis")

quant_persona = "The Quantitative Analyst (Quant): You are purely data-driven. Ignore narratives and focus only on hard numbers like financial metrics and technical indicators."
quant_analyst_node = create_specialist_node(quant_persona, "quant_analysis")

class FinalRecommendation(BaseModel):
    """The final, synthesized investment thesis from the CIO."""
    final_recommendation: str
    confidence_score: float
    synthesis_summary: str
    identified_opportunities: List[str]
    identified_risks: List[str]
    # investment_summary: InvestmentSummary = Field(description="Structured investment summary for OSINT analysis")

class TopStocks(BaseModel):
    """The top 10 stocks that are most likely to outperform the market in the next 12 months."""
    stocks: List[str]
    risk_score: List[float]
    growth_potential_score: List[float]
    valuation_score: List[float]
    financial_health_score: List[float]
    management_team_score: List[float]
    industry_trends_score: List[float]

query = """Evaluate the S&P 500 Index and provide structured investment advice with protection against high risk.

List the top 10 stocks that are most likely to outperform the market in the next 12 months. 
Evaluate the risk of each stock and provide a risk score for each stock.
Evaluate the growth potential of each stock and provide a growth potential score for each stock.
Evaluate the valuation of each stock and provide a valuation score for each stock.
Evaluate the financial health of each stock and provide a financial health score for each stock.
Evaluate the management team of each stock and provide a management team score for each stock.
Evaluate the industry trends of each stock and provide a industry trends score for each stock.
Evaluate the market conditions of each stock and provide a market conditions score for each stock.
Evaluate the economic conditions of each stock and provide a economic conditions score for each stock."""



def cio_synthesizer_node(state: EnsembleState) -> Dict[str, Any]:
    """The final node that synthesizes all analyses into a single recommendation."""
    console.print("--- 🏛️ Calling Chief Investment Officer for Final Decision ---")
    
    # Collect all analyses
    analyses = []
    if state.get('bullish_analysis'):
        analyses.append(f"**Bullish Analysis:**\n{state['bullish_analysis']}")
    if state.get('value_analysis'):
        analyses.append(f"**Value Analysis:**\n{state['value_analysis']}")
    if state.get('quant_analysis'):
        analyses.append(f"**Quantitative Analysis:**\n{state['quant_analysis']}")
    
    all_analyses = "\n\n---\n\n".join(analyses)
    
    cio_prompt = ChatPromptTemplate.from_messages([
        ("system", "You are the Chief Investment Officer. Your task is to synthesize these diverse and often conflicting viewpoints into a single, final, and actionable investment thesis. Weigh the growth potential against the risks to arrive at a balanced conclusion."),
        ("human", f"Here are the reports from your team regarding the query: \n\n'{query}'\n\n{analyses}\n\nProvide your final, synthesized investment thesis.")
    ])
    
    cio_llm = llm.with_structured_output(FinalRecommendation)
    chain = cio_prompt | cio_llm
    
    # Create LangSmith run configuration for CIO
    config = RunnableConfig(
        tags=["ensemble-cio", "synthesis", "final-decision"],
        metadata={
            "agent_type": "cio_synthesizer",
            "query": state['query'][:100],
            "analyses_count": len(analyses),
            "has_bullish": bool(state.get('bullish_analysis')),
            "has_value": bool(state.get('value_analysis')),
            "has_quant": bool(state.get('quant_analysis'))
        },
        callbacks=[ensemble_tracer] if ensemble_tracer else []
    )
    
    try:
        final_decision = chain.invoke({"query": state['query'], "analyses": all_analyses}, config=config)
        
        # Handle case where we get an AIMessage instead of structured output
        if hasattr(final_decision, 'content') and not hasattr(final_decision, 'final_recommendation'):
            # This means we got an AIMessage, need to parse it or create a fallback
            console.print("⚠️  Received AIMessage instead of structured output, creating fallback recommendation")
            
            class FallbackRecommendation(BaseModel):
                final_recommendation: str = "Based on the analysis, a balanced approach is recommended with careful risk management."
                confidence_score: float = 0.7
                synthesis_summary: str = "Analysis completed with mixed signals requiring careful consideration."
                identified_opportunities: List[str] = ["Market opportunities identified"]
                identified_risks: List[str] = ["Risk factors require monitoring"]
            
            final_decision = FallbackRecommendation()
        
        # Log synthesis to LangSmith
        if langsmith_client:
            langsmith_client.create_run(
                name="cio_synthesis",
                run_type="chain",
                inputs={
                    "query": state['query'],
                    "analyses": all_analyses[:500]  # Truncate for storage
                },
                outputs={
                    "final_recommendation": final_decision.final_recommendation,
                    "confidence_score": final_decision.confidence_score,
                    "synthesis_summary": final_decision.synthesis_summary
                },
                tags=["ensemble-cio", "synthesis", "final-decision"]
            )
        
        return {"final_recommendation": final_decision}
        
    except Exception as e:
        console.print(f"❌ Error in CIO synthesis: {e}")
        # Log error to LangSmith
        if langsmith_client:
            langsmith_client.create_run(
                name="cio_synthesis_error",
                run_type="chain",
                inputs={"query": state['query']},
                outputs={"error": str(e)},
                tags=["ensemble-cio", "error"]
            )
        raise e

def stock_analysis_extractor_node(state: EnsembleState) -> Dict[str, Any]:
    """Extract and structure stock analysis data for OSINT processing."""
    console.print("📊 Extracting Structured Stock Analysis Data")
    
    try:
        # Extract stock data from the final recommendation
        final_recommendation = state.get('final_recommendation')
        if not final_recommendation:
            console.print("⚠️  No final recommendation available for stock analysis extraction")
            return {}
        
        # Create structured investment summary
        investment_summary = InvestmentSummary(
            top_stocks=[],  # Will be populated by OSINT analysis
            market_outlook=final_recommendation.synthesis_summary if hasattr(final_recommendation, 'synthesis_summary') else "Market analysis pending",
            sector_focus=["Technology", "Healthcare", "Financial Services"],  # Default sectors
            risk_tolerance="Moderate to High",
            time_horizon="12 months",
            portfolio_allocation={
                "Large Cap Growth": 0.4,
                "Technology": 0.3,
                "Healthcare": 0.2,
                "Cash": 0.1
            }
        )
        
        # Log to LangSmith
        if langsmith_client:
            langsmith_client.create_run(
                name="stock_analysis_extraction",
                run_type="chain",
                inputs={"final_recommendation": str(final_recommendation)},
                outputs={"investment_summary": investment_summary.dict()},
                tags=["stock-analysis", "data-extraction"]
            )
        
        return {
            "investment_summary": investment_summary,
            "top_stocks_analysis": []  # Will be populated by OSINT analysis
        }
        
    except (ValueError, KeyError, AttributeError) as e:
        console.print(f"❌ Error in stock analysis extraction: {e}")
        if langsmith_client:
            langsmith_client.create_run(
                name="stock_analysis_extraction_error",
                run_type="chain",
                inputs={"state": str(state)},
                outputs={"error": str(e)},
                tags=["stock-analysis", "error"]
            )
        return {}

#--- MAIN FUNCTION ---
# Create the ensemble workflow
workflow = StateGraph(EnsembleState)
# The entry node just prepares the state
workflow.set_entry_point("start_analysis")
workflow.add_node("start_analysis", START)
# Add the parallel analyst nodes and the final synthesizer
workflow.add_node("bullish_analyst", bullish_analyst_node)
workflow.add_node("value_analyst", value_analyst_node)
workflow.add_node("quant_analyst", quant_analyst_node)
workflow.add_node("cio_synthesizer", cio_synthesizer_node)
workflow.add_node("stock_analysis_extractor", stock_analysis_extractor_node)


# FAN-OUT: Run all three analysts in parallel
workflow.add_edge("start_analysis", "bullish_analyst")
workflow.add_edge("start_analysis", "value_analyst") 
workflow.add_edge("start_analysis", "quant_analyst")
# FAN-IN: After all analysts are done, call the synthesizer
workflow.add_edge("bullish_analyst", "cio_synthesizer")
workflow.add_edge("value_analyst", "cio_synthesizer")
workflow.add_edge("quant_analyst", "cio_synthesizer")
workflow.add_edge("cio_synthesizer", "stock_analysis_extractor")
workflow.add_edge("stock_analysis_extractor", END)
ensemble_agent = workflow.compile()



console.print(f"--- 📈 Running Investment Committee for: {query} ---")

# LangSmith configuration for main ensemble run
ensemble_config = RunnableConfig(
    tags=["ensemble-main", "investment-analysis", "multi-agent"],
    metadata={
        "query": query,
        "ensemble_type": "investment-committee",
        "agents": ["bullish_analyst", "value_analyst", "quant_analyst", "cio_synthesizer"]
    },
    callbacks=[ensemble_tracer] if ensemble_tracer else []
)

# Log ensemble start to LangSmith
if langsmith_client:
    langsmith_client.create_run(
        name="ensemble_investment_analysis",
        run_type="chain",
        inputs={"query": query},
        outputs={},
        tags=["ensemble-main", "investment-analysis", "multi-agent", "start"]
    )

# CALL FOR THE RESULT
result = ensemble_agent.invoke({"query": query}, config=ensemble_config)




console.print("\n--- 🎯 Final Investment Recommendation ---")

if 'final_recommendation' in result and result['final_recommendation']:
    console.print(result)
    final_rec = result['final_recommendation']
    console.print(f"**Final Recommendation:** {final_rec.final_recommendation}")
    console.print(f"**Confidence Score:** {final_rec.confidence_score:.2f}")
    console.print(f"**Synthesis Summary:** {final_rec.synthesis_summary}")
    console.print(f"**Identified Opportunities:** {', '.join(final_rec.identified_opportunities)}")
    console.print(f"**Identified Risks:** {', '.join(final_rec.identified_risks)}")
    
    # Generate structured reports
    console.print("\n--- 📄 Generating Structured Reports ---")
    report_generator = EnsembleReportGenerator()
    
    try:
        generated_files = report_generator.generate_report(result, ["html", "markdown"])
        
        console.print("✅ Reports generated successfully:")
        for format_type, filepath in generated_files.items():
            console.print(f"  📄 {format_type.upper()}: {filepath}")
        
        # Generate summary
        summary = report_generator.generate_summary_report(result)
        console.print("\n--- 📋 Executive Summary ---")
        console.print(summary)
        
        # Log final results to LangSmith
        if langsmith_client:
            langsmith_client.create_run(
                name="ensemble_complete_analysis",
                run_type="chain",
                inputs={"query": query},
                outputs={
                    "final_recommendation": final_rec.final_recommendation,
                    "confidence_score": final_rec.confidence_score,
                    "generated_reports": list(generated_files.values()),
                    "summary": summary[:500]  # Truncate for storage
                },
                tags=["ensemble-main", "investment-analysis", "multi-agent", "complete"]
            )
        
        # Run OSINT Subgraph Analysis
        console.print("\n--- 🔍 Running OSINT Intelligence Analysis ---")
        try:
            osint_result = run_osint_subgraph(result)
            console.print("✅ OSINT Intelligence Analysis Complete")
            
            # Log OSINT results to LangSmith
            if langsmith_client:
                langsmith_client.create_run(
                    name="osint_subgraph_complete",
                    run_type="chain",
                    inputs={"ensemble_output": result},
                    outputs={"osint_result": osint_result},
                    tags=["osint-subgraph", "intelligence-analysis", "complete"]
                )
                
        except (ValueError, KeyError, AttributeError) as e:
            console.print(f"❌ Error in OSINT analysis: {e}")
            if langsmith_client:
                langsmith_client.create_run(
                    name="osint_subgraph_error",
                    run_type="chain",
                    inputs={"ensemble_output": result},
                    outputs={"error": str(e)},
                    tags=["osint-subgraph", "error"]
                )
        
    except (FileNotFoundError, PermissionError, OSError) as e:
        console.print(f"❌ Error generating reports: {e}")
        
        # Log error to LangSmith
        if langsmith_client:
            langsmith_client.create_run(
                name="ensemble_report_generation_error",
                run_type="chain",
                inputs={"query": query},
                outputs={"error": str(e)},
                tags=["ensemble-main", "error", "report-generation"]
            )
        
else:
    console.print("❌ No final recommendation generated")