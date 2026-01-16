"""
Email Dispatcher
Layer 4: The Dispatcher

Delivers generated proposals to clients via Email (Resend).
"""

import os
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv
import resend
from datetime import datetime

load_dotenv()


class ProposalDispatcher:
    """
    Sends email notifications with proposal attachments using Resend.
    """
    
    def __init__(self):
        self.api_key = os.getenv("RESEND_API_KEY")
        self.from_email = os.getenv("FROM_EMAIL", "onboarding@resend.dev") # Default test sender
        
        if not self.api_key:
            raise ValueError("RESEND_API_KEY must be set in environment variables")
            
        resend.api_key = self.api_key

    def send_proposal(self, client: Dict[str, Any], opportunity: Dict[str, Any], match_result: Dict[str, Any], doc_path: str) -> Optional[Dict[str, Any]]:
        """
        Send proposal email with attached document.
        """
        try:
            # 1. Prepare Content
            title_truncated = (opportunity.get('title', 'Untitled')[:40] + '...') if len(opportunity.get('title', '')) > 40 else opportunity.get('title')
            subject = f"🎯 Match Found: {title_truncated} - Draft Attached"
            html_body = self._build_html_body(client, opportunity, match_result)
            
            # 2. Prepare Attachment
            attachment_content = self._read_attachment(doc_path)
            filename = os.path.basename(doc_path)
            
            # 3. Send Email
            params = {
                "from": self.from_email,
                "to": [client.get("contact_email")],
                "subject": subject,
                "html": html_body,
                "attachments": [
                    {
                        "filename": filename,
                        "content": attachment_content
                    }
                ]
            }
            
            response = resend.Emails.send(params)
            print(f"Email sent successfully to {client.get('contact_email')}")
            return response
            
        except Exception as e:
            print(f"Error sending email: {str(e)}")
            return None

    def _build_html_body(self, client: Dict[str, Any], opportunity: Dict[str, Any], match_result: Dict[str, Any]) -> str:
        """Build the HTML email body"""
        
        # Helper for list formatting
        def format_list(items):
            if not items: return "<li>None identified</li>"
            return "".join([f"<li>{item}</li>" for item in items])
        
        # Styles
        style_header = "font-family: Arial, sans-serif; color: #333;"
        style_table = "width: 100%; border-collapse: collapse; margin: 20px 0;"
        style_td = "border: 1px solid #ddd; padding: 8px;"
        style_th = "border: 1px solid #ddd; padding: 8px; background-color: #f2f2f2; text-align: left;"
        
        return f"""
        <!DOCTYPE html>
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h1 style="color: #2563eb;">🎯 Opportunity Match Found</h1>
                
                <p>Hello {client.get('contact_name', 'there')},</p>
                
                <p>Silent Bid Architect has identified a high-potential opportunity for {client.get('company_name')}. Based on your profile, we've generated a <strong>first draft proposal</strong> attached to this email.</p>
                
                <table style="{style_table}">
                    <tr>
                        <th style="{style_th}">Opportunity</th>
                        <td style="{style_td}">{opportunity.get('title')}</td>
                    </tr>
                    <tr>
                        <th style="{style_th}">Agency</th>
                        <td style="{style_td}">{opportunity.get('agency')}</td>
                    </tr>
                    <tr>
                        <th style="{style_th}">Deadline</th>
                        <td style="{style_td}">{opportunity.get('responseDeadLine', 'N/A')}</td>
                    </tr>
                    <tr>
                        <th style="{style_th}">Match Score</th>
                        <td style="{style_td}"><strong>{match_result.get('match_score')}/100</strong></td>
                    </tr>
                     <tr>
                        <th style="{style_th}">Win Prob.</th>
                        <td style="{style_td}">{match_result.get('win_probability_estimate', 'N/A')}</td>
                    </tr>
                </table>
                
                <h3 style="{style_header}">Why This Is a Good Fit</h3>
                <ul>
                    {format_list(match_result.get('strengths', []))}
                </ul>
                
                <h3 style="{style_header}">Key Discriminators to Emphasize</h3>
                <ul>
                    {format_list(match_result.get('key_discriminators', []))}
                </ul>
                
                <h3 style="{style_header}">Areas to Address (Gaps)</h3>
                <ul>
                    {format_list(match_result.get('gaps', []))}
                </ul>
                
                <div style="background-color: #f0f9ff; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <p style="margin: 0;"><strong>📎 Attached: Draft Proposal (~80% Complete)</strong></p>
                    <p style="margin: 5px 0 0 0; font-size: 0.9em;">Please review the Word document. Look for highlighted sections marked <code>[CLIENT INPUT NEEDED]</code> to add your specific pricing and personnel details.</p>
                </div>
                
                <hr style="border: 0; border-top: 1px solid #eee; margin: 20px 0;">
                
                <p style="font-size: 0.8em; color: #666; text-align: center;">
                    This draft was auto-generated by Silent Bid Architect.<br>
                    To stop receiving these emails, please contact support.
                </p>
            </div>
        </body>
        </html>
        """

    def _read_attachment(self, doc_path: str) -> List[int]:
        """Read file and return binary content directly (resend-python handles bytes)"""
        if not os.path.exists(doc_path):
            raise FileNotFoundError(f"Attachment not found at: {doc_path}")
            
        with open(doc_path, "rb") as f:
            return list(f.read())

    def record_sent_proposal(self, supabase_client, client_id: str, opportunity_id: str, email_id: str):
        """Insert record into sent_proposals table"""
        try:
            data = {
                "client_id": client_id,
                "opportunity_id": opportunity_id,
                "email_id": email_id,
                "sent_at": datetime.now().isoformat(),
                "outcome": "pending"
            }
            supabase_client.table("sent_proposals").insert(data).execute()
            print(f"Recorded sent proposal for Client {client_id}")
        except Exception as e:
            print(f"Failed to record sent proposal: {str(e)}")


def test_dispatcher():
    """Test the Email Dispatcher"""
    print("=" * 60)
    print("SILENT BID ARCHITECT - Email Dispatcher Test")
    print("=" * 60)
    
    if not os.getenv("RESEND_API_KEY"):
        print("Skipping test: RESEND_API_KEY not configured")
        return

    dispatcher = ProposalDispatcher()
    
    # Mock Data
    mock_client = {
        "contact_name": "Test User",
        "company_name": "Test Corp",
        "contact_email": "delivered@resend.dev"  # Safe test email for Resend
    }
    
    mock_opp = {
        "title": "TEST: Enterprise Cybersecurity Services",
        "agency": "Department of Testing",
        "responseDeadLine": "2025-12-31"
    }
    
    mock_match = {
        "match_score": 92,
        "win_probability_estimate": "45%",
        "strengths": ["Strong Past Performance", "ISO 27001 Certified"],
        "key_discriminators": ["Proprietary AI Tool"],
        "gaps": ["No facility clearance"]
    }
    
    # Use a dummy file for attachment
    dummy_path = "outputs/test_attachment.txt"
    os.makedirs("outputs", exist_ok=True)
    with open(dummy_path, "w") as f:
        f.write("This is a dummy proposal attachment.")
        
    try:
        print(f"\nSending test email to {mock_client['contact_email']}...")
        response = dispatcher.send_proposal(mock_client, mock_opp, mock_match, dummy_path)
        
        if response:
            print(f"\n✅ Email Sent! ID: {response.get('id')}")
            
    except Exception as e:
        print(f"\n❌ Email failed: {e}")
    finally:
        # Cleanup
        if os.path.exists(dummy_path):
            os.remove(dummy_path)

if __name__ == "__main__":
    test_dispatcher()
