"""
SAM.gov Opportunity Scraper
Layer 1: The Watchtower

Monitors SAM.gov for IT/Cybersecurity contract opportunities
and filters them based on relevance keywords.
"""

import requests
from datetime import datetime, timedelta
import os
import json
from dotenv import load_dotenv

load_dotenv()


class SAMWatchtower:
    """
    Scrapes and filters IT/Cybersecurity opportunities from SAM.gov
    """
    
    def __init__(self):
        self.api_key = os.getenv("SAM_API_KEY")
        self.base_url = "https://api.sam.gov/opportunities/v2/search"
        
        # IT/Cybersecurity NAICS codes
        self.target_naics = [
            "541512",  # Computer Systems Design Services
            "541511",  # Custom Computer Programming Services
            "541513",  # Computer Facilities Management Services
            "541519",  # Other Computer Related Services
            "541690",  # Other Scientific and Technical Consulting
            "561621",  # Security Systems Services (except Locksmiths)
            "518210",  # Data Processing, Hosting, and Related Services
            "541330",  # Engineering Services
            "541715",  # R&D in Physical, Engineering, and Life Sciences
        ]
        
        # Keywords that signal strong IT/Cyber opportunities
        self.positive_keywords = [
            # Cybersecurity specific
            "cybersecurity", "cyber security", "information security", 
            "network security", "endpoint security", "cloud security",
            "zero trust", "siem", "soc", "security operations",
            "penetration testing", "pen test", "vulnerability assessment",
            "incident response", "threat intelligence", "threat hunting",
            "security assessment", "security audit", "compliance assessment",
            
            # Compliance frameworks
            "fedramp", "fisma", "nist", "rmf", "cmmc", "ato", "ato authorization",
            "800-53", "800-171", "cybersecurity maturity",
            
            # Cloud & Infrastructure
            "cloud migration", "aws", "azure", "gcp", "google cloud",
            "devops", "devsecops", "infrastructure as code", "iaac",
            "kubernetes", "containerization", "docker", "microservices",
            
            # Software Development
            "software development", "application development", "agile",
            "system integration", "api development", "full stack",
            "modernization", "legacy modernization", "digital transformation",
            
            # IT Services
            "it support", "help desk", "managed services", "msp",
            "network engineering", "system administration",
            "it infrastructure", "data center",
            
            # Data & AI
            "data analytics", "data engineering", "machine learning",
            "artificial intelligence", "business intelligence",
        ]
        
        # Keywords that indicate wrong-fit opportunities
        self.negative_keywords = [
            "janitorial", "cleaning", "custodial",
            "food service", "catering", "cafeteria",
            "construction", "building", "renovation", "hvac",
            "furniture", "office supplies",
            "vehicle", "fleet", "transportation",
            "medical supplies", "pharmaceutical",
            "landscaping", "grounds maintenance",
            "printing", "copying",
            "guard service", "physical security",  # Different from cybersecurity
            "moving services", "relocation",
        ]
    
    def fetch_opportunities(self, days_back: int = 7) -> list:
        """
        Fetch IT/Cyber opportunities from SAM.gov
        
        Args:
            days_back: How many days back to search
            
        Returns:
            List of filtered, scored opportunities
        """
        if not self.api_key:
            raise ValueError("SAM_API_KEY not found in environment variables")
        
        posted_from = (datetime.now() - timedelta(days=days_back)).strftime("%m/%d/%Y")
        posted_to = datetime.now().strftime("%m/%d/%Y")
        
        all_opportunities = []
        
        print(f"Fetching opportunities from {posted_from} to {posted_to}...")
        
        for naics in self.target_naics:
            try:
                opportunities = self._fetch_by_naics(naics, posted_from, posted_to)
                all_opportunities.extend(opportunities)
                print(f"  NAICS {naics}: Found {len(opportunities)} opportunities")
            except Exception as e:
                print(f"  NAICS {naics}: Error - {str(e)}")
        
        # Remove duplicates based on noticeId
        unique_opportunities = self._deduplicate(all_opportunities)
        print(f"\nTotal unique opportunities: {len(unique_opportunities)}")
        
        # Apply keyword filtering and scoring
        filtered = self._filter_and_score(unique_opportunities)
        print(f"After keyword filtering: {len(filtered)} opportunities")
        
        return filtered
    
    def _fetch_by_naics(self, naics: str, posted_from: str, posted_to: str) -> list:
        """Fetch opportunities for a specific NAICS code"""
        
        params = {
            "api_key": self.api_key,
            "postedFrom": posted_from,
            "postedTo": posted_to,
            "naicsCode": naics,
            "ptype": "o,k,p",  # Opportunities, Combined Synopsis, Presolicitation
            "limit": 100,
            "offset": 0,
        }
        
        response = requests.get(self.base_url, params=params, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            return data.get("opportunitiesData", [])
        elif response.status_code == 401:
            raise ValueError("Invalid API key")
        else:
            raise Exception(f"API returned status {response.status_code}")
    
    def _deduplicate(self, opportunities: list) -> list:
        """Remove duplicate opportunities based on noticeId"""
        
        seen = set()
        unique = []
        
        for opp in opportunities:
            notice_id = opp.get("noticeId")
            if notice_id and notice_id not in seen:
                seen.add(notice_id)
                unique.append(opp)
        
        return unique
    
    def _filter_and_score(self, opportunities: list) -> list:
        """
        Filter out irrelevant opportunities and score the rest
        
        Scoring logic:
        - Each positive keyword match = +1 point
        - Any negative keyword = discard
        - Minimum score of 2 required
        """
        
        filtered = []
        
        for opp in opportunities:
            title = (opp.get("title") or "").lower()
            description = (opp.get("description") or "").lower()
            combined_text = f"{title} {description}"
            
            # Check for disqualifying keywords
            if any(neg in combined_text for neg in self.negative_keywords):
                continue
            
            # Score based on positive keywords
            score = 0
            matched_keywords = []
            
            for keyword in self.positive_keywords:
                if keyword in combined_text:
                    score += 1
                    matched_keywords.append(keyword)
            
            # Require minimum relevance
            if score >= 2:
                opp["match_score"] = score
                opp["matched_keywords"] = matched_keywords[:5]  # Top 5 for reference
                filtered.append(opp)
        
        # Sort by score (highest first)
        return sorted(filtered, key=lambda x: x.get("match_score", 0), reverse=True)
    
    def get_opportunity_details(self, notice_id: str) -> dict:
        """
        Fetch detailed information for a specific opportunity
        
        Args:
            notice_id: The SAM.gov notice ID
            
        Returns:
            Full opportunity details including attachments info
        """
        
        params = {
            "api_key": self.api_key,
            "noticeid": notice_id,
            "limit": 1,
        }
        
        response = requests.get(self.base_url, params=params, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            opportunities = data.get("opportunitiesData", [])
            return opportunities[0] if opportunities else None
        
        return None
    
    def format_opportunity_summary(self, opp: dict) -> str:
        """Format an opportunity for display"""
        
        return f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 {opp.get('title', 'Untitled')}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Notice ID:    {opp.get('noticeId', 'N/A')}
Agency:       {opp.get('fullParentPathName', 'N/A')}
Type:         {opp.get('type', 'N/A')}
Posted:       {opp.get('postedDate', 'N/A')}
Deadline:     {opp.get('responseDeadLine', 'N/A')}
Set-Aside:    {opp.get('typeOfSetAside', 'None')}
NAICS:        {opp.get('naicsCode', 'N/A')}
Match Score:  {opp.get('match_score', 0)}/10+
Keywords:     {', '.join(opp.get('matched_keywords', []))}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""


def test_watchtower():
    """Test the SAM.gov scraper"""
    
    print("=" * 60)
    print("SILENT BID ARCHITECT - Watchtower Test")
    print("=" * 60)
    
    watchtower = SAMWatchtower()
    
    # Fetch last 14 days of opportunities
    opportunities = watchtower.fetch_opportunities(days_back=14)
    
    print(f"\n{'=' * 60}")
    print(f"TOP 10 MATCHES")
    print(f"{'=' * 60}")
    
    for opp in opportunities[:10]:
        print(watchtower.format_opportunity_summary(opp))
    
    # Save results to file for inspection
    output_path = "outputs/watchtower_results.json"
    os.makedirs("outputs", exist_ok=True)
    
    with open(output_path, "w") as f:
        json.dump(opportunities[:50], f, indent=2, default=str)
    
    print(f"\nFull results saved to: {output_path}")
    
    return opportunities


if __name__ == "__main__":
    test_watchtower()
