"""
Structured schema for LinkedIn and social media network analysis.
Provides comprehensive data models for researcher deep agents.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class ConnectionType(str, Enum):
    """Types of professional connections."""
    DIRECT = "direct"
    MUTUAL = "mutual"
    SECOND_DEGREE = "second_degree"
    THIRD_DEGREE = "third_degree"
    INDUSTRY = "industry"
    ALUMNI = "alumni"
    COMPANY = "company"

class SocialPlatform(str, Enum):
    """Social media platforms."""
    LINKEDIN = "linkedin"
    TWITTER = "twitter"
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"
    GITHUB = "github"
    YOUTUBE = "youtube"
    TIKTOK = "tiktok"
    THREADS = "threads"

class ProfessionalRole(BaseModel):
    """Professional role and position information."""
    title: str = Field(description="Job title or position")
    company: str = Field(description="Company name")
    department: Optional[str] = Field(description="Department or division", default=None)
    location: Optional[str] = Field(description="Geographic location", default=None)
    start_date: Optional[str] = Field(description="Start date of role", default=None)
    end_date: Optional[str] = Field(description="End date of role (if applicable)", default=None)
    is_current: bool = Field(description="Whether this is their current role", default=True)
    description: Optional[str] = Field(description="Role description or responsibilities", default=None)

class SocialMediaProfile(BaseModel):
    """Social media profile information."""
    platform: SocialPlatform = Field(description="Social media platform")
    username: str = Field(description="Username or handle")
    url: str = Field(description="Profile URL")
    followers_count: Optional[int] = Field(description="Number of followers", default=None)
    following_count: Optional[int] = Field(description="Number of people they follow", default=None)
    posts_count: Optional[int] = Field(description="Number of posts", default=None)
    verified: bool = Field(description="Whether the account is verified", default=False)
    bio: Optional[str] = Field(description="Profile bio or description", default=None)
    last_active: Optional[str] = Field(description="Last active date", default=None)

class ContactInformation(BaseModel):
    """Contact information for a person."""
    email: Optional[str] = Field(description="Email address", default=None)
    phone: Optional[str] = Field(description="Phone number", default=None)
    website: Optional[str] = Field(description="Personal or company website", default=None)
    address: Optional[str] = Field(description="Physical address", default=None)
    timezone: Optional[str] = Field(description="Timezone", default=None)

class EducationRecord(BaseModel):
    """Education background."""
    institution: str = Field(description="Educational institution name")
    degree: Optional[str] = Field(description="Degree type", default=None)
    field_of_study: Optional[str] = Field(description="Field of study", default=None)
    graduation_year: Optional[int] = Field(description="Graduation year", default=None)
    gpa: Optional[float] = Field(description="GPA if available", default=None)
    activities: List[str] = Field(description="Extracurricular activities", default_factory=list)

class Skill(BaseModel):
    """Professional skill or expertise."""
    name: str = Field(description="Skill name")
    category: str = Field(description="Skill category (e.g., technical, soft skills)")
    proficiency_level: Optional[str] = Field(description="Proficiency level", default=None)
    endorsements: Optional[int] = Field(description="Number of endorsements", default=None)
    years_experience: Optional[int] = Field(description="Years of experience", default=None)

class NetworkConnection(BaseModel):
    """Connection between people in the network."""
    person_id: str = Field(description="ID of the connected person")
    connection_type: ConnectionType = Field(description="Type of connection")
    strength: float = Field(description="Connection strength (0-1)", ge=0, le=1)
    mutual_connections: int = Field(description="Number of mutual connections", default=0)
    interaction_frequency: Optional[str] = Field(description="How often they interact", default=None)
    last_interaction: Optional[str] = Field(description="Last interaction date", default=None)
    shared_interests: List[str] = Field(description="Shared interests or topics", default_factory=list)
    relationship_context: Optional[str] = Field(description="Context of the relationship", default=None)

class PersonProfile(BaseModel):
    """Comprehensive person profile for network analysis."""
    id: str = Field(description="Unique identifier for the person")
    name: str = Field(description="Full name")
    first_name: Optional[str] = Field(description="First name", default=None)
    last_name: Optional[str] = Field(description="Last name", default=None)
    middle_name: Optional[str] = Field(description="Middle name", default=None)
    nickname: Optional[str] = Field(description="Nickname or preferred name", default=None)
    
    # Professional Information
    current_role: Optional[ProfessionalRole] = Field(description="Current professional role", default=None)
    professional_history: List[ProfessionalRole] = Field(description="Professional history", default_factory=list)
    education: List[EducationRecord] = Field(description="Education background", default_factory=list)
    skills: List[Skill] = Field(description="Professional skills", default_factory=list)
    
    # Social Media Presence
    social_profiles: List[SocialMediaProfile] = Field(description="Social media profiles", default_factory=list)
    contact_info: Optional[ContactInformation] = Field(description="Contact information", default=None)
    
    # Network Information
    connections: List[NetworkConnection] = Field(description="Network connections", default_factory=list)
    network_size: int = Field(description="Total network size", default=0)
    influence_score: float = Field(description="Influence score (0-1)", ge=0, le=1, default=0.0)
    engagement_score: float = Field(description="Engagement score (0-1)", ge=0, le=1, default=0.0)
    
    # Research and Analysis
    relevance_score: float = Field(description="Relevance to investment thesis (0-1)", ge=0, le=1, default=0.0)
    networking_priority: str = Field(description="Networking priority level", default="medium")
    research_notes: List[str] = Field(description="Research notes and insights", default_factory=list)
    opportunities: List[str] = Field(description="Identified opportunities", default_factory=list)
    risks: List[str] = Field(description="Identified risks", default_factory=list)
    
    # Metadata
    data_sources: List[str] = Field(description="Sources of information", default_factory=list)
    last_updated: datetime = Field(description="Last update timestamp", default_factory=datetime.now)
    confidence_score: float = Field(description="Confidence in data accuracy (0-1)", ge=0, le=1, default=0.0)

class CompanyProfile(BaseModel):
    """Company profile for network analysis."""
    id: str = Field(description="Unique identifier for the company")
    name: str = Field(description="Company name")
    ticker: Optional[str] = Field(description="Stock ticker symbol", default=None)
    industry: Optional[str] = Field(description="Industry sector", default=None)
    size: Optional[str] = Field(description="Company size (startup, small, medium, large)", default=None)
    headquarters: Optional[str] = Field(description="Headquarters location", default=None)
    website: Optional[str] = Field(description="Company website", default=None)
    description: Optional[str] = Field(description="Company description", default=None)
    
    # Key People
    executives: List[str] = Field(description="List of executive IDs", default_factory=list)
    board_members: List[str] = Field(description="List of board member IDs", default_factory=list)
    key_employees: List[str] = Field(description="List of key employee IDs", default_factory=list)
    
    # Network Analysis
    network_connections: List[str] = Field(description="Connected person IDs", default_factory=list)
    influence_score: float = Field(description="Company influence score (0-1)", ge=0, le=1, default=0.0)
    strategic_importance: float = Field(description="Strategic importance to investment thesis (0-1)", ge=0, le=1, default=0.0)
    
    # Metadata
    data_sources: List[str] = Field(description="Sources of information", default_factory=list)
    last_updated: datetime = Field(description="Last update timestamp", default_factory=datetime.now)

class NetworkingOpportunity(BaseModel):
    """Specific networking opportunity with actionable steps."""
    person_id: str = Field(description="ID of the person to network with")
    opportunity_type: str = Field(description="Type of networking opportunity")
    priority: str = Field(description="Priority level (high, medium, low)")
    rationale: str = Field(description="Why this person is valuable to network with")
    
    # Actionable Steps
    approach_strategy: str = Field(description="Recommended approach strategy")
    introduction_method: str = Field(description="How to get introduced")
    conversation_starters: List[str] = Field(description="Suggested conversation topics", default_factory=list)
    mutual_connections: List[str] = Field(description="Mutual connection IDs", default_factory=list)
    
    # Expected Outcomes
    potential_value: str = Field(description="Potential value from this connection")
    timeline: str = Field(description="Recommended timeline for outreach")
    success_metrics: List[str] = Field(description="How to measure success", default_factory=list)
    
    # Research Context
    research_notes: List[str] = Field(description="Research notes about this opportunity", default_factory=list)
    risk_factors: List[str] = Field(description="Potential risks or challenges", default_factory=list)

class NetworkAnalysis(BaseModel):
    """Comprehensive network analysis results."""
    analysis_id: str = Field(description="Unique analysis identifier")
    timestamp: datetime = Field(description="Analysis timestamp", default_factory=datetime.now)
    
    # Network Structure
    people_profiles: List[PersonProfile] = Field(description="Individual person profiles", default_factory=list)
    company_profiles: List[CompanyProfile] = Field(description="Company profiles", default_factory=list)
    networking_opportunities: List[NetworkingOpportunity] = Field(description="Networking opportunities", default_factory=list)
    
    # Network Metrics
    total_people: int = Field(description="Total number of people in network", default=0)
    total_companies: int = Field(description="Total number of companies in network", default=0)
    average_network_size: float = Field(description="Average network size per person", default=0.0)
    network_density: float = Field(description="Network density (0-1)", ge=0, le=1, default=0.0)
    
    # Key Insights
    key_influencers: List[str] = Field(description="IDs of key influencers", default_factory=list)
    industry_clusters: Dict[str, List[str]] = Field(description="Industry clusters and member IDs", default_factory=dict)
    geographic_clusters: Dict[str, List[str]] = Field(description="Geographic clusters and member IDs", default_factory=dict)
    
    # Strategic Analysis
    strategic_connections: List[str] = Field(description="Most strategically important person IDs", default_factory=list)
    growth_opportunities: List[str] = Field(description="Identified growth opportunities", default_factory=list)
    risk_factors: List[str] = Field(description="Network-related risk factors", default_factory=list)
    
    # Research Recommendations
    research_priorities: List[str] = Field(description="Research priorities for deep agents", default_factory=list)
    data_gaps: List[str] = Field(description="Identified data gaps", default_factory=list)
    follow_up_actions: List[str] = Field(description="Recommended follow-up actions", default_factory=list)

class ResearcherAgentContext(BaseModel):
    """Context for researcher deep agents."""
    agent_id: str = Field(description="Researcher agent identifier")
    focus_area: str = Field(description="Primary focus area for research")
    target_people: List[str] = Field(description="Target person IDs for research", default_factory=list)
    target_companies: List[str] = Field(description="Target company IDs for research", default_factory=list)
    
    # Research Parameters
    research_depth: str = Field(description="Research depth (shallow, medium, deep)", default="medium")
    data_sources: List[str] = Field(description="Preferred data sources", default_factory=list)
    output_format: str = Field(description="Desired output format", default="structured")
    
    # Network Context
    network_analysis: Optional[NetworkAnalysis] = Field(description="Network analysis context", default=None)
    networking_opportunities: List[NetworkingOpportunity] = Field(description="Relevant networking opportunities", default_factory=list)
    
    # Research Goals
    research_objectives: List[str] = Field(description="Research objectives", default_factory=list)
    success_criteria: List[str] = Field(description="Success criteria", default_factory=list)
    timeline: str = Field(description="Research timeline", default="1 week")
    
    # Metadata
    created_at: datetime = Field(description="Context creation timestamp", default_factory=datetime.now)
    last_updated: datetime = Field(description="Last update timestamp", default_factory=datetime.now)
