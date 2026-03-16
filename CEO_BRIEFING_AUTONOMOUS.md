# CEO Briefing - Autonomous Setup Guide

## Overview
The CEO Briefing system is now fully autonomous and can run on a schedule without manual intervention.

## Components

1. **generate_briefing.py** - Standalone briefing generator
2. **schedule_ceo.py** - Automatic scheduler (Sunday 8 PM PKT)
3. **audit_logic.py** - Financial analysis engine
4. **generate-ceo-briefing skill** - Claude integration

## Quick Setup (5 minutes)

### 1. Install Dependencies
```bash
pip install schedule pytz frontmatter
```

### 2. Test Manual Generation
```bash
python generate_briefing.py
```

Expected output:
- Briefing created in /Briefings/
- Cost optimization files in /Pending_Approval/ (if applicable)
- Logs in /Logs/

### 3. Start Scheduler
```bash
# Test it first
python schedule_ceo.py --test

# Run scheduler (keeps running)
python schedule_ceo.py
```

### 4. Run in Background

**Windows:**
```bash
start /B python schedule_ceo.py
```

**Linux/Mac:**
```bash
nohup python schedule_ceo.py &
```

## Schedule

**Primary:** Sunday 8:00 PM PKT
**Backup:** Monday 6:00 AM PKT

## What It Does Automatically

### Data Collection
- ✓ Scans /Done for completed tasks (past 7 days)
- ✓ Reads Business_Goals.md for objectives
- ✓ Parses /Accounting/Current_Month.md or CSV files
- ✓ Checks /Plans for bottlenecks (>7 days pending)

### Financial Analysis
- ✓ Calculates revenue (sum of positive transactions)
- ✓ Detects subscriptions (recurring charges)
- ✓ Identifies cost leaks (duplicate/unused subscriptions)
- ✓ Quantifies potential savings

### Proactive Actions
- ✓ Creates approval files for cost optimizations
- ✓ Flags high-priority bottlenecks
- ✓ Generates actionable recommendations
- ✓ Links tasks to business goals

### Output
- ✓ Comprehensive briefing in /Briefings/
- ✓ Cost optimization approvals in /Pending_Approval/
- ✓ Activity logs in /Logs/

## Manual Trigger

### Via Python
```bash
python generate_briefing.py
```

### Via Claude
```
"Use generate-ceo-briefing skill"
```

## Monitoring

### Check Scheduler Status
```bash
# View logs
tail -f Logs/ceo_briefing_scheduler.log

# Check if running (Windows)
tasklist | findstr python

# Check if running (Linux/Mac)
ps aux | grep schedule_ceo
```

### View Generated Briefings
```bash
ls -lt Briefings/
```

### Check Approval Files
```bash
ls -lt Pending_Approval/COST_OPTIMIZATION_*
```

## Customization

### Change Schedule
Edit `schedule_ceo.py`:
```python
# Change from Sunday 8 PM to Friday 6 PM
schedule.every().friday.at("18:00").do(generate_briefing_job)
```

### Adjust Analysis Period
Edit `generate_briefing.py`:
```python
# Change from 7 days to 14 days
completed_tasks = scan_completed_tasks(14)
```

### Add Custom Metrics
Edit `generate_briefing.py` to add your own analysis functions.

## Troubleshooting

### "No financial data available"
- Add bank CSV to /Accounting/
- Or populate /Accounting/Current_Month.md
- Format: `date: description: $amount`

### "No completed tasks"
- Ensure tasks are moved to /Done after completion
- Check file timestamps (must be within past 7 days)

### Scheduler not running
- Check logs: `Logs/ceo_briefing_scheduler.log`
- Verify Python process is running
- Test manually: `python schedule_ceo.py --test`

### Briefing generation fails
- Run manually to see errors: `python generate_briefing.py`
- Check dependencies: `pip list | grep -E "schedule|pytz|frontmatter"`
- Verify file permissions on /Briefings directory

## Production Deployment

### Windows Service
Use NSSM (Non-Sucking Service Manager):
```bash
nssm install CEOBriefing "C:\Python\python.exe" "C:\path\to\schedule_ceo.py"
nssm start CEOBriefing
```

### Linux Systemd
Create `/etc/systemd/system/ceo-briefing.service`:
```ini
[Unit]
Description=CEO Briefing Scheduler
After=network.target

[Service]
Type=simple
User=youruser
WorkingDirectory=/path/to/vault
ExecStart=/usr/bin/python3 schedule_ceo.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable ceo-briefing
sudo systemctl start ceo-briefing
```

### Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "schedule_ceo.py"]
```

## Integration with Other Systems

### Email Delivery
Add to `generate_briefing.py`:
```python
# After generating briefing
send_email(
    to="ceo@company.com",
    subject=f"CEO Briefing - {briefing_date}",
    body=content
)
```

### Slack Notification
```python
import requests
requests.post(
    "https://hooks.slack.com/services/YOUR/WEBHOOK/URL",
    json={"text": f"📊 CEO Briefing generated: {briefing_file}"}
)
```

### Dashboard Integration
Expose briefing data via API for real-time dashboard display.

## Success Metrics

The autonomous system is working correctly if:
- ✅ Briefings generated every Sunday/Monday
- ✅ Financial data analyzed (when available)
- ✅ Cost optimizations identified and approved
- ✅ Bottlenecks flagged and resolved
- ✅ Task completion velocity tracked
- ✅ Business goals progress measured

## Next Steps

1. **Week 1:** Run manually, verify output quality
2. **Week 2:** Enable scheduler, monitor logs
3. **Week 3:** Review and approve cost optimizations
4. **Week 4:** Measure impact (time saved, costs reduced)

---

**Status:** Fully Autonomous ✅
**Maintenance:** Review logs weekly, update goals monthly
**Support:** Check logs in /Logs/ for any issues
