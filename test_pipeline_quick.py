"""
Quick test script - runs pipeline without re-ingesting opportunities
"""
import os
import logging
from dotenv import load_dotenv
from watchtower.job_queue import JobQueue
from vault.client_manager import ClientManager
from brain.analyzer import RFPAnalyzer
from brain.matcher import ClientMatcher
from brain.drafter import ProposalDrafter
from dispatcher.document_generator import ProposalDocGenerator
from dispatcher.email_sender import ProposalDispatcher

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger("QuickTest")

logger.info("Initializing components...")
job_queue = JobQueue()
client_manager = ClientManager()
analyzer = RFPAnalyzer()
matcher = ClientMatcher()
drafter = ProposalDrafter()
doc_gen = ProposalDocGenerator()
dispatcher = ProposalDispatcher()

logger.info("Step 1: Analyzing pending opportunities (limit 5 for testing)...")
pending = job_queue.get_pending_opportunities(limit=5)
logger.info(f"Found {len(pending)} pending opportunities")

for opp in pending:
    try:
        logger.info(f"Analyzing: {opp['title'][:50]}...")
        # Format text content for analysis
        text_content = f"Title: {opp.get('title')}\n\nDescription: {opp.get('description')}\n\nNAICS: {opp.get('naics')}"
        analysis = analyzer.analyze_opportunity(text_content)

        # Check for NO-GO
        recommendation = analysis.get("go_no_go_flags", {}).get("recommendation", "GO").upper()

        if "NO-GO" in recommendation:
            job_queue.update_status(opp['notice_id'], 'no_go', {"analysis": analysis})
            logger.info(f"✗ NO-GO - Reason: {analysis.get('go_no_go_flags', {}).get('reasoning', 'N/A')}")
        else:
            job_queue.mark_analyzed(opp['notice_id'], analysis)
            logger.info(f"✓ GO - Score potential: {analysis.get('go_no_go_flags', {}).get('opportunity_strengths', [])}")
    except Exception as e:
        logger.error(f"Error analyzing: {e}")

logger.info("\nStep 2: Matching analyzed opportunities to clients...")
active_clients = client_manager.get_active_clients()
logger.info(f"Found {len(active_clients)} active clients")

analyzed_opps = job_queue.get_opportunities_by_status('analyzed', limit=10)
logger.info(f"Found {len(analyzed_opps)} analyzed opportunities")

matches = []
for opp in analyzed_opps:
    for client in active_clients:
        try:
            logger.info(f"Matching {opp['title'][:40]} to {client['company_name']}...")
            # Build client context string
            client_context = client_manager.build_client_context(client)
            # Get analysis from opportunity
            analysis = opp.get('analysis', {})
            result = matcher.calculate_match(analysis, client_context)

            if result['match_score'] >= 50:  # Lowered for testing
                job_queue.mark_matched(opp['notice_id'], client['id'], result)
                matches.append((opp, client, result))
                logger.info(f"✓ MATCH - Score: {result['match_score']}")
                break  # One client per opportunity for testing
        except Exception as e:
            logger.error(f"Error matching: {e}")

logger.info(f"\nStep 3: Drafting proposals for {len(matches)} matches...")
for opp, client, match_result in matches:
    try:
        logger.info(f"Drafting proposal for {opp['title'][:40]}...")

        sections = {}
        sections['executive_summary'] = drafter.draft_executive_summary(opp, client, match_result)
        sections['technical_approach'] = drafter.draft_technical_approach(opp, client)
        sections['management_approach'] = drafter.draft_management_approach(opp, client)
        sections['past_performance'] = drafter.draft_past_performance(opp, client)

        logger.info("Generating Word document...")
        doc_path = doc_gen.generate_proposal(opp, client, sections)

        logger.info("Sending email...")
        success = dispatcher.send_proposal(client, opp, match_result, doc_path)

        if success:
            job_queue.mark_sent(opp['notice_id'])
            logger.info(f"✓ SENT to {client['contact_email']}")
        else:
            logger.error("Failed to send email")

    except Exception as e:
        logger.error(f"Error in drafting/dispatch: {e}")
        import traceback
        traceback.print_exc()

logger.info("\n✓ Test complete! Check your email.")
