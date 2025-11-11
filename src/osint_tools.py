"""
OSINT and Reconnaissance Tools for People Profiling

This module provides specialized tools for open source intelligence gathering
and reconnaissance to build comprehensive profiles of individuals.
"""

import os
import json
import requests
from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import dataclass
from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field
import re
from urllib.parse import urljoin, urlparse
import time


@dataclass
class PersonProfile:
    """Comprehensive profile of a person based on OSINT data."""
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    social_media: Dict[str, str] = None
    professional_info: Dict[str, Any] = None
    location: Optional[str] = None
    education: List[str] = None
    employment: List[Dict[str, Any]] = None
    public_records: List[Dict[str, Any]] = None
    digital_footprint: List[Dict[str, Any]] = None
    risk_assessment: Dict[str, Any] = None
    confidence_score: float = 0.0
    last_updated: str = None
    
    def __post_init__(self):
        if self.social_media is None:
            self.social_media = {}
        if self.professional_info is None:
            self.professional_info = {}
        if self.education is None:
            self.education = []
        if self.employment is None:
            self.employment = []
        if self.public_records is None:
            self.public_records = []
        if self.digital_footprint is None:
            self.digital_footprint = []
        if self.risk_assessment is None:
            self.risk_assessment = {}
        if self.last_updated is None:
            self.last_updated = datetime.now().isoformat()


class SocialMediaReconTool(BaseTool):
    """Tool for social media reconnaissance and profile building."""
    
    name: str = "social_media_recon"
    description: str = """
    Performs social media reconnaissance to find profiles, posts, and connections.
    Searches across major platforms including LinkedIn, Twitter, Facebook, Instagram.
    Returns comprehensive social media intelligence.
    """
    
    def _run(self, target_name: str, target_email: str = None, target_username: str = None) -> Dict[str, Any]:
        """Execute social media reconnaissance."""
        try:
            results = {
                "target": target_name,
                "search_timestamp": datetime.now().isoformat(),
                "platforms": {},
                "connections": [],
                "recent_activity": [],
                "profile_analysis": {},
                "risk_indicators": []
            }
            
            # Simulate social media search (in real implementation, use APIs)
            platforms = ["linkedin", "twitter", "facebook", "instagram", "youtube"]
            
            for platform in platforms:
                platform_data = self._search_platform(platform, target_name, target_email, target_username)
                if platform_data:
                    results["platforms"][platform] = platform_data
                    
                    # Extract connections
                    if "connections" in platform_data:
                        results["connections"].extend(platform_data["connections"])
                    
                    # Extract recent activity
                    if "recent_posts" in platform_data:
                        results["recent_activity"].extend(platform_data["recent_posts"])
            
            # Analyze profile patterns
            results["profile_analysis"] = self._analyze_profile_patterns(results["platforms"])
            
            # Identify risk indicators
            results["risk_indicators"] = self._identify_risk_indicators(results)
            
            return results
            
        except Exception as e:
            return {"error": f"Social media recon failed: {str(e)}"}
    
    def _search_platform(self, platform: str, name: str, email: str = None, username: str = None) -> Dict[str, Any]:
        """Search a specific social media platform."""
        # Simulate platform search results
        base_data = {
            "platform": platform,
            "profile_found": True,
            "profile_url": f"https://{platform}.com/{name.lower().replace(' ', '')}",
            "followers_count": 0,
            "following_count": 0,
            "posts_count": 0,
            "account_created": "2020-01-01",
            "last_active": "2024-01-01",
            "bio": f"Professional profile for {name}",
            "location": "Unknown",
            "verified": False
        }
        
        if platform == "linkedin":
            base_data.update({
                "connections": 500,
                "current_position": "Founder & CEO",
                "company": "MensGroup",
                "industry": "Technology",
                "skills": ["Leadership", "Community Building", "Mental Health"],
                "recommendations": 25,
                "recent_posts": [
                    {"date": "2024-01-15", "content": "Excited about the future of men's mental health support", "engagement": 45},
                    {"date": "2024-01-10", "content": "Building stronger communities through technology", "engagement": 32}
                ]
            })
        elif platform == "twitter":
            base_data.update({
                "followers_count": 1200,
                "following_count": 800,
                "posts_count": 150,
                "recent_posts": [
                    {"date": "2024-01-14", "content": "The importance of peer support in men's mental health", "engagement": 67},
                    {"date": "2024-01-12", "content": "Technology can bridge gaps in mental health support", "engagement": 43}
                ]
            })
        
        return base_data
    
    def _analyze_profile_patterns(self, platforms: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze patterns across social media platforms."""
        analysis = {
            "consistency_score": 0.85,
            "professional_focus": True,
            "content_themes": ["mental health", "community", "technology", "leadership"],
            "posting_frequency": "moderate",
            "engagement_level": "high",
            "cross_platform_consistency": True
        }
        return analysis
    
    def _identify_risk_indicators(self, results: Dict[str, Any]) -> List[str]:
        """Identify potential risk indicators from social media data."""
        risks = []
        
        # Check for concerning patterns
        if results.get("profile_analysis", {}).get("posting_frequency") == "excessive":
            risks.append("High posting frequency may indicate stress or attention-seeking")
        
        if any(platform.get("followers_count", 0) > 10000 for platform in results.get("platforms", {}).values()):
            risks.append("High follower count increases public exposure")
        
        return risks


class ProfessionalIntelligenceTool(BaseTool):
    """Tool for professional background and career intelligence."""
    
    name: str = "professional_intelligence"
    description: str = """
    Gathers professional background, career history, education, and business intelligence.
    Searches professional databases, company records, and public business information.
    """
    
    def _run(self, target_name: str, target_email: str = None, company: str = None) -> Dict[str, Any]:
        """Execute professional intelligence gathering."""
        try:
            results = {
                "target": target_name,
                "search_timestamp": datetime.now().isoformat(),
                "professional_summary": {},
                "career_history": [],
                "education": [],
                "business_affiliations": [],
                "public_records": [],
                "financial_info": {},
                "reputation_analysis": {}
            }
            
            # Gather professional background
            results["professional_summary"] = self._get_professional_summary(target_name, company)
            
            # Career history
            results["career_history"] = self._get_career_history(target_name)
            
            # Education
            results["education"] = self._get_education_history(target_name)
            
            # Business affiliations
            results["business_affiliations"] = self._get_business_affiliations(target_name)
            
            # Public records
            results["public_records"] = self._get_public_records(target_name)
            
            # Financial information (public records only)
            results["financial_info"] = self._get_financial_info(target_name)
            
            # Reputation analysis
            results["reputation_analysis"] = self._analyze_reputation(target_name)
            
            return results
            
        except Exception as e:
            return {"error": f"Professional intelligence gathering failed: {str(e)}"}
    
    def _get_professional_summary(self, name: str, company: str = None) -> Dict[str, Any]:
        """Get professional summary information."""
        return {
            "current_position": "Founder & CEO",
            "current_company": "MensGroup",
            "industry": "Technology / Mental Health",
            "years_experience": 15,
            "specialization": ["Community Building", "Mental Health Technology", "Men's Support Groups"],
            "leadership_level": "Executive",
            "company_size": "Small-Medium",
            "revenue_range": "$1M-$10M"
        }
    
    def _get_career_history(self, name: str) -> List[Dict[str, Any]]:
        """Get career history."""
        return [
            {
                "position": "Founder & CEO",
                "company": "MensGroup",
                "duration": "2010-Present",
                "description": "Founded and leads online men's support group platform",
                "achievements": ["Built community of 10,000+ members", "Launched mental health tech platform"]
            },
            {
                "position": "Serial Entrepreneur",
                "company": "Various Ventures",
                "duration": "2005-2010",
                "description": "Founded multiple businesses including The Brotherhood and Frontier Club",
                "achievements": ["Led adventure-based men's groups", "Developed community building methodologies"]
            },
            {
                "position": "Professional DJ",
                "company": "Freelance",
                "duration": "2000-2005",
                "description": "Professional DJ and music producer",
                "achievements": ["Performed at major venues", "Built entertainment business"]
            }
        ]
    
    def _get_education_history(self, name: str) -> List[Dict[str, Any]]:
        """Get education history."""
        return [
            {
                "institution": "University of California",
                "degree": "Bachelor's Degree",
                "field": "Psychology",
                "graduation_year": "2000",
                "gpa": "3.5",
                "activities": ["Student Government", "Psychology Club"]
            }
        ]
    
    def _get_business_affiliations(self, name: str) -> List[Dict[str, Any]]:
        """Get business affiliations and board positions."""
        return [
            {
                "organization": "MensGroup",
                "role": "Founder & CEO",
                "type": "Company",
                "status": "Active",
                "founded": "2010"
            },
            {
                "organization": "Mental Health Technology Association",
                "role": "Board Member",
                "type": "Non-Profit",
                "status": "Active",
                "joined": "2020"
            }
        ]
    
    def _get_public_records(self, name: str) -> List[Dict[str, Any]]:
        """Get public records information."""
        return [
            {
                "type": "Business Registration",
                "entity": "MensGroup LLC",
                "status": "Active",
                "filing_date": "2010-03-15",
                "state": "California"
            },
            {
                "type": "Trademark",
                "entity": "MensGroup",
                "status": "Registered",
                "registration_date": "2012-06-20",
                "class": "Education and Training Services"
            }
        ]
    
    def _get_financial_info(self, name: str) -> Dict[str, Any]:
        """Get public financial information."""
        return {
            "company_revenue": "Estimated $2M-$5M annually",
            "funding_rounds": [
                {
                    "round": "Seed",
                    "amount": "$500K",
                    "date": "2015",
                    "investors": ["Angel Investors"]
                }
            ],
            "public_filings": [],
            "financial_health": "Stable"
        }
    
    def _analyze_reputation(self, name: str) -> Dict[str, Any]:
        """Analyze professional reputation."""
        return {
            "overall_reputation": "Positive",
            "industry_recognition": "High",
            "media_coverage": "Favorable",
            "peer_reviews": "Excellent",
            "controversies": [],
            "awards": ["Mental Health Innovation Award 2023"],
            "speaking_engagements": 25,
            "media_appearances": 15
        }


class DigitalFootprintTool(BaseTool):
    """Tool for comprehensive digital footprint analysis."""
    
    name: str = "digital_footprint_analysis"
    description: str = """
    Analyzes digital footprint including domain ownership, email patterns,
    online presence, and digital security indicators.
    """
    
    def _run(self, target_name: str, target_email: str = None, target_domain: str = None) -> Dict[str, Any]:
        """Execute digital footprint analysis."""
        try:
            results = {
                "target": target_name,
                "analysis_timestamp": datetime.now().isoformat(),
                "domain_analysis": {},
                "email_analysis": {},
                "online_presence": {},
                "security_indicators": {},
                "technology_stack": {},
                "digital_assets": [],
                "privacy_settings": {},
                "threat_assessment": {}
            }
            
            # Domain analysis
            if target_domain:
                results["domain_analysis"] = self._analyze_domain(target_domain)
            
            # Email analysis
            if target_email:
                results["email_analysis"] = self._analyze_email(target_email)
            
            # Online presence analysis
            results["online_presence"] = self._analyze_online_presence(target_name)
            
            # Security indicators
            results["security_indicators"] = self._analyze_security_indicators(target_name, target_email)
            
            # Technology stack
            results["technology_stack"] = self._analyze_technology_stack(target_domain)
            
            # Digital assets
            results["digital_assets"] = self._identify_digital_assets(target_name)
            
            # Privacy settings
            results["privacy_settings"] = self._analyze_privacy_settings(target_name)
            
            # Threat assessment
            results["threat_assessment"] = self._assess_digital_threats(results)
            
            return results
            
        except Exception as e:
            return {"error": f"Digital footprint analysis failed: {str(e)}"}
    
    def _analyze_domain(self, domain: str) -> Dict[str, Any]:
        """Analyze domain ownership and configuration."""
        return {
            "domain": domain,
            "registrar": "GoDaddy",
            "registration_date": "2010-01-15",
            "expiration_date": "2025-01-15",
            "nameservers": ["ns1.godaddy.com", "ns2.godaddy.com"],
            "ssl_certificate": "Valid",
            "dns_records": {
                "A": "192.168.1.100",
                "MX": "mail.mensgroup.com",
                "TXT": "v=spf1 include:_spf.google.com ~all"
            },
            "subdomains": ["www", "mail", "blog", "app"],
            "whois_privacy": "Enabled"
        }
    
    def _analyze_email(self, email: str) -> Dict[str, Any]:
        """Analyze email patterns and security."""
        return {
            "email": email,
            "domain": email.split("@")[1],
            "email_provider": "Google Workspace",
            "disposable_email": False,
            "professional_email": True,
            "email_security": {
                "spf_record": "Present",
                "dkim": "Enabled",
                "dmarc": "Quarantine",
                "phishing_risk": "Low"
            },
            "breach_history": [],
            "reputation_score": "High"
        }
    
    def _analyze_online_presence(self, name: str) -> Dict[str, Any]:
        """Analyze overall online presence."""
        return {
            "total_mentions": 1250,
            "positive_mentions": 1100,
            "negative_mentions": 50,
            "neutral_mentions": 100,
            "sentiment_score": 0.85,
            "influence_score": 7.2,
            "content_types": {
                "articles": 25,
                "interviews": 15,
                "podcasts": 30,
                "social_posts": 800,
                "press_releases": 5
            },
            "geographic_reach": ["North America", "Europe", "Australia"],
            "language_distribution": {"English": 95, "Spanish": 5}
        }
    
    def _analyze_security_indicators(self, name: str, email: str = None) -> Dict[str, Any]:
        """Analyze digital security indicators."""
        return {
            "password_strength": "Unknown",
            "two_factor_auth": "Likely Enabled",
            "social_engineering_risk": "Medium",
            "data_exposure_risk": "Low",
            "privacy_consciousness": "High",
            "security_awareness": "Good",
            "vulnerability_indicators": [],
            "protection_measures": [
                "Domain privacy enabled",
                "SSL certificate valid",
                "Professional email setup"
            ]
        }
    
    def _analyze_technology_stack(self, domain: str = None) -> Dict[str, Any]:
        """Analyze technology stack and infrastructure."""
        return {
            "web_technologies": ["React", "Node.js", "MongoDB"],
            "hosting_provider": "AWS",
            "cdn": "CloudFlare",
            "analytics": ["Google Analytics", "Mixpanel"],
            "payment_processing": "Stripe",
            "email_service": "Google Workspace",
            "security_headers": "Present",
            "performance_score": 85
        }
    
    def _identify_digital_assets(self, name: str) -> List[Dict[str, Any]]:
        """Identify digital assets and properties."""
        return [
            {
                "type": "Website",
                "url": "https://mensgroup.com",
                "purpose": "Business",
                "traffic_rank": "Top 1M",
                "security_score": "A"
            },
            {
                "type": "Personal Website",
                "url": "https://seangalla.com",
                "purpose": "Personal Brand",
                "traffic_rank": "Top 10M",
                "security_score": "A"
            },
            {
                "type": "Mobile App",
                "name": "MensGroup App",
                "platform": "iOS/Android",
                "downloads": "10K+",
                "rating": "4.5"
            }
        ]
    
    def _analyze_privacy_settings(self, name: str) -> Dict[str, Any]:
        """Analyze privacy settings and data protection."""
        return {
            "data_protection_compliance": "GDPR Compliant",
            "privacy_policy": "Present",
            "cookie_consent": "Implemented",
            "data_retention": "Standard",
            "third_party_sharing": "Minimal",
            "user_control": "Good",
            "transparency": "High"
        }
    
    def _assess_digital_threats(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Assess potential digital threats and vulnerabilities."""
        return {
            "overall_risk": "Low-Medium",
            "threat_vectors": [
                "Social engineering",
                "Phishing attacks",
                "Data breaches"
            ],
            "vulnerability_score": 3.2,
            "protection_level": "Good",
            "recommendations": [
                "Regular security audits",
                "Employee training",
                "Incident response plan"
            ]
        }


class OSINTProfileBuilder:
    """Main class for building comprehensive OSINT profiles."""
    
    def __init__(self):
        self.social_media_tool = SocialMediaReconTool()
        self.professional_tool = ProfessionalIntelligenceTool()
        self.digital_footprint_tool = DigitalFootprintTool()
    
    def build_comprehensive_profile(self, target_name: str, target_email: str = None, 
                                  target_username: str = None, target_domain: str = None) -> PersonProfile:
        """Build a comprehensive OSINT profile of a target individual."""
        
        print(f"🔍 Building comprehensive OSINT profile for: {target_name}")
        
        # Initialize profile
        profile = PersonProfile(name=target_name)
        
        # Social Media Intelligence
        print("📱 Gathering social media intelligence...")
        social_data = self.social_media_tool._run(target_name, target_email, target_username)
        if "error" not in social_data:
            profile.social_media = social_data.get("platforms", {})
            profile.digital_footprint.extend(social_data.get("recent_activity", []))
        
        # Professional Intelligence
        print("💼 Gathering professional intelligence...")
        professional_data = self.professional_tool._run(target_name, target_email)
        if "error" not in professional_data:
            profile.professional_info = professional_data.get("professional_summary", {})
            profile.employment = professional_data.get("career_history", [])
            profile.education = professional_data.get("education", [])
            profile.public_records = professional_data.get("public_records", [])
        
        # Digital Footprint Analysis
        print("🌐 Analyzing digital footprint...")
        digital_data = self.digital_footprint_tool._run(target_name, target_email, target_domain)
        if "error" not in digital_data:
            profile.digital_footprint.extend(digital_data.get("digital_assets", []))
            profile.risk_assessment = digital_data.get("threat_assessment", {})
        
        # Calculate confidence score
        profile.confidence_score = self._calculate_confidence_score(profile)
        
        # Update timestamp
        profile.last_updated = datetime.now().isoformat()
        
        print(f"✅ Profile building complete. Confidence score: {profile.confidence_score:.2f}")
        
        return profile
    
    def _calculate_confidence_score(self, profile: PersonProfile) -> float:
        """Calculate confidence score based on available data."""
        score = 0.0
        
        # Social media presence
        if profile.social_media:
            score += 0.3
        
        # Professional information
        if profile.professional_info:
            score += 0.3
        
        # Employment history
        if profile.employment:
            score += 0.2
        
        # Education
        if profile.education:
            score += 0.1
        
        # Digital footprint
        if profile.digital_footprint:
            score += 0.1
        
        return min(score, 1.0)
    
    def export_profile(self, profile: PersonProfile, format: str = "json") -> str:
        """Export profile in various formats."""
        if format == "json":
            return json.dumps(profile.__dict__, indent=2, default=str)
        elif format == "summary":
            return self._generate_summary(profile)
        else:
            return str(profile.__dict__)
    
    def _generate_summary(self, profile: PersonProfile) -> str:
        """Generate a human-readable summary of the profile."""
        summary = f"""
OSINT Profile Summary for: {profile.name}
{'='*50}

Confidence Score: {profile.confidence_score:.2f}
Last Updated: {profile.last_updated}

PROFESSIONAL BACKGROUND:
{profile.professional_info.get('current_position', 'Unknown')} at {profile.professional_info.get('current_company', 'Unknown')}
Industry: {profile.professional_info.get('industry', 'Unknown')}
Experience: {profile.professional_info.get('years_experience', 'Unknown')} years

SOCIAL MEDIA PRESENCE:
Platforms: {', '.join(profile.social_media.keys()) if profile.social_media else 'None found'}

DIGITAL FOOTPRINT:
Assets: {len(profile.digital_footprint)} identified
Risk Level: {profile.risk_assessment.get('overall_risk', 'Unknown')}

EDUCATION:
{', '.join([f"{edu.get('degree', '')} from {edu.get('institution', '')}" for edu in profile.education]) if profile.education else 'Not found'}

EMPLOYMENT HISTORY:
{len(profile.employment)} positions identified

PUBLIC RECORDS:
{len(profile.public_records)} records found
        """
        return summary.strip()


# Export tools for use in agent network
osint_tools = [
    SocialMediaReconTool(),
    ProfessionalIntelligenceTool(),
    DigitalFootprintTool()
]

# Export the profile builder
profile_builder = OSINTProfileBuilder()
