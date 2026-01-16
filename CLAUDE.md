# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Silent Bid Architect is an automated RFP monitoring and proposal generation system for IT/Cybersecurity government contractors. It monitors SAM.gov for opportunities, analyzes them using OpenAI GPT-4, matches them to client profiles, generates 80%-complete proposal drafts, and delivers them via email with zero UI.

**Target Market:** IT/Cybersecurity government contractors (10-50 employees, $2M-$20M annual revenue)
**Business Model:** $2,000/month SaaS subscription per client
**Revenue Goal:** $18,000/month from 9 clients

## Architecture: Five-Layer System

The system follows a modular pipeline architecture with clear separation of concerns:

```
WATCHTOWER → VAULT → BRAIN → DISPATCHER → ORCHESTRATOR
(Ingestion)  (State) (AI)    (Delivery)   (Coordination)
```

### Layer 1: Watchtower (Ingestion & Filtering)
- **Purpose:** Monitors SAM.gov for relevant opportunities
- **Primary File:** `watchtower/sam_scraper.py` (API-based scraping)
- **Alternative:** `watchtower/bulk_scraper.py` (CSV-based bulk processing)
- **CSV Updater:** `watchtower/csv_updater.py` (automated CSV downloads from SAM.gov)
- **Queue Management:** `watchtower/job_queue.py` (Supabase integration for opportunity tracking)
- **Key Features:**
  - NAICS code filtering (541512, 541511, 541513, 541519, 518210, 561621, etc.)
  - Keyword scoring (30+ positive keywords like "cybersecurity", "fedramp", "cloud migration")
  - Negative keyword exclusion ("janitorial", "construction", "food service")
  - Deduplication by notice_id
  - Minimum match score threshold (2+ positive keywords)

### Layer 2: Vault (State & Identity)
- **Purpose:** Manages database operations and client profiles
- **Database:** Supabase (PostgreSQL)
- **Schema:** `vault/schema.sql` (clients, opportunities, sent_proposals tables)
- **Client Manager:** `vault/client_manager.py`
- **Key Tables:**
  - `clients`: Company profiles, certifications, labor rates, subscription status
  - `opportunities`: SAM.gov opportunities with processing status (pending → analyzed → matched → drafted → sent)
  - `sent_proposals`: Delivery tracking with outcome monitoring
- **Client Context Building:** Formats client data into AI-ready prompts with capability statements, past performance, personnel, certifications, NAICS codes, CAGE codes, and labor rates

### Layer 3: Brain (AI Intelligence)
- **Purpose:** AI-powered analysis, matching, and drafting
- **AI Provider:** OpenAI GPT-4 API (model: `gpt-4o`)
- **Modules:**
  - `brain/analyzer.py`: Extracts structured requirements from RFPs (opportunity type, contract vehicle, technical requirements, evaluation criteria, go/no-go flags)
  - `brain/matcher.py`: Calculates match scores (0-100), identifies strengths/gaps, makes bid/no-bid recommendations (threshold: 70+)
  - `brain/drafter.py`: Generates proposal sections (executive summary, technical approach, management approach, past performance)
- **Prompts:** Detailed system prompts in `docs/PROMPTS.md`
- **Key Behavior:** Marks missing information with `[CLIENT INPUT NEEDED: description]` rather than fabricating data

### Layer 4: Dispatcher (Delivery)
- **Purpose:** Converts drafts to documents and delivers via email
- **Document Generator:** `dispatcher/document_generator.py` (creates formatted .docx files)
- **Email Sender:** `dispatcher/email_sender.py` (Resend API integration)
- **Output Format:** Markdown → Word document with:
  - Title page with opportunity details
  - All proposal sections with formatting
  - Highlighted `[CLIENT INPUT NEEDED]` areas in yellow
  - Footer: "DRAFT - AUTO-GENERATED"
- **Email Content:** Match summary, strengths/gaps, key discriminators, attached draft
- **Delivery Rules:**
  - Only sends to active/trial clients
  - Maximum 3 proposals per client per day
  - No duplicate proposals for same opportunity

### Layer 5: Orchestrator (Pipeline Coordination)
- **Purpose:** Coordinates end-to-end workflow
- **Main File:** `orchestrator/pipeline.py`
- **Pipeline Steps:**
  1. `run_ingestion()`: Fetch opportunities from CSV and queue in database
  2. `run_analysis()`: Analyze pending opportunities, mark go/no-go
  3. `run_matching()`: Match analyzed opportunities to active clients
  4. `run_drafting()`: Generate proposal drafts for matches
  5. `run_dispatch()`: Create documents and send emails
- **Scheduling:** Runs every 6 hours via Python `schedule` library
- **Error Handling:** Graceful degradation—failures don't stop pipeline
- **Logging:** Comprehensive logging to `pipeline.log` and console

## Development Commands

### Environment Setup
```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Unix/MacOS)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with your API keys
```

### Running the System

**Full Pipeline (Production):**
```bash
python orchestrator/pipeline.py
```
This runs the complete pipeline once, then schedules it to run every 6 hours.

**Individual Module Testing:**
```bash
# Test SAM.gov scraper (API-based)
python watchtower/sam_scraper.py

# Test CSV updater (downloads latest SAM.gov CSV)
python watchtower/csv_updater.py

# Test job queue
python watchtower/job_queue.py

# Test client manager
python vault/client_manager.py

# Test RFP analyzer
python brain/analyzer.py

# Test client matcher
python brain/matcher.py

# Test proposal drafter
python brain/drafter.py

# Test document generator
python dispatcher/document_generator.py

# Test email sender
python dispatcher/email_sender.py
```

**Integration Tests:**
```bash
# Full integration test (end-to-end simulation)
python tests/integration_test.py

# Simplified integration test
python tests/integration_test_simple.py

# Run pytest suite
pytest tests/
```

**Demo Scripts:**
```bash
# Demo with real data
python demo_paul_proposal.py

# Demo with mock data (no API calls)
python demo_paul_proposal_mock.py
```

### Database Management

**Deploy Schema:**
1. Open Supabase SQL Editor
2. Copy contents of `vault/schema.sql`
3. Execute the SQL

**Add Test Client:**
```python
from vault.client_manager import ClientManager
cm = ClientManager()
client = cm.create_client({
    "company_name": "Test Corp",
    "contact_email": "test@example.com",
    "capability_statement": "We provide IT services...",
    "certifications": ["8(a)", "ISO 27001"],
    "naics_codes": ["541512"],
    "labor_rates": {"senior_engineer": 150, "analyst": 95}
})
```

### CSV Processing (Current Primary Workflow)

The system currently operates primarily on CSV files downloaded from SAM.gov rather than direct API calls:

```bash
# Update CSV from SAM.gov (run daily at 12pm IST via scheduled task)
python watchtower/csv_updater.py

# Process CSV through pipeline
python orchestrator/pipeline.py
```

**CSV Location:** `docs/ContractOpportunitiesFullCSV.csv`

**Automated Scheduling (Windows):**
- `setup_scheduler_12pm_IST.ps1`: Sets up Windows Task Scheduler for daily CSV updates
- `schedule_csv_update.bat`: Batch script for manual CSV updates
- `schedule_csv_update.sh`: Shell script for Unix/Linux systems

## Key Configuration

### Required Environment Variables
```bash
# SAM.gov API (for direct API access, optional if using CSV)
SAM_API_KEY=your_key_here

# Supabase Database
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=your_anon_key

# OpenAI GPT-4 API (REQUIRED for AI analysis)
OPENAI_API_KEY=sk-proj-xxx

# Resend Email (REQUIRED for delivery)
RESEND_API_KEY=re_xxx
FROM_EMAIL=proposals@yourdomain.com

# Stripe (for subscription management, optional for testing)
STRIPE_SECRET_KEY=sk_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx
```

### NAICS Codes (IT/Cybersecurity Focus)
- 541512: Computer Systems Design Services
- 541511: Custom Computer Programming Services
- 541513: Computer Facilities Management Services
- 541519: Other Computer Related Services
- 518210: Data Processing, Hosting, and Related Services
- 561621: Security Systems Services (except Locksmiths)
- 541330: Engineering Services
- 541690: Other Scientific and Technical Consulting
- 541715: R&D in Physical, Engineering, and Life Sciences

## Important Patterns & Conventions

### Status Flow
Opportunities follow this status progression:
```
pending → analyzed → matched → drafted → sent
         ↓
      no_go (if analysis recommends NO-GO)
```

### Error Handling Philosophy
- **Graceful degradation:** Continue processing other items if one fails
- **Comprehensive logging:** All errors logged to `pipeline.log` with full tracebacks
- **Retry logic:** Not currently implemented but can be added for transient failures
- **No silent failures:** Always log what happened

### AI Prompt Design
- **System prompts:** Position AI as expert (analyst, capture manager, proposal writer)
- **Structured output:** Request JSON with specific schema for parsing
- **Honest gaps:** Mark missing information with `[CLIENT INPUT NEEDED]` rather than fabricate
- **Third person:** All proposal content uses "The Contractor shall..." format
- **Government contracting language:** Professional, formal, compliance-focused

### Data Normalization
When processing SAM.gov data:
- API returns: `noticeId`, `fullParentPathName`, `responseDeadLine` (camelCase)
- CSV returns: `NoticeId`, `Department/Ind.Agency`, `Response Date` (various formats)
- Database stores: `notice_id`, `agency`, `deadline` (snake_case)
- Always use `normalize_opportunity()` methods to convert between formats

### Client Context Building
The `build_client_context()` method creates a formatted string for AI prompts:
- Company name and basic info
- Capability statement (1000+ words ideal)
- Past performance (3-5 relevant contracts)
- Key personnel with bios
- Certifications (8(a), SDVOSB, HUBZone, ISO 27001, etc.)
- NAICS codes
- CAGE code
- Labor rates (role → hourly rate mapping)

## Testing Strategy

### Unit Tests
Located in `tests/` directory:
- `test_watchtower.py`: Keyword scoring, deduplication, NAICS filtering
- `test_brain.py`: JSON parsing, threshold logic, section generation
- `test_dispatcher.py`: Document generation, email formatting
- `conftest.py`: pytest fixtures for sample data

### Integration Tests
- `tests/integration_test.py`: Full end-to-end simulation with real data
- `tests/integration_test_simple.py`: Simplified version for quick testing

### Manual Testing
Demo scripts in root directory:
- `demo_paul_proposal.py`: Demonstrates proposal generation with real API calls
- `demo_paul_proposal_mock.py`: Mock version for testing without API credits

## Common Development Tasks

### Adding a New NAICS Code
1. Edit `watchtower/sam_scraper.py` → `self.target_naics` list
2. Edit `watchtower/bulk_scraper.py` → `TECH_NAICS` constant
3. Update this CLAUDE.md documentation

### Adding New Keywords
1. Edit `watchtower/sam_scraper.py` → `self.positive_keywords` or `self.negative_keywords`
2. Edit `watchtower/bulk_scraper.py` → `POSITIVE_KEYWORDS` or `NEGATIVE_KEYWORDS`
3. Test keyword scoring logic

### Modifying AI Prompts
1. Edit prompts in `brain/analyzer.py`, `brain/matcher.py`, or `brain/drafter.py`
2. Reference `docs/PROMPTS.md` for detailed prompt templates
3. Test with sample data before deploying
4. Monitor token usage and costs

### Adjusting Match Threshold
Current threshold is 70/100. To change:
1. Edit `orchestrator/pipeline.py` → `run_matching()` method
2. Or pass as parameter: `pipeline.run_matching(match_threshold=80)`
3. Update client preferences: `client.min_match_score` in database

### Changing Email Template
1. Edit `dispatcher/email_sender.py` → `_build_html_body()` method
2. Test with your own email address first
3. Ensure all placeholders are properly escaped

### Updating Document Formatting
1. Edit `dispatcher/document_generator.py`
2. Use `python-docx` library features
3. Test document generation locally before deployment
4. Check output in `outputs/` directory

## Deployment

### Render (Recommended for Production)
1. Push code to GitHub
2. Connect repo to Render
3. Create Background Worker service
4. Set environment variables in Render dashboard
5. Deploy (uses `render.yaml` configuration)

### Manual/VPS Deployment
```bash
# Use screen or tmux to keep running
screen -S bid-architect
python orchestrator/pipeline.py
# Ctrl+A, D to detach
```

### Windows Scheduled Tasks (Current Setup)
```powershell
# Setup daily CSV update at 12pm IST
.\setup_scheduler_12pm_IST.ps1

# Or setup with different time
.\setup_windows_scheduler.ps1
```

## Monitoring & Debugging

### Logs
- **Console output:** Shows real-time pipeline progress
- **pipeline.log:** Complete history with timestamps
- **csv_updater.log:** CSV download and merge operations

### Database Queries
```sql
-- Check processing status
SELECT status, COUNT(*) FROM opportunities GROUP BY status;

-- Recent matches
SELECT o.title, c.company_name, o.match_score
FROM opportunities o
JOIN clients c ON o.matched_client_id = c.id
WHERE o.status = 'matched'
ORDER BY o.matched_at DESC
LIMIT 10;

-- Sent proposals today
SELECT COUNT(*) FROM sent_proposals
WHERE sent_at >= CURRENT_DATE;

-- Active clients
SELECT company_name, subscription_status, trial_ends_at
FROM clients
WHERE subscription_status IN ('trial', 'active');
```

### Key Metrics
- Opportunities fetched per day
- Match rate (matched / analyzed)
- Proposals sent per client
- Average match score
- No-go rate

## Troubleshooting

### "SAM_API_KEY not found"
- Check `.env` file exists and has valid key
- Note: API access optional if using CSV workflow
- API key rotates every 90 days on SAM.gov

### "No opportunities found"
- If using API: SAM.gov may be slow, retry later
- If using CSV: Run `python watchtower/csv_updater.py` to download latest
- Check CSV exists at `docs/ContractOpportunitiesFullCSV.csv`
- Expand date range: `min_days_remaining=7` instead of `min_days_remaining=3`

### "Analysis failed" or OpenAI API Errors
- Check `OPENAI_API_KEY` is valid
- Verify account has credits at platform.openai.com
- Check model name: `gpt-4o` is correct
- Reduce `max_tokens` if hitting limits
- Opportunity text may be too short—skip or flag for manual review

### "Email not delivered"
- Verify Resend domain setup at resend.com
- Check `FROM_EMAIL` matches verified domain
- Check Resend API key is valid
- Test with your own email first
- Check attachment size (Resend limit: 40MB)

### Supabase Connection Fails
- Verify `SUPABASE_URL` format: `https://xxx.supabase.co`
- Verify `SUPABASE_KEY` is the `anon` key, not `service_role`
- Check Supabase project is active (not paused)
- Verify schema is deployed

### CSV Processing Issues
- Ensure CSV file is in correct location: `docs/ContractOpportunitiesFullCSV.csv`
- Check CSV headers match expected format (NoticeId, Title, Description, etc.)
- Run CSV updater to get fresh data: `python watchtower/csv_updater.py`
- Check for encoding issues (file should be UTF-8)

## Cost Estimates (per month at 10 clients)

| Service | Cost |
|---------|------|
| Supabase | $0 (free tier) |
| Render | $0-7 (free or starter) |
| OpenAI GPT-4 API | ~$40-80 ($0.15-0.25 per opportunity with GPT-4o) |
| Resend Email | $0 (free tier: 3,000 emails/month) |
| Stripe | $0 (pay-as-you-go) |
| **Total** | **~$50-100/month** |

## Documentation Files

- `README.md`: Project overview and quick start guide
- `docs/PRD.md`: Product requirements document (business goals, user stories)
- `docs/TECHNICAL_SPEC.md`: Detailed technical implementation guide
- `docs/PROMPTS.md`: All AI prompts with usage notes
- `docs/BUILD_SEQUENCE.md`: Step-by-step build instructions for AI coding tools
- `docs/SYSTEM_FLOW_SUMMARY.md`: System architecture and data flow
- `docs/SCHEDULING_GUIDE.md`: Guide for setting up automated scheduling
- `docs/DEV_LOG.md`: Development notes and changelog

## Important Notes for Future Development

### Data Flow Architecture
The system is designed for bulk CSV processing rather than real-time API calls:
- CSV files provide more comprehensive data with fewer API limits
- `bulk_scraper.py` is the primary ingestion method
- `sam_scraper.py` remains available for API-based fetching as fallback
- CSV updates scheduled daily via Windows Task Scheduler

### Client Subscription Management
- Trial status: 14-day trial by default
- Active status: Paying customers via Stripe
- Paused status: Payment failed but within grace period
- Cancelled status: No longer receiving proposals
- Rate limiting: Max 3 proposals per client per day

### Scaling Considerations
- Current design supports up to 50 clients without changes
- Database indexes optimized for status queries and filtering
- AI API calls are sequential—could parallelize for speed
- Email delivery is async-safe via Resend
- Consider caching analysis results to avoid re-processing

### Security & Compliance
- All API keys in environment variables (never committed)
- No client data in logs
- HTTPS for all API communications
- Supabase Row Level Security can be enabled
- Stripe webhook signature verification for payment events

### Future Enhancements (Out of Scope for V1)
- User-facing dashboard or web UI
- PDF/attachment parsing (currently description text only)
- Multi-user accounts per client
- Custom document branding
- CRM integration
- Bid/no-bid workflow with approvals
- Pricing/cost volume generation
- Advanced analytics and reporting
