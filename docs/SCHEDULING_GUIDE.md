# SAM.gov CSV Auto-Update - Scheduling Guide

## Overview

The CSV updater automatically downloads the latest Contract Opportunities data from SAM.gov and merges it with your local CSV file, adding only new opportunities.

**Features:**
- ✅ Automatic download from SAM.gov
- ✅ Deduplication (only adds new opportunities)
- ✅ Backup creation before updates
- ✅ Detailed logging
- ✅ Error handling and retry logic

---

## Quick Start

### Windows (Recommended)

**Option 1: PowerShell Automatic Setup**

1. Open PowerShell as Administrator
2. Navigate to project directory:
   ```powershell
   cd "C:\Users\vasum\OneDrive\Work\silent-bid-architect4"
   ```
3. Run setup script:
   ```powershell
   .\setup_windows_scheduler.ps1
   ```

This creates a daily task that runs at 2:00 AM.

**Option 2: Custom Schedule**

```powershell
# Daily at 3:00 AM
.\setup_windows_scheduler.ps1 -Schedule "Daily" -Time "03:00"

# Weekly on Monday at 1:00 AM
.\setup_windows_scheduler.ps1 -Schedule "Weekly" -Time "01:00"

# Every 6 hours starting at midnight
.\setup_windows_scheduler.ps1 -Schedule "Custom" -Time "00:00"
```

**Option 3: Manual Task Scheduler Setup**

1. Open Task Scheduler (`taskschd.msc`)
2. Create Basic Task
3. Name: `SAM_CSV_Updater`
4. Trigger: Daily at 2:00 AM
5. Action: Start a program
6. Program: `C:\Users\vasum\OneDrive\Work\silent-bid-architect4\schedule_csv_update.bat`
7. Finish

---

### Linux/Mac (Cron)

1. Make script executable:
   ```bash
   chmod +x schedule_csv_update.sh
   ```

2. Edit crontab:
   ```bash
   crontab -e
   ```

3. Add one of these lines:

   **Daily at 2:00 AM:**
   ```
   0 2 * * * /path/to/silent-bid-architect4/schedule_csv_update.sh >> /path/to/silent-bid-architect4/csv_updater.log 2>&1
   ```

   **Every 6 hours:**
   ```
   0 */6 * * * /path/to/silent-bid-architect4/schedule_csv_update.sh >> /path/to/silent-bid-architect4/csv_updater.log 2>&1
   ```

   **Weekly on Monday at 1:00 AM:**
   ```
   0 1 * * 1 /path/to/silent-bid-architect4/schedule_csv_update.sh >> /path/to/silent-bid-architect4/csv_updater.log 2>&1
   ```

---

## Manual Testing

Test the updater before scheduling:

```bash
# Windows
python watchtower\csv_updater.py

# Linux/Mac
python3 watchtower/csv_updater.py
```

Expected output:
```
================================================================================
SAM.GOV CSV UPDATE STARTED
================================================================================
Start time: 2024-12-10 23:45:00

================================================================================
Starting SAM.gov CSV download...
================================================================================
Downloading from: https://sam.gov/data-services/Contract%20Opportunities/datagov?privacy=Public
This may take several minutes for large files...
Download size: 150.00 MB
Progress: 10.0% (15.0 MB)
Progress: 20.0% (30.0 MB)
...
✓ Download complete: temp/sam_download_20241210_234500.csv

================================================================================
Merging downloaded CSV with local file...
================================================================================
[1] Loading downloaded CSV...
  Loaded 70,000 records
  Unique Notice IDs: 68,500

[2] Loading existing local CSV...
  Loaded 66,824 records
  Unique Notice IDs: 65,200

[3] Identifying new records...
  New records found: 3,300
  Duplicates skipped: 66,700

[4] Creating backup of local CSV...
  ✓ Backup created: backups/ContractOpportunities_backup_20241210_234530.csv

[5] Writing merged CSV...
  ✓ Merged CSV written: docs/ContractOpportunitiesFullCSV.csv
  Final record count: 70,124

Cleaning up temporary files...
  Deleted: temp/sam_download_20241210_234500.csv

================================================================================
UPDATE COMPLETE
================================================================================
Duration: 145.3 seconds

Statistics:
  Downloaded records: 70,000
  Existing local records: 66,824
  New records added: 3,300
  Duplicates skipped: 66,700
  Final total: 70,124

✓ SUCCESS: Added 3,300 new opportunities!
================================================================================
```

---

## How It Works

### Process Flow

```
┌─────────────────────────────────────────┐
│  1. Download Latest CSV from SAM.gov   │
│     (150+ MB file)                      │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  2. Load Downloaded CSV                 │
│     - Parse all records                 │
│     - Extract Notice IDs                │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  3. Load Existing Local CSV             │
│     (if exists)                          │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  4. Compare & Identify New Records      │
│     - Match by Notice ID                │
│     - Only add new opportunities        │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  5. Create Backup (if updates exist)    │
│     backups/ContractOpportunities_      │
│     backup_YYYYMMDD_HHMMSS.csv          │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  6. Write Merged CSV                    │
│     - Existing + New records            │
│     - Sorted by date (optional)         │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  7. Cleanup Temporary Files             │
│     - Delete downloaded temp file       │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  8. Log Statistics                      │
│     - Records added                     │
│     - Duplicates skipped                │
│     - Final total                       │
└─────────────────────────────────────────┘
```

### Deduplication Logic

Uses `NoticeId` field as unique identifier:
- Each opportunity has a unique Notice ID
- Updater maintains set of existing Notice IDs
- Only opportunities with new IDs are added
- Prevents duplicate entries

### Backup Strategy

Before modifying local CSV:
1. Creates timestamped backup in `backups/` directory
2. Format: `ContractOpportunities_backup_YYYYMMDD_HHMMSS.csv`
3. Keeps all backups (manual cleanup recommended monthly)

---

## Monitoring & Logs

### Log File

Location: `csv_updater.log`

Contents:
- Download progress
- Merge statistics
- Errors and warnings
- Timestamp for each run

**View recent logs:**
```bash
# Windows
type csv_updater.log | more

# Linux/Mac
tail -100 csv_updater.log
```

### Check Last Run

**Windows PowerShell:**
```powershell
Get-ScheduledTaskInfo -TaskName "SAM_CSV_Updater" | Select-Object LastRunTime, LastTaskResult
```

**Linux/Mac:**
```bash
grep "UPDATE COMPLETE" csv_updater.log | tail -1
```

---

## Troubleshooting

### Issue: Download fails with timeout

**Cause:** SAM.gov server slow or network issues

**Solution:**
1. Check internet connection
2. Try manual download: https://sam.gov/data-services/Contract%20Opportunities/datagov?privacy=Public
3. Increase timeout in `csv_updater.py` (line with `timeout=300`)

---

### Issue: No new records added

**Cause:** SAM.gov CSV hasn't been updated since last run

**Solution:**
- This is normal! SAM.gov updates their export periodically (not continuously)
- Recommended: Run daily or weekly to catch updates
- Log will show: "SUCCESS: CSV is up to date (no new records)"

---

### Issue: Task doesn't run automatically (Windows)

**Solutions:**

1. **Check Task Scheduler:**
   - Open Task Scheduler
   - Find "SAM_CSV_Updater"
   - Check "Last Run Result" (should be 0x0 for success)

2. **Check Task Settings:**
   - Right-click task → Properties
   - "Conditions" tab: Uncheck "Start only if on AC power"
   - "Settings" tab: Check "Run task as soon as possible after scheduled start is missed"

3. **Test Manually:**
   ```powershell
   Start-ScheduledTask -TaskName "SAM_CSV_Updater"
   ```

4. **Check Logs:**
   - Review `csv_updater.log` for error messages

---

### Issue: Permission denied

**Cause:** Script doesn't have write access to files

**Solution:**
```bash
# Windows - Run PowerShell as Administrator
# Linux/Mac - Add write permissions
chmod +w docs/ContractOpportunitiesFullCSV.csv
```

---

## Advanced Configuration

### Change Update Frequency

**Windows:**
```powershell
# Remove existing task
Unregister-ScheduledTask -TaskName "SAM_CSV_Updater"

# Create new with different schedule
.\setup_windows_scheduler.ps1 -Schedule "Daily" -Time "04:00"
```

**Linux/Mac:**
Edit crontab schedule:
```
# Every 12 hours
0 */12 * * * /path/to/schedule_csv_update.sh

# Twice weekly (Monday & Thursday)
0 2 * * 1,4 /path/to/schedule_csv_update.sh
```

### Email Notifications (Optional)

Add to end of batch file (Windows):
```batch
REM Send email notification
powershell -Command "Send-MailMessage -To 'you@example.com' -From 'scheduler@yourcompany.com' -Subject 'CSV Update Complete' -Body 'Check csv_updater.log for details' -SmtpServer 'smtp.yourcompany.com'"
```

---

## Recommended Schedules

| Use Case | Recommended Schedule | Rationale |
|----------|---------------------|-----------|
| Active bidding | Daily at 2:00 AM | Catch new opportunities quickly |
| Monitoring only | Weekly on Monday | Sufficient for tracking trends |
| High volume | Every 6 hours | Maximum currency with SAM.gov |
| Development/testing | Manual runs | Control when updates occur |

---

## File Locations

```
silent-bid-architect4/
├── watchtower/
│   └── csv_updater.py          # Main updater script
├── docs/
│   └── ContractOpportunitiesFullCSV.csv  # Local CSV (updated)
├── backups/                     # Timestamped backups
│   └── ContractOpportunities_backup_*.csv
├── temp/                        # Temporary download files (auto-cleaned)
├── csv_updater.log             # Activity log
├── schedule_csv_update.bat     # Windows scheduler script
├── schedule_csv_update.sh      # Linux/Mac cron script
└── setup_windows_scheduler.ps1 # Windows automatic setup
```

---

## Best Practices

1. **Monitor logs weekly** to ensure updates are running
2. **Keep backups** for at least 30 days before cleanup
3. **Test manually** after initial setup
4. **Schedule during off-hours** (2-4 AM) to avoid conflicts
5. **Check disk space** - CSV can grow to 200+ MB

---

## FAQ

**Q: How large is the download?**
A: Typically 100-200 MB depending on SAM.gov data volume

**Q: How long does it take?**
A: 2-5 minutes for download + merge on typical broadband

**Q: Will it overwrite my local data?**
A: No - it only adds new records, never removes existing ones

**Q: Can I run it manually?**
A: Yes - just run: `python watchtower/csv_updater.py`

**Q: What if SAM.gov is down?**
A: Update will fail gracefully and retry on next scheduled run

**Q: How do I disable automatic updates?**
A: Windows: Disable task in Task Scheduler
   Linux/Mac: Comment out cron entry with `#`

---

## Support

For issues:
1. Check `csv_updater.log` for error messages
2. Test manual run: `python watchtower/csv_updater.py`
3. Verify SAM.gov URL is accessible in browser
4. Check Python and dependencies are installed

---

**Last Updated:** 2024-12-10
