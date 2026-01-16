"""
SAM.gov Bulk CSV Scraper - v3
Layer 1: The Watchtower (Bulk Download Edition)

This version uses the daily bulk CSV export from SAM.gov instead of the API.
No rate limits - process thousands of opportunities instantly.

Data Source: https://sam.gov/data-services/Contract%20Opportunities/datagov?privacy=Public
Update Schedule: Daily (typically overnight EST)

Usage:
1. Download the CSV from SAM.gov Data Services
2. Place it in the data/ directory (or specify path)
3. Run this script to filter and score opportunities
"""

import csv
import os
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from dotenv import load_dotenv

load_dotenv()


class SAMBulkWatchtower:
    """
    Processes SAM.gov bulk CSV exports to find IT/Cybersecurity opportunities.
    No API rate limits - works entirely with local CSV files.
    """
    
    # CSV Column mapping (from SAM.gov export)
    COLUMNS = {
        'notice_id': 'NoticeId',
        'title': 'Title',
        'solicitation_number': 'Sol#',
        'department': 'Department/Ind.Agency',
        'sub_tier': 'Sub-Tier',
        'office': 'Office',
        'posted_date': 'PostedDate',
        'type': 'Type',
        'base_type': 'BaseType',
        'set_aside_code': 'SetASideCode',
        'set_aside': 'SetASide',
        'response_deadline': 'ResponseDeadLine',
        'naics_code': 'NaicsCode',
        'classification_code': 'ClassificationCode',
        'pop_city': 'PopCity',
        'pop_state': 'PopState',
        'pop_country': 'PopCountry',
        'active': 'Active',
        'award_number': 'AwardNumber',
        'award_date': 'AwardDate',
        'award_amount': 'Award$',
        'awardee': 'Awardee',
        'primary_contact_name': 'PrimaryContactFullname',
        'primary_contact_email': 'PrimaryContactEmail',
        'primary_contact_phone': 'PrimaryContactPhone',
        'link': 'Link',
        'description': 'Description',
    }
    
    def __init__(self, debug: bool = False):
        self.debug = debug
        
        # IT/Cybersecurity NAICS codes
        self.target_naics = [
            "541512",  # Computer Systems Design Services
            "541511",  # Custom Computer Programming Services
            "541513",  # Computer Facilities Management Services
            "541519",  # Other Computer Related Services
            "518210",  # Data Processing, Hosting, and Related Services
            "541715",  # R&D in Physical, Engineering, and Life Sciences
            "541330",  # Engineering Services
            "541690",  # Other Scientific and Technical Consulting
            "561621",  # Security Systems Services
            "334111",  # Electronic Computer Manufacturing
            "334118",  # Computer Terminal and Other Computer Peripheral Equipment
            "511210",  # Software Publishers
            "517110",  # Wired Telecommunications Carriers
            "517210",  # Wireless Telecommunications Carriers
            "517911",  # Telecommunications Resellers
            "519190",  # All Other Information Services
        ]
        
        # Positive keywords (IT/Cyber focused)
        self.positive_keywords = [
            # Core IT
            "software", "system", "network", "data", "cloud", 
            "computer", "digital", "technology", "application", 
            "database", "server", "infrastructure", "platform", "web",
            "information technology", "it support", "it services",
            
            # Security/Cyber
            "security", "cyber", "cybersecurity", "secure", "protection",
            "vulnerability", "penetration", "threat", "incident",
            "siem", "soc", "firewall", "encryption",
            
            # Development
            "development", "programming", "developer", "coding",
            "agile", "devops", "devsecops", "engineering", "scrum",
            "api", "microservice", "fullstack", "frontend", "backend",
            
            # Cloud/Infrastructure
            "aws", "azure", "gcp", "amazon web services", "microsoft azure",
            "cloud migration", "cloud computing", "saas", "paas", "iaas",
            "kubernetes", "docker", "container", "virtualization",
            
            # Compliance/Government specific
            "fedramp", "fisma", "nist", "rmf", "ato", "cmmc",
            "800-53", "800-171", "compliance", "authorization",
            "il4", "il5", "impact level",
            
            # Services
            "help desk", "helpdesk", "support services", "managed services",
            "maintenance", "operations", "monitoring",
            
            # Data/Analytics
            "analytics", "data science", "machine learning", "artificial intelligence",
            "ai", "ml", "big data", "business intelligence", "bi",
            
            # Modernization
            "modernization", "transformation", "migration", "upgrade",
            "legacy", "optimization",
        ]
        
        # Negative keywords (definite non-IT)
        self.negative_keywords = [
            "janitorial", "cleaning", "custodial",
            "food service", "catering", "cafeteria",
            "construction", "building renovation", "hvac", "plumbing",
            "furniture", "office supplies", "office furniture",
            "vehicle", "fleet management", "transportation",
            "medical supplies", "pharmaceutical", "medical equipment",
            "landscaping", "grounds maintenance", "lawn",
            "moving services", "relocation services",
            "guard service", "security guard", "physical security",
            "laundry", "linen", "uniform",
            "roofing", "paving", "concrete",
            "painting", "flooring", "carpentry",
        ]
    
    def load_csv(self, csv_path: str) -> List[Dict]:
        """
        Load opportunities from SAM.gov bulk CSV export.
        
        Args:
            csv_path: Path to the CSV file
            
        Returns:
            List of opportunity dictionaries
        """
        if not os.path.exists(csv_path):
            raise FileNotFoundError(f"CSV file not found: {csv_path}")
        
        opportunities = []
        
        # Try multiple encodings
        encodings = ['utf-8-sig', 'utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        
        for encoding in encodings:
            try:
                with open(csv_path, 'r', encoding=encoding, errors='replace') as f:
                    reader = csv.DictReader(f)
                    
                    for row in reader:
                        # Normalize the row (strip whitespace from keys and values)
                        normalized = {}
                        for key, value in row.items():
                            if key:
                                clean_key = key.strip()
                                clean_value = value.strip() if value else ""
                                normalized[clean_key] = clean_value
                        
                        opportunities.append(normalized)
                
                print(f"Loaded {len(opportunities)} opportunities from CSV (encoding: {encoding})")
                return opportunities
                
            except UnicodeDecodeError:
                continue
        
        raise ValueError(f"Could not decode CSV file with any supported encoding")
        return opportunities
    
    def filter_by_naics(self, opportunities: List[Dict]) -> List[Dict]:
        """Filter opportunities by target NAICS codes."""
        
        filtered = []
        for opp in opportunities:
            naics = opp.get('NaicsCode', '')
            if naics in self.target_naics:
                filtered.append(opp)
        
        print(f"After NAICS filter: {len(filtered)} opportunities")
        return filtered
    
    def filter_active_only(self, opportunities: List[Dict]) -> List[Dict]:
        """Filter to only active opportunities."""
        
        filtered = [opp for opp in opportunities if opp.get('Active', '').lower() == 'yes']
        print(f"After active filter: {len(filtered)} opportunities")
        return filtered
    
    def filter_by_type(self, opportunities: List[Dict], 
                       include_types: List[str] = None) -> List[Dict]:
        """
        Filter by opportunity type.
        
        Default includes: Solicitation, Combined Synopsis/Solicitation, 
        Sources Sought, Presolicitation
        """
        if include_types is None:
            include_types = [
                'Solicitation',
                'Combined Synopsis/Solicitation', 
                'Sources Sought',
                'Presolicitation',
                'Special Notice',
            ]
        
        filtered = []
        for opp in opportunities:
            opp_type = opp.get('Type', '')
            if any(t.lower() in opp_type.lower() for t in include_types):
                filtered.append(opp)
        
        print(f"After type filter: {len(filtered)} opportunities")
        return filtered
    
    def filter_by_deadline(self, opportunities: List[Dict], 
                           min_days_remaining: int = 0) -> List[Dict]:
        """Filter out opportunities with passed deadlines."""
        
        now = datetime.now()
        filtered = []
        
        for opp in opportunities:
            deadline_str = opp.get('ResponseDeadLine', '')
            
            # If no deadline, include it (might be Sources Sought, etc.)
            if not deadline_str:
                filtered.append(opp)
                continue
            
            try:
                # Parse ISO format deadline (e.g., "2025-12-22T10:00:00+09:00")
                # Handle various formats
                if 'T' in deadline_str:
                    # Remove timezone for simple parsing
                    clean_deadline = deadline_str.split('+')[0].split('-05:00')[0].split('-06:00')[0]
                    deadline = datetime.fromisoformat(clean_deadline.replace('Z', ''))
                else:
                    deadline = datetime.strptime(deadline_str[:10], '%Y-%m-%d')
                
                days_remaining = (deadline - now).days
                
                if days_remaining >= min_days_remaining:
                    opp['days_remaining'] = days_remaining
                    filtered.append(opp)
                    
            except (ValueError, TypeError) as e:
                # If we can't parse the deadline, include it anyway
                if self.debug:
                    print(f"  Could not parse deadline '{deadline_str}': {e}")
                filtered.append(opp)
        
        print(f"After deadline filter (>={min_days_remaining} days): {len(filtered)} opportunities")
        return filtered
    
    def score_opportunities(self, opportunities: List[Dict]) -> List[Dict]:
        """
        Score opportunities based on keyword matches.
        Also filters out opportunities with negative keywords.
        """
        
        scored = []
        rejected_negative = 0
        rejected_low_score = 0
        
        for opp in opportunities:
            title = (opp.get('Title') or '').lower()
            description = (opp.get('Description') or '').lower()
            combined_text = f"{title} {description}"
            
            # Check for negative keywords
            has_negative = False
            for neg in self.negative_keywords:
                if neg in combined_text:
                    has_negative = True
                    if self.debug:
                        print(f"  REJECTED ('{neg}'): {title[:50]}...")
                    break
            
            if has_negative:
                rejected_negative += 1
                continue
            
            # Score based on positive keywords
            score = 0
            matched_keywords = []
            
            for keyword in self.positive_keywords:
                if keyword in combined_text:
                    score += 1
                    matched_keywords.append(keyword)
            
            # Boost score for NAICS match (already filtered, but good for ranking)
            naics = opp.get('NaicsCode', '')
            if naics in self.target_naics[:6]:  # Top priority NAICS codes
                score += 2
            
            # Include if score >= 1 (relaxed threshold)
            if score >= 1:
                opp['match_score'] = score
                opp['matched_keywords'] = matched_keywords[:10]
                scored.append(opp)
            else:
                rejected_low_score += 1
                if self.debug:
                    print(f"  LOW SCORE (0): {title[:50]}...")
        
        print(f"\nScoring summary:")
        print(f"  - Rejected (negative keywords): {rejected_negative}")
        print(f"  - Rejected (no positive keywords): {rejected_low_score}")
        print(f"  - Scored and included: {len(scored)}")
        
        # Sort by score (highest first)
        return sorted(scored, key=lambda x: x.get('match_score', 0), reverse=True)
    
    def process_csv(self, csv_path: str, 
                    naics_filter: bool = True,
                    active_only: bool = True,
                    min_days_remaining: int = 3) -> List[Dict]:
        """
        Main processing pipeline for CSV data.
        
        Args:
            csv_path: Path to SAM.gov CSV export
            naics_filter: Whether to filter by target NAICS codes
            active_only: Whether to only include active opportunities
            min_days_remaining: Minimum days until deadline (0 = include all)
            
        Returns:
            List of scored, filtered opportunities
        """
        print("=" * 60)
        print("SILENT BID ARCHITECT - Bulk CSV Processing")
        print("=" * 60)
        print(f"\nProcessing: {csv_path}")
        print("-" * 60)
        
        # Load CSV
        opportunities = self.load_csv(csv_path)
        
        # Apply filters
        if active_only:
            opportunities = self.filter_active_only(opportunities)
        
        if naics_filter:
            opportunities = self.filter_by_naics(opportunities)
        
        opportunities = self.filter_by_type(opportunities)
        opportunities = self.filter_by_deadline(opportunities, min_days_remaining)
        
        # Score and rank
        opportunities = self.score_opportunities(opportunities)

        # Limit to first 100 for manageable processing
        opportunities = opportunities[:100]

        print("-" * 60)
        print(f"FINAL: {len(opportunities)} opportunities ready for processing (limited to 100)")

        return opportunities
    
    def normalize_opportunity(self, raw_opp: Dict) -> Dict:
        """
        Normalize a raw CSV row to the standard format used by the pipeline.
        This ensures compatibility with the existing Brain/Dispatcher modules.
        """
        return {
            'notice_id': raw_opp.get('NoticeId', ''),
            'title': raw_opp.get('Title', ''),
            'solicitation_number': raw_opp.get('Sol#', ''),
            'agency': raw_opp.get('Department/Ind.Agency', ''),
            'sub_tier': raw_opp.get('Sub-Tier', ''),
            'office': raw_opp.get('Office', ''),
            'posted_date': raw_opp.get('PostedDate', ''),
            'type': raw_opp.get('Type', ''),
            'base_type': raw_opp.get('BaseType', ''),
            'set_aside_code': raw_opp.get('SetASideCode', ''),
            'set_aside': raw_opp.get('SetASide', ''),
            'deadline': raw_opp.get('ResponseDeadLine', ''),
            'naics': raw_opp.get('NaicsCode', ''),
            'classification_code': raw_opp.get('ClassificationCode', ''),
            'pop_city': raw_opp.get('PopCity', ''),
            'pop_state': raw_opp.get('PopState', ''),
            'pop_country': raw_opp.get('PopCountry', ''),
            'active': raw_opp.get('Active', ''),
            'primary_contact_name': raw_opp.get('PrimaryContactFullname', ''),
            'primary_contact_email': raw_opp.get('PrimaryContactEmail', ''),
            'primary_contact_phone': raw_opp.get('PrimaryContactPhone', ''),
            'link': raw_opp.get('Link', ''),
            'description': raw_opp.get('Description', ''),
            'match_score': raw_opp.get('match_score', 0),
            'matched_keywords': raw_opp.get('matched_keywords', []),
            'days_remaining': raw_opp.get('days_remaining'),
        }
    
    def format_opportunity_summary(self, opp: Dict) -> str:
        """Format an opportunity for display."""
        
        # Handle both raw CSV format and normalized format
        title = opp.get('title') or opp.get('Title', 'Untitled')
        notice_id = opp.get('notice_id') or opp.get('NoticeId', 'N/A')
        agency = opp.get('agency') or opp.get('Department/Ind.Agency', 'N/A')
        opp_type = opp.get('type') or opp.get('Type', 'N/A')
        deadline = opp.get('deadline') or opp.get('ResponseDeadLine', 'N/A')
        set_aside = opp.get('set_aside') or opp.get('SetASide', 'None')
        naics = opp.get('naics') or opp.get('NaicsCode', 'N/A')
        score = opp.get('match_score', 'N/A')
        keywords = opp.get('matched_keywords', [])
        days = opp.get('days_remaining', 'N/A')
        link = opp.get('link') or opp.get('Link', '')
        
        return f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 {title[:70]}{'...' if len(title) > 70 else ''}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Notice ID:     {notice_id}
Agency:        {agency[:50]}{'...' if len(str(agency)) > 50 else ''}
Type:          {opp_type}
Deadline:      {deadline} ({days} days remaining)
Set-Aside:     {set_aside}
NAICS:         {naics}
Match Score:   {score}
Keywords:      {', '.join(keywords[:5]) if keywords else 'N/A'}
Link:          {link}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
    
    def save_results(self, opportunities: List[Dict], output_path: str = "outputs/filtered_opportunities.json"):
        """Save filtered opportunities to JSON."""
        
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Normalize all opportunities before saving
        normalized = [self.normalize_opportunity(opp) for opp in opportunities]
        
        with open(output_path, 'w') as f:
            json.dump(normalized, f, indent=2, default=str)
        
        print(f"\nResults saved to: {output_path}")
        return output_path


def test_bulk_watchtower(csv_path: str = None):
    """Test the bulk CSV processor."""
    
    # Default to looking for CSV in common locations
    if csv_path is None:
        possible_paths = [
            "data/sam_opportunities.csv",
            "data/opportunities.csv",
            "../data/sam_opportunities.csv",
            "/mnt/user-data/uploads/sam_gov_contracts_11225-101225.csv",  # Uploaded file
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                csv_path = path
                break
        
        if csv_path is None:
            print("ERROR: No CSV file found. Please specify path.")
            print("Download from: https://sam.gov/data-services/Contract%20Opportunities/datagov?privacy=Public")
            return
    
    watchtower = SAMBulkWatchtower(debug=False)
    
    # Process CSV
    opportunities = watchtower.process_csv(
        csv_path,
        naics_filter=True,
        active_only=True,
        min_days_remaining=3
    )
    
    # Show top results
    print(f"\n{'=' * 60}")
    print(f"TOP 10 IT/CYBERSECURITY OPPORTUNITIES")
    print(f"{'=' * 60}")
    
    for opp in opportunities[:10]:
        print(watchtower.format_opportunity_summary(opp))
    
    # Save results
    watchtower.save_results(opportunities)
    
    # Summary statistics
    print(f"\n{'=' * 60}")
    print("SUMMARY STATISTICS")
    print(f"{'=' * 60}")
    
    # Count by type
    type_counts = {}
    for opp in opportunities:
        t = opp.get('Type', 'Unknown')
        type_counts[t] = type_counts.get(t, 0) + 1
    
    print("\nBy Type:")
    for t, count in sorted(type_counts.items(), key=lambda x: -x[1]):
        print(f"  {t}: {count}")
    
    # Count by set-aside
    setaside_counts = {}
    for opp in opportunities:
        sa = opp.get('SetASide', 'None') or 'None'
        setaside_counts[sa] = setaside_counts.get(sa, 0) + 1
    
    print("\nBy Set-Aside:")
    for sa, count in sorted(setaside_counts.items(), key=lambda x: -x[1])[:10]:
        print(f"  {sa}: {count}")
    
    return opportunities


if __name__ == "__main__":
    import sys
    
    csv_path = sys.argv[1] if len(sys.argv) > 1 else None
    test_bulk_watchtower(csv_path)
