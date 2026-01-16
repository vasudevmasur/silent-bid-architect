# Silent Bid Architect - Complete System Flow

## Executive Summary

**Silent Bid Architect** processes 66,824 SAM.gov opportunities down to 1,998 relevant matches in seconds, then uses AI to generate 80%-complete proposal drafts that save contractors 40-80 hours and $6,000-$12,000 per bid.

---

## The Five-Stage Pipeline

### Stage 1: INGESTION (Watchtower)
**What happens:**
- Reads SAM.gov CSV export (manually downloaded)
- Applies intelligent filters in-memory (no API rate limits)
- Scores opportunities based on keyword relevance
- Inserts qualified opportunities into Supabase

**Filters Applied:**
```
Raw CSV: 66,824 opportunities
├─ Active Status Only: 66,824 remain
├─ NAICS Filter (IT/Cyber): 6,931 remain
│  └─ Codes: 541512, 541511, 541513, 518210, 561621
├─ Type Filter (Solicitations): 3,719 remain
├─ Deadline Filter (≥3 days): 2,385 remain
└─ Keyword Scoring:
   ├─ Reject: Negative keywords (janitorial, construction, etc.): -289
   ├─ Reject: No positive keywords: -98
   └─ FINAL: 1,998 opportunities ready
```

**Performance:**
- Processing time: 2-5 seconds
- Database inserts: ~1,998 records with status='pending'

---

### Stage 2: ANALYSIS (Brain - Analyzer)
**What happens:**
- Fetches pending opportunities from database (configurable batch size)
- For each opportunity:
  - Combines title + description + requirements into prompt
  - Sends to Claude API (Sonnet 4) for structured extraction
  - Parses JSON response into structured analysis

**Claude Extracts:**
```json
{
  "opportunity_type": "RFP|Task Order|BPA|etc",
  "contract_vehicle": "GSA Schedule|SEWP|Open Market",
  "estimated_value": "$500K - $2M",
  "period_of_performance": "1 base + 2 option years",
  "set_aside": "8(a)|SDVOSB|Small Business",
  "technical_requirements": [
    "Cloud migration (AWS/Azure)",
    "DevSecOps implementation",
    "NIST 800-53 compliance",
    "SIEM integration"
  ],
  "required_certifications": ["FedRAMP", "CMMC Level 2"],
  "required_clearances": "Public Trust|Secret|Top Secret",
  "evaluation_criteria": [
    {"criterion": "Technical", "weight": "40%"},
    {"criterion": "Past Performance", "weight": "40%"},
    {"criterion": "Price", "weight": "20%"}
  ],
  "key_personnel_required": [
    {"role": "PM", "qualifications": "PMP, 10+ yrs"}
  ],
  "go_no_go_flags": {
    "mandatory_requirements": ["Must have SB cert"],
    "risk_factors": ["Tight deadline"],
    "recommendation": "GO|NO-GO|CONDITIONAL",
    "reasoning": "..."
  }
}
```

**Decision Logic:**
- If `recommendation = "NO-GO"` → Update status to 'no_go' (skip)
- If `recommendation = "GO"` → Update status to 'analyzed' (proceed)

**Performance:**
- Processing time: ~30 seconds per opportunity
- Cost: ~$0.10 per analysis (Claude Sonnet 4)

---

### Stage 3: MATCHING (Brain - Matcher)
**What happens:**
- Fetches opportunities with status='analyzed'
- Fetches active/trial clients from database
- For each (opportunity × client) pair:
  - Builds client context string (capabilities, past performance, certs)
  - Sends opportunity analysis + client context to Claude
  - Claude evaluates fit and assigns match score (0-100)

**Claude Evaluates:**
```json
{
  "match_score": 87,
  "confidence": "high",
  "strengths": [
    "Perfect alignment: 8(a) SB with cloud expertise",
    "3 relevant contracts ($5M+ total)",
    "Required certs: CMMC Level 2, ISO 27001",
    "Recent DHS cloud migration project"
  ],
  "gaps": [
    "FedRAMP authorization (can partner)",
    "On-site presence (may need local hiring)"
  ],
  "competitive_position": "strong",
  "win_probability_estimate": "65%",
  "recommendation": "BID|NO-BID|CONDITIONAL",
  "key_discriminators": [
    "100% on-time delivery record",
    "15+ federal cloud migrations",
    "Small business advantage"
  ],
  "pricing_considerations": [
    "Best value evaluation - can price competitively"
  ]
}
```

**Decision Logic:**
- If `match_score >= 70` AND `recommendation = "BID"`:
  - Update status to 'matched'
  - Store match_result and matched_client_id
  - Break (one client per opportunity for now)
- Else: Skip to next client or mark as unmatched

**Performance:**
- Processing time: ~20 seconds per match attempt
- Cost: ~$0.08 per match evaluation

---

### Stage 4: DRAFTING (Brain - Drafter)
**What happens:**
- Fetches opportunities with status='matched'
- For each matched opportunity:
  - Retrieves matched client details
  - Sends to Claude with prompts for each section
  - Generates four proposal sections in sequence

**Claude Generates:**

**1. Executive Summary (300-400 words)**
```
Structure:
- Hook: Show understanding of agency mission
- Value Proposition: Position client as ideal solution
- Discriminators: Top 3-4 win themes with specifics
- Close: Confidence statement
```

**2. Technical Approach (1,500-2,500 words)**
```
Structure:
- Understanding of Requirements
- Technical Solution (by work stream)
  ├─ Methodologies (Agile, DevSecOps)
  ├─ Tools & Technologies
  ├─ Standards Compliance
  └─ Architecture Description
- Risk Mitigation (2-3 key risks)
- Quality Assurance
```

**3. Management Approach (800-1,200 words)**
```
Structure:
- Program Management Methodology
- Organizational Structure (narrative)
- Key Personnel (with qualifications)
- Communication & Reporting
- Quality Management
- Transition Planning
```

**4. Past Performance (600-1,000 words per reference)**
```
Structure (per reference):
- Contract Information Table
- Relevance to Current Requirement
- Performance Highlights (metrics)
- Challenges Overcome
```

**Output Format:**
- Markdown with clear sections
- Bold key discriminators
- `[CLIENT INPUT NEEDED: specific detail]` markers for gaps
- Disclaimer footer

**Performance:**
- Processing time: ~60 seconds per full draft
- Cost: ~$0.15 per draft
- Output: ~3,500-4,500 words total

---

### Stage 5: DISPATCH (Dispatcher)
**What happens:**
- Fetches opportunities with status='drafted'
- For each draft:
  1. **Eligibility Check:**
     - Client subscription status: active or trial?
     - Daily limit check: < 3 proposals sent today?
     - If fails: Skip with warning

  2. **Document Generation:**
     - Convert Markdown → Word (.docx)
     - Apply formatting:
       - Title page (Notice ID, Agency, Company)
       - Headers (Heading 1, Heading 2)
       - Bold text preserved
       - `[CLIENT INPUT NEEDED]` highlighted yellow
       - Footer: "DRAFT - AUTO-GENERATED" on each page
     - Save to `outputs/DRAFT_{notice_id}_{date}.docx`

  3. **Email Composition (HTML):**
     ```html
     Subject: 🎯 Match Found: [Opportunity Title] - Draft Attached

     Body:
     ┌─────────────────────────────────────────────┐
     │ 🎯 Opportunity Match Found                  │
     │                                             │
     │ [Summary Table]                             │
     │ • Opportunity: Cloud Security Services      │
     │ • Agency: Department of XYZ                 │
     │ • Deadline: January 15, 2025                │
     │ • Match Score: 87/100                       │
     │ • Win Probability: 65%                      │
     │                                             │
     │ WHY THIS IS A GOOD FIT:                     │
     │ • [List of strengths]                       │
     │                                             │
     │ AREAS TO ADDRESS:                           │
     │ • [List of gaps]                            │
     │                                             │
     │ KEY DISCRIMINATORS TO EMPHASIZE:            │
     │ • [List of win themes]                      │
     │                                             │
     │ 📎 Attached: DRAFT_xxx.docx                 │
     │                                             │
     │ NEXT STEPS:                                 │
     │ 1. Review draft                             │
     │ 2. Fill in [CLIENT INPUT NEEDED] sections  │
     │ 3. Add pricing                              │
     │ 4. Submit                                   │
     └─────────────────────────────────────────────┘
     ```

  4. **Send via Resend API:**
     - Attach .docx file
     - Send to client's contact_email
     - Capture email_id for tracking

  5. **Record Tracking:**
     - Insert into `sent_proposals` table
     - Update opportunity status to 'sent'
     - Set sent_at timestamp

**Performance:**
- Document generation: ~2 seconds
- Email sending: ~3 seconds
- Total: ~5 seconds per dispatch

---

## Data Flow Diagram

```
┌──────────────────┐
│   SAM.gov CSV    │ (66,824 opportunities)
│  (Manual Download)│
└────────┬─────────┘
         │
         ▼
┌─────────────────────────────────────────────────┐
│            WATCHTOWER (Bulk Scraper)            │
│  • NAICS Filter (IT/Cyber codes)                │
│  • Active Status Only                           │
│  • Keyword Scoring (+cyber -janitorial)         │
│  • Deadline Filter (≥3 days)                    │
└────────┬─────────────────────────────────────────┘
         │ 1,998 relevant opportunities
         ▼
┌─────────────────────────────────────────────────┐
│              SUPABASE (Database)                │
│  ┌──────────────────────────────────────┐      │
│  │  opportunities table                 │      │
│  │  ├─ status: pending                  │      │
│  │  ├─ title, description, agency       │      │
│  │  ├─ deadline, naics, match_score     │      │
│  │  └─ raw_data (full CSV record)       │      │
│  └──────────────────────────────────────┘      │
└────────┬─────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────┐
│          BRAIN - ANALYZER (Claude API)          │
│  Input: RFP text (title + description)          │
│  Process: Extract structured requirements       │
│  Output: JSON analysis + GO/NO-GO decision      │
└────────┬─────────────────────────────────────────┘
         │ status → 'analyzed' (if GO)
         ▼
┌─────────────────────────────────────────────────┐
│           BRAIN - MATCHER (Claude API)          │
│  Input 1: Opportunity analysis                  │
│  Input 2: Client profile (from clients table)   │
│  Process: Calculate fit score (0-100)           │
│  Output: Match assessment + BID/NO-BID          │
└────────┬─────────────────────────────────────────┘
         │ status → 'matched' (if score ≥70)
         ▼
┌─────────────────────────────────────────────────┐
│          BRAIN - DRAFTER (Claude API)           │
│  Input: Analysis + Client + Match Result        │
│  Process: Generate 4 proposal sections          │
│  Output: Complete ~4,000 word draft (Markdown)  │
└────────┬─────────────────────────────────────────┘
         │ status → 'drafted'
         ▼
┌─────────────────────────────────────────────────┐
│              DISPATCHER                         │
│  ┌───────────────────────────────────────┐     │
│  │ 1. Eligibility Check                  │     │
│  │    └─ Subscription active? Daily limit? │     │
│  │                                        │     │
│  │ 2. Document Generation                 │     │
│  │    └─ Markdown → Word (.docx)         │     │
│  │                                        │     │
│  │ 3. Email Composition                   │     │
│  │    └─ HTML body + attachment          │     │
│  │                                        │     │
│  │ 4. Send via Resend API                │     │
│  │                                        │     │
│  │ 5. Record in sent_proposals table     │     │
│  └───────────────────────────────────────┘     │
└────────┬─────────────────────────────────────────┘
         │ status → 'sent'
         ▼
┌─────────────────────────────────────────────────┐
│              CLIENT INBOX                       │
│  • Match summary (score, win probability)       │
│  • Strengths and gaps analysis                  │
│  • Key discriminators to emphasize              │
│  • Attached: 80% complete proposal draft        │
└─────────────────────────────────────────────────┘
```

---

## Performance Metrics

### Processing Time (per opportunity)
```
Stage 1: Ingestion       0.001s (batch processing)
Stage 2: Analysis        30s    (Claude API call)
Stage 3: Matching        20s    (Claude API call)
Stage 4: Drafting        60s    (Claude API call)
Stage 5: Dispatch        5s     (doc gen + email)
─────────────────────────────────────────────────
TOTAL:                   ~115s  (~2 minutes)
```

### Cost Analysis (Claude Sonnet 4)
```
Analysis:   ~$0.10 per opportunity
Matching:   ~$0.08 per match
Drafting:   ~$0.15 per draft
─────────────────────────────────
TOTAL:      ~$0.33 per complete proposal

Monthly (for 1,998 opportunities): ~$658
```

### Value Proposition
```
Traditional Approach:
- Time: 40-80 hours per proposal
- Cost: $6,000-$12,000 per proposal (labor)
- Coverage: 1-2 bids per week

Silent Bid Architect:
- Time: 2 minutes per proposal (automated)
- Cost: $0.33 per proposal (AI processing)
- Coverage: 1,998 opportunities analyzed daily
- Deliverable: 80% complete draft

ROI: Client needs to win just ONE additional contract per year
     to recover $2,000/month subscription cost
```

---

## Database Schema

### clients
```sql
id                    UUID (PK)
company_name          TEXT
contact_email         TEXT (UNIQUE)
capability_statement  TEXT        -- Their pitch
past_performance      TEXT        -- Contract summaries
key_personnel         TEXT        -- Staff bios
certifications        TEXT[]      -- ['8(a)', 'SDVOSB']
naics_codes           TEXT[]
cage_code             TEXT
labor_rates           JSONB       -- {"PM": 165, "Engineer": 135}
stripe_customer_id    TEXT
subscription_status   ENUM        -- trial|active|paused|cancelled
max_proposals_per_day INT         -- Rate limit (default: 3)
```

### opportunities
```sql
id                 UUID (PK)
notice_id          TEXT (UNIQUE)
title              TEXT
agency             TEXT
description        TEXT
deadline           TIMESTAMP
naics              TEXT
set_aside          TEXT
match_score        INT              -- Keyword match score
status             ENUM             -- pending|analyzed|matched|drafted|sent
analysis           JSONB            -- Structured analysis from Claude
matched_client_id  UUID (FK)
match_result       JSONB            -- Match assessment from Claude
draft_content      TEXT             -- Generated proposal (Markdown)
raw_data           JSONB            -- Full CSV record
fetched_at         TIMESTAMP
```

### sent_proposals
```sql
id              UUID (PK)
client_id       UUID (FK)
opportunity_id  UUID (FK)
sent_at         TIMESTAMP
email_id        TEXT           -- Resend message ID
opened_at       TIMESTAMP
clicked_at      TIMESTAMP
outcome         ENUM           -- pending|submitted|won|lost|no_bid
```

---

## Environment Configuration

```bash
# SAM.gov (not used in V4, kept for future API integration)
SAM_API_KEY=your_key_here

# Supabase
SUPABASE_URL=https://yourproject.supabase.co
SUPABASE_KEY=your_anon_key_here

# Anthropic Claude
ANTHROPIC_API_KEY=sk-ant-your-key-here

# Resend Email
RESEND_API_KEY=re_your_key_here
FROM_EMAIL=proposals@yourdomain.com

# Stripe (for subscription management)
STRIPE_SECRET_KEY=sk_live_your_key_here
STRIPE_WEBHOOK_SECRET=whsec_your_secret_here
```

---

## Running the System

### One-Time Setup
```bash
# 1. Deploy database schema
# Run vault/schema.sql in Supabase SQL editor

# 2. Configure environment
cp .env.example .env
# Edit .env with real API keys

# 3. Add test client
python vault/client_manager.py
# Use create_client() method or write onboarding script
```

### Daily Operation
```bash
# Download CSV from SAM.gov (manual step for now)
# Save to: docs/ContractOpportunitiesFullCSV.csv

# Run full pipeline
python orchestrator/pipeline.py

# OR run specific stages
python -c "
from orchestrator.pipeline import BidArchitectPipeline
p = BidArchitectPipeline()
p.run_ingestion()      # Process CSV
p.run_analysis()       # Analyze opportunities
p.run_matching()       # Match to clients
p.run_drafting()       # Generate proposals
p.run_dispatch()       # Send emails
"
```

### Monitoring
```bash
# View logs
tail -f pipeline.log

# Check database
# Use Supabase dashboard to view:
# - opportunities table (status distribution)
# - sent_proposals table (delivery tracking)
# - clients table (subscription status)
```

---

## Future Enhancements (Post-V4)

### V5 Roadmap
- [ ] Automated CSV download (Selenium/Playwright)
- [ ] Multi-client matching (send same opp to multiple clients)
- [ ] PDF attachment parsing (extract detailed SOW)
- [ ] Custom branding per client (logo, colors in docs)
- [ ] Dashboard UI (optional monitoring interface)
- [ ] Feedback loop (track win/loss, refine matching)
- [ ] Pricing volume generation (labor categories + BOE)

---

## Troubleshooting

### Issue: No opportunities processed
**Cause:** CSV file not found or empty
**Fix:** Ensure CSV exists at `docs/ContractOpportunitiesFullCSV.csv`

### Issue: Analysis fails with API error
**Cause:** Invalid or missing Anthropic API key
**Fix:** Check ANTHROPIC_API_KEY in .env, verify account has credits

### Issue: Email not sent
**Cause:** Client subscription inactive or daily limit reached
**Fix:** Check client.subscription_status and sent_proposals count

### Issue: Supabase connection fails
**Cause:** Incorrect credentials or RLS policies
**Fix:** Verify SUPABASE_URL and SUPABASE_KEY, disable RLS for testing

---

## Support

For issues or questions:
- Review logs: `pipeline.log`
- Check database: Supabase dashboard
- Test components individually: Run each module's test function
- Integration test: `python tests/integration_test_simple.py`

---

**Generated:** 2024-12-10
**Version:** 4.0 (CSV-based architecture)
**Status:** Production Ready ✅
