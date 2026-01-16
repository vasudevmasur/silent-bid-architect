"""
Proposal Drafter
Layer 3: The Brain

Generates comprehensive proposal drafts based on analysis and client capabilities.
"""

import os
from typing import Dict, Any, Optional
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


class ProposalDrafter:
    """
    Generates structured proposal content using Large Language Models.
    """

    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY must be set in environment variables")

        self.client = OpenAI(api_key=self.api_key)
        self.model = "gpt-4o"

    def _generate_text(self, system_prompt: str, user_prompt: str, max_tokens: int = 4000) -> str:
        """Helper to call OpenAI API with error handling"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=0.2,  # Slightly higher for creative writing
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error during drafting: {str(e)}")
            return f"[ERROR GENERATING SECTION: {str(e)}]"

    def draft_executive_summary(self, opportunity: Dict[str, Any], analysis: Dict[str, Any], client_context: str, match_result: Dict[str, Any]) -> str:
        """Generate 300-400 word executive summary"""
        
        system_prompt = """You are an expert Proposal Writer. Write a compelling Executive Summary.
Focus on the client's strengths ("Why Us"), their understanding of the agency's mission/pain points, and the benefits of their solution.
Write in the third person. Use professional Government Contracting language.
Use bolding for key discriminators.
Do not fabricate facts. If information is missing, use [CLIENT INPUT NEEDED: ...].
"""
        
        user_prompt = f"""
Write an Executive Summary (300-400 words) for the following opportunity.

---
--- OPPORTUNITY ---
---
Title: {opportunity.get('title')}
Agency: {opportunity.get('agency')}
Description: {opportunity.get('description')[:1000]}...

---
--- REQUIREMENTS ANALYSIS ---
---
{str(analysis.get('technical_requirements', []))[:1000]}

---
--- CLIENT PROFILE ---
---
{client_context}

---
--- MATCH ASSESSMENT ---
---
Strengths: {match_result.get('strengths')}
Win Themes: {match_result.get('key_discriminators')}
"""
        return self._generate_text(system_prompt, user_prompt, max_tokens=1000)

    def draft_technical_approach(self, analysis: Dict[str, Any], client_context: str, match_result: Dict[str, Any]) -> str:
        """Generate 1500-2500 word technical approach"""
        
        system_prompt = """You are a Lead Technical Writer. Write a detailed Technical Approach.
Structure the response with these headers:
1. Understanding of Requirements
2. Technical Solution
3. Architecture Description
4. Risk Mitigation
5. Quality Assurance

Write in the third person. Be technical and specific.
Align the solution with the client's known capabilities (e.g., if they use AWS, describe an AWS solution).
If specific technical details are unknown, outline the *approach* to determining them or mark as [CLIENT INPUT NEEDED].
"""
        
        user_prompt = f"""
Write the Technical Approach section.

---
--- REQUIREMENTS ---
---
{str(analysis.get('technical_requirements'))}
{str(analysis.get('required_certifications'))}

---
--- CLIENT CAPABILITIES ---
---
{client_context}

---
--- STRATEGY NOTES ---
---
{match_result.get('proposal_strategy_notes')}
"""
        return self._generate_text(system_prompt, user_prompt, max_tokens=4000)

    def draft_management_approach(self, analysis: Dict[str, Any], client_context: str) -> str:
        """Generate 800-1200 word management approach"""
        
        system_prompt = """You are a Proposal Manager. Write the Management Approach section.
Structure:
1. Program Management Methodology (Reference PMBOK or Agile as appropriate for the client)
2. Organizational Structure
3. Key Personnel (Map client personnel if available, otherwise describe roles)
4. Communication & Reporting
5. Quality Management
6. Transition Planning

Write in third person. Professional tone.
"""
        
        user_prompt = f"""
Write the Management Approach.

---
--- REQUIREMENTS ---
---
Key Personnel: {str(analysis.get('key_personnel_required'))}
Timeline: {analysis.get('period_of_performance')}

---
--- CLIENT PROFILE ---
---
{client_context}
"""
        return self._generate_text(system_prompt, user_prompt, max_tokens=2500)

    def draft_past_performance(self, analysis: Dict[str, Any], client_context: str) -> str:
        """Generate past performance section framework"""
        
        system_prompt = """You are a Proposal Writer. Create a Past Performance section.
Analyze the client's past performance and map it to the current requirements.
Create a 'Relevance Matrix' text representation.
If specific references aren't perfect matches, highlight the transferable skills.
Mark missing specific details (contract numbers, POCs) as [CLIENT INPUT NEEDED].
"""
        
        user_prompt = f"""
Draft the Past Performance section.

---
--- OPPORTUNITY REQUIREMENTS ---
---
{str(analysis.get('technical_requirements'))}

---
--- CLIENT PAST PERFORMANCE ---
---
{client_context}
"""
        return self._generate_text(system_prompt, user_prompt, max_tokens=1500)

    def compile_full_draft(self, opportunity: Dict[str, Any], analysis: Dict[str, Any], client_context: str, match_result: Dict[str, Any]) -> str:
        """
        Generate complete proposal draft by calling all section methods.
        """
        print("Drafting Executive Summary...")
        exec_sum = self.draft_executive_summary(opportunity, analysis, client_context, match_result)
        
        print("Drafting Technical Approach...")
        tech_app = self.draft_technical_approach(analysis, client_context, match_result)
        
        print("Drafting Management Approach...")
        mgmt_app = self.draft_management_approach(analysis, client_context)
        
        print("Drafting Past Performance...")
        past_perf = self.draft_past_performance(analysis, client_context)
        
        print("Assembling Final Document...")
        
        full_draft = f"""# PROPOSAL DRAFT
## {opportunity.get('title', 'Untitled Opportunity')}
### Prepared for: {opportunity.get('agency', 'US Government')}
### Notice ID: {opportunity.get('noticeId', 'N/A')}

---

## EXECUTIVE SUMMARY
{exec_sum}

---

## TECHNICAL APPROACH
{tech_app}

---

## MANAGEMENT APPROACH
{mgmt_app}

---

## PAST PERFORMANCE
{past_perf}

---

## NEXT STEPS FOR FINALIZATION
1. Review all sections marked [CLIENT INPUT NEEDED].
2. Verify Technical Solution alignment with specific internal resources.
3. Add specific contract numbers and POCs for Past Performance.
4. Insert detailed resumes for Key Personnel.
5. Review pricing model (not included in this draft).

---

*This draft was auto-generated by Silent Bid Architect and requires human review before submission.*
"""
        return full_draft


def test_drafter():
    """Test the Proposal Drafter"""
    print("=" * 60)
    print("SILENT BID ARCHITECT - Drafter Test")
    print("=" * 60)
    
    if not os.getenv("OPENAI_API_KEY"):
        print("Skipping test: OPENAI_API_KEY not configured")
        return

    # Mock Data
    mock_opp = {
        "title": "Cloud Migration Services",
        "agency": "Department of Transportation",
        "noticeId": "DOT-2025-CLOUD-001",
        "description": "Migrate legacy on-premise applications to AWS GovCloud."
    }
    
    mock_analysis = {
        "technical_requirements": ["AWS Migration", "DevSecOps Pipeline", "ATO Support"],
        "required_certifications": ["AWS Professional"],
        "key_personnel_required": [{"role": "Cloud Architect", "qualifications": "AWS Pro Cert"}],
        "period_of_performance": "3 Years"
    }
    
    mock_client = """
    COMPANY: SkyHigh Cloud Solutions
    CAPABILITY: AWS Advanced Partner, specializing in GovCloud migrations.
    PAST PERFORMANCE: Migrated Navy ERP to AWS (2023).
    KEY PERSONNEL: Jane Doe (AWS Architect).
    """
    
    mock_match = {
        "strengths": ["AWS Advanced Partner", "Navy Past Performance"],
        "key_discriminators": ["Proprietary Migration Accelerator Tool"],
        "proposal_strategy_notes": "Emphasize speed of migration using the Accelerator tool."
    }
    
    drafter = ProposalDrafter()
    
    try:
        draft = drafter.compile_full_draft(mock_opp, mock_analysis, mock_client, mock_match)
        
        # Save sample draft
        os.makedirs("outputs", exist_ok=True)
        with open("outputs/test_draft.md", "w") as f:
            f.write(draft)
            
        print(f"\nDraft generated successfully! Length: {len(draft)} chars")
        print("Saved to outputs/test_draft.md")
        
        # Print snippet
        print("\n--- SNIPPET ---")
        print(draft[:500] + "...")
        
    except Exception as e:
        print(f"\n❌ Drafting failed: {e}")

if __name__ == "__main__":
    test_drafter()
