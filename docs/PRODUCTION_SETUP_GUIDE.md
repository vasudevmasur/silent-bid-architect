# Silent Bid Architect - Production Setup Guide
## From Zero to Selling in One Afternoon

**Time Required:** 2-3 hours
**Cost:** $0 upfront (all services have free tiers)
**Result:** Fully operational system ready to accept paying clients

---

## 📋 PREREQUISITES CHECKLIST

Before you start, have these ready:

```
☐ Credit/debit card (for account verification - won't be charged)
☐ A domain name you own (e.g., yourbusiness.com)
  - Don't have one? Buy at Namecheap.com ($8/year)
  - Or use a subdomain from an existing domain
☐ Access to your domain's DNS settings
☐ Gmail or business email address
☐ This codebase on your computer
☐ 2-3 hours of uninterrupted time
```

---

# PART 1: DATABASE SETUP (SUPABASE)
**Time: 20 minutes**

## Step 1.1: Create Supabase Account

1. **Go to:** https://supabase.com
2. **Click:** "Start your project" (green button, top right)
3. **Click:** "Sign in with GitHub" (recommended) OR "Continue with email"
4. **If using GitHub:**
   - Click "Authorize supabase"
   - Allow access
5. **If using email:**
   - Enter email address
   - Check inbox for verification email
   - Click verification link
   - Set password

## Step 1.2: Create New Project

1. **You'll see:** "New Project" dialog (or click "+ New Project" if not)
2. **Fill in:**
   - **Organization Name:** "Your Business Name" (e.g., "Silent Bid Services")
   - Click "Create organization"
3. **Now create project:**
   - **Project Name:** `silent-bid-architect-prod`
   - **Database Password:** Click "Generate a password" → **SAVE THIS PASSWORD**
     - 💾 Copy to Notepad/TextEdit - you'll need it later
   - **Region:** Choose closest to you (e.g., "US East" or "Europe West")
   - **Pricing Plan:** "Free" (already selected)
4. **Click:** "Create new project"
5. **Wait:** 2-3 minutes while project provisions
   - You'll see a progress indicator
   - Don't close the browser

## Step 1.3: Get Your API Credentials

1. **When project is ready, you'll see the dashboard**
2. **Click:** ⚙️ "Project Settings" (bottom left sidebar)
3. **Click:** "API" (in the settings menu)
4. **You'll see two important values:**

   **Copy these NOW (to Notepad):**

   ```
   Project URL: https://xxxxxxxxxxxxx.supabase.co
   anon public key: eyJhbGc.........(very long string)
   ```

5. **Leave this tab open** - you'll need it in a moment

## Step 1.4: Deploy Database Schema

1. **Click:** 🔧 "SQL Editor" (left sidebar)
2. **Click:** "+ New query" (top left)
3. **Open this file on your computer:**
   - Navigate to: `silent-bid-architect4\vault\schema.sql`
   - Open with Notepad or any text editor
4. **Copy the ENTIRE contents** (Ctrl+A, Ctrl+C)
5. **Paste into Supabase SQL Editor** (Ctrl+V)
6. **Click:** "Run" (bottom right, or press Ctrl+Enter)
7. **You should see:**
   - ✅ "Success. No rows returned"
   - This is CORRECT (the schema creates tables, doesn't return data)

## Step 1.5: Verify Tables Created

1. **Click:** 📊 "Table Editor" (left sidebar)
2. **You should see 3 tables:**
   - ✅ `clients`
   - ✅ `opportunities`
   - ✅ `sent_proposals`
3. **If you see these, database is ready! ✅**

**💾 SAVE THESE FOR LATER:**
```
SUPABASE_URL=https://xxxxxxxxxxxxx.supabase.co
SUPABASE_KEY=eyJhbGc.........
```

---

# PART 2: AI API SETUP (OPENAI GPT-4)
**Time: 10 minutes**

## Step 2.1: Sign In to OpenAI Account

1. **Go to:** https://platform.openai.com
2. **Click:** "Sign up" OR "Log in" if you already have an account
3. **If signing up:**
   - Enter email address
   - Verify email
   - Set password
4. **If already have account:**
   - Just log in with your credentials

## Step 2.2: Add Payment Method (if not already added)

1. **Click:** Your profile icon (top right)
2. **Click:** "Settings"
3. **Click:** "Billing" (left sidebar)
4. **Click:** "Payment methods"
5. **Click:** "Add payment method"
6. **Enter credit card details**
   - Required for API access
   - You only pay for what you use
   - No upfront charges
7. **Click:** "Save"

## Step 2.3: Add Credits (Optional but Recommended)

1. **Still in Billing section**
2. **Click:** "Billing" → "Overview"
3. **You can:**
   - **Option A:** Add prepaid credits ($50 recommended)
     - Click "Add to credit balance"
     - Enter $50
     - Click "Continue"
   - **Option B:** Use automatic billing (pay-as-you-go)
     - Set a spending limit to avoid surprises
     - Recommended: $100/month limit

**Note:** $50 will last for ~200-300 proposals with GPT-4o

## Step 2.4: Get API Key

1. **Click:** "API keys" (left sidebar)
2. **Click:** "+ Create new secret key"
3. **Name it:** `silent-bid-architect-production`
4. **Permissions:** "All" (default)
5. **Click:** "Create secret key"
6. **IMMEDIATELY COPY THE KEY:**
   - It starts with `sk-proj-...` or `sk-...`
   - ⚠️ **THIS IS SHOWN ONLY ONCE**
   - 💾 Copy to Notepad immediately
7. **Click:** "Done"

**💾 SAVE THIS FOR LATER:**
```
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxx
```

---

# PART 3: EMAIL SETUP (RESEND)
**Time: 30 minutes** (includes DNS propagation wait time)

## Step 3.1: Create Resend Account

1. **Go to:** https://resend.com
2. **Click:** "Sign Up" (top right)
3. **Click:** "Continue with GitHub" OR "Continue with Email"
4. **If using GitHub:**
   - Authorize Resend
5. **If using Email:**
   - Enter email and password
   - Verify email address

## Step 3.2: Get API Key (Temporary)

1. **After signup, you'll see the dashboard**
2. **Click:** "API Keys" (left sidebar)
3. **You'll see a default API key already created**
4. **Click:** "Create API Key"
5. **Name:** `silent-bid-architect-production`
6. **Permission:** "Full access"
7. **Click:** "Create"
8. **Copy the key:** `re_xxxxxxxxxxxxx`
9. **💾 Save to Notepad**

**⚠️ NOTE:** You MUST add a domain before sending to clients. For now, this key works but only for testing.

## Step 3.3: Add Your Domain

### Option A: If You Have a Domain (Recommended)

1. **Click:** "Domains" (left sidebar)
2. **Click:** "+ Add Domain"
3. **Enter your domain:**
   - ✅ Good: `yourbusiness.com`
   - ✅ Good: `mail.yourbusiness.com` (subdomain)
   - ❌ Bad: `gmail.com` (can't use)
4. **Click:** "Add"
5. **You'll see DNS records to add (4 records):**

   ```
   Type: TXT
   Name: @
   Value: v=spf1 include:resend.io ~all

   Type: TXT
   Name: resend._domainkey
   Value: (long string provided by Resend)

   Type: MX
   Name: @
   Value: feedback-smtp.us-east-1.amazonses.com
   Priority: 10

   Type: CNAME
   Name: resend
   Value: feedback.resend.io
   ```

### Option B: If You DON'T Have a Domain Yet

1. **Quick option: Buy domain now**
   - Go to Namecheap.com
   - Search for `yourbusinessname.com`
   - Buy for ~$8-12/year
   - Come back here

2. **Alternative: Use subdomain of existing domain**
   - If you have ANY domain, use: `proposals.existingdomain.com`

## Step 3.4: Configure DNS Records

**This varies by DNS provider. I'll show common ones:**

### If Using Namecheap:

1. **Go to:** Namecheap.com → Sign in
2. **Click:** "Domain List"
3. **Click:** "Manage" next to your domain
4. **Click:** "Advanced DNS" tab
5. **For each DNS record Resend showed you:**

   **Add TXT Record #1 (SPF):**
   - Click "+ Add New Record"
   - Type: `TXT Record`
   - Host: `@`
   - Value: `v=spf1 include:resend.io ~all`
   - TTL: `Automatic`
   - Click ✓

   **Add TXT Record #2 (DKIM):**
   - Click "+ Add New Record"
   - Type: `TXT Record`
   - Host: `resend._domainkey`
   - Value: (paste the long string from Resend)
   - TTL: `Automatic`
   - Click ✓

   **Add MX Record:**
   - Click "+ Add New Record"
   - Type: `MX Record`
   - Host: `@`
   - Value: `feedback-smtp.us-east-1.amazonses.com`
   - Priority: `10`
   - TTL: `Automatic`
   - Click ✓

   **Add CNAME Record:**
   - Click "+ Add New Record"
   - Type: `CNAME Record`
   - Host: `resend`
   - Value: `feedback.resend.io`
   - TTL: `Automatic`
   - Click ✓

6. **Click:** "Save All Changes"

### If Using Cloudflare:

1. **Go to:** Cloudflare dashboard
2. **Click:** Your domain
3. **Click:** "DNS" tab
4. **Click:** "+ Add record" for each DNS entry
5. **Follow same pattern as above**

### If Using GoDaddy, Google Domains, etc:

1. **Find DNS management section**
2. **Add records following the same pattern**
3. **If stuck, search: "How to add DNS records on [your provider]"**

## Step 3.5: Verify Domain in Resend

1. **Go back to Resend dashboard**
2. **Click:** "Domains"
3. **You'll see your domain with status: "Pending"**
4. **Wait 5-10 minutes** (DNS propagation time)
   - ☕ Take a break, grab coffee
5. **Refresh the page**
6. **Click:** "Verify" button next to your domain
7. **You should see:** ✅ "Verified"
   - If not, wait another 10 mins and try again
   - DNS can take up to 24 hours, but usually 10-30 mins

**💾 SAVE THIS FOR LATER:**
```
RESEND_API_KEY=re_xxxxxxxxxxxxx
FROM_EMAIL=proposals@yourdomain.com
```

---

# PART 4: PAYMENT SETUP (STRIPE)
**Time: 20 minutes**

## Step 4.1: Create Stripe Account

1. **Go to:** https://stripe.com
2. **Click:** "Sign up" (top right)
3. **Enter:**
   - Email address
   - Password
   - Country: (your country)
4. **Click:** "Create account"
5. **Verify email:**
   - Check inbox
   - Click verification link

## Step 4.2: Complete Business Profile

1. **After login, you'll see onboarding prompts**
2. **Click:** "Start verification"
3. **Fill out:**
   - Business type: (Individual or Company)
   - Business name: "Your Business Name"
   - Industry: "Software as a Service"
   - Tax ID / SSN: (your tax ID)
   - Phone number
   - Business address
4. **Click:** "Submit"
5. **Add bank account:**
   - Routing number
   - Account number
   - This is where customer payments will be deposited
6. **Click:** "Continue"

## Step 4.3: Create Product

1. **Click:** "Products" (left sidebar)
2. **Click:** "+ Add product"
3. **Fill in:**
   - **Name:** `Silent Bid Architect - Monthly Subscription`
   - **Description:** `Automated RFP monitoring and proposal generation for government contractors`
   - **Pricing model:** "Recurring"
   - **Price:** `$2000.00`
   - **Billing period:** "Monthly"
   - **Currency:** USD
4. **Click:** "Save product"

## Step 4.4: Create Payment Link

1. **Still on the product page**
2. **Click:** "Create payment link" (top right)
3. **Configure:**
   - **Payment link description:** Leave as is
   - **After payment:** "Show a confirmation page"
   - **Custom message:** `Thank you! We'll contact you within 24 hours to get started.`
4. **Click:** "Create link"
5. **Copy the link:** `https://buy.stripe.com/xxxxxxxxxxxxx`
6. **💾 Save this link** - this is what you'll send to prospects

## Step 4.5: Get API Keys

1. **Click:** "Developers" (top right)
2. **Click:** "API keys" (left sidebar)
3. **You'll see two keys:**
   - **Publishable key:** `pk_test_xxxxx` (for testing)
   - **Secret key:** `sk_test_xxxxx` (for testing)
4. **For now, copy the TEST secret key:**
   - Click "Reveal test key token"
   - Copy: `sk_test_xxxxxxxxxxxxx`
   - 💾 Save to Notepad

**⚠️ NOTE:** You're in TEST mode. After your first real customer, you'll switch to LIVE mode and get live keys.

## Step 4.6: Set Up Test Payment (Optional but Recommended)

1. **Open your payment link in incognito/private browser**
2. **Use Stripe test card:**
   - Card number: `4242 4242 4242 4242`
   - Expiry: Any future date (e.g., 12/25)
   - CVC: Any 3 digits (e.g., 123)
   - ZIP: Any 5 digits (e.g., 12345)
3. **Fill in fake name and email**
4. **Click:** "Subscribe"
5. **You should see:** Confirmation page
6. **Check Stripe dashboard:**
   - Click "Payments" → You should see the test payment

**💾 SAVE THIS FOR LATER:**
```
STRIPE_SECRET_KEY=sk_test_xxxxxxxxxxxxx
STRIPE_PAYMENT_LINK=https://buy.stripe.com/xxxxxxxxxxxxx
```

---

# PART 5: CONFIGURE YOUR APPLICATION
**Time: 10 minutes**

## Step 5.1: Update Environment Variables

1. **On your computer, navigate to:**
   - `C:\Users\vasum\OneDrive\Work\silent-bid-architect4\`
2. **Open `.env` file with Notepad**
3. **Replace ALL the mock values with your real keys:**

```env
# Supabase (from Part 1)
SUPABASE_URL=https://xxxxxxxxxxxxx.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFz...

# Anthropic (from Part 2)
ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxxx

# Resend (from Part 3)
RESEND_API_KEY=re_xxxxxxxxxxxxx
FROM_EMAIL=proposals@yourdomain.com

# Stripe (from Part 4)
STRIPE_SECRET_KEY=sk_test_xxxxxxxxxxxxx

# SAM.gov (Optional - you're using CSV workflow)
SAM_API_KEY=
```

4. **Save the file** (Ctrl+S)
5. **Close Notepad**

## Step 5.2: Verify File Structure

**Open Command Prompt (Windows) or Terminal (Mac):**

1. **Windows:** Press Win+R, type `cmd`, press Enter
2. **Navigate to your project:**
   ```
   cd C:\Users\vasum\OneDrive\Work\silent-bid-architect4
   ```

3. **Verify Python is installed:**
   ```
   python --version
   ```
   - Should show: `Python 3.12.10` or similar
   - If not, install Python from python.org

4. **Activate virtual environment:**
   ```
   venv\Scripts\activate
   ```
   - You should see `(venv)` appear in your command prompt

5. **Verify dependencies are installed:**
   ```
   pip install -r requirements.txt
   ```
   - This will install/update all required packages

---

# PART 6: FIRST TEST RUN
**Time: 15 minutes**

## Step 6.1: Add Yourself as Test Client

1. **In Command Prompt (with venv activated):**

```bash
python
```

2. **You'll see Python interactive shell `>>>`**

3. **Paste this code** (update YOUR_EMAIL):

```python
from vault.client_manager import ClientManager
from datetime import datetime, timedelta

cm = ClientManager()

test_client = cm.create_client({
    "company_name": "Test Company (DELETE LATER)",
    "contact_email": "YOUR_EMAIL@gmail.com",  # ← YOUR REAL EMAIL HERE
    "contact_name": "Your Name",
    "capability_statement": """
    We are a leading IT and cybersecurity services provider specializing in
    federal government contracts. Our core competencies include cloud migration,
    DevSecOps implementation, cybersecurity assessments, and FedRAMP authorization
    support. We have successfully delivered 15+ federal contracts over the past
    5 years with a 98% customer satisfaction rating.
    """,
    "past_performance": """
    Contract 1: Department of Defense - Cloud Migration (2023-2024)
    - Migrated 50+ legacy applications to AWS GovCloud
    - Achieved FedRAMP Moderate ATO in 6 months
    - Contract value: $2.5M

    Contract 2: Department of Homeland Security - Cybersecurity Assessment (2022-2023)
    - Conducted comprehensive security assessments across 20 systems
    - Implemented NIST 800-53 controls
    - Contract value: $1.8M
    """,
    "key_personnel": """
    John Smith, CEO - 20 years federal IT experience, former DoD contractor
    Jane Doe, CTO - AWS Certified Solutions Architect, 15 years cloud experience
    Bob Johnson, CISO - CISSP, CISM, former NSA analyst
    """,
    "certifications": ["8(a)", "SDVOSB", "ISO 27001", "CMMC Level 2"],
    "naics_codes": ["541512", "541519", "518210"],
    "cage_code": "1A2B3",
    "labor_rates": {
        "Program Manager": 175,
        "Senior Engineer": 150,
        "Engineer": 125,
        "Analyst": 95
    },
    "subscription_status": "trial",
    "trial_ends_at": (datetime.now() + timedelta(days=14)).isoformat()
})

print("✅ Test client created!")
print(f"Client ID: {test_client['id']}")
```

4. **Press Enter**
5. **You should see:** `✅ Test client created!`
6. **Type:** `exit()` to leave Python shell

## Step 6.2: Run Pipeline (First Time)

1. **Still in Command Prompt:**

```bash
python orchestrator/pipeline.py
```

2. **You'll see output like:**
   ```
   ============================================================
   SILENT BID ARCHITECT - ORCHESTRATOR
   ============================================================
   Running initial cycle...
   2024-12-15 - Orchestrator - INFO - === STARTING PIPELINE CYCLE ===
   2024-12-15 - Orchestrator - INFO - --- Starting Ingestion (Bulk CSV) ---
   2024-12-15 - Orchestrator - INFO - Found 66000+ opportunities processed...
   ```

3. **THIS WILL TAKE 5-10 MINUTES for first run**
   - Ingestion: ~30 seconds
   - Analysis: ~2-3 minutes (analyzing 10 opportunities)
   - Matching: ~1-2 minutes
   - Drafting: ~2-3 minutes
   - Dispatch: ~1 minute

4. **Watch for:**
   ```
   INFO - Drafting Complete: 1-3 proposals generated
   INFO - Dispatch Complete: 1-3 sent
   ```

5. **After first cycle completes, STOP IT:**
   - Press **Ctrl+C**
   - You'll see: `Stopping pipeline...`

## Step 6.3: Check Your Email

1. **Open your email inbox** (the one you used for test client)
2. **Look for email with subject:** `🎯 Match Found: [Opportunity Title] - Draft Attached`
3. **Open the email**
4. **You should see:**
   - Opportunity summary table
   - Match score (70-100)
   - Strengths and gaps
   - Attached Word document (.docx)
5. **Download and open the Word document**
6. **You should see:**
   - Title page
   - Executive Summary
   - Technical Approach
   - Management Approach
   - Past Performance
   - **Look for yellow highlights:** `[CLIENT INPUT NEEDED]` markers

**✅ IF YOU GOT THIS EMAIL, YOUR SYSTEM IS WORKING!**

---

# PART 7: SET UP AUTOMATION
**Time: 10 minutes**

## Step 7.1: Schedule CSV Updates (Windows)

1. **Right-click on `setup_scheduler_12pm_IST.ps1`**
2. **Click:** "Run with PowerShell"
3. **If you see security warning:**
   - Right-click the file → Properties
   - Check "Unblock" → Click OK
   - Try again
4. **OR run manually:**
   - Press Win+R
   - Type: `taskschd.msc` → Enter
   - This opens Task Scheduler
   - Click "Create Basic Task"
   - Name: "SAM.gov CSV Update"
   - Trigger: Daily
   - Time: 12:00 PM (or your preferred time)
   - Action: Start a program
   - Program: `C:\Users\vasum\OneDrive\Work\silent-bid-architect4\schedule_csv_update.bat`
   - Click Finish

## Step 7.2: Schedule Pipeline Runs (Optional for Testing)

**For now, DON'T auto-schedule the pipeline.**

Run it manually 2-3 times per day while testing:
```bash
python orchestrator/pipeline.py
# Let it run one cycle
# Press Ctrl+C to stop
```

**After 1 week of testing, then set up automation:**
- Same process as CSV update
- Run every 6 hours: 6am, 12pm, 6pm, 12am
- Program: `python C:\Users\vasum\OneDrive\Work\silent-bid-architect4\orchestrator\pipeline.py`

---

# PART 8: CLIENT ONBOARDING PROCESS
**Time: 30 minutes to set up**

## Step 8.1: Create Client Onboarding Form

**Use Google Forms (Free & Easy):**

1. **Go to:** https://forms.google.com
2. **Click:** "+ Blank" (create new form)
3. **Title:** `Silent Bid Architect - Client Onboarding`
4. **Description:**
   ```
   Welcome! Please provide the following information so we can
   customize your automated proposal service.
   ```

5. **Add these questions:**

   **Question 1:**
   - Type: Short answer
   - Question: `Company Name (Legal Name)`
   - Required: Yes

   **Question 2:**
   - Type: Short answer
   - Question: `Primary Contact Email`
   - Required: Yes
   - Validation: Text → Email

   **Question 3:**
   - Type: Short answer
   - Question: `Primary Contact Name`
   - Required: Yes

   **Question 4:**
   - Type: Short answer
   - Question: `CAGE Code`
   - Required: No

   **Question 5:**
   - Type: Checkboxes
   - Question: `Certifications (select all that apply)`
   - Options:
     - 8(a)
     - SDVOSB
     - WOSB
     - HUBZone
     - Small Business
     - ISO 27001
     - ISO 9001
     - CMMC Level 1
     - CMMC Level 2
     - CMMC Level 3
     - Other

   **Question 6:**
   - Type: Short answer
   - Question: `NAICS Codes (comma-separated, e.g., 541512, 541519)`
   - Required: Yes
   - Help text: `Common IT codes: 541512, 541511, 541513, 541519, 518210`

   **Question 7:**
   - Type: Paragraph
   - Question: `Capability Statement (500-1000 words)`
   - Required: Yes
   - Description:
     ```
     Please provide your company's capability statement or "About Us"
     description. Include:
     - Core competencies
     - Specialized expertise
     - Unique differentiators
     - Geographic coverage
     - Team size and composition
     ```

   **Question 8:**
   - Type: Paragraph
   - Question: `Past Performance (3-5 relevant contracts)`
   - Required: Yes
   - Description:
     ```
     For each contract, include:
     - Client/Agency name
     - Contract title
     - Period of performance
     - Contract value
     - Brief description of work
     - Key achievements/results
     ```

   **Question 9:**
   - Type: Paragraph
   - Question: `Key Personnel (3-5 key team members)`
   - Required: Yes
   - Description:
     ```
     For each person, include:
     - Name and title
     - Years of experience
     - Key qualifications/certifications
     - Relevant expertise
     ```

   **Question 10:**
   - Type: Paragraph
   - Question: `Labor Rates (by role)`
   - Required: No
   - Description:
     ```
     Example format:
     Program Manager: $175/hr
     Senior Engineer: $150/hr
     Engineer: $125/hr
     Analyst: $95/hr
     ```

6. **Click:** "Send" (top right)
7. **Copy the form link**
8. **💾 Save this link**

## Step 8.2: Create Client Onboarding Email Template

**Create a text file: `client_onboarding_email_template.txt`**

```
Subject: Welcome to Silent Bid Architect! 🎯

Hi [CLIENT NAME],

Thank you for subscribing to Silent Bid Architect!

To get started, please complete this quick onboarding form:
👉 [YOUR GOOGLE FORM LINK]

This form collects the information we need to:
✅ Match opportunities to your capabilities
✅ Generate customized proposal drafts
✅ Highlight your competitive advantages

What happens next:
1. Complete the form (10-15 minutes)
2. We'll set up your profile (24 hours)
3. You'll start receiving proposal drafts (within 48 hours)
4. Average: 2-5 high-quality matches per week

Questions? Just reply to this email.

Best regards,
[Your Name]
[Your Title]
Silent Bid Architect
[Your Phone]
```

## Step 8.3: Create Manual Client Addition Script

**Create file: `add_client_from_form.py`**

```python
"""
Quick script to add client from Google Form responses
"""

from vault.client_manager import ClientManager
from datetime import datetime, timedelta
import json

def add_client_interactive():
    """Interactive prompt to add a client"""
    cm = ClientManager()

    print("=" * 60)
    print("ADD NEW CLIENT")
    print("=" * 60)

    # Basic info
    company_name = input("\nCompany Name: ")
    contact_email = input("Contact Email: ")
    contact_name = input("Contact Name: ")
    cage_code = input("CAGE Code (or press Enter to skip): ")

    # Certifications
    print("\nCertifications (comma-separated, e.g., 8(a), SDVOSB): ")
    certs_input = input()
    certifications = [c.strip() for c in certs_input.split(",")] if certs_input else []

    # NAICS
    print("\nNAICS Codes (comma-separated): ")
    naics_input = input()
    naics_codes = [n.strip() for n in naics_input.split(",")]

    # Long text - allow paste
    print("\nCapability Statement (paste and press Enter twice when done):")
    capability_lines = []
    while True:
        line = input()
        if line == "":
            break
        capability_lines.append(line)
    capability_statement = "\n".join(capability_lines)

    print("\nPast Performance (paste and press Enter twice when done):")
    past_perf_lines = []
    while True:
        line = input()
        if line == "":
            break
        past_perf_lines.append(line)
    past_performance = "\n".join(past_perf_lines)

    print("\nKey Personnel (paste and press Enter twice when done):")
    personnel_lines = []
    while True:
        line = input()
        if line == "":
            break
        personnel_lines.append(line)
    key_personnel = "\n".join(personnel_lines)

    # Labor rates
    print("\nLabor Rates - Enter rates in format 'Role: Rate'")
    print("Press Enter without input when done")
    labor_rates = {}
    while True:
        rate_input = input("Rate (e.g., 'Program Manager: 175'): ")
        if not rate_input:
            break
        try:
            role, rate = rate_input.split(":")
            labor_rates[role.strip()] = int(rate.strip().replace("$", ""))
        except:
            print("Invalid format, skipping...")

    # Create client data
    client_data = {
        "company_name": company_name,
        "contact_email": contact_email,
        "contact_name": contact_name,
        "cage_code": cage_code if cage_code else None,
        "capability_statement": capability_statement,
        "past_performance": past_performance,
        "key_personnel": key_personnel,
        "certifications": certifications,
        "naics_codes": naics_codes,
        "labor_rates": labor_rates,
        "subscription_status": "active",  # Set to active after payment
        "trial_ends_at": None
    }

    # Show summary
    print("\n" + "=" * 60)
    print("SUMMARY - Please confirm:")
    print("=" * 60)
    print(json.dumps(client_data, indent=2))

    confirm = input("\n✅ Add this client? (yes/no): ")

    if confirm.lower() in ['yes', 'y']:
        result = cm.create_client(client_data)
        if result:
            print(f"\n✅ SUCCESS! Client added with ID: {result['id']}")
            print(f"📧 They will start receiving proposals within 24 hours")
        else:
            print("\n❌ Error creating client. Check database connection.")
    else:
        print("❌ Cancelled")

if __name__ == "__main__":
    add_client_interactive()
```

**Save this in your project root folder**

---

# PART 9: YOUR FIRST SALE
**Time: Variable (depends on your sales process)**

## Step 9.1: Prepare Your Sales Materials

**Create a simple one-page pitch document:**

```
SILENT BID ARCHITECT
Automated RFP Monitoring & Proposal Drafting

WHAT WE DO:
✅ Monitor SAM.gov 24/7 for IT/Cybersecurity opportunities
✅ Analyze each RFP against YOUR capabilities
✅ Generate 80%-complete proposal drafts automatically
✅ Deliver drafts to your inbox within hours

YOUR BENEFITS:
⚡ Never miss an opportunity again
⚡ Save 30-40 hours per proposal
⚡ Bid on 3-5x more opportunities
⚡ Win rate stays the same = 3-5x more revenue

PRICING:
$2,000/month
- Unlimited opportunity monitoring
- 2-5 high-quality matches per week
- Fully drafted proposals
- 14-day free trial

PERFECT FOR:
- IT/Cybersecurity contractors
- 10-50 employees
- $2M-$20M annual revenue
- Already registered on SAM.gov

ROI:
Winning just ONE additional $500K contract per year =
$500,000 revenue - $24,000 cost = $476,000 profit

NEXT STEPS:
1. Start your free trial: [STRIPE PAYMENT LINK]
2. We'll send you an onboarding form
3. Start receiving proposals within 48 hours
```

## Step 9.2: Identify Prospects

**Where to find ideal clients:**

1. **LinkedIn:**
   - Search: "government contractor" + "IT" OR "cybersecurity"
   - Filter: Company size 10-50 employees
   - Filter: Location USA
   - Save 50-100 prospects

2. **SAM.gov:**
   - Search entity registrations
   - Filter by NAICS: 541512
   - Export contact list

3. **GovWin IQ / BGov** (paid databases):
   - Filter: Small business, IT/Cyber, active contracts

4. **Your Network:**
   - Former colleagues
   - Industry associations
   - LinkedIn connections
   - Chamber of Commerce

**Target: 50 prospects for outreach**

## Step 9.3: Outreach Email Template

```
Subject: Cut 30 hours off your next RFP response

Hi [NAME],

I noticed [COMPANY] does [TYPE OF WORK] for [AGENCY/AGENCIES].

Quick question: How much time does your team spend monitoring
SAM.gov and drafting proposals?

I built a system that:
✅ Monitors SAM.gov 24/7 automatically
✅ Analyzes opportunities against YOUR capabilities
✅ Generates 80%-complete proposal drafts
✅ Delivers them to your inbox in hours, not days

The result? Our clients bid on 3-5x more opportunities with
the same team size.

Interested in a 14-day free trial?

Just reply "YES" and I'll send you the details.

Best,
[YOUR NAME]
[YOUR TITLE]
[YOUR PHONE]

P.S. No credit card required for the trial.
```

## Step 9.4: Sales Call Script

**When someone replies interested:**

1. **Schedule 15-minute call**

2. **Discovery questions:**
   - How many proposals do you submit per year?
   - What's your average time per proposal?
   - What's your win rate?
   - Who monitors SAM.gov currently?
   - What's your biggest pain point in the proposal process?

3. **Pitch:**
   - We've automated the first 80% of proposal writing
   - You still review, customize, and finalize
   - But instead of 40 hours, you spend 8 hours
   - That means you can bid 5x more with same team

4. **Demo:**
   - Share screen
   - Show sample proposal output
   - Show email notification
   - Walk through what they'd receive

5. **Close:**
   - "Want to try it for 14 days free?"
   - If yes: Send Stripe payment link
   - Explain: "No charge for 14 days, then $2000/month"
   - After they pay: Send onboarding form email

## Step 9.5: After First Payment

1. **Send welcome email** (use template from Step 8.2)
2. **Wait for onboarding form response** (usually same day)
3. **Run the script:**
   ```bash
   python add_client_from_form.py
   ```
4. **Copy/paste their responses into the prompts**
5. **Verify client added:**
   ```bash
   python
   >>> from vault.client_manager import ClientManager
   >>> cm = ClientManager()
   >>> clients = cm.get_active_clients()
   >>> for c in clients: print(c['company_name'])
   ```
6. **Run pipeline manually to test:**
   ```bash
   python orchestrator/pipeline.py
   # Let it run one cycle
   # Ctrl+C to stop
   ```
7. **Check with client:** "Did you receive any proposal emails?"
8. **Get feedback:** "What do you think of the first draft?"

---

# PART 10: ONGOING OPERATIONS

## Daily Tasks (5 minutes/day)

**Morning:**
```bash
# Check if CSV updated successfully
# Look at: csv_updater.log

# Check if pipeline ran successfully
# Look at: pipeline.log

# Check Anthropic API usage
# Go to: console.anthropic.com/settings/billing
# Make sure you're not burning through credits too fast
```

## Weekly Tasks (30 minutes/week)

**Monday:**
- Review proposals sent last week (Supabase → sent_proposals table)
- Check client feedback
- Adjust prompts if needed (brain/*.py files)

**Friday:**
- Check Stripe dashboard for payments
- Follow up with trial clients about converting
- Review match accuracy (are we sending relevant opps?)

## Monthly Tasks (2 hours/month)

**First of month:**
- Export analytics from Supabase
- Calculate metrics:
  - Opportunities processed
  - Proposals sent per client
  - Average match score
  - Client retention rate
- Verify all payments processed
- Update labor rates in client profiles if needed
- Review and improve AI prompts based on feedback

## Handling Client Issues

**"I'm not receiving any proposals"**
1. Check subscription_status: `SELECT * FROM clients WHERE contact_email='their@email.com'`
2. Check if matched: `SELECT * FROM opportunities WHERE matched_client_id='client_id'`
3. Check daily limit: They might have hit 3/day max
4. Check their NAICS codes match opportunities

**"The proposals are too generic"**
1. Ask for more detailed capability statement
2. Update their client profile
3. Adjust prompts in brain/drafter.py

**"Too many proposals / not enough proposals"**
1. Adjust match_threshold in their client record
2. Update max_proposals_per_day
3. Fine-tune their NAICS codes

---

# TROUBLESHOOTING

## Common Issues & Solutions

### "Database connection failed"
```bash
# Check your .env file
# Verify SUPABASE_URL and SUPABASE_KEY are correct
# Test connection:
python
>>> from vault.client_manager import ClientManager
>>> cm = ClientManager()
# If no error, connection works
```

### "Email not sending"
```bash
# Check Resend domain is verified
# Go to: resend.com/domains
# Should show: ✅ Verified

# Check FROM_EMAIL matches your domain
# If domain is: yourbusiness.com
# FROM_EMAIL must be: anything@yourbusiness.com
```

### "Anthropic API errors"
```bash
# Check API key is valid
# Go to: console.anthropic.com/settings/keys
# Make sure key is listed

# Check credit balance
# Go to: console.anthropic.com/settings/billing
# Make sure you have credits
```

### "No opportunities being found"
```bash
# Check CSV file exists
# Should be at: docs/ContractOpportunitiesFullCSV.csv

# Update CSV manually:
python watchtower/csv_updater.py

# Check CSV has data:
# Open CSV in Excel/Notepad
# Should have 50,000+ rows
```

---

# APPENDIX: QUICK REFERENCE

## URLs to Bookmark

```
Supabase Dashboard: https://app.supabase.com
Anthropic Console: https://console.anthropic.com
Resend Dashboard: https://resend.com/dashboard
Stripe Dashboard: https://dashboard.stripe.com

Your Payment Link: [YOUR STRIPE LINK]
Your Onboarding Form: [YOUR GOOGLE FORM LINK]
```

## Important Commands

```bash
# Activate environment
venv\Scripts\activate

# Add new client
python add_client_from_form.py

# Run pipeline once
python orchestrator/pipeline.py
# Press Ctrl+C after one cycle

# Update CSV
python watchtower/csv_updater.py

# Check active clients
python -c "from vault.client_manager import ClientManager; cm = ClientManager(); print([c['company_name'] for c in cm.get_active_clients()])"
```

## File Locations

```
Environment variables: .env
Database schema: vault/schema.sql
Logs: pipeline.log, csv_updater.log
Generated proposals: outputs/
SAM.gov data: docs/ContractOpportunitiesFullCSV.csv
```

## Support Resources

```
Supabase Docs: https://supabase.com/docs
Anthropic Docs: https://docs.anthropic.com
Resend Docs: https://resend.com/docs
Stripe Docs: https://stripe.com/docs
Python Docs: https://docs.python.org
```

---

# 🎉 CONGRATULATIONS!

You now have a fully operational Silent Bid Architect system.

**Next steps:**
1. ✅ Test with yourself as client (you did this!)
2. ✅ Run for 3-5 days, monitor outputs
3. ✅ Adjust prompts based on proposal quality
4. ✅ Reach out to 50 prospects
5. ✅ Sign your first paying client
6. ✅ Scale to $18K/month (9 clients)

**Need help?**
- Review docs/ folder for detailed documentation
- Check logs: pipeline.log, csv_updater.log
- Test each component individually before running full pipeline

**Good luck! 🚀**
