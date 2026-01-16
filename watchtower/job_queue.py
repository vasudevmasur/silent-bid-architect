"""
Job Queue Manager
Layer 2: The Vault Interface

Manages opportunity state and workflow transitions in Supabase.
"""

import os
import json
from datetime import datetime
from typing import List, Optional, Dict, Any
from dotenv import load_dotenv
from supabase import create_client, Client
from supabase.lib.client_options import ClientOptions

load_dotenv()


class JobQueue:
    """
    Manages the lifecycle of opportunities in the Supabase database.
    """
    
    def __init__(self):
        self.url = os.getenv("SUPABASE_URL")
        self.key = os.getenv("SUPABASE_KEY")
        
        if not self.url or not self.key:
            raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set in environment variables")
            
        try:
            # Increase timeout for potential cold starts or large payloads
            self.supabase: Client = create_client(
                self.url, 
                self.key
            )
        except Exception as e:
            print(f"Failed to initialize Supabase client: {str(e)}")
            raise e

    def add_opportunity(self, opportunity: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Add opportunity to database if not exists.
        
        Args:
            opportunity: Dictionary containing normalized opportunity details
            
        Returns:
            The inserted record or None if it already exists
        """
        notice_id = opportunity.get("notice_id") or opportunity.get("noticeId")
        if not notice_id:
            print("Error: Opportunity missing notice_id")
            return None
            
        try:
            # Check if exists
            existing = self.supabase.table("opportunities").select("notice_id").eq("notice_id", notice_id).execute()
            if existing.data and len(existing.data) > 0:
                print(f"Opportunity {notice_id} already exists. Skipping.")
                return None
                
            # Prepare record - Use standardized keys
            record = {
                "notice_id": notice_id,
                "title": opportunity.get("title"),
                "agency": opportunity.get("agency"),
                "description": opportunity.get("description"),
                "deadline": opportunity.get("deadline") or opportunity.get("responseDeadLine"),
                "naics": opportunity.get("naics") or opportunity.get("naicsCode"),
                "set_aside": opportunity.get("set_aside") or opportunity.get("typeOfSetAside"),
                "match_score": opportunity.get("match_score", 0),
                "matched_keywords": opportunity.get("matched_keywords", []),
                "status": "pending",
                "raw_data": opportunity,
                "fetched_at": datetime.now().isoformat()
            }
            
            # Insert
            result = self.supabase.table("opportunities").insert(record).execute()
            
            if result.data:
                print(f"Successfully added opportunity: {notice_id}")
                return result.data[0]
            return None
            
        except Exception as e:
            print(f"Error adding opportunity {notice_id}: {str(e)}")
            return None

    def get_pending_opportunities(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get opportunities where status='pending', ordered by match_score desc.
        """
        try:
            response = self.supabase.table("opportunities") \
                .select("*") \
                .eq("status", "pending") \
                .order("match_score", desc=True) \
                .limit(limit) \
                .execute()
                
            return response.data
        except Exception as e:
            print(f"Error fetching pending opportunities: {str(e)}")
            return []

    def get_opportunities_by_status(self, status: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get opportunities by any status.
        """
        try:
            response = self.supabase.table("opportunities") \
                .select("*") \
                .eq("status", status) \
                .order("fetched_at", desc=True) \
                .limit(limit) \
                .execute()
                
            return response.data
        except Exception as e:
            print(f"Error fetching opportunities with status {status}: {str(e)}")
            return []

    def update_status(self, notice_id: str, status: str, additional_data: Dict[str, Any] = None) -> None:
        """
        Update opportunity status and optionally merge additional_data.
        """
        valid_statuses = [
            "pending", "analyzed", "matched", "drafted", 
            "sent", "archived", "no_go"
        ]
        
        if status not in valid_statuses:
            print(f"Warning: '{status}' is not a standard status")
            
        data = {"status": status}
        if additional_data:
            data.update(additional_data)
            
        try:
            self.supabase.table("opportunities") \
                .update(data) \
                .eq("notice_id", notice_id) \
                .execute()
            print(f"Updated {notice_id} status to {status}")
        except Exception as e:
            print(f"Error updating status for {notice_id}: {str(e)}")

    def mark_analyzed(self, notice_id: str, analysis: Dict[str, Any]) -> None:
        """
        Update status to 'analyzed' and store analysis JSON.
        """
        self.update_status(notice_id, "analyzed", {"analysis": analysis})

    def mark_matched(self, notice_id: str, client_id: str, match_result: Dict[str, Any]) -> None:
        """
        Update status to 'matched' and store client_id and match_result.
        """
        data = {
            "client_id": client_id,
            "match_result": match_result
        }
        self.update_status(notice_id, "matched", data)

    def mark_drafted(self, notice_id: str, draft_content: str) -> None:
        """
        Update status to 'drafted' and store draft_content.
        """
        self.update_status(notice_id, "drafted", {"draft_content": draft_content})

    def mark_sent(self, notice_id: str) -> None:
        """
        Update status to 'sent' and set sent_at timestamp.
        """
        self.update_status(notice_id, "sent", {"sent_at": datetime.now().isoformat()})


def test_job_queue():
    """Test the Job Queue operations"""
    print("=" * 60)
    print("SILENT BID ARCHITECT - Job Queue Test")
    print("=" * 60)
    
    # Check for Supabase credentials before running
    if not os.getenv("SUPABASE_URL") or "your_supabase_url_here" in os.getenv("SUPABASE_URL", ""):
        print("Skipping test: SUPABASE_URL not configured in .env")
        return

    try:
        queue = JobQueue()
        
        # 1. Create a mock opportunity
        test_id = f"TEST-{int(datetime.now().timestamp())}"
        mock_opp = {
            "noticeId": test_id,
            "title": "TEST: Cybersecurity Implementation",
            "fullParentPathName": "Department of Tests",
            "description": "This is a test opportunity for the job queue.",
            "responseDeadLine": (datetime.now()).isoformat(),
            "naicsCode": "541512",
            "typeOfSetAside": "Total Small Business",
            "match_score": 5,
            "matched_keywords": ["cybersecurity", "test"]
        }
        
        print(f"\n1. Adding test opportunity: {test_id}")
        queue.add_opportunity(mock_opp)
        
        # 2. Verify it's pending
        print("\n2. Checking pending list...")
        pending = queue.get_pending_opportunities(limit=5)
        found = any(p["notice_id"] == test_id for p in pending)
        print(f"   Found in pending: {found}")
        
        if found:
            # 3. Mark analyzed
            print("\n3. Marking analyzed...")
            queue.mark_analyzed(test_id, {"summary": "Good fit", "risk": "low"})
            
            # 4. Mark matched
            print("\n4. Marking matched...")
            queue.mark_matched(test_id, "client_123", {"score": 95, "notes": "Perfect match"})
            
            # 5. Mark drafted
            print("\n5. Marking drafted...")
            queue.mark_drafted(test_id, "# Proposal Draft\n\nThis is a draft.")
            
            # 6. Mark sent
            print("\n6. Marking sent...")
            queue.mark_sent(test_id)
            
            # 7. Clean up (Archive/Delete)
            print("\n7. Cleaning up...")
            try:
                queue.supabase.table("opportunities").delete().eq("notice_id", test_id).execute()
                print("   Test record deleted.")
            except Exception as e:
                print(f"   Could not delete test record: {e}")
                queue.update_status(test_id, "no_go")
                
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")

if __name__ == "__main__":
    test_job_queue()
