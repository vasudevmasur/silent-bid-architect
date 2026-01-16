# Silent Bid Architect - Launch Checklist
## Print this and check off as you complete each step

---

## ✅ PART 1: SUPABASE DATABASE (20 min)

```
☐ Created Supabase account
☐ Created new project: silent-bid-architect-prod
☐ Saved database password
☐ Copied Project URL
☐ Copied anon public key
☐ Deployed schema (vault/schema.sql) via SQL Editor
☐ Verified 3 tables created (clients, opportunities, sent_proposals)

📝 SAVED TO NOTEPAD:
   SUPABASE_URL: https://your-project.supabase.co
   SUPABASE_KEY: [YOUR_ANON_KEY_HERE]

   (Get these from your Supabase project settings → API)
```

---

## ✅ PART 2: OPENAI GPT-4 API (10 min)

```
☐ Logged in to OpenAI account at platform.openai.com
☐ Added payment method (if not already added)
☐ Added prepaid credits OR set spending limit
☐ Created API key: silent-bid-architect-production
☐ Copied and saved API key (starts with sk-proj- or sk-)

📝 SAVED TO NOTEPAD:
   OPENAI_API_KEY: [YOUR_OPENAI_API_KEY_HERE]
```

---

## ✅ PART 3: RESEND EMAIL (30 min)

```
☐ Created Resend account at resend.com
☐ Created API key: silent-bid-architect-production
☐ Copied and saved API key (starts with re_)
☐ Added domain to Resend
☐ Added DNS records to domain provider:
   ☐ TXT record (SPF)
   ☐ TXT record (DKIM)
   ☐ MX record
   ☐ CNAME record
☐ Waited 10-30 minutes for DNS propagation
☐ Verified domain in Resend (shows ✅)

📝 SAVED TO NOTEPAD:
   RESEND_API_KEY: _______________________________________
   FROM_EMAIL: _______________________________________
   Domain verified: ☐ YES  ☐ NO (wait longer)
```

---

## ✅ PART 4: STRIPE PAYMENTS (20 min)

```
☐ Created Stripe account at stripe.com
☐ Completed business profile verification
☐ Added bank account for payouts
☐ Created product: Silent Bid Architect - Monthly ($2000)
☐ Created payment link
☐ Copied payment link URL
☐ Got TEST secret API key (sk_test_...)
☐ Tested payment link with test card (4242 4242 4242 4242)

📝 SAVED TO NOTEPAD:
   STRIPE_SECRET_KEY: _______________________________________
   PAYMENT_LINK: _______________________________________
```

---

## ✅ PART 5: CONFIGURE APPLICATION (10 min)

```
☐ Opened .env file in Notepad
☐ Updated SUPABASE_URL with real value
☐ Updated SUPABASE_KEY with real value
☐ Updated OPENAI_API_KEY with real value
☐ Updated RESEND_API_KEY with real value
☐ Updated FROM_EMAIL with real value
☐ Updated STRIPE_SECRET_KEY with real value
☐ Saved .env file
☐ Activated virtual environment (venv\Scripts\activate)
☐ Ran: pip install -r requirements.txt
```

---

## ✅ PART 6: FIRST TEST RUN (15 min)

```
☐ Added myself as test client using Python script
☐ Verified test client created (saw "Client ID" output)
☐ Ran pipeline: python orchestrator/pipeline.py
☐ Waited for first cycle to complete (5-10 minutes)
☐ Stopped pipeline with Ctrl+C
☐ Checked my email inbox
☐ Found email: "🎯 Match Found: [Title] - Draft Attached"
☐ Downloaded and opened Word document
☐ Verified proposal looks good

✅ SYSTEM IS WORKING!

Time completed: ___________
```

---

## ✅ PART 7: SET UP AUTOMATION (10 min)

```
☐ Scheduled CSV updates (daily at 12pm):
   Method used:
   ☐ Ran setup_scheduler_12pm_IST.ps1
   ☐ Set up Task Scheduler manually
☐ Verified task appears in Task Scheduler
☐ Test ran: schedule_csv_update.bat (should complete in 30 sec)

PIPELINE AUTOMATION:
☐ For now: Running manually 2-3x per day
☐ Later: Will set up Task Scheduler after 1 week testing
```

---

## ✅ PART 8: CLIENT ONBOARDING (30 min)

```
☐ Created Google Form at forms.google.com
☐ Added all 10 questions:
   ☐ Company Name
   ☐ Contact Email
   ☐ Contact Name
   ☐ CAGE Code
   ☐ Certifications
   ☐ NAICS Codes
   ☐ Capability Statement
   ☐ Past Performance
   ☐ Key Personnel
   ☐ Labor Rates
☐ Got form link
☐ Created client_onboarding_email_template.txt
☐ Created add_client_from_form.py script
☐ Tested: python add_client_from_form.py

📝 SAVED TO NOTEPAD:
   GOOGLE_FORM_LINK: _______________________________________
```

---

## ✅ PART 9: SALES PREP (Variable time)

```
☐ Created one-page pitch document
☐ Identified 50 prospects:
   ☐ LinkedIn search
   ☐ SAM.gov entity search
   ☐ Personal network
   ☐ Other: _____________
☐ Saved prospect list to Excel/spreadsheet
☐ Created outreach email template
☐ Prepared for sales calls (script ready)
☐ Bookmarked all important URLs

READY TO SELL: ☐ YES
```

---

## ✅ FIRST CLIENT ONBOARDING

```
CLIENT NAME: _______________________________________
DATE SIGNED: _______________________________________

☐ Received payment via Stripe
☐ Sent welcome email with onboarding form
☐ Received completed onboarding form
☐ Ran: python add_client_from_form.py
☐ Added all client information
☐ Verified client in database
☐ Ran pipeline manually to test
☐ Client received first proposal email
☐ Followed up: "Did you get it? What do you think?"

FEEDBACK: _______________________________________
         _______________________________________
         _______________________________________
```

---

## 🎯 MONTHLY METRICS TRACKER

### Month: ____________

```
START OF MONTH:
Active Clients: ___
MRR: $___________

WEEKLY PROGRESS:

Week 1:
☐ New clients signed: ___
☐ Proposals sent: ___
☐ Pipeline runs: ___
☐ Anthropic costs: $___
☐ Issues/bugs: _______________

Week 2:
☐ New clients signed: ___
☐ Proposals sent: ___
☐ Pipeline runs: ___
☐ Anthropic costs: $___
☐ Issues/bugs: _______________

Week 3:
☐ New clients signed: ___
☐ Proposals sent: ___
☐ Pipeline runs: ___
☐ Anthropic costs: $___
☐ Issues/bugs: _______________

Week 4:
☐ New clients signed: ___
☐ Proposals sent: ___
☐ Pipeline runs: ___
☐ Anthropic costs: $___
☐ Issues/bugs: _______________

END OF MONTH:
Active Clients: ___
MRR: $___________
Churn: ___
Net New MRR: $___________
```

---

## 🚨 TROUBLESHOOTING CHECKLIST

### If emails not sending:
```
☐ Check Resend domain is verified
☐ Check FROM_EMAIL matches domain
☐ Check RESEND_API_KEY is correct
☐ Check Resend dashboard for error messages
☐ Try sending test email from Resend dashboard
```

### If no proposals being generated:
```
☐ Check CSV file exists at docs/ContractOpportunitiesFullCSV.csv
☐ Run: python watchtower/csv_updater.py
☐ Check pipeline.log for errors
☐ Verify client is in database with status 'trial' or 'active'
☐ Check match_threshold isn't too high (should be 70)
```

### If Anthropic API errors:
```
☐ Check API key is valid at console.anthropic.com
☐ Check credit balance (should have >$5)
☐ Check model name is: claude-sonnet-4-20250514
☐ If model not found, check docs for current model name
```

### If database connection fails:
```
☐ Check SUPABASE_URL format: https://xxx.supabase.co
☐ Check SUPABASE_KEY is the anon key (not service_role)
☐ Check Supabase project is active (not paused)
☐ Verify schema deployed (3 tables exist)
```

---

## 📞 QUICK CONTACTS

```
Supabase Support: _______________________________________
Anthropic Support: _______________________________________
Resend Support: _______________________________________
Stripe Support: _______________________________________

Your Domain Registrar: _______________________________________
Your Domain Registrar Login: _______________________________________
```

---

## 🎉 MILESTONE TRACKER

```
☐ First test proposal received
   Date: ___________

☐ First paying client signed
   Date: ___________
   Client: _______________________________________

☐ First client feedback received
   Date: ___________
   Rating: ___ / 10

☐ $6,000 MRR (3 clients)
   Date: ___________

☐ $12,000 MRR (6 clients)
   Date: ___________

☐ $18,000 MRR (9 clients) 🎯 TARGET!
   Date: ___________

☐ First client wins contract using our proposal
   Date: ___________
   Client: _______________________________________
   Contract Value: $_______________________________________
```

---

## 💰 FINANCIAL TRACKER

```
MONTHLY COSTS:
- Supabase: $0 (free tier)
- Anthropic: $_______ (actual usage)
- Resend: $0 (free tier under 3,000 emails)
- Stripe: ~$60-70 per client (3% of $2,000)
- Domain: $1/month ($12/year)
- Total: $_______

MONTHLY REVENUE:
- Active clients: ___
- MRR: $_______

PROFIT:
- Revenue: $_______
- Costs: $_______
- Net: $_______
```

---

## 🔄 WEEKLY OPERATIONS CHECKLIST

**Print this section weekly:**

### Week of: ___________

**Monday:**
```
☐ Check pipeline.log for errors from weekend
☐ Verify CSV updated successfully (check csv_updater.log)
☐ Review proposals sent last week (Supabase → sent_proposals)
☐ Follow up with any trial clients (7 days in)
```

**Tuesday:**
```
☐ Check Anthropic usage/costs for week
☐ Review any client feedback emails
☐ Update client profiles if needed
```

**Wednesday:**
```
☐ Sales outreach: Contact 10 new prospects
☐ Follow up with prospects from previous weeks
☐ Schedule calls for interested leads
```

**Thursday:**
```
☐ Review match quality (are opps relevant?)
☐ Adjust prompts if needed based on feedback
☐ Test any code changes
```

**Friday:**
```
☐ Check Stripe for successful payments
☐ Invoice any failed payments
☐ Calculate weekly metrics:
   - New clients: ___
   - Total clients: ___
   - MRR: $_______
   - Proposals sent: ___
   - Average match score: ___
☐ Plan next week's sales outreach
```

---

**Last updated:** ___________
**Next review:** ___________
