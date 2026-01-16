# Build Sequence: Silent Bid Architect

## How to Use This Document

This document contains **sequential prompts** to build the Silent Bid Architect system. Each prompt is designed to be copy-pasted directly into an AI coding tool (Claude Code, Cursor, GitHub Copilot, etc.).

**Rules:**
1. Execute prompts in order (1 → 2 → 3...)
2. Verify each step works before proceeding
3. Don't skip steps—later prompts assume earlier work is complete
4. Each prompt is self-contained with all context needed

**Prerequisites:**
- Python 3.11+ installed
- Git installed
- API keys ready: SAM.gov, Supabase, Anthropic, Resend

---

## Phase 1: Foundation

### Prompt 1.1: Project Initialization

```
I'm building "Silent Bid Architect" - an automated system that monitors government RFPs and generates proposal drafts for IT/Cybersecurity contractors.

Set up the project structure:

1. Create this directory structure:
   silent-bid-architect/
   ├── watchtower/          # SAM.gov scraping
   │   └── __init__.py
   ├── vault/               # Database operations
   │   └── __init__.py
   ├── brain/               # AI analysis & drafting
   │   └── __init__.py
   ├── dispatcher/          # Email delivery
   │   └── __init__.py
   ├── orchestrator/        # Pipeline coordination
   │   └── __init__.py
   ├── tests/
   │   └── __init__.py
   ├── outputs/             # Generated docs (gitignored)
   ├── docs/
   ├── .env.example
   ├── .gitignore
   ├── requirements.txt
   └── README.md

2. Create requirements.txt with:
   requests==2.31.0
   python-dotenv==1.0.0
   supabase==2.3.4
   anthropic==0.18.1
   python-docx==1.1.0
   resend==0.7.2
   schedule==1.2.1
   stripe==7.0.0

3. Create .env.example with placeholders for:
   - SAM_API_KEY
   - SUPABASE_URL
   - SUPABASE_KEY
   - ANTHROPIC_API_KEY
   - RESEND_API_KEY
   - FROM_EMAIL
   - STRIPE_SECRET_KEY
   - STRIPE_WEBHOOK_SECRET

4. Create .gitignore excluding:
   - .env
   - venv/
   - __pycache__/
   - outputs/
   - *.pyc
   - .DS_Store

5. Create a basic README.md explaining the project

After creating, show me the tree structure to verify.
```

---

### Prompt 1.2: SAM.gov Scraper (Watchtower Layer)

```
Create the SAM.gov scraper module in watchtower/sam_scraper.py

Requirements:

1. Class SAMWatchtower with:
   - __init__ that loads SAM_API_KEY from environment
   - base_url = "https://api.sam.gov/opportunities/v2/search"
   
2. Target NAICS codes (IT/Cybersecurity):
   - 541512 (Computer Systems Design)
   - 541511 (Custom Programming)
   - 541513 (Computer Facilities Management)
   - 541519 (Other Computer Services)
   - 518210 (Data Processing/Hosting)
   - 561621 (Security Systems Services)

3. Keyword filtering:
   Positive keywords (at least 30): cybersecurity, cloud migration, devops, devsecops, 
   fedramp, fisma, nist, cmmc, zero trust, siem, penetration testing, 
   vulnerability assessment, aws, azure, software development, agile, 
   system integration, it modernization, ato, network security, etc.
   
   Negative keywords: janitorial, cleaning, construction, food service, 
   furniture, vehicle, medical supplies, landscaping, etc.

4. Methods:
   - fetch_opportunities(days_back=7) -> List[dict]
     * Fetches from API for each NAICS code
     * Deduplicates by notice_id
     * Filters by keywords
     * Scores matches (count of positive keyword hits)
     * Returns sorted list (highest score first)
   
   - _fetch_by_naics(naics, posted_from, posted_to) -> List[dict]
     * Single API call for one NAICS
     * Handles pagination if needed
     * Returns raw API response
   
   - _deduplicate(opportunities) -> List[dict]
   
   - _filter_and_score(opportunities) -> List[dict]
     * Reject if any negative keyword present
     * Score = count of positive keywords found
     * Minimum score of 2 to include
     * Add match_score and matched_keywords to each result

5. Include a test function at bottom:
   if __name__ == "__main__":
       test_watchtower()
   
   That fetches last 14 days and prints top 10 matches with formatted output.

6. Error handling:
   - Raise ValueError if API key missing
   - Handle API errors gracefully (401, 403, 500)
   - Use 30 second timeout on requests

Include detailed docstrings and type hints.
```

---

### Prompt 1.3: Job Queue (Database Integration)

```
Create watchtower/job_queue.py for managing opportunities in Supabase.

Requirements:

1. Class JobQueue with:
   - __init__ that creates Supabase client from env vars
   
2. Methods:

   add_opportunity(opportunity: dict) -> Optional[dict]:
   """
   Add opportunity to database if not exists.
   
   - Check if notice_id already exists
   - If exists, return None
   - If new, insert with fields:
     * notice_id (from noticeId)
     * title
     * agency (from fullParentPathName)
     * description
     * deadline (from responseDeadLine)
     * naics (from naicsCode)
     * set_aside (from typeOfSetAside)
     * match_score
     * matched_keywords
     * status = 'pending'
     * raw_data (full JSON)
     * fetched_at = now()
   - Return inserted record
   """
   
   get_pending_opportunities(limit: int = 10) -> List[dict]:
   """Get opportunities where status='pending', ordered by match_score desc"""
   
   get_opportunities_by_status(status: str, limit: int = 50) -> List[dict]:
   """Get opportunities by any status"""
   
   update_status(notice_id: str, status: str, additional_data: dict = None) -> None:
   """
   Update opportunity status and optionally merge additional_data.
   Status options: pending, analyzed, matched, drafted, sent, archived, no_go
   """
   
   mark_analyzed(notice_id: str, analysis: dict) -> None:
   """Update status to 'analyzed' and store analysis JSON"""
   
   mark_matched(notice_id: str, client_id: str, match_result: dict) -> None:
   """Update status to 'matched' and store client_id and match_result"""
   
   mark_drafted(notice_id: str, draft_content: str) -> None:
   """Update status to 'drafted' and store draft_content"""
   
   mark_sent(notice_id: str) -> None:
   """Update status to 'sent' and set sent_at timestamp"""

3. Include test function that:
   - Connects to Supabase
   - Creates a test opportunity
   - Updates its status through the workflow
   - Cleans up test data

Add error handling for Supabase connection failures.
```

---

## Phase 2: Database Setup

### Prompt 2.1: Supabase Schema

```
Create vault/schema.sql with the complete database schema for Supabase.

Include these tables:

1. clients
   - id (UUID, primary key, auto-generated)
   - company_name (TEXT, not null)
   - contact_email (TEXT, not null, unique)
   - contact_name (TEXT)
   - capability_statement (TEXT) -- their pitch/about
   - past_performance (TEXT) -- summary of past contracts
   - key_personnel (TEXT) -- bios of key staff
   - certifications (TEXT[], default '{}') -- ['8(a)', 'SDVOSB']
   - naics_codes (TEXT[], default '{}')
   - cage_code (TEXT)
   - labor_rates (JSONB, default '{}')
   - stripe_customer_id (TEXT)
   - subscription_status (TEXT, default 'trial', check constraint for: trial, active, paused, cancelled)
   - trial_ends_at (TIMESTAMP)
   - max_proposals_per_day (INTEGER, default 3)
   - min_match_score (INTEGER, default 70)
   - created_at (TIMESTAMP, default now())
   - updated_at (TIMESTAMP, default now())

2. opportunities
   - id (UUID, primary key)
   - notice_id (TEXT, unique, not null)
   - title (TEXT)
   - agency (TEXT)
   - description (TEXT)
   - deadline (TIMESTAMP)
   - naics (TEXT)
   - set_aside (TEXT)
   - place_of_performance (TEXT)
   - match_score (INTEGER)
   - matched_keywords (TEXT[])
   - status (TEXT, default 'pending', check: pending/analyzed/matched/drafted/sent/archived/no_go)
   - analysis (JSONB)
   - matched_client_id (UUID, FK to clients)
   - match_result (JSONB)
   - draft_content (TEXT)
   - raw_data (JSONB)
   - fetched_at (TIMESTAMP, default now())
   - analyzed_at (TIMESTAMP)
   - matched_at (TIMESTAMP)
   - drafted_at (TIMESTAMP)
   - sent_at (TIMESTAMP)

3. sent_proposals
   - id (UUID, primary key)
   - client_id (UUID, FK to clients, on delete cascade)
   - opportunity_id (UUID, FK to opportunities, on delete cascade)
   - sent_at (TIMESTAMP, default now())
   - email_id (TEXT) -- Resend message ID
   - opened_at (TIMESTAMP)
   - clicked_at (TIMESTAMP)
   - feedback (TEXT)
   - outcome (TEXT, default 'pending', check: pending/submitted/won/lost/no_bid)
   - UNIQUE(client_id, opportunity_id)

Include:
- All necessary indexes (on status, deadline, notice_id, email, subscription_status)
- Updated_at trigger function for clients table
- Comments explaining each table's purpose

Format as clean SQL that can be run directly in Supabase SQL editor.
```

---

### Prompt 2.2: Client Manager

```
Create vault/client_manager.py for managing client profiles.

Requirements:

1. Class ClientManager with:
   - __init__ creates Supabase client
   
2. Methods:

   create_client(data: dict) -> dict:
   """
   Create new client. Required fields: company_name, contact_email
   Returns created record.
   """
   
   get_client(client_id: str) -> Optional[dict]:
   """Get client by UUID"""
   
   get_client_by_email(email: str) -> Optional[dict]:
   """Get client by email address"""
   
   get_active_clients() -> List[dict]:
   """Get all clients where subscription_status in ('trial', 'active')"""
   
   update_client(client_id: str, data: dict) -> dict:
   """Update client fields"""
   
   update_subscription_status(client_id: str, status: str) -> None:
   """Update subscription_status field"""
   
   build_client_context(client: dict) -> str:
   """
   Build a formatted string for AI prompts containing all client info.
   
   Format:
   COMPANY: {company_name}
   
   CAPABILITY STATEMENT:
   {capability_statement}
   
   PAST PERFORMANCE:
   {past_performance}
   
   KEY PERSONNEL:
   {key_personnel}
   
   CERTIFICATIONS: {comma-separated list}
   
   NAICS CODES: {comma-separated list}
   
   CAGE CODE: {cage_code}
   
   LABOR RATES:
   {formatted labor rates}
   """
   
   can_receive_proposal(client: dict) -> bool:
   """Check if client can receive proposals (active/trial status)"""
   
   get_proposals_sent_today(client_id: str) -> int:
   """Count proposals sent to this client today (for rate limiting)"""

3. Include test function demonstrating CRUD operations.

Add proper error handling and type hints.
```

---

## Phase 3: AI Brain

### Prompt 3.1: RFP Analyzer

```
Create brain/analyzer.py for analyzing RFP opportunities using Claude.

Requirements:

1. Class RFPAnalyzer with:
   - __init__ creates Anthropic client
   - model = "claude-sonnet-4-20250514"
   
2. Main method:

   analyze_opportunity(opportunity_text: str) -> dict:
   """
   Analyze RFP text and extract structured requirements.
   
   Use Claude to analyze and return JSON with:
   - opportunity_type: RFP|RFI|Sources Sought|Task Order|etc
   - contract_vehicle: GSA Schedule|SEWP|BPA|Open Market|etc
   - estimated_value: dollar range or "Not specified"
   - period_of_performance: duration string
   - set_aside: type or "None"
   - technical_requirements: List[str]
   - required_certifications: List[str]
   - required_clearances: str
   - required_experience: List[str]
   - evaluation_criteria: List[{criterion, weight, details}]
   - key_personnel_required: List[{role, qualifications, dedicated}]
   - go_no_go_flags: {mandatory_requirements, risk_factors, opportunity_strengths, recommendation, reasoning}
   - proposal_sections_needed: List[str]
   """
   
   The prompt should:
   - Position Claude as expert government contracting analyst
   - Request JSON output with specific structure
   - Handle cases where info is missing (use "Not specified")
   - Be conservative with NO-GO recommendations
   
3. Helper method:

   _parse_json_response(response_text: str) -> dict:
   """
   Extract JSON from Claude's response.
   Handle cases where JSON is wrapped in ```json blocks.
   Return parsed dict or raise ValueError if parsing fails.
   """

4. Test function that:
   - Takes a sample RFP text
   - Runs analysis
   - Pretty prints the result

Include the full prompt text in the code (see docs/PROMPTS.md for reference).
Handle API errors gracefully.
```

---

### Prompt 3.2: Client Matcher

```
Create brain/matcher.py for matching opportunities to clients.

Requirements:

1. Class ClientMatcher with:
   - __init__ creates Anthropic client
   - model = "claude-sonnet-4-20250514"
   - match_threshold = 70  # Minimum score to recommend bidding
   
2. Main method:

   calculate_match(opportunity_analysis: dict, client_context: str) -> dict:
   """
   Assess how well a client matches an opportunity.
   
   Use Claude to return JSON with:
   - match_score: 0-100 integer
   - confidence: high|medium|low
   - strengths: List[str] - why client is well-positioned
   - gaps: List[str] - requirements client may not meet
   - competitive_position: strong|moderate|weak
   - win_probability_estimate: "X%"
   - recommendation: BID|NO-BID|CONDITIONAL
   - conditions: List[str] - if conditional, what needs to be true
   - teaming_suggestions: List[str] - partner types to fill gaps
   - key_discriminators: List[str] - what to emphasize in proposal
   - pricing_considerations: List[str]
   - proposal_strategy_notes: str
   """
   
3. Helper method:

   should_bid(match_result: dict) -> bool:
   """Return True if match_score >= threshold and recommendation is BID"""
   
   get_match_summary(match_result: dict) -> str:
   """Return human-readable summary of the match"""

4. Prompt should:
   - Position Claude as senior capture manager
   - Include scoring guidelines (90-100 exceptional, 80-89 strong, etc.)
   - Request realistic assessments, not optimistic
   - Only recommend BID for 70+ scores

5. Test function with sample analysis and client profile.

Include the full prompt in code. Handle API errors.
```

---

### Prompt 3.3: Proposal Drafter

```
Create brain/drafter.py for generating proposal drafts.

Requirements:

1. Class ProposalDrafter with:
   - __init__ creates Anthropic client
   - model = "claude-sonnet-4-20250514"
   
2. Section drafting methods:

   draft_executive_summary(opportunity: dict, analysis: dict, client_context: str, match_result: dict) -> str:
   """Generate 300-400 word executive summary"""
   
   draft_technical_approach(analysis: dict, client_context: str, match_result: dict) -> str:
   """Generate 1500-2500 word technical approach with sections:
   - Understanding of Requirements
   - Technical Solution
   - Architecture Description
   - Risk Mitigation
   - Quality Assurance
   """
   
   draft_management_approach(analysis: dict, client_context: str) -> str:
   """Generate 800-1200 word management approach with sections:
   - Program Management Methodology
   - Organizational Structure
   - Key Personnel
   - Communication & Reporting
   - Quality Management
   - Transition Planning
   """
   
   draft_past_performance(analysis: dict, client_context: str) -> str:
   """Generate past performance section framework:
   - Use actual past performance from client profile
   - Create relevance matrices
   - Mark missing info with [CLIENT INPUT NEEDED]
   """

3. Compilation method:

   compile_full_draft(opportunity: dict, analysis: dict, client_context: str, match_result: dict) -> str:
   """
   Generate complete proposal draft by calling all section methods.
   
   Output format (Markdown):
   
   # PROPOSAL DRAFT
   ## {Opportunity Title}
   ### Prepared for: {Agency}
   ### Notice ID: {notice_id}
   
   ---
   
   ## EXECUTIVE SUMMARY
   {executive_summary}
   
   ---
   
   ## TECHNICAL APPROACH
   {technical_approach}
   
   ---
   
   ## MANAGEMENT APPROACH
   {management_approach}
   
   ---
   
   ## PAST PERFORMANCE
   {past_performance}
   
   ---
   
   ## NEXT STEPS FOR FINALIZATION
   [Checklist of items to complete]
   
   ---
   
   *This draft was auto-generated and requires human review before submission.*
   """

4. All prompts should:
   - Write in third person
   - Mark missing info with [CLIENT INPUT NEEDED: specific description]
   - Not fabricate contract details
   - Use government contracting language
   - Bold key discriminators

5. Test function that generates a full draft from sample data.
```

---

## Phase 4: Delivery System

### Prompt 4.1: Document Generator

```
Create dispatcher/document_generator.py for creating Word documents.

Requirements:

1. Class ProposalDocGenerator with:
   - __init__ creates output directory if not exists
   - output_dir = "outputs"
   
2. Main method:

   create_proposal_doc(draft_content: str, opportunity: dict, client: dict) -> str:
   """
   Convert markdown draft to formatted Word document.
   
   Document structure:
   - Title page with:
     * "DRAFT PROPOSAL" heading
     * Opportunity title
     * "Prepared for: {Agency}"
     * "Notice ID: {notice_id}"
     * "Prepared by: {Company Name}"
     * "Generated: {date}"
   
   - Table of Contents placeholder
   
   - Each section from markdown:
     * ## becomes Heading 1
     * ### becomes Heading 2
     * Regular text as paragraphs
     * Bold text preserved
     * [CLIENT INPUT NEEDED] highlighted in yellow
   
   - Footer on each page: "DRAFT - AUTO-GENERATED"
   
   Returns: Path to generated .docx file
   
   Filename format: DRAFT_{notice_id}_{YYYYMMDD}.docx
   """

3. Helper methods:

   _parse_markdown_sections(content: str) -> List[dict]:
   """Parse markdown into sections with headers and content"""
   
   _add_formatted_content(doc: Document, content: str):
   """Add content to doc, handling bold, italics, lists"""
   
   _highlight_client_input_needed(paragraph):
   """Find [CLIENT INPUT NEEDED: ...] and highlight in yellow"""

4. Use python-docx library features:
   - Document()
   - add_heading(text, level)
   - add_paragraph()
   - add_page_break()
   - WD_ALIGN_PARAGRAPH for centering
   - Font styling for bold

5. Test function that:
   - Takes sample markdown
   - Generates document
   - Prints path to created file
```

---

### Prompt 4.2: Email Sender

```
Create dispatcher/email_sender.py for sending proposals via Resend.

Requirements:

1. Class ProposalDispatcher with:
   - __init__ sets up Resend API key and from_email from env vars
   
2. Main method:

   send_proposal(client: dict, opportunity: dict, match_result: dict, doc_path: str) -> dict:
   """
   Send proposal email with attached document.
   
   Subject: "🎯 Match Found: {opportunity_title_truncated} - Draft Attached"
   
   HTML Body containing:
   - Header: "🎯 Opportunity Match Found"
   
   - Summary table:
     | Field | Value |
     | Opportunity | {title} |
     | Agency | {agency} |
     | Deadline | {deadline} |
     | Match Score | {score}/100 |
     | Win Probability | {estimate} |
   
   - Section: "Why This Is a Good Fit"
     * Bulleted list of strengths
   
   - Section: "Areas to Address"
     * Bulleted list of gaps
   
   - Section: "Key Discriminators to Emphasize"
     * Bulleted list
   
   - Attachment note: "📎 Attached: Draft proposal (~80% complete)"
   
   - Instructions: "Review the draft, add your specific details..."
   
   - Footer: "This draft was auto-generated by Silent Bid Architect."
   
   Attach the .docx file from doc_path.
   
   Returns: Resend API response with email_id
   """

3. Helper methods:

   _build_html_body(client: dict, opportunity: dict, match_result: dict) -> str:
   """Build the HTML email body"""
   
   _read_attachment(doc_path: str) -> List[int]:
   """Read file and convert to list of bytes for Resend"""

4. Recording method:

   record_sent_proposal(supabase_client, client_id: str, opportunity_id: str, email_id: str):
   """Insert record into sent_proposals table"""

5. Test function that:
   - Creates a test email (to your own address)
   - Attaches a sample document
   - Sends and prints response

Handle Resend API errors gracefully.
```

---

## Phase 5: Orchestration

### Prompt 5.1: Main Pipeline

```
Create orchestrator/pipeline.py that coordinates the entire system.

Requirements:

1. Class BidArchitectPipeline with:
   - __init__ initializes all components:
     * SAMWatchtower
     * JobQueue
     * ClientManager
     * RFPAnalyzer
     * ClientMatcher
     * ProposalDrafter
     * ProposalDocGenerator
     * ProposalDispatcher
   
2. Pipeline step methods:

   run_ingestion(self, days_back: int = 7):
   """
   Step 1: Fetch and queue new opportunities
   - Call watchtower.fetch_opportunities()
   - For each opportunity, call job_queue.add_opportunity()
   - Log: found count, queued count, skipped (duplicate) count
   """
   
   run_analysis(self, limit: int = 10):
   """
   Step 2: Analyze pending opportunities
   - Get pending opportunities from job_queue
   - For each:
     * Combine title + description into text
     * Call analyzer.analyze_opportunity()
     * If go_no_go_flags.recommendation == "NO-GO":
       - Update status to 'no_go'
     * Else:
       - Call job_queue.mark_analyzed()
   - Log: analyzed count, no-go count, errors
   """
   
   run_matching(self, match_threshold: int = 70):
   """
   Step 3: Match analyzed opportunities to clients
   - Get opportunities with status='analyzed'
   - Get active clients
   - For each opportunity:
     * For each client:
       * Call matcher.calculate_match()
       * If score >= threshold:
         - Call job_queue.mark_matched()
         - Break (one client per opportunity for now)
   - Log: matched count, no-match count
   """
   
   run_drafting(self):
   """
   Step 4: Generate proposals for matched opportunities
   - Get opportunities with status='matched'
   - For each:
     * Get matched client
     * Build client context
     * Call drafter.compile_full_draft()
     * Call job_queue.mark_drafted()
   - Log: drafted count, errors
   """
   
   run_dispatch(self):
   """
   Step 5: Send proposals to clients
   - Get opportunities with status='drafted'
   - For each:
     * Get client
     * Check can_receive_proposal() and daily limit
     * Generate document
     * Send email
     * Call job_queue.mark_sent()
     * Record in sent_proposals
   - Log: sent count, skipped count
   """
   
   run_full_cycle(self, days_back: int = 3):
   """Run all steps in sequence"""

3. Main entry point:

   def main():
       pipeline = BidArchitectPipeline()
       
       # Run immediately
       pipeline.run_full_cycle()
       
       # Schedule recurring runs
       schedule.every(6).hours.do(pipeline.run_full_cycle)
       
       print("Pipeline scheduled. Running every 6 hours...")
       print("Press Ctrl+C to stop.")
       
       while True:
           schedule.run_pending()
           time.sleep(60)

4. Add comprehensive logging:
   - Use Python logging module
   - Log to console and file (pipeline.log)
   - Include timestamps
   - Log start/end of each step
   - Log errors with full traceback

5. Error handling:
   - Wrap each opportunity processing in try/except
   - Continue with next item on error
   - Don't let one failure stop the pipeline
```

---

### Prompt 5.2: Deployment Configuration

```
Create deployment configuration files for Render.

1. Create render.yaml:
   - Worker service (not web)
   - Python environment
   - Build command: pip install -r requirements.txt
   - Start command: python orchestrator/pipeline.py
   - Environment variables (sync: false for secrets)

2. Create Procfile (for alternative deployments):
   worker: python orchestrator/pipeline.py

3. Create runtime.txt:
   python-3.11.x

4. Update README.md with:
   - Project overview
   - Setup instructions (local and deployment)
   - Environment variables list
   - How to add a client
   - How to monitor the system
   - Troubleshooting section

5. Create a simple health check endpoint (optional):
   - Flask app that returns system status
   - Can be used for monitoring
```

---

## Phase 6: Testing & Polish

### Prompt 6.1: Test Suite

```
Create a comprehensive test suite in the tests/ directory.

1. tests/test_watchtower.py:
   - test_keyword_scoring: verify positive/negative keyword logic
   - test_deduplication: verify duplicates removed
   - test_naics_filtering: verify correct NAICS codes used
   - test_api_error_handling: verify graceful failure

2. tests/test_brain.py:
   - test_analyzer_json_parsing: verify JSON extraction works
   - test_matcher_threshold: verify bid/no-bid logic
   - test_drafter_sections: verify all sections generated

3. tests/test_dispatcher.py:
   - test_document_generation: verify .docx created
   - test_email_formatting: verify HTML structure

4. tests/conftest.py:
   - pytest fixtures for:
     * Sample opportunity data
     * Sample client data
     * Sample analysis result
     * Mock Supabase client
     * Mock Anthropic client

5. Create tests/sample_data/:
   - sample_opportunity.json
   - sample_client.json
   - sample_analysis.json
   - sample_rfp_text.txt

Use pytest. Include docstrings explaining each test.
Make tests runnable without API keys (use mocks).
```

---

### Prompt 6.2: Client Onboarding Script

```
Create scripts/onboard_client.py for adding new clients.

Interactive CLI script that:

1. Prompts for client information:
   - Company name (required)
   - Contact email (required)
   - Contact name
   - CAGE code
   - Certifications (comma-separated)
   - NAICS codes (comma-separated)

2. Prompts for capability statement:
   - Option to paste multi-line text
   - Option to read from file

3. Prompts for past performance:
   - Same options as above

4. Prompts for key personnel:
   - Same options as above

5. Prompts for labor rates:
   - Interactive: "Add role? (y/n)"
   - For each role: name and rate

6. Shows summary and confirms before saving

7. Inserts into Supabase

8. Optionally creates Stripe customer and payment link

Usage:
   python scripts/onboard_client.py

Or with file input:
   python scripts/onboard_client.py --capability-file cap.txt --past-perf-file pp.txt
```

---

## Verification Checklist

After completing all prompts, verify:

```
[ ] Project structure matches specification
[ ] All __init__.py files present
[ ] requirements.txt complete
[ ] .env.example has all variables
[ ] .gitignore excludes sensitive files

[ ] SAM.gov scraper fetches real opportunities
[ ] Keyword filtering works correctly
[ ] Deduplication prevents duplicates

[ ] Supabase schema deployed
[ ] Client CRUD operations work
[ ] Opportunity status transitions work

[ ] RFP analyzer returns valid JSON
[ ] Matcher scores are reasonable
[ ] Drafter generates all sections
[ ] [CLIENT INPUT NEEDED] markers present in drafts

[ ] Document generation creates valid .docx
[ ] Email sending works (test with your email)
[ ] Full pipeline runs without crashing

[ ] Deployment to Render works
[ ] Scheduled runs execute
[ ] Errors are logged properly
```

---

## Troubleshooting Common Issues

### "Module not found" errors
```bash
pip install -r requirements.txt
```

### "API key not found"
- Check .env file exists
- Check variable names match exactly
- Restart terminal after editing .env

### Supabase connection fails
- Verify SUPABASE_URL format: `https://xxx.supabase.co`
- Verify SUPABASE_KEY is the `anon` key, not `service_role`

### Claude API errors
- Check API key is valid
- Check account has credits
- Reduce max_tokens if hitting limits

### Empty opportunity results
- SAM.gov API may be slow - wait and retry
- Check API key hasn't expired (90-day rotation)
- Expand date range in fetch_opportunities()

---

## Quick Copy-Paste Sequence

For fastest execution, copy these prompts in order:

1. **Prompt 1.1** → Creates project structure
2. **Prompt 1.2** → Creates SAM.gov scraper
3. **Prompt 1.3** → Creates job queue
4. **Prompt 2.1** → Creates database schema
5. **Prompt 2.2** → Creates client manager
6. **Prompt 3.1** → Creates RFP analyzer
7. **Prompt 3.2** → Creates client matcher
8. **Prompt 3.3** → Creates proposal drafter
9. **Prompt 4.1** → Creates document generator
10. **Prompt 4.2** → Creates email sender
11. **Prompt 5.1** → Creates main pipeline
12. **Prompt 5.2** → Creates deployment config
13. **Prompt 6.1** → Creates test suite
14. **Prompt 6.2** → Creates onboarding script

**Estimated time:** 2-4 hours with a capable AI coding tool.

---

## Post-Build Checklist

After all prompts complete:

1. [ ] Run `python watchtower/sam_scraper.py` - verify opportunities fetched
2. [ ] Deploy schema to Supabase
3. [ ] Add test client via client_manager
4. [ ] Run `python orchestrator/pipeline.py` once manually
5. [ ] Check your email for test proposal
6. [ ] Deploy to Render
7. [ ] Monitor first 24 hours of automated runs
8. [ ] Begin client acquisition outreach
