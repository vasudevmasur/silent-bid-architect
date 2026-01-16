"""
Matchmaker
Layer 3: The Brain

Evaluates alignment between analyzed opportunities and client capabilities.
"""

import os
import json
import re
from typing import Dict, Any, Optional
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


class ClientMatcher:
    """
    Evaluates fit between Client Context and Opportunity Analysis using LLMs.
    """

    def __init__(self, match_threshold: int = 70):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY must be set in environment variables")

        self.client = OpenAI(api_key=self.api_key)
        self.model = "gpt-4o"
        self.match_threshold = match_threshold

    def calculate_match(self, opportunity_analysis: Dict[str, Any], client_context: str) -> Dict[str, Any]:
        """
        Assess how well a client matches an opportunity. 
        
        Args:
            opportunity_analysis: Structured output from RFPAnalyzer
            client_context: Formatted string from ClientManager
            
        Returns:
            Dictionary containing match assessment and score
        """
        
        system_prompt = """You are a Senior Capture Manager for a government contractor.
Your job is to objectively evaluate the probability of winning (Pwin) for a specific opportunity given a company's capabilities.
You are critical and realistic. You do not give false hope. If a client lacks a mandatory certification or specific experience, the score must reflect that significantly.

Scoring Guidelines:
- 90-100 (Exceptional): Perfect fit. All mandatory requirements met + strong differentiators.
- 80-89 (Strong): Meets all mandatory requirements. Good past performance match.
- 70-79 (Good): Meets most requirements. Some gaps but solvable via teaming or explanation.
- 50-69 (Weak): Major gaps in experience or capabilities. High risk.
- <50 (No Go): Missing mandatory certifications, clearances, or fundamental capability.

Only recommend "BID" if the score is >= 70.
"""

        user_prompt = f"""
Evaluate the match between this specific Opportunity and this Client.

--- OPPORTUNITY ANALYSIS ---
{json.dumps(opportunity_analysis, indent=2)}

--- CLIENT PROFILE ---
{client_context}

Return the assessment in this exact JSON structure:
{{
    "match_score": 0-100 (integer),
    "confidence": "high|medium|low",
    "strengths": ["list", "of", "strong", "points"],
    "gaps": ["list", "of", "missing", "capabilities"],
    "competitive_position": "strong|moderate|weak",
    "win_probability_estimate": "percentage string e.g. '30%'",
    "recommendation": "BID|NO-BID|CONDITIONAL",
    "conditions": ["list", "of", "conditions", "if", "conditional"],
    "teaming_suggestions": ["types of partners needed to fill gaps"],
    "key_discriminators": ["what to emphasize to win"],
    "pricing_considerations": ["strategic pricing notes"],
    "proposal_strategy_notes": "Short paragraph on how to approach the response"
}}
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                max_tokens=2000,
                temperature=0,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]
            )

            response_text = response.choices[0].message.content
            return self._parse_json_response(response_text)

        except Exception as e:
            print(f"Error during matching: {str(e)}")
            raise e

    def _parse_json_response(self, response_text: str) -> Dict[str, Any]:
        """Extract and parse JSON from response"""
        try:
            clean_text = response_text.strip()
            json_match = re.search(r'```json\s*(.*?)\s*```', clean_text, re.DOTALL)
            if json_match:
                clean_text = json_match.group(1)
            
            clean_text = clean_text.strip()
            return json.loads(clean_text)
        except json.JSONDecodeError as e:
            print(f"Failed to parse match JSON: {response_text[:100]}...")
            raise ValueError(f"Invalid JSON from Matcher: {str(e)}")

    def should_bid(self, match_result: Dict[str, Any]) -> bool:
        """
        Determine if the system should proceed to drafting.
        """
        score = match_result.get("match_score", 0)
        recommendation = match_result.get("recommendation", "NO-BID").upper()
        
        return score >= self.match_threshold and recommendation in ["BID", "CONDITIONAL"]

    def get_match_summary(self, match_result: Dict[str, Any]) -> str:
        """Return human-readable summary of the match"""
        
        return f"""
MATCH SUMMARY
-------------
Score:          {match_result.get('match_score')}/100
Recommendation: {match_result.get('recommendation')}
Win Prob:       {match_result.get('win_probability_estimate')}

Strengths:
{self._format_list(match_result.get('strengths'))}

Gaps:
{self._format_list(match_result.get('gaps'))}

Strategy:
{match_result.get('proposal_strategy_notes')}
"""

    def _format_list(self, items: list) -> str:
        if not items:
            return "  - None"
        return "\n".join([f"  - {item}" for item in items])


def test_matcher():
    """Test the Client Matcher"""
    print("=" * 60)
    print("SILENT BID ARCHITECT - Matcher Test")
    print("=" * 60)
    
    if not os.getenv("OPENAI_API_KEY"):
        print("Skipping test: OPENAI_API_KEY not configured")
        return

    # Mock Data
    mock_opp_analysis = {
        "opportunity_type": "RFP",
        "technical_requirements": [
            "Provide Tier 1-3 Help Desk Support",
            "Manage Active Directory for 5000 users",
            "Maintain 99.9% uptime"
        ],
        "required_certifications": ["ISO 20000", "HDI Support Center Manager"],
        "required_clearances": "Secret",
        "set_aside": "Small Business"
    }
    
    mock_client_context = """
    COMPANY: TechSupport Pro LLC
    CAPABILITY STATEMENT: Expert IT support and managed services provider.
    PAST PERFORMANCE: Supported Dept of Education Help Desk (3000 users).
    CERTIFICATIONS: ISO 9001, ISO 20000.
    NAICS CODES: 541512, 541519.
    CLEARANCE: Secret Facility Clearance.
    """
    
    matcher = ClientMatcher(match_threshold=70)
    
    print("\nCalculating Match...")
    try:
        result = matcher.calculate_match(mock_opp_analysis, mock_client_context)
        print("\nMatch Result:")
        print(json.dumps(result, indent=2))
        
        should_bid = matcher.should_bid(result)
        print(f"\nShould Bid? {should_bid}")
        
        print("\nSummary:")
        print(matcher.get_match_summary(result))
        
    except Exception as e:
        print(f"\n❌ Matcher failed: {e}")

if __name__ == "__main__":
    test_matcher()