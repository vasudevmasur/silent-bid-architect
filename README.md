# Silent Bid Architect

**Automated RFP monitoring and proposal generation for government contractors.**

An AI-powered backend system that watches SAM.gov for IT/Cybersecurity opportunities, matches them to your clients, and generates 80%-complete proposal drafts—delivered via email with zero UI.

---

## Quick Start

### Prerequisites
- Python 3.11+
- API Keys: SAM.gov, Supabase, Anthropic (Claude), Resend

### Setup

```bash
# Clone/download project
cd silent-bid-architect

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys

# Deploy database schema
# Copy contents of vault/schema.sql to Supabase SQL editor

# Run the pipeline
python orchestrator/pipeline.py
```

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│  Layer 1: WATCHTOWER - SAM.gov Monitoring               │
│  Scrapes opportunities, filters by NAICS & keywords     │
└─────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────┐
│  Layer 2: VAULT - Supabase Database                     │
│  Stores clients, opportunities, proposal history        │
└─────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────┐
│  Layer 3: BRAIN - Claude AI                             │
│  Analyzes RFPs, matches clients, drafts proposals       │
└─────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────┐
│  Layer 4: DISPATCHER - Email Delivery                   │
│  Generates Word docs, sends via Resend                  │
└─────────────────────────────────────────────────────────┘
```

---

## Project Structure

```
silent-bid-architect/
├── docs/
│   ├── PRD.md              # Product requirements
│   ├── TECHNICAL_SPEC.md   # Technical details
│   ├── PROMPTS.md          # AI prompts for Brain module
│   └── BUILD_SEQUENCE.md   # Step-by-step build instructions
├── watchtower/             # SAM.gov scraping
│   ├── sam_scraper.py
│   └── job_queue.py
├── vault/                  # Database operations
│   ├── schema.sql
│   └── client_manager.py
├── brain/                  # AI analysis & drafting
│   ├── analyzer.py
│   ├── matcher.py
│   └── drafter.py
├── dispatcher/             # Email delivery
│   ├── document_generator.py
│   └── email_sender.py
├── orchestrator/           # Pipeline coordination
│   └── pipeline.py
├── tests/
├── outputs/                # Generated documents
├── .env.example
├── requirements.txt
└── render.yaml             # Deployment config
```

---

## Configuration

### Required Environment Variables

```bash
# SAM.gov API (get from sam.gov account)
SAM_API_KEY=your_key

# Supabase (from project settings)
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=your_anon_key

# Anthropic Claude (from console.anthropic.com)
ANTHROPIC_API_KEY=sk-ant-xxx

# Resend Email (from resend.com)
RESEND_API_KEY=re_xxx
FROM_EMAIL=proposals@yourdomain.com

# Stripe (optional, for payments)
STRIPE_SECRET_KEY=sk_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx
```

---

## Usage

### Run Full Pipeline

```bash
python orchestrator/pipeline.py
```

This will:
1. Fetch new opportunities from SAM.gov
2. Analyze each with Claude AI
3. Match to active clients
4. Generate proposal drafts
5. Email drafts to clients
6. Repeat every 6 hours

### Run Individual Steps

```python
from orchestrator.pipeline import BidArchitectPipeline

pipeline = BidArchitectPipeline()

# Just fetch new opportunities
pipeline.run_ingestion(days_back=7)

# Just analyze pending
pipeline.run_analysis(limit=10)

# Just match to clients
pipeline.run_matching()

# Just generate drafts
pipeline.run_drafting()

# Just send emails
pipeline.run_dispatch()
```

### Add a Client

```python
from vault.client_manager import ClientManager

cm = ClientManager()

client = cm.create_client({
    "company_name": "Acme Cybersecurity Inc",
    "contact_email": "ceo@acme.com",
    "contact_name": "Jane Smith",
    "capability_statement": "Acme provides enterprise cybersecurity...",
    "past_performance": "Contract 1: DoD SIEM implementation...",
    "key_personnel": "Jane Smith, CEO - 20 years cybersecurity...",
    "certifications": ["SDVOSB", "ISO 27001"],
    "naics_codes": ["541512", "541519"],
    "cage_code": "ABC12",
    "labor_rates": {
        "program_manager": 175,
        "senior_engineer": 150,
        "analyst": 95
    }
})
```

---

## Deployment

### Render (Recommended)

1. Push code to GitHub
2. Connect repo to Render
3. Create Background Worker service
4. Add environment variables
5. Deploy

### Manual/VPS

```bash
# Use screen or tmux to keep running
screen -S bid-architect
python orchestrator/pipeline.py
# Ctrl+A, D to detach
```

---

## Monitoring

### Logs
- Console output shows pipeline progress
- `pipeline.log` contains full history

### Database
- Check `opportunities` table for processing status
- Check `sent_proposals` for delivery history

### Key Metrics
- Opportunities fetched per day
- Match rate (matched / analyzed)
- Proposals sent per client

---

## Troubleshooting

### "SAM_API_KEY not found"
- Ensure `.env` file exists with valid key
- Check key hasn't been rotated (90-day cycle)

### "No opportunities found"
- SAM.gov may be slow—retry later
- Check NAICS codes match your target market
- Expand date range: `days_back=14`

### "Analysis failed"
- Check Anthropic API key and credits
- Opportunity text may be too short—skip

### "Email not delivered"
- Verify Resend domain setup
- Check `FROM_EMAIL` matches verified domain

---

## Cost Estimates

| Service | Monthly Cost (10 clients) |
|---------|---------------------------|
| Supabase | $0 (free tier) |
| Render | $0-7 (free/starter) |
| Anthropic | ~$50-100 |
| Resend | $0 (free tier) |
| **Total** | **~$50-100** |

---

## License

Proprietary - All rights reserved.

---

## Support

Built for IT/Cybersecurity government contractors.
Target: $18,000/month from 9 clients at $2,000/month each.
