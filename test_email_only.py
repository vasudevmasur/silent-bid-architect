"""
Super simple test - just draft and send one email
"""
import os
import logging
from dotenv import load_dotenv
from watchtower.job_queue import JobQueue
from vault.client_manager import ClientManager
from brain.drafter import ProposalDrafter
from dispatcher.document_generator import ProposalDocGenerator
from dispatcher.email_sender import ProposalDispatcher

load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("EmailTest")

# Get one analyzed opportunity and the test client
job_queue = JobQueue()
client_manager = ClientManager()

opps = job_queue.get_opportunities_by_status('analyzed', limit=1)
clients = client_manager.get_active_clients()

if not opps:
    logger.error("No analyzed opportunities found!")
    exit(1)

if not clients:
    logger.error("No active clients found!")
    exit(1)

opp = opps[0]
client = clients[0]

logger.info(f"Creating proposal for: {opp['title'][:50]}")
logger.info(f"Sending to: {client['contact_email']}")

# Create mock match result
match_result = {
    "match_score": 75,
    "strengths": ["Great technical fit", "Relevant past performance"],
    "gaps": ["Need more certifications"],
    "recommendation": "MEDIUM-HIGH"
}

# Initialize components
drafter = ProposalDrafter()
doc_gen = ProposalDocGenerator()
dispatcher = ProposalDispatcher()

try:
    # Build context strings
    analysis = opp.get('analysis', {})
    client_context = client_manager.build_client_context(client)

    logger.info("Drafting full proposal...")
    draft_content = drafter.compile_full_draft(opp, analysis, client_context, match_result)

    logger.info("Generating Word document...")
    doc_path = doc_gen.create_proposal_doc(draft_content, opp, client)
    logger.info(f"Document created: {doc_path}")

    logger.info("Sending email...")
    success = dispatcher.send_proposal(client, opp, match_result, doc_path)

    if success:
        logger.info(f"✓ EMAIL SENT to {client['contact_email']}")
        logger.info("Check your inbox!")
    else:
        logger.error("Email sending failed")

except Exception as e:
    logger.error(f"Error: {e}")
    import traceback
    traceback.print_exc()
