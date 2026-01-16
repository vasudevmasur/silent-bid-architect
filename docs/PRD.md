# Product Requirements Document: Silent Bid Architect

## Executive Summary

**Product Name:** Silent Bid Architect  
**Version:** 1.0  
**Last Updated:** December 2024  
**Target Launch:** 30 days from development start

### One-Line Description
An automated backend system that monitors government RFP marketplaces, matches opportunities to client profiles, and generates 80%-complete proposal drafts—delivered via email with zero user interface.

### Business Objective
Generate $18,000/month recurring revenue by serving 9 IT/Cybersecurity government contractors at $2,000/month each.

---

## Problem Statement

### The Pain
Small-to-mid IT/Cybersecurity contractors registered on SAM.gov face a brutal reality:
- **40-80 hours** required per RFP response
- **2-5% win rate** on open bids
- **$6,000-$12,000** labor cost per bid attempt
- Opportunities are missed because teams can't monitor all sources daily

### The Opportunity
- 400,000+ businesses actively bidding on SAM.gov
- $160 billion in small business set-asides annually
- IT/Cybersecurity is one of the fastest-growing federal procurement categories

### Our Solution
A "headless" automation system that:
1. **Watches** SAM.gov 24/7 for relevant opportunities
2. **Analyzes** each RFP against client capabilities
3. **Drafts** 80% of the proposal automatically
4. **Delivers** completed drafts to client inbox

The client wakes up to completed work, not a login screen.

---

## Target Customer

### Primary Persona: IT/Cybersecurity Government Contractor

| Attribute | Details |
|-----------|---------|
| Company Size | 10-50 employees |
| Annual Revenue | $2M - $20M |
| Contract Value | $100K - $5M per award |
| Certifications | Often 8(a), SDVOSB, HUBZone |
| Current Process | Manual RFP monitoring, freelance writers |
| Pain Level | High—missing opportunities, burning resources |

### Why They Pay $2,000/month
- One won contract = $100K-$5M in revenue
- System replaces 1-2 FTE worth of monitoring/drafting
- ROI is immediate if they win even one additional contract per year

---

## System Architecture

### Design Philosophy: Headless Service-as-Software
- **No frontend UI** for users
- **Email-based delivery** of all outputs
- **Fully automated** pipeline with minimal human intervention
- **Database-driven** client customization

### Five-Layer Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    LAYER 1: WATCHTOWER                      │
│              (Ingestion & Filtering)                        │
│  SAM.gov API → NAICS Filter → Keyword Scoring → Queue      │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                     LAYER 2: VAULT                          │
│                (State & Identity)                           │
│  Supabase: Clients, Opportunities, Proposals, Tracking     │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                     LAYER 3: BRAIN                          │
│              (Intelligence & Reasoning)                     │
│  Claude API: Analyzer → Matcher → Drafter Agents           │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                   LAYER 4: DISPATCHER                       │
│                    (Delivery)                               │
│  Document Generation → Email Delivery → Tracking           │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    LAYER 5: LEDGER                          │
│                 (Monetization)                              │
│  Stripe Subscriptions → Webhook Handlers → Access Control  │
└─────────────────────────────────────────────────────────────┘
```

---

## Functional Requirements

### Layer 1: Watchtower (Ingestion & Filtering)

#### FR-1.1: SAM.gov API Integration
- Connect to SAM.gov Opportunities API v2
- Authenticate using public API key
- Handle rate limits (1,000 requests/day for non-federal)

#### FR-1.2: Scheduled Scraping
- Run every 6 hours via cron job
- Configurable lookback window (default: 7 days)
- Handle API failures gracefully with retry logic

#### FR-1.3: NAICS-Based Filtering
- Target specific NAICS codes for IT/Cybersecurity:
  - 541512 (Computer Systems Design)
  - 541511 (Custom Computer Programming)
  - 541513 (Computer Facilities Management)
  - 541519 (Other Computer Related Services)
  - 518210 (Data Processing & Hosting)
  - 561621 (Security Systems Services)

#### FR-1.4: Keyword Scoring
- Positive keywords: cybersecurity, cloud migration, devops, fedramp, etc.
- Negative keywords: janitorial, construction, food service, etc.
- Minimum score threshold: 2 matching positive keywords
- No negative keyword matches allowed

#### FR-1.5: Deduplication
- Track processed opportunities by notice_id
- Skip already-processed opportunities
- Maintain processing history in database

### Layer 2: Vault (State & Identity)

#### FR-2.1: Client Profile Storage
Required fields:
- `company_name`: Legal business name
- `contact_email`: Primary delivery email
- `contact_name`: POC name
- `capability_statement`: Their "About Us" pitch (1000+ words ideal)
- `past_performance`: Summary of 3-5 relevant past contracts
- `key_personnel`: Bios of principals and key staff
- `certifications`: Array of certs (8(a), SDVOSB, HUBZone, etc.)
- `naics_codes`: Array of NAICS they bid on
- `cage_code`: Their government identifier
- `labor_rates`: JSON object of role → hourly rate
- `subscription_status`: trial | active | paused | cancelled

#### FR-2.2: Opportunity Tracking
Required fields:
- `notice_id`: SAM.gov unique identifier
- `title`: Opportunity title
- `agency`: Contracting agency
- `description`: Full description text
- `deadline`: Response deadline
- `naics`: Primary NAICS code
- `set_aside`: Set-aside type if any
- `match_score`: Keyword match score
- `status`: pending | analyzed | matched | drafted | sent | archived
- `analysis`: JSON object from AI analysis
- `matched_client_id`: FK to matched client
- `draft_content`: Generated proposal text

#### FR-2.3: Proposal History
Track:
- Which proposals were sent to which clients
- Open/click tracking (via email provider)
- Client feedback (manual entry)
- Win/loss outcomes (manual entry)

### Layer 3: Brain (Intelligence & Reasoning)

#### FR-3.1: RFP Analyzer Agent
Input: Raw opportunity text (title + description + attachments)
Output: Structured JSON containing:
- `opportunity_type`: RFP, RFI, Sources Sought, Task Order
- `contract_vehicle`: GSA Schedule, SEWP, BPA, Open Market
- `estimated_value`: Dollar range if mentioned
- `period_of_performance`: Contract duration
- `set_aside`: Type of set-aside
- `technical_requirements`: Array of specific requirements
- `required_certifications`: FedRAMP, CMMC, etc.
- `required_experience`: Past performance requirements
- `evaluation_criteria`: Array with weights if available
- `key_personnel_required`: Roles and qualifications
- `go_no_go_flags`: Mandatory requirements, risks, recommendation
- `proposal_sections_needed`: Required sections to submit

#### FR-3.2: Client Matcher Agent
Input: Opportunity analysis + Client profile
Output: Match assessment containing:
- `match_score`: 0-100 numeric score
- `confidence`: high | medium | low
- `strengths`: Why client is well-positioned
- `gaps`: Requirements client may not meet
- `competitive_position`: strong | moderate | weak
- `win_probability_estimate`: Percentage
- `recommendation`: BID | NO-BID | CONDITIONAL
- `conditions`: What would need to be true for conditional
- `teaming_suggestions`: Partner types to fill gaps
- `key_discriminators`: What to emphasize in proposal

Matching threshold: 70+ score required to proceed

#### FR-3.3: Proposal Drafter Agent
Input: Opportunity analysis + Client profile + Match analysis
Output: Complete proposal draft containing:
- Executive Summary (300-400 words)
- Technical Approach (1500-2500 words)
- Management Approach (800-1200 words)
- Past Performance framework (600-1000 words per reference)
- Next Steps checklist

Requirements:
- Use client's actual past performance where provided
- Mark gaps with `[CLIENT INPUT NEEDED: description]`
- Write in third person ("The Contractor shall...")
- Include government contracting language
- Bold key discriminators and win themes
- Never fabricate specific contract details

### Layer 4: Dispatcher (Delivery)

#### FR-4.1: Document Generation
- Generate Word documents (.docx) from drafts
- Include proper formatting: headers, sections, page breaks
- Add metadata: Notice ID, Agency, Deadline, Generated date
- Include disclaimer: "AUTO-GENERATED DRAFT - Requires review"

#### FR-4.2: Email Delivery
- Send via Resend API
- Subject format: "🎯 Match Found: [Opportunity Title] - Draft Attached"
- HTML body containing:
  - Opportunity summary table
  - Match score and win probability
  - Strengths and gaps lists
  - Key discriminators
  - Attached Word document
- Track delivery, opens, clicks

#### FR-4.3: Delivery Rules
- Only send to clients with `subscription_status` in (trial, active)
- Maximum 3 proposals per client per day
- Never send duplicate proposals for same opportunity
- Include unsubscribe mechanism

### Layer 5: Ledger (Monetization)

#### FR-5.1: Stripe Integration
- Create Stripe subscription products ($2,000/month)
- Generate payment links for onboarding
- Store `stripe_customer_id` in client record

#### FR-5.2: Webhook Handlers
Handle events:
- `checkout.session.completed`: Activate client
- `invoice.paid`: Confirm renewal
- `invoice.payment_failed`: Pause client dispatching
- `customer.subscription.deleted`: Cancel client

#### FR-5.3: Access Control
- Check `subscription_status` before dispatching
- Grace period: 3 days after payment failure
- Automatic reactivation on successful payment

---

## Non-Functional Requirements

### NFR-1: Performance
- SAM.gov scrape: Complete within 5 minutes
- Analysis per opportunity: < 30 seconds
- Full pipeline cycle: < 30 minutes for 50 opportunities
- Email delivery: < 5 seconds after draft completion

### NFR-2: Reliability
- 99% uptime for scheduled jobs
- Retry failed API calls up to 3 times with exponential backoff
- Alert on consecutive failures (> 3 cycles)

### NFR-3: Scalability
- Support up to 50 clients without architecture changes
- Handle 500+ opportunities per day
- Parallel processing for analysis/drafting

### NFR-4: Security
- API keys stored in environment variables only
- No client data in logs
- HTTPS for all API communications
- Supabase Row Level Security enabled

### NFR-5: Cost Efficiency
- Target < $100/month infrastructure at 10 clients
- AI API costs < $10/client/month average
- Use caching to minimize redundant API calls

---

## Tech Stack

| Component | Technology | Rationale |
|-----------|------------|-----------|
| Language | Python 3.11+ | Ecosystem, AI library support |
| Database | Supabase (PostgreSQL) | Free tier, real-time, auth built-in |
| AI | Anthropic Claude API | Superior reasoning for complex docs |
| Email | Resend | Developer-friendly, good free tier |
| Payments | Stripe | Industry standard, webhooks |
| Hosting | Render | Free tier workers, easy deploy |
| Scheduling | Python schedule / Render Cron | Simple, reliable |

---

## Data Models

### Client
```python
{
    "id": "uuid",
    "company_name": "string",
    "contact_email": "string",
    "contact_name": "string",
    "capability_statement": "text",
    "past_performance": "text",
    "key_personnel": "text",
    "certifications": ["string"],
    "naics_codes": ["string"],
    "cage_code": "string",
    "labor_rates": {"role": rate},
    "stripe_customer_id": "string",
    "subscription_status": "enum",
    "created_at": "timestamp",
    "updated_at": "timestamp"
}
```

### Opportunity
```python
{
    "id": "uuid",
    "notice_id": "string (unique)",
    "title": "string",
    "agency": "string",
    "description": "text",
    "deadline": "timestamp",
    "naics": "string",
    "set_aside": "string",
    "match_score": "integer",
    "status": "enum",
    "analysis": "jsonb",
    "matched_client_id": "uuid (fk)",
    "match_result": "jsonb",
    "draft_content": "text",
    "raw_data": "jsonb",
    "created_at": "timestamp"
}
```

### SentProposal
```python
{
    "id": "uuid",
    "client_id": "uuid (fk)",
    "opportunity_id": "uuid (fk)",
    "sent_at": "timestamp",
    "opened_at": "timestamp",
    "feedback": "text",
    "outcome": "enum (pending, won, lost)"
}
```

---

## API Contracts

### Internal Module Interfaces

#### Watchtower → Vault
```python
def add_opportunity(opportunity: dict) -> Optional[dict]:
    """
    Add new opportunity to database.
    Returns inserted record or None if duplicate.
    """
```

#### Vault → Brain
```python
def get_pending_opportunities(limit: int = 10) -> List[dict]:
    """Return opportunities with status='pending'"""

def get_active_clients() -> List[dict]:
    """Return clients with subscription_status in ('trial', 'active')"""

def build_client_context(client: dict) -> str:
    """Format client profile for AI prompts"""
```

#### Brain → Vault
```python
def update_opportunity_status(
    notice_id: str, 
    status: str, 
    additional_data: dict = None
) -> None:
    """Update opportunity status and optional fields"""
```

#### Brain → Dispatcher
```python
def compile_full_draft(
    opportunity: dict,
    analysis: dict,
    client_context: str,
    match_result: dict
) -> str:
    """Generate complete proposal draft markdown"""
```

#### Dispatcher → Vault
```python
def record_sent_proposal(
    client_id: str,
    opportunity_id: str
) -> dict:
    """Record proposal delivery in sent_proposals table"""
```

---

## Success Metrics

### Week 1
- [ ] Pipeline processing 10+ opportunities/day
- [ ] 80%+ filter accuracy (relevant opportunities surfaced)

### Week 2
- [ ] Draft quality rated 7+/10 by manual review
- [ ] Match scores correlating with actual fit

### Week 3
- [ ] 50 outreach emails sent
- [ ] 30%+ open rate
- [ ] 10%+ response rate

### Week 4
- [ ] 3+ paying clients ($6K MRR)
- [ ] First client feedback incorporated

### Month 2
- [ ] 9 clients ($18K MRR)
- [ ] <5 hours/week maintenance

---

## Risks & Mitigations

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| AI drafts too generic | High | High | Heavy investment in per-client context; use Claude for reasoning |
| SAM.gov API changes | Low | High | Monitor for changes; maintain fallback scraping |
| Client expects "press button, win" | High | Medium | Clear positioning: "First draft, not final" |
| Low conversion on outreach | Medium | High | Lead with free value (send proposal first) |
| Payment collection issues | Low | Medium | Stripe auto-pause on failed payment |

---

## Out of Scope (V1)

- User-facing dashboard or UI
- Attachment/PDF parsing (description text only for V1)
- Multi-user accounts per client
- Custom branding on documents
- Integration with client's CRM
- Bid/no-bid workflow approval
- Pricing/cost volume generation

---

## Appendix A: File Structure

```
silent-bid-architect/
├── docs/
│   ├── PRD.md                    # This document
│   ├── TECHNICAL_SPEC.md         # Detailed technical specification
│   ├── PROMPTS.md                # AI prompts for each agent
│   └── BUILD_SEQUENCE.md         # Sequential build instructions
├── watchtower/
│   ├── __init__.py
│   ├── sam_scraper.py            # SAM.gov API integration
│   └── job_queue.py              # Opportunity queue management
├── vault/
│   ├── __init__.py
│   ├── client_manager.py         # Client CRUD operations
│   ├── opportunity_manager.py    # Opportunity CRUD operations
│   └── schema.sql                # Supabase schema
├── brain/
│   ├── __init__.py
│   ├── analyzer.py               # RFP analysis agent
│   ├── matcher.py                # Client matching agent
│   └── drafter.py                # Proposal drafting agent
├── dispatcher/
│   ├── __init__.py
│   ├── document_generator.py     # Word doc creation
│   └── email_sender.py           # Resend integration
├── orchestrator/
│   ├── __init__.py
│   └── pipeline.py               # Main orchestration logic
├── tests/
│   ├── test_watchtower.py
│   ├── test_brain.py
│   └── test_dispatcher.py
├── outputs/                       # Generated documents (gitignored)
├── .env.example                   # Environment template
├── .gitignore
├── requirements.txt
├── render.yaml                    # Render deployment config
└── README.md
```

---

## Appendix B: Environment Variables

```bash
# SAM.gov API
SAM_API_KEY=                      # From sam.gov account

# Supabase
SUPABASE_URL=                     # Project URL
SUPABASE_KEY=                     # Anon/public key

# Anthropic
ANTHROPIC_API_KEY=                # From console.anthropic.com

# Resend
RESEND_API_KEY=                   # From resend.com
FROM_EMAIL=                       # Verified sending domain

# Stripe
STRIPE_SECRET_KEY=                # From stripe.com
STRIPE_WEBHOOK_SECRET=            # Webhook signing secret
```
