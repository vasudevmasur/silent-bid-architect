"""
RFP Analyzer
Layer 3: The Brain

Uses OpenAI's GPT-4 to analyze RFP documents and extract structured data.
"""

import os
import json
import re
from typing import Dict, Any, Optional
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


class RFPAnalyzer:
    """
    Analyzes government solicitation documents using Large Language Models.
    """

    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY must be set in environment variables")

        self.client = OpenAI(api_key=self.api_key)
        # Using GPT-4o for optimal performance and cost
        self.model = "gpt-4o" 
        
    def analyze_opportunity(self, opportunity_text: str) -> Dict[str, Any]:
        """
        Analyze RFP text and extract structured requirements.
        
        Args:
            opportunity_text: The raw text content of the solicitation
            
        Returns:
            Dictionary containing structured analysis
        """
        
        system_prompt = """You are an expert Government Contracting Proposal Manager and Capture Manager with 20 years of experience. 
Your task is to analyze a government solicitation (RFP/RFI/RFQ) and extract critical information into a structured JSON format.

Analyze the provided text deeply. Look for hidden requirements, specific compliance needs, and evaluation criteria.
Be conservative with "GO/NO-GO" recommendations - only recommend NO-GO if there is a hard blocker (like a required facility clearance the typical small business wouldn't have, or a specific set-aside).

Return ONLY valid JSON. Do not include preamble or explanation outside the JSON object.
"""

        user_prompt = f"""
Analyze the following solicitation text and extract the required information into the JSON structure specified below.

---
BEGIN SOLICITATION TEXT ---
{opportunity_text[:50000]} 
---
END SOLICITATION TEXT ---

Return the analysis in this exact JSON structure:
{{
    "opportunity_type": "RFP|RFI|Sources Sought|Task Order|etc",
    "contract_vehicle": "GSA Schedule|SEWP|BPA|Open Market|etc",
    "estimated_value": "dollar range or 'Not specified'",
    "period_of_performance": "duration string",
    "set_aside": "type or 'None'",
    "technical_requirements": ["list", "of", "specific", "technical", "tasks"],
    "required_certifications": ["list", "of", "certs"],
    "required_clearances": "Facility or Personnel clearance level required",
    "required_experience": ["list", "of", "experience", "requirements"],
    "evaluation_criteria": [
        {{
            "criterion": "name",
            "weight": "percentage or points",
            "details": "description"
        }}
    ],
    "key_personnel_required": [
        {{
            "role": "job title",
            "qualifications": "requirements",
            "dedicated": true/false
        }}
    ],
    "go_no_go_flags": {{
        "mandatory_requirements": ["list of hard requirements"],
        "risk_factors": ["list of potential risks"],
        "opportunity_strengths": ["list of attractive features"],
        "recommendation": "GO or NO-GO",
        "reasoning": "summary of why"
    }},
    "proposal_sections_needed": ["list", "of", "required", "proposal", "volumes/sections"]
}}
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                max_tokens=4000,
                temperature=0,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]
            )

            response_text = response.choices[0].message.content
            return self._parse_json_response(response_text)

        except Exception as e:
            print(f"Error during analysis: {str(e)}")
            raise e

    def _parse_json_response(self, response_text: str) -> Dict[str, Any]:
        """
        Extract JSON from Claude's response.
        """
        try:
            # Clean up potential markdown formatting
            clean_text = response_text.strip()
            
            # Find JSON block if wrapped in markdown
            json_match = re.search(r'```json\s*(.*?)\s*```', clean_text, re.DOTALL)
            if json_match:
                clean_text = json_match.group(1)
            
            # Remove any leading/trailing characters that aren't brackets
            clean_text = clean_text.strip()
            
            return json.loads(clean_text)
            
        except json.JSONDecodeError as e:
            print(f"Failed to parse JSON response: {response_text[:100]}...")
            raise ValueError(f"Invalid JSON received from API: {str(e)}")


def test_analyzer():
    """Test the RFP Analyzer"""
    print("=" * 60)
    print("SILENT BID ARCHITECT - Analyzer Test")
    print("=" * 60)
    
    if not os.getenv("OPENAI_API_KEY"):
        print("Skipping test: OPENAI_API_KEY not configured")
        return

    # Sample condensed RFP text
    sample_rfp = """
    SOLICITATION: FA8750-25-R-1000
    TITLE: Next-Gen Cybersecurity Support Services
    AGENCY: Department of the Air Force
    
    1.0 BACKGROUND
    The Air Force Research Laboratory (AFRL) requires cybersecurity engineering support.
    
    2.0 SCOPE
    The contractor shall provide:
    - Vulnerability Assessment and Penetration Testing
    - RMF Package development and maintenance
    - Cloud Security Architecture review (AWS/Azure)
    - Zero Trust implementation strategy
    
    3.0 REQUIREMENTS
    - Contractor must hold Top Secret Facility Clearance (FCL).
    - Key Personnel: 
      1. Senior Security Architect (CISSP required, 10+ years exp)
      2. Cloud Security Engineer (AWS Certified Security Specialty required)
    - Certifications: Contractor must be ISO 9001 and ISO 27001 certified.
    
    4.0 EVALUATION
    - Technical Approach: 40%
    - Past Performance: 30%
    - Price: 30%
    
    5.0 SUBMISSION
    Due Date: 15 Jan 2026.
    Set-Aside: Total Small Business.
    NAICS: 541512.
    """
    
    print("\nAnalyzing sample RFP...")
    analyzer = RFPAnalyzer()
    
    try:
        result = analyzer.analyze_opportunity(sample_rfp)
        print("\nAnalysis Result:")
        print(json.dumps(result, indent=2))
        
        # specific checks
        print(f"\nRecommendation: {result.get('go_no_go_flags', {}).get('recommendation')}")
        print(f"Clearance: {result.get('required_clearances')}")
        
    except Exception as e:
        print(f"\n❌ Analysis failed: {e}")

if __name__ == "__main__":
    test_analyzer()
