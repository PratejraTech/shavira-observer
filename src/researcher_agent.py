"""
Researcher Deep Agent for Network Analysis and Intelligence Gathering.

This agent uses structured network data to perform deep research on people,
companies, and networking opportunities identified through the OSINT analysis.
"""

import os
import json
from typing import Dict, Any
from datetime import datetime
from pathlib import Path

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableConfig
from langchain_core.tracers import LangChainTracer
from langsmith import Client

from llm import llm
from tools import search_tool
from network_schema import (
    PersonProfile, CompanyProfile, NetworkAnalysis,
    ResearcherAgentContext
)
from langsrc import console

# LangSmith Configuration
LANGCHAIN_API_KEY = os.getenv("LANGCHAIN_API_KEY")
langsmith_client = Client() if LANGCHAIN_API_KEY else None
researcher_tracer = LangChainTracer(
    project_name="researcher-deep-agent",
    client=langsmith_client
) if LANGCHAIN_API_KEY else None

class ResearcherDeepAgent:
    """Deep research agent that analyzes network data and provides actionable intelligence."""
    
    def __init__(self, agent_id: str = "researcher_001"):
        self.agent_id = agent_id
        self.llm = llm
        self.search_tool = search_tool
        
    def create_research_context(self, network_analysis: NetworkAnalysis, focus_area: str = "investment_intelligence") -> ResearcherAgentContext:
        """Create research context from network analysis."""
        try:
            # Identify high-priority targets
            high_priority_people = [p.id for p in network_analysis.people_profiles if p.relevance_score > 0.8]
            high_priority_companies = [c.id for c in network_analysis.company_profiles if c.strategic_importance > 0.8]
            
            # Create research objectives based on network analysis
            research_objectives = [
                "Deep dive into key influencer backgrounds and career trajectories",
                "Map mutual connections between target people for warm introductions",
                "Research company partnership and collaboration opportunities",
                "Analyze industry trends and market positioning",
                "Identify potential investment opportunities and risks"
            ]
            
            # Create success criteria
            success_criteria = [
                "Complete profiles for all high-priority targets",
                "Identify 3+ warm introduction paths per target",
                "Map strategic partnership opportunities",
                "Generate actionable networking strategies",
                "Provide risk assessment for each opportunity"
            ]
            
            context = ResearcherAgentContext(
                agent_id=self.agent_id,
                focus_area=focus_area,
                target_people=high_priority_people,
                target_companies=high_priority_companies,
                research_depth="deep",
                data_sources=["LinkedIn", "Company websites", "SEC filings", "News articles", "Industry reports"],
                output_format="structured",
                network_analysis=network_analysis,
                networking_opportunities=network_analysis.networking_opportunities,
                research_objectives=research_objectives,
                success_criteria=success_criteria,
                timeline="2 weeks"
            )
            
            return context
            
        except (ValueError, KeyError, AttributeError) as e:
            console.print(f"❌ Error creating research context: {e}")
            return ResearcherAgentContext(
                agent_id=self.agent_id,
                focus_area=focus_area
            )
    
    def deep_research_person(self, person: PersonProfile, research_context: ResearcherAgentContext) -> Dict[str, Any]:
        """Perform deep research on a specific person."""
        try:
            console.print(f"🔍 Deep research on: {person.name}")
            # research_context is used for future enhancements
            
            # Create comprehensive research query
            research_query = f"""
            Deep research on {person.name}:
            - Current role: {person.current_role.title if person.current_role else 'Unknown'} at {person.current_role.company if person.current_role else 'Unknown'}
            - Professional background: {[role.title for role in person.professional_history]}
            - Education: {[edu.institution for edu in person.education]}
            - Skills: {[skill.name for skill in person.skills]}
            - Social media: {[profile.platform for profile in person.social_profiles]}
            
            Research focus:
            1. Career trajectory and key achievements
            2. Current company role and responsibilities
            3. Industry influence and thought leadership
            4. Mutual connections and networking opportunities
            5. Potential collaboration or partnership opportunities
            6. Risk factors or concerns
            """
            
            # Use Tavily search for comprehensive research
            search_result = self.search_tool.invoke({"query": research_query})
            
            if hasattr(search_result, 'content'):
                content = search_result.content
            else:
                content = str(search_result)
            
            # Analyze research results using LLM
            analysis_prompt = ChatPromptTemplate.from_messages([
                ("system", """You are a professional intelligence researcher. Analyze research data about a person and provide structured insights.
                
                Return a JSON object with:
                {
                    "career_highlights": ["Key career achievements"],
                    "current_influence": "Assessment of current industry influence",
                    "networking_opportunities": ["Specific networking opportunities"],
                    "collaboration_potential": "Potential for collaboration or partnership",
                    "risk_factors": ["Risk factors or concerns"],
                    "research_insights": ["Key research insights"],
                    "follow_up_actions": ["Recommended follow-up actions"],
                    "confidence_score": 0.8
                }
                
                Focus on actionable intelligence for networking and business development."""),
                ("human", f"Analyze research data for: {person.name}\n\nResearch data:\n{content}")
            ])
            
            # Create LangSmith configuration
            config = RunnableConfig(
                tags=["researcher-agent", "deep-research", "person-analysis"],
                metadata={"person_name": person.name, "person_id": person.id},
                callbacks=[researcher_tracer] if researcher_tracer else []
            )
            
            # Analyze research data
            analysis_chain = analysis_prompt | self.llm
            result = analysis_chain.invoke({"person_name": person.name, "content": content}, config=config)
            
            # Parse JSON result
            if hasattr(result, 'content'):
                try:
                    research_data = json.loads(result.content)
                    return research_data
                except json.JSONDecodeError:
                    console.print(f"⚠️  Could not parse JSON for {person.name}")
                    return {}
            else:
                console.print(f"⚠️  No content in result for {person.name}")
                return {}
                
        except (ValueError, KeyError, AttributeError, json.JSONDecodeError) as e:
            console.print(f"❌ Error in deep research for {person.name}: {e}")
            if langsmith_client:
                langsmith_client.create_run(
                    name="deep_research_person_error",
                    run_type="chain",
                    inputs={"person_name": person.name, "person_id": person.id},
                    outputs={"error": str(e)},
                    tags=["researcher-agent", "error"]
                )
            return {}
    
    def deep_research_company(self, company: CompanyProfile, research_context: ResearcherAgentContext) -> Dict[str, Any]:
        """Perform deep research on a specific company."""
        try:
            console.print(f"🏢 Deep research on: {company.name}")
            # research_context is used for future enhancements
            
            # Create comprehensive research query
            research_query = f"""
            Deep research on {company.name}:
            - Industry: {company.industry}
            - Size: {company.size}
            - Headquarters: {company.headquarters}
            - Key executives: {company.executives}
            - Strategic importance: {company.strategic_importance}
            
            Research focus:
            1. Company strategy and market positioning
            2. Key executives and leadership team
            3. Recent news and developments
            4. Partnership and collaboration opportunities
            5. Competitive landscape and positioning
            6. Investment potential and risks
            """
            
            # Use Tavily search for comprehensive research
            search_result = self.search_tool.invoke({"query": research_query})
            
            if hasattr(search_result, 'content'):
                content = search_result.content
            else:
                content = str(search_result)
            
            # Analyze research results using LLM
            analysis_prompt = ChatPromptTemplate.from_messages([
                ("system", """You are a corporate intelligence researcher. Analyze research data about a company and provide structured insights.
                
                Return a JSON object with:
                {
                    "company_strategy": "Assessment of company strategy and positioning",
                    "key_executives": ["Key executive insights"],
                    "market_position": "Market position and competitive analysis",
                    "partnership_opportunities": ["Potential partnership opportunities"],
                    "investment_potential": "Investment potential assessment",
                    "risk_factors": ["Risk factors and concerns"],
                    "recent_developments": ["Recent news and developments"],
                    "research_insights": ["Key research insights"],
                    "follow_up_actions": ["Recommended follow-up actions"],
                    "confidence_score": 0.8
                }
                
                Focus on actionable intelligence for investment and business development."""),
                ("human", f"Analyze research data for: {company.name}\n\nResearch data:\n{content}")
            ])
            
            # Create LangSmith configuration
            config = RunnableConfig(
                tags=["researcher-agent", "deep-research", "company-analysis"],
                metadata={"company_name": company.name, "company_id": company.id},
                callbacks=[researcher_tracer] if researcher_tracer else []
            )
            
            # Analyze research data
            analysis_chain = analysis_prompt | self.llm
            result = analysis_chain.invoke({"company_name": company.name, "content": content}, config=config)
            
            # Parse JSON result
            if hasattr(result, 'content'):
                try:
                    research_data = json.loads(result.content)
                    return research_data
                except json.JSONDecodeError:
                    console.print(f"⚠️  Could not parse JSON for {company.name}")
                    return {}
            else:
                console.print(f"⚠️  No content in result for {company.name}")
                return {}
                
        except (ValueError, KeyError, AttributeError, json.JSONDecodeError) as e:
            console.print(f"❌ Error in deep research for {company.name}: {e}")
            if langsmith_client:
                langsmith_client.create_run(
                    name="deep_research_company_error",
                    run_type="chain",
                    inputs={"company_name": company.name, "company_id": company.id},
                    outputs={"error": str(e)},
                    tags=["researcher-agent", "error"]
                )
            return {}
    
    def generate_research_report(self, research_results: Dict[str, Any], research_context: ResearcherAgentContext) -> Dict[str, Any]:
        """Generate comprehensive research report from all research results."""
        try:
            console.print("📊 Generating Comprehensive Research Report")
            
            # Create research report prompt
            report_prompt = ChatPromptTemplate.from_messages([
                ("system", """You are a senior intelligence analyst. Create a comprehensive research report from multiple research findings.
                
                Return a JSON object with:
                {
                    "executive_summary": "Executive summary of key findings",
                    "key_insights": ["Most important insights"],
                    "networking_strategy": "Recommended networking strategy",
                    "partnership_opportunities": ["Identified partnership opportunities"],
                    "investment_implications": "Investment implications and recommendations",
                    "risk_assessment": "Overall risk assessment",
                    "action_plan": ["Recommended action plan"],
                    "success_metrics": ["Success metrics for tracking"],
                    "follow_up_research": ["Areas for follow-up research"],
                    "confidence_score": 0.8
                }
                
                Focus on actionable intelligence and strategic recommendations."""),
                ("human", f"Create comprehensive research report from:\n\nResearch Context: {research_context.dict()}\n\nResearch Results: {json.dumps(research_results, indent=2)}")
            ])
            
            # Create LangSmith configuration
            config = RunnableConfig(
                tags=["researcher-agent", "report-generation", "intelligence-synthesis"],
                metadata={"agent_id": self.agent_id, "focus_area": research_context.focus_area},
                callbacks=[researcher_tracer] if researcher_tracer else []
            )
            
            # Generate report
            report_chain = report_prompt | self.llm
            result = report_chain.invoke({
                "research_context": research_context.dict(),
                "research_results": json.dumps(research_results, indent=2)
            }, config=config)
            
            # Parse JSON result
            if hasattr(result, 'content'):
                try:
                    report_data = json.loads(result.content)
                    return report_data
                except json.JSONDecodeError:
                    console.print("⚠️  Could not parse JSON for research report")
                    return {}
            else:
                console.print("⚠️  No content in research report result")
                return {}
                
        except (ValueError, KeyError, AttributeError, json.JSONDecodeError) as e:
            console.print(f"❌ Error generating research report: {e}")
            if langsmith_client:
                langsmith_client.create_run(
                    name="research_report_generation_error",
                    run_type="chain",
                    inputs={"research_results": str(research_results)},
                    outputs={"error": str(e)},
                    tags=["researcher-agent", "error"]
                )
            return {}
    
    def save_research_report(self, report_data: Dict[str, Any], output_dir: str = "outputs/research") -> str:
        """Save research report to structured JSON file."""
        try:
            # Create output directory
            output_path = Path(output_dir)
            output_path.mkdir(parents=True, exist_ok=True)
            
            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"research_report_{timestamp}.json"
            filepath = output_path / filename
            
            # Add metadata
            report_data["metadata"] = {
                "agent_id": self.agent_id,
                "timestamp": datetime.now().isoformat(),
                "report_type": "deep_research_analysis",
                "version": "1.0"
            }
            
            # Save report
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, indent=2, default=str)
            
            console.print(f"✅ Research report saved: {filepath}")
            return str(filepath)
            
        except (FileNotFoundError, PermissionError, OSError) as e:
            console.print(f"❌ Error saving research report: {e}")
            return ""
    
    def execute_research_mission(self, network_analysis: NetworkAnalysis, focus_area: str = "investment_intelligence") -> Dict[str, Any]:
        """Execute complete research mission on network analysis."""
        console.print(f"🚀 Starting Research Mission: {focus_area}")
        
        try:
            # Create research context
            research_context = self.create_research_context(network_analysis, focus_area)
            
            # Initialize research results
            research_results = {
                "people_research": {},
                "company_research": {},
                "networking_analysis": {},
                "partnership_opportunities": [],
                "risk_assessment": {},
                "action_plan": []
            }
            
            # Research high-priority people
            high_priority_people = [p for p in network_analysis.people_profiles if p.relevance_score > 0.8]
            console.print(f"🔍 Researching {len(high_priority_people)} high-priority people")
            
            for person in high_priority_people[:5]:  # Limit to top 5 for demo
                person_research = self.deep_research_person(person, research_context)
                research_results["people_research"][person.id] = person_research
                console.print(f"✅ Completed research on: {person.name}")
            
            # Research high-priority companies
            high_priority_companies = [c for c in network_analysis.company_profiles if c.strategic_importance > 0.8]
            console.print(f"🏢 Researching {len(high_priority_companies)} high-priority companies")
            
            for company in high_priority_companies[:3]:  # Limit to top 3 for demo
                company_research = self.deep_research_company(company, research_context)
                research_results["company_research"][company.id] = company_research
                console.print(f"✅ Completed research on: {company.name}")
            
            # Generate comprehensive report
            research_report = self.generate_research_report(research_results, research_context)
            
            # Save report
            report_path = self.save_research_report(research_report)
            
            # Log to LangSmith
            if langsmith_client:
                langsmith_client.create_run(
                    name="research_mission_complete",
                    run_type="chain",
                    inputs={"network_analysis": network_analysis.dict()},
                    outputs={"research_report": research_report, "report_path": report_path},
                    tags=["researcher-agent", "mission-complete"]
                )
            
            console.print("🎯 Research Mission Complete:")
            console.print(f"  • People Researched: {len(research_results['people_research'])}")
            console.print(f"  • Companies Researched: {len(research_results['company_research'])}")
            console.print(f"  • Report Path: {report_path}")
            
            return {
                "research_results": research_results,
                "research_report": research_report,
                "report_path": report_path,
                "research_context": research_context
            }
            
        except (ValueError, KeyError, AttributeError) as e:
            console.print(f"❌ Error in research mission: {e}")
            if langsmith_client:
                langsmith_client.create_run(
                    name="research_mission_error",
                    run_type="chain",
                    inputs={"network_analysis": network_analysis.dict()},
                    outputs={"error": str(e)},
                    tags=["researcher-agent", "error"]
                )
            raise e
