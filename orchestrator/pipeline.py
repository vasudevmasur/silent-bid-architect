"""
Orchestrator
Layer 5: The Pipeline

Coordinates the flow of data through the Silent Bid Architect system.
"""

import os
import time
import logging
import schedule
import traceback
from datetime import datetime
from dotenv import load_dotenv

# Import components
from watchtower.bulk_scraper import SAMBulkWatchtower
from watchtower.job_queue import JobQueue
from vault.client_manager import ClientManager
from brain.analyzer import RFPAnalyzer
from brain.matcher import ClientMatcher
from brain.drafter import ProposalDrafter
from dispatcher.document_generator import ProposalDocGenerator
from dispatcher.email_sender import ProposalDispatcher

load_dotenv()

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("pipeline.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("Orchestrator")


class BidArchitectPipeline:
    """
    Coordinates the end-to-end process of finding, analyzing, and bidding on opportunities.
    """

    def __init__(self):
        try:
            logger.info("Initializing system components...")
            self.watchtower = SAMBulkWatchtower()
            self.job_queue = JobQueue()
            self.client_manager = ClientManager()
            self.analyzer = RFPAnalyzer()
            self.matcher = ClientMatcher()
            self.drafter = ProposalDrafter()
            self.doc_generator = ProposalDocGenerator()
            self.dispatcher = ProposalDispatcher()
            logger.info("All components initialized successfully.")
        except Exception as e:
            logger.critical(f"Failed to initialize components: {e}")
            raise e

    def run_ingestion(self, csv_path: str = None):
        """
        Step 1: Ingest opportunities from CSV
        
        Args:
            csv_path: Path to the SAM.gov CSV file. If None, uses default search paths.
        """
        logger.info("--- Starting Ingestion (Bulk CSV) ---")
        
        # Determine CSV path if not provided
        if csv_path is None:
            possible_paths = [
                "data/sam_opportunities.csv",
                "data/opportunities.csv",
                "docs/ContractOpportunitiesFullCSV.csv", # Common download name
                "docs/sam.gov contracts 11225-101225.csv"
            ]
            for path in possible_paths:
                if os.path.exists(path):
                    csv_path = path
                    break
        
        if not csv_path or not os.path.exists(csv_path):
            logger.error("No CSV file found for ingestion.")
            return

        try:
            # Process CSV using the Bulk Watchtower
            opportunities = self.watchtower.process_csv(
                csv_path,
                naics_filter=True,
                active_only=True,
                min_days_remaining=3
            )
            
            added_count = 0
            skipped_count = 0
            
            for opp in opportunities:
                try:
                    # Normalize before adding (although process_csv returns dicts that are close,
                    # the bulk scraper's normalize_opportunity method is best used inside the class or explicitly here if needed.
                    # The process_csv returns dicts with 'NoticeId' etc.
                    # Let's use the watchtower's normalizer to ensure we get 'notice_id' snake_case keys expected by JobQueue
                    
                    normalized_opp = self.watchtower.normalize_opportunity(opp)
                    
                    result = self.job_queue.add_opportunity(normalized_opp)
                    if result:
                        added_count += 1
                    else:
                        skipped_count += 1
                except Exception as e:
                    # Handle raw key access safely just in case
                    nid = opp.get('NoticeId') or opp.get('notice_id')
                    logger.error(f"Error queueing opportunity {nid}: {e}")
            
            logger.info(f"Ingestion Complete: {len(opportunities)} processed, {added_count} new queued, {skipped_count} skipped.")
            
        except Exception as e:
            logger.error(f"Ingestion failed: {e}")
            logger.debug(traceback.format_exc())

    def run_analysis(self, limit: int = 10):
        """Step 2: Analyze pending opportunities"""
        logger.info("--- Starting Analysis ---")
        try:
            pending_opps = self.job_queue.get_pending_opportunities(limit=limit)
            logger.info(f"Found {len(pending_opps)} pending opportunities to analyze.")
            
            analyzed_count = 0
            nogo_count = 0
            
            for opp in pending_opps:
                notice_id = opp.get("notice_id")
                try:
                    logger.info(f"Analyzing {notice_id}...")
                    
                    # Combine title and description for analysis
                    text_content = f"Title: {opp.get('title')}\n\nDescription: {opp.get('description')}\n\nNAICS: {opp.get('naics')}"
                    
                    analysis = self.analyzer.analyze_opportunity(text_content)
                    
                    # Check for NO-GO
                    recommendation = analysis.get("go_no_go_flags", {}).get("recommendation", "GO").upper()
                    
                    if "NO-GO" in recommendation:
                        self.job_queue.update_status(notice_id, "no_go", {"analysis": analysis})
                        nogo_count += 1
                        logger.info(f"Marked {notice_id} as NO-GO.")
                    else:
                        self.job_queue.mark_analyzed(notice_id, analysis)
                        analyzed_count += 1
                        logger.info(f"Successfully analyzed {notice_id}.")
                        
                except Exception as e:
                    logger.error(f"Error analyzing {notice_id}: {e}")
                    # Don't update status, leave as pending to retry later or implement error count
            
            logger.info(f"Analysis Complete: {analyzed_count} analyzed, {nogo_count} no-go.")
            
        except Exception as e:
            logger.error(f"Analysis run failed: {e}")
            logger.debug(traceback.format_exc())

    def run_matching(self, match_threshold: int = 70):
        """Step 3: Match analyzed opportunities to clients"""
        logger.info("--- Starting Matching ---")
        try:
            analyzed_opps = self.job_queue.get_opportunities_by_status("analyzed", limit=20)
            if not analyzed_opps:
                logger.info("No analyzed opportunities waiting for matching.")
                return

            active_clients = self.client_manager.get_active_clients()
            if not active_clients:
                logger.warning("No active clients found for matching.")
                return

            logger.info(f"Matching {len(analyzed_opps)} opportunities against {len(active_clients)} clients.")
            
            matched_count = 0
            
            for opp in analyzed_opps:
                notice_id = opp.get("notice_id")
                match_found = False
                
                for client in active_clients:
                    try:
                        # Build context
                        client_context = self.client_manager.build_client_context(client)
                        
                        # Calculate match
                        logger.info(f"Checking match: {notice_id} <-> {client.get('company_name')}")
                        match_result = self.matcher.calculate_match(opp.get("analysis", {}), client_context)
                        
                        # Check threshold
                        if self.matcher.should_bid(match_result):
                            logger.info(f"MATCH FOUND! Score: {match_result.get('match_score')}")
                            self.job_queue.mark_matched(notice_id, client.get("id"), match_result)
                            matched_count += 1
                            match_found = True
                            break # Limit to one match per opportunity for now
                            
                    except Exception as e:
                        logger.error(f"Error matching {notice_id} with client {client.get('id')}: {e}")
                
                if not match_found:
                    pass

            logger.info(f"Matching Complete: {matched_count} new matches found.")

        except Exception as e:
            logger.error(f"Matching run failed: {e}")
            logger.debug(traceback.format_exc())

    def run_drafting(self):
        """Step 4: Generate proposals for matched opportunities"""
        logger.info("--- Starting Drafting ---")
        try:
            matched_opps = self.job_queue.get_opportunities_by_status("matched", limit=10)
            logger.info(f"Found {len(matched_opps)} opportunities ready for drafting.")
            
            drafted_count = 0
            
            for opp in matched_opps:
                notice_id = opp.get("notice_id")
                try:
                    logger.info(f"Drafting proposal for {notice_id}...")
                    
                    # Fetch client details
                    client_id = opp.get("matched_client_id") or opp.get("client_id") # handle schema variants
                    client = self.client_manager.get_client(client_id)
                    
                    if not client:
                        logger.error(f"Client {client_id} not found for opportunity {notice_id}")
                        continue
                        
                    client_context = self.client_manager.build_client_context(client)
                    
                    # Generate Draft
                    draft = self.drafter.compile_full_draft(
                        opportunity=opp, # Contains title, agency, etc from raw_data or flattened fields
                        analysis=opp.get("analysis", {}),
                        client_context=client_context,
                        match_result=opp.get("match_result", {})
                    )
                    
                    self.job_queue.mark_drafted(notice_id, draft)
                    drafted_count += 1
                    logger.info(f"Draft generated for {notice_id}.")
                    
                except Exception as e:
                    logger.error(f"Error drafting {notice_id}: {e}")
                    logger.debug(traceback.format_exc())
            
            logger.info(f"Drafting Complete: {drafted_count} proposals generated.")
            
        except Exception as e:
            logger.error(f"Drafting run failed: {e}")
            logger.debug(traceback.format_exc())

    def run_dispatch(self):
        """Step 5: Send proposals to clients"""
        logger.info("--- Starting Dispatch ---")
        try:
            drafted_opps = self.job_queue.get_opportunities_by_status("drafted", limit=10)
            logger.info(f"Found {len(drafted_opps)} proposals ready to send.")
            
            sent_count = 0
            skipped_count = 0
            
            for opp in drafted_opps:
                notice_id = opp.get("notice_id")
                try:
                    # Get Client
                    client_id = opp.get("matched_client_id") or opp.get("client_id")
                    client = self.client_manager.get_client(client_id)
                    
                    # 1. Eligibility Check
                    if not self.client_manager.can_receive_proposal(client):
                        logger.warning(f"Client {client.get('company_name')} is not eligible (subscription status). Skipping.")
                        skipped_count += 1
                        continue
                        
                    # 2. Rate Limit Check
                    daily_limit = client.get("max_proposals_per_day", 3)
                    sent_today = self.client_manager.get_proposals_sent_today(client_id)
                    
                    if sent_today >= daily_limit:
                        logger.warning(f"Client {client.get('company_name')} reached daily limit ({sent_today}/{daily_limit}). Skipping.")
                        skipped_count += 1
                        continue
                    
                    logger.info(f"Processing dispatch for {notice_id} to {client.get('contact_email')}...")
                    
                    # 3. Generate Document
                    doc_path = self.doc_generator.create_proposal_doc(
                        draft_content=opp.get("draft_content"),
                        opportunity=opp,
                        client=client
                    )
                    
                    # 4. Send Email
                    response = self.dispatcher.send_proposal(
                        client=client,
                        opportunity=opp,
                        match_result=opp.get("match_result", {}),
                        doc_path=doc_path
                    )
                    
                    if response and response.get("id"):
                        # 5. Update Status & Record
                        self.job_queue.mark_sent(notice_id)
                        self.dispatcher.record_sent_proposal(
                            self.job_queue.supabase,
                            client_id,
                            opp.get("id"), # UUID
                            response.get("id")
                        )
                        sent_count += 1
                        logger.info(f"Proposal sent successfully for {notice_id}")
                    else:
                        logger.error(f"Failed to send email for {notice_id}")
                        
                except Exception as e:
                    logger.error(f"Error dispatching {notice_id}: {e}")
                    logger.debug(traceback.format_exc())
            
            logger.info(f"Dispatch Complete: {sent_count} sent, {skipped_count} skipped.")
            
        except Exception as e:
            logger.error(f"Dispatch run failed: {e}")
            logger.debug(traceback.format_exc())

    def run_full_cycle(self):
        """Run all pipeline steps in sequence"""
        logger.info("=== STARTING PIPELINE CYCLE ===")
        start_time = time.time()
        
        self.run_ingestion()
        self.run_analysis()
        self.run_matching()
        self.run_drafting()
        self.run_dispatch()
        
        duration = time.time() - start_time
        logger.info(f"=== CYCLE COMPLETE (Duration: {duration:.2f}s) ===")


def main():
    print("=" * 60)
    print("SILENT BID ARCHITECT - ORCHESTRATOR")
    print("=" * 60)
    
    try:
        pipeline = BidArchitectPipeline()
        
        # Run immediately on startup
        print("Running initial cycle...")
        pipeline.run_full_cycle()
        
        # Schedule
        schedule.every(6).hours.do(pipeline.run_full_cycle)
        
        print("\n✅ Pipeline initialized and scheduled.")
        print("   Running every 6 hours.")
        print("   Logs: pipeline.log")
        print("   Press Ctrl+C to stop.")
        
        while True:
            schedule.run_pending()
            time.sleep(60)
            
    except KeyboardInterrupt:
        print("\nStopping pipeline...")
    except Exception as e:
        print(f"\n❌ Critical Error: {e}")
        logging.critical(f"Main loop crashed: {e}")
        logging.debug(traceback.format_exc())

if __name__ == "__main__":
    main()
