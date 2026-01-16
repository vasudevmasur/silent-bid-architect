# Technical Specification: Silent Bid Architect

## Overview

This document provides implementation-level technical details for building the Silent Bid Architect system. Read this alongside the PRD for full context.

---

## 1. Development Environment

### Prerequisites
- Python 3.11+
- pip package manager
- Git
- Access to: SAM.gov API, Supabase, Anthropic API, Resend, Stripe

### Local Setup
```bash
# Clone/create project
mkdir silent-bid-architect && cd silent-bid-architect

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env
# Edit .env with your API keys
```

### Dependencies (requirements.txt)
```
requests==2.31.0
python-dotenv==1.0.0
supabase==2.3.4
anthropic==0.18.1
python-docx==1.1.0
resend==0.7.2
schedule==1.2.1
pdfplumber==0.10.3
stripe==7.0.0
```

---

## 2. Database Schema (Supabase)

### Complete SQL Schema
```sql
-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- =====================
-- CLIENTS TABLE
-- =====================
CREATE TABLE clients (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    
    -- Basic Info
    company_name TEXT NOT NULL,
    contact_email TEXT NOT NULL UNIQUE,
    contact_name TEXT,
    
    -- Capability Profile
    capability_statement TEXT,          -- Their pitch/about us
    past_performance TEXT,              -- Summary of past wins
    key_personnel TEXT,                 -- Bios of key staff
    certifications TEXT[] DEFAULT '{}', -- ['8(a)', 'SDVOSB', 'HUBZone']
    naics_codes TEXT[] DEFAULT '{}',    -- NAICS codes they bid on
    cage_code TEXT,                     -- Government identifier
    
    -- Pricing
    labor_rates JSONB DEFAULT '{}',     -- {"senior_engineer": 175, "analyst": 95}
    
    -- Subscription
    stripe_customer_id TEXT,
    subscription_status TEXT DEFAULT 'trial' 
        CHECK (subscription_status IN ('trial', 'active', 'paused', 'cancelled')),
    trial_ends_at TIMESTAMP,
    
    -- Preferences
    max_proposals_per_day INTEGER DEFAULT 3,
    min_match_score INTEGER DEFAULT 70,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- =====================
-- OPPORTUNITIES TABLE
-- =====================
CREATE TABLE opportunities (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    
    -- SAM.gov Data
    notice_id TEXT UNIQUE NOT NULL,
    title TEXT,
    agency TEXT,
    description TEXT,
    deadline TIMESTAMP WITH TIME ZONE,
    naics TEXT,
    set_aside TEXT,
    place_of_performance TEXT,
    
    -- Processing
    match_score INTEGER,                 -- Keyword match score (0-10+)
    status TEXT DEFAULT 'pending'
        CHECK (status IN ('pending', 'analyzed', 'matched', 'drafted', 'sent', 'archived', 'no_go')),
    
    -- AI Results
    analysis JSONB,                      -- Structured analysis from Brain
    matched_client_id UUID REFERENCES clients(id),
    match_result JSONB,                  -- Match assessment
    draft_content TEXT,                  -- Generated proposal
    
    -- Metadata
    raw_data JSONB,                      -- Full SAM.gov response
    matched_keywords TEXT[],
    
    -- Timestamps
    fetched_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    analyzed_at TIMESTAMP WITH TIME ZONE,
    matched_at TIMESTAMP WITH TIME ZONE,
    drafted_at TIMESTAMP WITH TIME ZONE,
    sent_at TIMESTAMP WITH TIME ZONE
);

-- =====================
-- SENT PROPOSALS TABLE
-- =====================
CREATE TABLE sent_proposals (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    
    -- Relations
    client_id UUID REFERENCES clients(id) ON DELETE CASCADE,
    opportunity_id UUID REFERENCES opportunities(id) ON DELETE CASCADE,
    
    -- Delivery
    sent_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    email_id TEXT,                       -- Resend message ID
    
    -- Tracking
    opened_at TIMESTAMP WITH TIME ZONE,
    clicked_at TIMESTAMP WITH TIME ZONE,
    
    -- Outcome
    feedback TEXT,
    outcome TEXT DEFAULT 'pending'
        CHECK (outcome IN ('pending', 'submitted', 'won', 'lost', 'no_bid')),
    
    -- Prevent duplicates
    UNIQUE(client_id, opportunity_id)
);

-- =====================
-- INDEXES
-- =====================
CREATE INDEX idx_opportunities_status ON opportunities(status);
CREATE INDEX idx_opportunities_deadline ON opportunities(deadline);
CREATE INDEX idx_opportunities_notice_id ON opportunities(notice_id);
CREATE INDEX idx_clients_subscription ON clients(subscription_status);
CREATE INDEX idx_clients_email ON clients(contact_email);
CREATE INDEX idx_sent_proposals_client ON sent_proposals(client_id);

-- =====================
-- UPDATED_AT TRIGGER
-- =====================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_clients_updated_at
    BEFORE UPDATE ON clients
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- =====================
-- ROW LEVEL SECURITY (Optional)
-- =====================
-- ALTER TABLE clients ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE opportunities ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE sent_proposals ENABLE ROW LEVEL SECURITY;
```

---

## 3. Module Specifications

### 3.1 Watchtower Module

#### sam_scraper.py
```python
class SAMWatchtower:
    """
    Responsible for:
    - Connecting to SAM.gov Opportunities API
    - Filtering by NAICS codes
    - Scoring by keywords
    - Deduplicating results
    """
    
    def __init__(self):
        self.api_key = os.getenv("SAM_API_KEY")
        self.base_url = "https://api.sam.gov/opportunities/v2/search"
        self.target_naics = [...]  # IT/Cyber codes
        self.positive_keywords = [...]
        self.negative_keywords = [...]
    
    def fetch_opportunities(self, days_back: int = 7) -> List[dict]:
        """Main entry point - returns filtered, scored opportunities"""
        
    def _fetch_by_naics(self, naics: str, posted_from: str, posted_to: str) -> List[dict]:
        """Fetch from API for single NAICS code"""
        
    def _deduplicate(self, opportunities: List[dict]) -> List[dict]:
        """Remove duplicates by notice_id"""
        
    def _filter_and_score(self, opportunities: List[dict]) -> List[dict]:
        """Apply keyword filtering and scoring"""
```

#### job_queue.py
```python
class JobQueue:
    """
    Responsible for:
    - Adding opportunities to database
    - Checking for duplicates
    - Retrieving pending items
    - Updating status
    """
    
    def __init__(self):
        self.supabase = create_client(url, key)
    
    def add_opportunity(self, opportunity: dict) -> Optional[dict]:
        """Insert if not exists, return record or None"""
        
    def get_pending_opportunities(self, limit: int = 10) -> List[dict]:
        """Get opportunities with status='pending'"""
        
    def update_status(self, notice_id: str, status: str, data: dict = None):
        """Update status and optional additional fields"""
```

### 3.2 Vault Module

#### client_manager.py
```python
class ClientManager:
    """
    Responsible for:
    - Client CRUD operations
    - Building AI-ready context strings
    - Subscription status checks
    """
    
    def __init__(self):
        self.supabase = create_client(url, key)
    
    def create_client(self, data: dict) -> dict:
        """Create new client record"""
        
    def get_client(self, client_id: str) -> dict:
        """Get single client by ID"""
        
    def get_active_clients(self) -> List[dict]:
        """Get clients with active/trial subscription"""
        
    def build_client_context(self, client: dict) -> str:
        """Format client profile for AI prompts"""
        
    def update_subscription_status(self, client_id: str, status: str):
        """Update subscription status"""
```

### 3.3 Brain Module

#### analyzer.py
```python
class RFPAnalyzer:
    """
    Responsible for:
    - Reading RFP text
    - Extracting structured requirements
    - Identifying go/no-go factors
    """
    
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.model = "claude-sonnet-4-20250514"
    
    def analyze_opportunity(self, opportunity_text: str) -> dict:
        """
        Returns structured JSON:
        {
            "opportunity_type": str,
            "contract_vehicle": str,
            "estimated_value": str,
            "technical_requirements": List[str],
            "required_certifications": List[str],
            "evaluation_criteria": List[dict],
            "go_no_go_flags": {
                "mandatory_requirements": List[str],
                "risk_factors": List[str],
                "recommendation": "GO|NO-GO|CONDITIONAL"
            }
        }
        """
```

#### matcher.py
```python
class ClientMatcher:
    """
    Responsible for:
    - Comparing opportunities to client profiles
    - Scoring fit
    - Recommending bid/no-bid
    """
    
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.model = "claude-sonnet-4-20250514"
    
    def calculate_match(self, analysis: dict, client_context: str) -> dict:
        """
        Returns:
        {
            "match_score": int (0-100),
            "confidence": str,
            "strengths": List[str],
            "gaps": List[str],
            "recommendation": "BID|NO-BID|CONDITIONAL",
            "key_discriminators": List[str]
        }
        """
```

#### drafter.py
```python
class ProposalDrafter:
    """
    Responsible for:
    - Generating proposal sections
    - Compiling full draft
    - Marking areas needing client input
    """
    
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.model = "claude-sonnet-4-20250514"
    
    def draft_executive_summary(self, opp: dict, analysis: dict, client: str, match: dict) -> str:
        """300-400 word executive summary"""
        
    def draft_technical_approach(self, analysis: dict, client: str, match: dict) -> str:
        """1500-2500 word technical approach"""
        
    def draft_management_approach(self, analysis: dict, client: str) -> str:
        """800-1200 word management approach"""
        
    def draft_past_performance(self, analysis: dict, client: str) -> str:
        """Past performance framework"""
        
    def compile_full_draft(self, opp: dict, analysis: dict, client: str, match: dict) -> str:
        """Compile all sections into complete proposal"""
```

### 3.4 Dispatcher Module

#### document_generator.py
```python
class ProposalDocGenerator:
    """
    Responsible for:
    - Converting markdown to Word docs
    - Applying formatting
    - Adding metadata
    """
    
    def __init__(self):
        self.output_dir = "outputs"
    
    def create_proposal_doc(self, draft: str, opportunity: dict, client: dict) -> str:
        """
        Returns: Path to generated .docx file
        """
```

#### email_sender.py
```python
class ProposalDispatcher:
    """
    Responsible for:
    - Sending emails via Resend
    - Attaching documents
    - Formatting HTML body
    """
    
    def __init__(self):
        resend.api_key = os.getenv("RESEND_API_KEY")
        self.from_email = os.getenv("FROM_EMAIL")
    
    def send_proposal(self, client: dict, opportunity: dict, match: dict, doc_path: str) -> dict:
        """Send email with attached proposal, return Resend response"""
```

### 3.5 Orchestrator Module

#### pipeline.py
```python
class BidArchitectPipeline:
    """
    Responsible for:
    - Coordinating all layers
    - Running scheduled jobs
    - Error handling and logging
    """
    
    def __init__(self):
        self.watchtower = SAMWatchtower()
        self.job_queue = JobQueue()
        self.client_manager = ClientManager()
        self.analyzer = RFPAnalyzer()
        self.matcher = ClientMatcher()
        self.drafter = ProposalDrafter()
        self.doc_generator = ProposalDocGenerator()
        self.dispatcher = ProposalDispatcher()
    
    def run_ingestion(self):
        """Step 1: Fetch and queue new opportunities"""
        
    def run_analysis(self):
        """Step 2: Analyze pending opportunities"""
        
    def run_matching(self):
        """Step 3: Match to clients"""
        
    def run_drafting(self):
        """Step 4: Generate proposals"""
        
    def run_dispatch(self):
        """Step 5: Send emails"""
        
    def run_full_cycle(self):
        """Run complete pipeline"""


def main():
    pipeline = BidArchitectPipeline()
    pipeline.run_full_cycle()
    
    # Schedule recurring runs
    schedule.every(6).hours.do(pipeline.run_full_cycle)
    
    while True:
        schedule.run_pending()
        time.sleep(60)
```

---

## 4. API Integration Details

### 4.1 SAM.gov Opportunities API

**Endpoint:** `https://api.sam.gov/opportunities/v2/search`

**Authentication:** Query parameter `api_key`

**Key Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| api_key | string | Required. Your API key |
| postedFrom | string | mm/dd/yyyy format |
| postedTo | string | mm/dd/yyyy format |
| naicsCode | string | Single NAICS code |
| ptype | string | o=opportunities, k=combined, p=presolicitation |
| limit | integer | Max 1000 |
| offset | integer | For pagination |

**Response Structure:**
```json
{
  "totalRecords": 150,
  "opportunitiesData": [
    {
      "noticeId": "abc123",
      "title": "Cybersecurity Services",
      "description": "...",
      "fullParentPathName": "DEPT OF DEFENSE/NAVY",
      "postedDate": "2024-12-01",
      "responseDeadLine": "2024-12-31",
      "naicsCode": "541512",
      "typeOfSetAside": "SBA",
      "type": "Solicitation"
    }
  ]
}
```

**Rate Limits:**
- Non-federal: 1,000 requests/day
- Key rotation: Every 90 days

### 4.2 Anthropic Claude API

**Model:** `claude-sonnet-4-20250514` (recommended for cost/quality balance)

**Usage Pattern:**
```python
from anthropic import Anthropic

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

response = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=4000,
    messages=[
        {"role": "user", "content": prompt}
    ]
)

text = response.content[0].text
```

**Cost Estimate:**
- Input: $3/million tokens
- Output: $15/million tokens
- Per opportunity (full cycle): ~$0.10-0.30

### 4.3 Resend Email API

**Setup:**
```python
import resend
resend.api_key = os.getenv("RESEND_API_KEY")

params = {
    "from": "proposals@yourdomain.com",
    "to": ["client@example.com"],
    "subject": "Subject line",
    "html": "<h1>HTML content</h1>",
    "attachments": [
        {
            "filename": "proposal.docx",
            "content": list(file_bytes)  # List of byte values
        }
    ]
}

response = resend.Emails.send(params)
```

**Free Tier:** 100 emails/day, 3,000/month

### 4.4 Stripe Subscriptions

**Setup:**
```python
import stripe
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

# Create product (one-time setup)
product = stripe.Product.create(
    name="Silent Bid Architect",
    description="Automated RFP monitoring and proposal drafting"
)

# Create price
price = stripe.Price.create(
    product=product.id,
    unit_amount=200000,  # $2,000.00
    currency="usd",
    recurring={"interval": "month"}
)

# Create payment link
payment_link = stripe.PaymentLink.create(
    line_items=[{"price": price.id, "quantity": 1}]
)
```

**Webhook Events to Handle:**
- `checkout.session.completed`
- `invoice.paid`
- `invoice.payment_failed`
- `customer.subscription.deleted`

---

## 5. Deployment Configuration

### Render (render.yaml)
```yaml
services:
  - type: worker
    name: silent-bid-architect
    env: python
    plan: free  # or starter for $7/mo
    buildCommand: pip install -r requirements.txt
    startCommand: python orchestrator/pipeline.py
    envVars:
      - key: SAM_API_KEY
        sync: false
      - key: ANTHROPIC_API_KEY
        sync: false
      - key: SUPABASE_URL
        sync: false
      - key: SUPABASE_KEY
        sync: false
      - key: RESEND_API_KEY
        sync: false
      - key: FROM_EMAIL
        sync: false
      - key: STRIPE_SECRET_KEY
        sync: false
```

### Alternative: Railway
```toml
# railway.toml
[build]
builder = "nixpacks"

[deploy]
startCommand = "python orchestrator/pipeline.py"
restartPolicyType = "always"
```

---

## 6. Error Handling Patterns

### Retry Logic
```python
import time
from functools import wraps

def retry_with_backoff(max_retries=3, base_delay=1):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries - 1:
                        raise
                    delay = base_delay * (2 ** attempt)
                    print(f"Attempt {attempt + 1} failed: {e}. Retrying in {delay}s...")
                    time.sleep(delay)
        return wrapper
    return decorator

# Usage
@retry_with_backoff(max_retries=3)
def call_sam_api():
    ...
```

### Graceful Degradation
```python
def run_analysis(self):
    pending = self.job_queue.get_pending_opportunities()
    
    for opp in pending:
        try:
            analysis = self.analyzer.analyze_opportunity(opp)
            self.job_queue.update_status(opp['notice_id'], 'analyzed', {'analysis': analysis})
        except Exception as e:
            print(f"Failed to analyze {opp['notice_id']}: {e}")
            # Don't crash - continue with next opportunity
            continue
```

---

## 7. Testing Strategy

### Unit Tests (tests/test_watchtower.py)
```python
import pytest
from watchtower.sam_scraper import SAMWatchtower

def test_keyword_scoring():
    wt = SAMWatchtower()
    
    # Should match
    opp = {"title": "Cybersecurity Assessment", "description": "cloud security fedramp"}
    result = wt._filter_and_score([opp])
    assert len(result) == 1
    assert result[0]["match_score"] >= 2
    
    # Should reject (negative keyword)
    opp = {"title": "Janitorial Services", "description": "cleaning"}
    result = wt._filter_and_score([opp])
    assert len(result) == 0

def test_deduplication():
    wt = SAMWatchtower()
    opps = [
        {"noticeId": "123", "title": "Test"},
        {"noticeId": "123", "title": "Test"},  # Duplicate
        {"noticeId": "456", "title": "Test 2"},
    ]
    result = wt._deduplicate(opps)
    assert len(result) == 2
```

### Integration Tests
```python
def test_full_pipeline_integration():
    """Test complete flow with mock data"""
    # Requires test database and mock API responses
    pass
```

---

## 8. Monitoring & Logging

### Logging Setup
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('pipeline.log')
    ]
)

logger = logging.getLogger('silent-bid-architect')

# Usage
logger.info(f"Fetched {len(opps)} opportunities")
logger.error(f"Failed to analyze: {e}")
```

### Health Checks
```python
def health_check():
    """Verify all services are accessible"""
    checks = {
        "sam_api": check_sam_api(),
        "supabase": check_supabase(),
        "anthropic": check_anthropic(),
        "resend": check_resend()
    }
    return all(checks.values()), checks
```
