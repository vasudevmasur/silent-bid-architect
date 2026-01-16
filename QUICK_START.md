# Silent Bid Architect - Quick Start
## Daily Commands & Common Tasks

**Use this after you've completed the full setup guide**

---

## 🚀 DAILY STARTUP

```bash
# 1. Navigate to project
cd C:\Users\vasum\OneDrive\Work\silent-bid-architect4

# 2. Activate environment
venv\Scripts\activate

# 3. Run pipeline (one cycle)
python orchestrator/pipeline.py
# Press Ctrl+C after one cycle completes (5-10 minutes)
```

---

## 👥 CLIENT MANAGEMENT

### Add New Client (Manual)
```bash
python add_client_from_form.py
# Follow the prompts
```

### List All Active Clients
```bash
python -c "from vault.client_manager import ClientManager; cm = ClientManager(); clients = cm.get_active_clients(); [print(f'{c[\"company_name\"]} - {c[\"contact_email\"]}') for c in clients]"
```

### Check Client Details
```bash
python
>>> from vault.client_manager import ClientManager
>>> cm = ClientManager()
>>> client = cm.get_client_by_email("client@example.com")
>>> print(client)
```

### Update Client Subscription Status
```python
python
>>> from vault.client_manager import ClientManager
>>> cm = ClientManager()
>>> cm.update_subscription_status("client_id_here", "active")
# Options: trial, active, paused, cancelled
```

---

## 📧 CHECK PROPOSAL ACTIVITY

### See Recent Proposals Sent
```sql
-- In Supabase SQL Editor:
SELECT
  c.company_name,
  o.title,
  sp.sent_at
FROM sent_proposals sp
JOIN clients c ON sp.client_id = c.id
JOIN opportunities o ON sp.opportunity_id = o.id
ORDER BY sp.sent_at DESC
LIMIT 20;
```

### Count Proposals Sent Today
```sql
SELECT COUNT(*) as proposals_today
FROM sent_proposals
WHERE sent_at >= CURRENT_DATE;
```

### Check Match Rate
```sql
SELECT
  status,
  COUNT(*) as count
FROM opportunities
GROUP BY status;
```

---

## 📊 MONITORING

### Check Logs
```bash
# View pipeline log (last 50 lines)
tail -n 50 pipeline.log

# Or on Windows:
Get-Content pipeline.log -Tail 50

# View CSV updater log
tail -n 50 csv_updater.log
```

### Check OpenAI Costs
1. Go to: https://platform.openai.com/usage
2. View current usage
3. Check spending by day/model

### Check Resend Email Status
1. Go to: https://resend.com/emails
2. See recent sends
3. Check delivery status

### Check Stripe Revenue
1. Go to: https://dashboard.stripe.com
2. View payments
3. Check MRR

---

## 🔧 COMMON TASKS

### Update CSV Data
```bash
python watchtower/csv_updater.py
# Downloads latest from SAM.gov
# Takes 30-60 seconds
```

### Test Individual Components

**Test Database Connection:**
```bash
python vault/client_manager.py
```

**Test SAM Scraper:**
```bash
python watchtower/sam_scraper.py
```

**Test Proposal Drafter:**
```bash
python brain/drafter.py
```

**Test Email Sender:**
```bash
python dispatcher/email_sender.py
```

### Run Integration Test
```bash
python tests/integration_test.py
```

---

## 🐛 TROUBLESHOOTING

### Pipeline Stuck or Crashing?
```bash
# Check for errors in log
grep "ERROR" pipeline.log

# Or view last errors
tail -n 100 pipeline.log | grep "ERROR"
```

### No Emails Sending?
```bash
# Test Resend connection
python
>>> import resend
>>> resend.api_key = "your_key"
>>> resend.Emails.send({
...   "from": "proposals@yourdomain.com",
...   "to": "your@email.com",
...   "subject": "Test",
...   "html": "<p>Test email</p>"
... })
```

### Database Not Connecting?
```bash
# Test Supabase connection
python
>>> from supabase import create_client
>>> import os
>>> from dotenv import load_dotenv
>>> load_dotenv()
>>> supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))
>>> result = supabase.table("clients").select("*").limit(1).execute()
>>> print("Connected!" if result.data else "Failed")
```

### OpenAI API Failing?
```bash
# Test OpenAI API
python
>>> from openai import OpenAI
>>> import os
>>> from dotenv import load_dotenv
>>> load_dotenv()
>>> client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
>>> response = client.chat.completions.create(
...   model="gpt-4o",
...   max_tokens=100,
...   messages=[{"role": "user", "content": "Say hello"}]
... )
>>> print(response.choices[0].message.content)
```

---

## 📱 WHEN YOU GET A NEW CLIENT

**Step-by-step workflow:**

1. **They pay via Stripe**
   - You get notification email
   - Check Stripe dashboard to confirm

2. **Send welcome email**
   ```
   Use: client_onboarding_email_template.txt
   Include: Google Form link
   ```

3. **Wait for form response**
   - Check Google Forms responses
   - Usually same day

4. **Add to database**
   ```bash
   python add_client_from_form.py
   # Copy/paste their form responses
   ```

5. **Verify added**
   ```bash
   python -c "from vault.client_manager import ClientManager; cm = ClientManager(); clients = cm.get_active_clients(); print([c['company_name'] for c in clients])"
   ```

6. **Test run**
   ```bash
   python orchestrator/pipeline.py
   # Let one cycle run
   # Ctrl+C to stop
   ```

7. **Confirm with client**
   - Email: "You should receive your first proposals within 24 hours"
   - Follow up next day: "Did you get any?"

---

## 📈 WEEKLY REVIEW

**Every Monday morning:**

```sql
-- In Supabase, run these queries:

-- 1. Clients added this week
SELECT company_name, created_at
FROM clients
WHERE created_at >= CURRENT_DATE - INTERVAL '7 days'
ORDER BY created_at DESC;

-- 2. Proposals sent this week
SELECT COUNT(*) as proposals_this_week
FROM sent_proposals
WHERE sent_at >= CURRENT_DATE - INTERVAL '7 days';

-- 3. Match quality (average score)
SELECT AVG(match_score) as avg_match_score
FROM opportunities
WHERE status = 'matched'
AND matched_at >= CURRENT_DATE - INTERVAL '7 days';

-- 4. Top performing opportunities (most matched)
SELECT
  title,
  COUNT(*) as times_matched
FROM opportunities
WHERE status IN ('matched', 'drafted', 'sent')
GROUP BY title
ORDER BY times_matched DESC
LIMIT 10;
```

**Also check:**
- OpenAI costs for the week
- Any client feedback emails
- Pipeline errors in logs
- Stripe payments processed

---

## 💡 OPTIMIZATION TIPS

### If OpenAI Costs Too High
```python
# Reduce max_tokens in brain/ files
# Edit brain/drafter.py, brain/analyzer.py, brain/matcher.py
# Change max_tokens=4000 to max_tokens=2000

# Or switch to a cheaper model
# Edit all brain/*.py files
# Change model="gpt-4o" to model="gpt-4o-mini"
```

### If Getting Too Many Low-Quality Matches
```python
# Increase match threshold
# Edit orchestrator/pipeline.py
# Change: run_matching(match_threshold=70)
# To: run_matching(match_threshold=80)
```

### If Client Getting Too Many Proposals
```sql
-- Update their daily limit
UPDATE clients
SET max_proposals_per_day = 2  -- default is 3
WHERE contact_email = 'client@example.com';
```

### If Proposals Too Generic
```python
# Improve client profile - add more detail
# Run:
python
>>> from vault.client_manager import ClientManager
>>> cm = ClientManager()
>>> client = cm.get_client_by_email("client@example.com")
>>> cm.update_client(client['id'], {
...   'capability_statement': 'Much longer, more detailed statement...',
...   'past_performance': 'More specific contract details...'
... })
```

---

## 🔗 IMPORTANT URLS

```
Supabase Dashboard: https://app.supabase.com
OpenAI Platform: https://platform.openai.com
Resend Dashboard: https://resend.com/dashboard
Stripe Dashboard: https://dashboard.stripe.com

Your Payment Link: (add from setup)
Your Onboarding Form: (add from setup)
```

---

## 📞 QUICK REFERENCE

### Project Structure
```
silent-bid-architect4/
├── watchtower/          # Data ingestion (SAM.gov)
├── vault/               # Database (Supabase)
├── brain/               # AI analysis (OpenAI GPT-4)
├── dispatcher/          # Email delivery (Resend)
├── orchestrator/        # Pipeline coordination
├── tests/               # Testing
├── docs/                # Documentation
├── outputs/             # Generated proposals
├── .env                 # API keys (NEVER COMMIT)
└── pipeline.log         # Runtime logs
```

### Status Flow
```
Opportunities: pending → analyzed → matched → drafted → sent
                    ↓
                 no_go
```

### Environment Variables
```env
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=eyJhbGc...
OPENAI_API_KEY=sk-proj-... (or sk-...)
RESEND_API_KEY=re_...
FROM_EMAIL=proposals@yourdomain.com
STRIPE_SECRET_KEY=sk_test_... (or sk_live_...)
```

---

## 🚨 EMERGENCY CONTACTS

**System Down?**
1. Check logs: `pipeline.log`
2. Check API status pages:
   - Supabase: https://status.supabase.com
   - OpenAI: https://status.openai.com
   - Resend: https://resend.com/status
   - Stripe: https://status.stripe.com

**Data Loss?**
- Supabase has automatic backups
- Go to: Project Settings → Backups
- Restore from backup

**API Key Compromised?**
1. Revoke immediately in respective dashboard
2. Generate new key
3. Update `.env` file
4. Restart pipeline

---

## ✅ DAILY CHECKLIST

**Print this and check off each day:**

```
Morning:
☐ Check pipeline.log for overnight errors
☐ Verify CSV updated (if scheduled)
☐ Check OpenAI usage/credits
☐ Review any client emails

Afternoon:
☐ Run pipeline manually (if not scheduled)
☐ Check sent_proposals table
☐ Respond to client feedback

Evening:
☐ Check Stripe for new payments
☐ Send onboarding emails to new clients
☐ Update any client profiles if needed
```

---

**Last Updated:** [Add date when you complete setup]

**Questions?** Review:
- Full guide: `docs/PRODUCTION_SETUP_GUIDE.md`
- Checklist: `docs/LAUNCH_CHECKLIST.md`
- Documentation: `docs/` folder
- Code docs: `CLAUDE.md`
