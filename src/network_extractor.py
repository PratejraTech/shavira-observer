"""
Network extraction service using Tavily search and structured data analysis.
Generates comprehensive network profiles for researcher deep agents.
"""

import os
import json
from typing import List, Dict, Any
from datetime import datetime
from pathlib import Path

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableConfig
from langchain_core.tracers import LangChainTracer
from langsmith import Client

from llm import llm
from tools import search_tool
from network_schema import (
    PersonProfile, CompanyProfile, NetworkAnalysis, NetworkingOpportunity,
    ProfessionalRole, SocialMediaProfile, ContactInformation, EducationRecord,
    Skill, SocialPlatform
)
from langsrc import console

# LangSmith Configuration
LANGCHAIN_API_KEY = os.getenv("LANGCHAIN_API_KEY")
langsmith_client = Client() if LANGCHAIN_API_KEY else None
network_tracer = LangChainTracer(
    project_name="network-extraction-analysis",
    client=langsmith_client
) if LANGCHAIN_API_KEY else None

class NetworkExtractor:
    """Extracts and builds network profiles from investment data using Tavily search."""
    
    def __init__(self):
        self.search_tool = search_tool
        self.llm = llm
        
    def extract_people_from_investment_data(self, investment_summary: Any) -> List[str]:
        """Extract people names from investment summary for network research."""
        people_names = []
        
        try:
            # Extract from top stocks
            if hasattr(investment_summary, 'top_stocks') and investment_summary.top_stocks:
                for stock in investment_summary.top_stocks:
                    # Search for company executives
                    if hasattr(stock, 'company_name'):
                        people_names.append(f"{stock.company_name} CEO")
                        people_names.append(f"{stock.company_name} executives")
                        people_names.append(f"{stock.company_name} leadership team")
            
            # Extract from sector focus
            if hasattr(investment_summary, 'sector_focus') and investment_summary.sector_focus:
                for sector in investment_summary.sector_focus:
                    people_names.append(f"{sector} industry leaders")
                    people_names.append(f"{sector} experts")
                    people_names.append(f"{sector} investors")
            
            console.print(f"📊 Extracted {len(people_names)} people search terms from investment data")
            return people_names
            
        except (ValueError, KeyError, AttributeError) as e:
            console.print(f"❌ Error extracting people from investment data: {e}")
            return []
    
    def search_person_with_tavily(self, person_query: str) -> Dict[str, Any]:
        """Search for a person using Tavily and extract structured information."""
        try:
            # Create search query for person
            search_query = f"LinkedIn profile {person_query} professional background career"
            
            # Use Tavily search
            search_result = self.search_tool.invoke({"query": search_query})
            
            if hasattr(search_result, 'content'):
                content = search_result.content
            else:
                content = str(search_result)
            
            # Extract structured information using LLM
            extraction_prompt = ChatPromptTemplate.from_messages([
                ("system", """You are a professional network researcher. Extract structured information about a person from search results.
                
                Return a JSON object with the following structure:
                {
                    "name": "Full name",
                    "current_role": {
                        "title": "Job title",
                        "company": "Company name",
                        "location": "Location",
                        "is_current": true
                    },
                    "social_profiles": [
                        {
                            "platform": "linkedin",
                            "username": "username",
                            "url": "profile_url",
                            "followers_count": 1000,
                            "verified": false
                        }
                    ],
                    "skills": [
                        {
                            "name": "Skill name",
                            "category": "technical",
                            "proficiency_level": "expert"
                        }
                    ],
                    "education": [
                        {
                            "institution": "University name",
                            "degree": "Degree type",
                            "field_of_study": "Field of study",
                            "graduation_year": 2020
                        }
                    ],
                    "professional_history": [
                        {
                            "title": "Previous title",
                            "company": "Previous company",
                            "start_date": "2020-01",
                            "end_date": "2023-12",
                            "is_current": false
                        }
                    ],
                    "contact_info": {
                        "email": "email@example.com",
                        "website": "personal website"
                    },
                    "relevance_score": 0.8,
                    "networking_priority": "high",
                    "research_notes": ["Key insights about this person"],
                    "opportunities": ["Networking opportunities"],
                    "data_sources": ["LinkedIn", "Company website"]
                }
                
                Focus on accuracy and completeness. If information is not available, use null or empty arrays."""),
                ("human", f"Extract structured information about: {person_query}\n\nSearch results:\n{content}")
            ])
            
            # Create LangSmith configuration
            config = RunnableConfig(
                tags=["network-extraction", "person-research", "tavily-search"],
                metadata={"person_query": person_query[:100]},
                callbacks=[network_tracer] if network_tracer else []
            )
            
            # Extract structured data
            extraction_chain = extraction_prompt | self.llm
            result = extraction_chain.invoke({"person_query": person_query, "content": content}, config=config)
            
            # Parse JSON result
            if hasattr(result, 'content'):
                try:
                    person_data = json.loads(result.content)
                    return person_data
                except json.JSONDecodeError:
                    console.print(f"⚠️  Could not parse JSON for {person_query}")
                    return {}
            else:
                console.print(f"⚠️  No content in result for {person_query}")
                return {}
                
        except (ValueError, KeyError, AttributeError, json.JSONDecodeError) as e:
            console.print(f"❌ Error searching for person {person_query}: {e}")
            if langsmith_client:
                langsmith_client.create_run(
                    name="person_search_error",
                    run_type="chain",
                    inputs={"person_query": person_query},
                    outputs={"error": str(e)},
                    tags=["network-extraction", "error"]
                )
            return {}
    
    def search_company_with_tavily(self, company_name: str) -> Dict[str, Any]:
        """Search for a company using Tavily and extract structured information."""
        try:
            # Create search query for company
            search_query = f"{company_name} company executives leadership team LinkedIn"
            
            # Use Tavily search
            search_result = self.search_tool.invoke({"query": search_query})
            
            if hasattr(search_result, 'content'):
                content = search_result.content
            else:
                content = str(search_result)
            
            # Extract structured information using LLM
            extraction_prompt = ChatPromptTemplate.from_messages([
                ("system", """You are a company research specialist. Extract structured information about a company from search results.
                
                Return a JSON object with the following structure:
                {
                    "name": "Company name",
                    "ticker": "STOCK_TICKER",
                    "industry": "Industry sector",
                    "size": "large",
                    "headquarters": "City, State, Country",
                    "website": "https://company.com",
                    "description": "Company description",
                    "executives": [
                        {
                            "name": "Executive name",
                            "title": "CEO",
                            "linkedin_url": "https://linkedin.com/in/executive"
                        }
                    ],
                    "board_members": [
                        {
                            "name": "Board member name",
                            "title": "Board member",
                            "linkedin_url": "https://linkedin.com/in/boardmember"
                        }
                    ],
                    "key_employees": [
                        {
                            "name": "Employee name",
                            "title": "VP Engineering",
                            "linkedin_url": "https://linkedin.com/in/employee"
                        }
                    ],
                    "influence_score": 0.9,
                    "strategic_importance": 0.8,
                    "data_sources": ["Company website", "LinkedIn", "SEC filings"]
                }
                
                Focus on identifying key people and their LinkedIn profiles."""),
                ("human", f"Extract structured information about company: {company_name}\n\nSearch results:\n{content}")
            ])
            
            # Create LangSmith configuration
            config = RunnableConfig(
                tags=["network-extraction", "company-research", "tavily-search"],
                metadata={"company_name": company_name[:100]},
                callbacks=[network_tracer] if network_tracer else []
            )
            
            # Extract structured data
            extraction_chain = extraction_prompt | self.llm
            result = extraction_chain.invoke({"company_name": company_name, "content": content}, config=config)
            
            # Parse JSON result
            if hasattr(result, 'content'):
                try:
                    company_data = json.loads(result.content)
                    return company_data
                except json.JSONDecodeError:
                    console.print(f"⚠️  Could not parse JSON for company {company_name}")
                    return {}
            else:
                console.print(f"⚠️  No content in result for company {company_name}")
                return {}
                
        except (ValueError, KeyError, AttributeError, json.JSONDecodeError) as e:
            console.print(f"❌ Error searching for company {company_name}: {e}")
            if langsmith_client:
                langsmith_client.create_run(
                    name="company_search_error",
                    run_type="chain",
                    inputs={"company_name": company_name},
                    outputs={"error": str(e)},
                    tags=["network-extraction", "error"]
                )
            return {}
    
    def build_person_profile(self, person_data: Dict[str, Any], person_id: str) -> PersonProfile:
        """Build a PersonProfile from extracted data."""
        try:
            # Build professional roles
            professional_history = []
            if "professional_history" in person_data and person_data["professional_history"]:
                for role_data in person_data["professional_history"]:
                    role = ProfessionalRole(
                        title=role_data.get("title", ""),
                        company=role_data.get("company", ""),
                        location=role_data.get("location"),
                        start_date=role_data.get("start_date"),
                        end_date=role_data.get("end_date"),
                        is_current=role_data.get("is_current", False)
                    )
                    professional_history.append(role)
            
            # Build current role
            current_role = None
            if "current_role" in person_data and person_data["current_role"]:
                role_data = person_data["current_role"]
                current_role = ProfessionalRole(
                    title=role_data.get("title", ""),
                    company=role_data.get("company", ""),
                    location=role_data.get("location"),
                    is_current=True
                )
            
            # Build social profiles
            social_profiles = []
            if "social_profiles" in person_data and person_data["social_profiles"]:
                for profile_data in person_data["social_profiles"]:
                    profile = SocialMediaProfile(
                        platform=SocialPlatform(profile_data.get("platform", "linkedin")),
                        username=profile_data.get("username", ""),
                        url=profile_data.get("url", ""),
                        followers_count=profile_data.get("followers_count"),
                        verified=profile_data.get("verified", False)
                    )
                    social_profiles.append(profile)
            
            # Build skills
            skills = []
            if "skills" in person_data and person_data["skills"]:
                for skill_data in person_data["skills"]:
                    skill = Skill(
                        name=skill_data.get("name", ""),
                        category=skill_data.get("category", "technical"),
                        proficiency_level=skill_data.get("proficiency_level"),
                        endorsements=skill_data.get("endorsements")
                    )
                    skills.append(skill)
            
            # Build education
            education = []
            if "education" in person_data and person_data["education"]:
                for edu_data in person_data["education"]:
                    education_record = EducationRecord(
                        institution=edu_data.get("institution", ""),
                        degree=edu_data.get("degree"),
                        field_of_study=edu_data.get("field_of_study"),
                        graduation_year=edu_data.get("graduation_year")
                    )
                    education.append(education_record)
            
            # Build contact information
            contact_info = None
            if "contact_info" in person_data and person_data["contact_info"]:
                contact_data = person_data["contact_info"]
                contact_info = ContactInformation(
                    email=contact_data.get("email"),
                    website=contact_data.get("website")
                )
            
            # Create PersonProfile
            profile = PersonProfile(
                id=person_id,
                name=person_data.get("name", "Unknown"),
                current_role=current_role,
                professional_history=professional_history,
                education=education,
                skills=skills,
                social_profiles=social_profiles,
                contact_info=contact_info,
                relevance_score=person_data.get("relevance_score", 0.5),
                networking_priority=person_data.get("networking_priority", "medium"),
                research_notes=person_data.get("research_notes", []),
                opportunities=person_data.get("opportunities", []),
                data_sources=person_data.get("data_sources", []),
                confidence_score=0.8
            )
            
            return profile
            
        except (ValueError, KeyError, AttributeError) as e:
            console.print(f"❌ Error building person profile: {e}")
            # Return minimal profile
            return PersonProfile(
                id=person_id,
                name=person_data.get("name", "Unknown"),
                confidence_score=0.1
            )
    
    def build_company_profile(self, company_data: Dict[str, Any], company_id: str) -> CompanyProfile:
        """Build a CompanyProfile from extracted data."""
        try:
            # Extract key people IDs (simplified for now)
            executives = []
            board_members = []
            key_employees = []
            
            if "executives" in company_data and company_data["executives"]:
                executives = [f"exec_{i}" for i in range(len(company_data["executives"]))]
            
            if "board_members" in company_data and company_data["board_members"]:
                board_members = [f"board_{i}" for i in range(len(company_data["board_members"]))]
            
            if "key_employees" in company_data and company_data["key_employees"]:
                key_employees = [f"emp_{i}" for i in range(len(company_data["key_employees"]))]
            
            # Create CompanyProfile
            profile = CompanyProfile(
                id=company_id,
                name=company_data.get("name", "Unknown Company"),
                ticker=company_data.get("ticker"),
                industry=company_data.get("industry"),
                size=company_data.get("size"),
                headquarters=company_data.get("headquarters"),
                website=company_data.get("website"),
                description=company_data.get("description"),
                executives=executives,
                board_members=board_members,
                key_employees=key_employees,
                influence_score=company_data.get("influence_score", 0.5),
                strategic_importance=company_data.get("strategic_importance", 0.5),
                data_sources=company_data.get("data_sources", [])
            )
            
            return profile
            
        except (ValueError, KeyError, AttributeError) as e:
            console.print(f"❌ Error building company profile: {e}")
            # Return minimal profile
            return CompanyProfile(
                id=company_id,
                name=company_data.get("name", "Unknown Company"),
                confidence_score=0.1
            )
    
    def generate_networking_opportunities(self, people_profiles: List[PersonProfile]) -> List[NetworkingOpportunity]:
        """Generate networking opportunities from people profiles."""
        opportunities = []
        
        for person in people_profiles:
            if person.relevance_score > 0.7:  # High relevance threshold
                opportunity = NetworkingOpportunity(
                    person_id=person.id,
                    opportunity_type="professional_networking",
                    priority=person.networking_priority,
                    rationale=f"High relevance to investment thesis (score: {person.relevance_score:.2f})",
                    approach_strategy="Connect through mutual industry contacts and LinkedIn",
                    introduction_method="LinkedIn connection request with personalized message",
                    conversation_starters=[
                        f"Discuss {person.current_role.company if person.current_role else 'their company'}",
                        "Share insights about industry trends",
                        "Explore potential collaboration opportunities"
                    ],
                    potential_value=f"Access to {person.current_role.company if person.current_role else 'their network'}",
                    timeline="Within 2 weeks",
                    success_metrics=[
                        "Successful LinkedIn connection",
                        "Meaningful conversation exchange",
                        "Potential for future collaboration"
                    ],
                    research_notes=person.research_notes,
                    risk_factors=["May not respond to connection requests", "Competing priorities"]
                )
                opportunities.append(opportunity)
        
        return opportunities
    
    def save_network_analysis(self, network_analysis: NetworkAnalysis, output_dir: str = "outputs/networks") -> str:
        """Save network analysis to structured JSON file."""
        try:
            # Create output directory
            output_path = Path(output_dir)
            output_path.mkdir(parents=True, exist_ok=True)
            
            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"network_analysis_{timestamp}.json"
            filepath = output_path / filename
            
            # Convert to dict and save
            network_data = network_analysis.dict()
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(network_data, f, indent=2, default=str)
            
            console.print(f"✅ Network analysis saved: {filepath}")
            return str(filepath)
            
        except (FileNotFoundError, PermissionError, OSError) as e:
            console.print(f"❌ Error saving network analysis: {e}")
            return ""
    
    def extract_network_from_investment_data(self, investment_summary: Any) -> NetworkAnalysis:
        """Main method to extract network from investment data."""
        console.print("🔍 Starting Network Extraction from Investment Data")
        
        try:
            # Extract people search terms
            people_queries = self.extract_people_from_investment_data(investment_summary)
            
            # Search for people using Tavily
            people_profiles = []
            for i, query in enumerate(people_queries[:10]):  # Limit to top 10
                console.print(f"🔍 Searching for: {query}")
                person_data = self.search_person_with_tavily(query)
                
                if person_data:
                    person_id = f"person_{i+1}"
                    profile = self.build_person_profile(person_data, person_id)
                    people_profiles.append(profile)
                    console.print(f"✅ Created profile for: {profile.name}")
            
            # Extract company names and search for companies
            company_profiles = []
            if hasattr(investment_summary, 'top_stocks') and investment_summary.top_stocks:
                for i, stock in enumerate(investment_summary.top_stocks):
                    if hasattr(stock, 'company_name'):
                        console.print(f"🏢 Searching for company: {stock.company_name}")
                        company_data = self.search_company_with_tavily(stock.company_name)
                        
                        if company_data:
                            company_id = f"company_{i+1}"
                            profile = self.build_company_profile(company_data, company_id)
                            company_profiles.append(profile)
                            console.print(f"✅ Created company profile for: {profile.name}")
            
            # Generate networking opportunities
            networking_opportunities = self.generate_networking_opportunities(people_profiles)
            
            # Create network analysis
            network_analysis = NetworkAnalysis(
                analysis_id=f"network_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                people_profiles=people_profiles,
                company_profiles=company_profiles,
                networking_opportunities=networking_opportunities,
                total_people=len(people_profiles),
                total_companies=len(company_profiles),
                key_influencers=[p.id for p in people_profiles if p.influence_score > 0.7],
                strategic_connections=[p.id for p in people_profiles if p.relevance_score > 0.8],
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
            
            console.print("📊 Network Analysis Complete:")
            console.print(f"  • People Profiles: {len(people_profiles)}")
            console.print(f"  • Company Profiles: {len(company_profiles)}")
            console.print(f"  • Networking Opportunities: {len(networking_opportunities)}")
            console.print(f"  • Key Influencers: {len(network_analysis.key_influencers)}")
            
            return network_analysis
            
        except (ValueError, KeyError, AttributeError) as e:
            console.print(f"❌ Error in network extraction: {e}")
            if langsmith_client:
                langsmith_client.create_run(
                    name="network_extraction_error",
                    run_type="chain",
                    inputs={"investment_summary": str(investment_summary)},
                    outputs={"error": str(e)},
                    tags=["network-extraction", "error"]
                )
            raise e
