"""
Client Profile Manager
Layer 2: The Vault Interface

Manages client profiles and context assembly for proposal generation.
"""

import os
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from dotenv import load_dotenv
from supabase import create_client, Client
from supabase.lib.client_options import ClientOptions

load_dotenv()


class ClientManager:
    """
    Manages client profiles, subscriptions, and context building.
    """
    
    def __init__(self):
        self.url = os.getenv("SUPABASE_URL")
        self.key = os.getenv("SUPABASE_KEY")
        
        if not self.url or not self.key:
            raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set in environment variables")
            
        try:
            self.supabase: Client = create_client(
                self.url,
                self.key
            )
        except Exception as e:
            print(f"Failed to initialize Supabase client: {str(e)}")
            raise e

    def create_client(self, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Create new client.
        
        Args:
            data: Dictionary with client details. Must include company_name and contact_email.
            
        Returns:
            Created client record or None on error
        """
        if "company_name" not in data or "contact_email" not in data:
            print("Error: company_name and contact_email are required")
            return None
            
        try:
            result = self.supabase.table("clients").insert(data).execute()
            if result.data:
                print(f"Created client: {data['company_name']}")
                return result.data[0]
            return None
        except Exception as e:
            print(f"Error creating client: {str(e)}")
            return None

    def get_client(self, client_id: str) -> Optional[Dict[str, Any]]:
        """Get client by UUID"""
        try:
            response = self.supabase.table("clients").select("*").eq("id", client_id).execute()
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            print(f"Error fetching client {client_id}: {str(e)}")
            return None
    def get_client_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get client by email address"""
        try:
            response = self.supabase.table("clients").select("*").eq("contact_email", email).execute()
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            print(f"Error fetching client by email {email}: {str(e)}")
            return None
    def get_active_clients(self) -> List[Dict[str, Any]]:
        """Get all clients where subscription_status in ('trial', 'active')"""
        try:
            response = self.supabase.table("clients") \
                .select("*") \
                .in_("subscription_status", ["trial", "active"]) \
                .execute()
            return response.data
        except Exception as e:
            print(f"Error fetching active clients: {str(e)}")
            return []

    def update_client(self, client_id: str, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update client fields"""
        try:
            response = self.supabase.table("clients") \
                .update(data) \
                .eq("id", client_id) \
                .execute()
            
            if response.data:
                print(f"Updated client {client_id}")
                return response.data[0]
            return None
        except Exception as e:
            print(f"Error updating client {client_id}: {str(e)}")
            return None

    def update_subscription_status(self, client_id: str, status: str) -> None:
        """Update subscription_status field"""
        valid_statuses = ["trial", "active", "paused", "cancelled"]
        if status not in valid_statuses:
            print(f"Error: Invalid status '{status}'. Must be one of {valid_statuses}")
            return
            
        self.update_client(client_id, {"subscription_status": status})

    def build_client_context(self, client: Dict[str, Any]) -> str:
        """
        Build a formatted string for AI prompts containing all client info.
        """
        certifications = ", ".join(client.get("certifications", []) or [])
        naics = ", ".join(client.get("naics_codes", []) or [])
        labor_rates = client.get("labor_rates", {})
        
        # Format labor rates nicely
        formatted_rates = ""
        if isinstance(labor_rates, dict):
            for role, rate in labor_rates.items():
                formatted_rates += f"- {role}: ${rate}/hr\n"
        elif isinstance(labor_rates, list): # Handle if stored as list of dicts
            for item in labor_rates:
                if isinstance(item, dict):
                    role = item.get("role", "Unknown")
                    rate = item.get("rate", "N/A")
                    formatted_rates += f"- {role}: ${rate}/hr\n"
        else:
            formatted_rates = str(labor_rates)

        return f"""
COMPANY: {client.get('company_name', 'N/A')}

CAPABILITY STATEMENT:
{client.get('capability_statement', 'N/A')}

PAST PERFORMANCE:
{client.get('past_performance', 'N/A')}

KEY PERSONNEL:
{client.get('key_personnel', 'N/A')}

CERTIFICATIONS: {certifications}

NAICS CODES: {naics}

CAGE CODE: {client.get('cage_code', 'N/A')}

LABOR RATES:
{formatted_rates}
"""

    def can_receive_proposal(self, client: Dict[str, Any]) -> bool:
        """Check if client can receive proposals (active/trial status)"""
        status = client.get("subscription_status")
        if status not in ["trial", "active"]:
            return False
            
        # Check trial expiration if applicable
        if status == "trial":
            trial_end = client.get("trial_ends_at")
            if trial_end:
                end_date = datetime.fromisoformat(trial_end.replace('Z', '+00:00'))
                # Naive comparison fix if needed, assuming UTC
                if datetime.now().astimezone() > end_date:
                    return False
                    
        return True

    def get_proposals_sent_today(self, client_id: str) -> int:
        """Count proposals sent to this client today (for rate limiting)"""
        try:
            today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).isoformat()
            
            # Count records in sent_proposals table for this client since midnight
            response = self.supabase.table("sent_proposals") \
                .select("id", count="exact") \
                .eq("client_id", client_id) \
                .gte("sent_at", today_start) \
                .execute()
                
            return response.count if response.count is not None else 0
        except Exception as e:
            print(f"Error counting daily proposals for {client_id}: {str(e)}")
            return 999 # Fail safe to prevent spam on error


def test_client_manager():
    """Test Client Manager operations"""
    print("=" * 60)
    print("SILENT BID ARCHITECT - Client Manager Test")
    print("=" * 60)
    
    if not os.getenv("SUPABASE_URL") or "your_supabase_url_here" in os.getenv("SUPABASE_URL", ""):
        print("Skipping test: SUPABASE_URL not configured")
        return

    manager = ClientManager()
    
    # 1. Create Test Client
    test_email = f"test_{int(datetime.now().timestamp())}@example.com"
    client_data = {
        "company_name": "Acme Cyber Solutions",
        "contact_email": test_email,
        "capability_statement": "We provide elite cybersecurity services.",
        "certifications": ["8(a)", "ISO 27001"],
        "labor_rates": {"Security Architect": 180, "Analyst": 120},
        "trial_ends_at": (datetime.now() + timedelta(days=14)).isoformat()
    }
    
    print(f"\n1. Creating client: {test_email}")
    client = manager.create_client(client_data)
    
    if client:
        client_id = client["id"]
        
        # 2. Retrieve Client
        print(f"\n2. Retrieving client {client_id}...")
        fetched = manager.get_client(client_id)
        print(f"   Found: {fetched['company_name']}")
        
        # 3. Update Client
        print("\n3. Updating capability statement...")
        manager.update_client(client_id, {
            "capability_statement": "Updated: We are the #1 cyber experts."
        })
        
        # 4. Context Building
        print("\n4. Building AI context...")
        context = manager.build_client_context(fetched)
        print("-" * 20)
        print(context)
        print("-" * 20)
        
        # 5. Check Eligibility
        print("\n5. Checking eligibility...")
        can_receive = manager.can_receive_proposal(fetched)
        print(f"   Can receive proposals: {can_receive}")
        
        # 6. Check Rate Limit
        print("\n6. Checking daily rate limit...")
        count = manager.get_proposals_sent_today(client_id)
        print(f"   Proposals sent today: {count}")
        
        # 7. Cleanup
        print("\n7. Cleaning up...")
        try:
            manager.supabase.table("clients").delete().eq("id", client_id).execute()
            print("   Test client deleted.")
        except Exception as e:
            print(f"   Cleanup failed: {e}")

if __name__ == "__main__":
    test_client_manager()
