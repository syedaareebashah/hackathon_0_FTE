# Gold Tier Quick Reference Guide

**One-page cheat sheet for the AI Employee Vault**

---

## 🚀 Quick Start Commands

```bash
# Check system status
python check_status.py

# Start orchestrator
python orchestrator.py

# Stop orchestrator
Ctrl+C  # or use stop_orchestrator.sh/.bat

# Test file processing
echo "Test" > Inbox/test.txt

# View Dashboard
cat Dashboard.md

# View today's audit log
cat Logs/$(date +%Y-%m-%d)_audit.json | jq '.'

# Get audit summary
python -c "from audit_log import get_today_summary; import json; print(json.dumps(get_today_summary(), indent=2))"

# Check stuck tasks
python -c "from audit_log import get_stuck_tasks; import json; print(json.dumps(get_stuck_tasks(), indent=2))"
```

---

## 📁 Folder Structure

| Folder | Purpose | Action |
|--------|---------|--------|
| **Inbox/** | Drop files here | Auto-processed instantly |
| **Needs_Action/** | Processing queue | Auto-processed by orchestrator |
| **Pending_Approval/** | Awaiting review | Move to Approved/ or Rejected/ |
| **Approved/** | Ready to execute | Auto-executed by orchestrator |
| **Rejected/** | Cancelled items | Archive only |
| **Done/** | Completed tasks | Archive with full history |
| **Logs/** | Audit logs | JSON + text logs |
| **Briefings/** | CEO briefings | Weekly summaries |

---

## 🎯 File Type Routing

| File Pattern | Skill Triggered | Purpose |
|--------------|----------------|---------|
| EMAIL_*.md | triage-email | Process email, draft reply |
| WHATSAPP_*.md | process-whatsapp-message | Process WhatsApp, draft reply |
| FILE_*.md | process-needs-action | Generic file processing |
| LINKEDIN_*.md | post-linkedin | LinkedIn content generation |

---

## 🔧 Configuration Files

| File | Purpose | Location |
|------|---------|----------|
| .env | Credentials | Root (create from .env.example) |
| .claude.json | MCP servers | Root |
| requirements.txt | Python deps | Root |
| package.json | Node deps | mcp/*/package.json |

---

## 🛠️ Troubleshooting

### Orchestrator won't start
```bash
python --version  # Check 3.12+
pip install -r requirements.txt
cat Logs/$(date +%Y-%m-%d)_orchestrator.log
```

### Watcher crashed
```bash
ps aux | grep watcher  # Check running
tail -f Logs/$(date +%Y-%m-%d)_orchestrator.log  # Watch auto-restart
```

### Skills not executing
```bash
python ralph_loop.py --help  # Verify Ralph loop
claude --version  # Check Claude CLI
ls -la .claude/skills/  # Verify skills
```

### No files in Needs_Action
```bash
# Test manually
echo "Test" > Inbox/test.txt
# Check watchers
ps aux | grep watcher
```

---

## 📊 Monitoring Commands

```bash
# Watch Dashboard (updates every 5 min)
watch -n 5 cat Dashboard.md

# Tail orchestrator logs
tail -f Logs/$(date +%Y-%m-%d)_orchestrator.log

# Tail audit logs
tail -f Logs/$(date +%Y-%m-%d)_audit.json

# Count pending approvals
ls -1 Pending_Approval/*.md | wc -l

# Count completed today
ls -1 Done/*.md | wc -l
```

---

## 🧪 Testing Commands

```bash
# System status
python check_status.py

# Integration tests
python test_integration.py

# Test CEO briefing
python ralph_loop.py "Use generate-ceo-briefing skill" \
  --completion-promise "CEO_BRIEFING_COMPLETE" \
  --max-iterations 5

# Test social media (DRY_RUN)
python ralph_loop.py "Use post-linkedin skill" \
  --completion-promise "LINKEDIN_POST_COMPLETE" \
  --max-iterations 3

# Test audit logging
python audit_log.py
```

---

## 🔄 Approval Workflow

```bash
# 1. Review pending item
cat Pending_Approval/EMAIL_REPLY_*.md

# 2. Approve (move to Approved/)
mv Pending_Approval/EMAIL_REPLY_*.md Approved/

# 3. Or reject (move to Rejected/)
mv Pending_Approval/EMAIL_REPLY_*.md Rejected/

# 4. Watch execution
tail -f Logs/$(date +%Y-%m-%d)_orchestrator.log

# 5. Verify completion
ls -la Done/
```

---

## 📈 Performance Metrics

| Metric | Value |
|--------|-------|
| Email detection | ~2 minutes |
| WhatsApp detection | ~30 seconds |
| File drop detection | <1 second |
| Skill execution | 10-60 seconds |
| End-to-end | 2-5 minutes |
| RAM usage | ~300 MB |
| CPU usage | <10% |

---

## 🚨 Error Recovery

| Issue | Auto-Recovery | Manual Action |
|-------|---------------|---------------|
| Watcher crash | 3 retries, 60s delay | Check logs after 3 failures |
| Skill timeout | Logged, file stays in queue | Review logs, retry manually |
| MCP failure | Graceful degradation | Check MCP logs, restart |
| Stuck task (>30 min) | Alert logged | Review Pending_Approval/ |

---

## 📚 Documentation Quick Links

| Document | Purpose | Size |
|----------|---------|------|
| [README.md](README.md) | Overview & quick start | 5KB |
| [ARCHITECTURE.md](ARCHITECTURE.md) | System architecture | 25KB |
| [LESSONS_LEARNED.md](LESSONS_LEARNED.md) | Implementation challenges | 15KB |
| [DEMO_FLOW.md](DEMO_FLOW.md) | Demo script | 12KB |
| [SUBMISSION.md](SUBMISSION.md) | Submission guide | 10KB |
| [GOLD_TIER_FINAL.md](GOLD_TIER_FINAL.md) | Completion summary | 8KB |

---

## 🎯 Key Features

- ✅ **90% automation** - Minimal human intervention
- ✅ **3 domains** - Personal, Business, Social
- ✅ **5 MCP servers** - Email, LinkedIn, WhatsApp, FB/IG, Twitter
- ✅ **15+ skills** - Processing, generation, execution
- ✅ **Error recovery** - 3-tier strategy with auto-restart
- ✅ **Audit logging** - Complete JSON-based trail
- ✅ **Production-ready** - Tested and documented

---

## 🔐 Security Checklist

- [ ] Credentials in .env (never commit)
- [ ] DRY_RUN=true for testing
- [ ] Review all approvals before moving to Approved/
- [ ] Check audit logs regularly
- [ ] Backup Done/ folder weekly
- [ ] Rotate logs monthly

---

## 📞 Support

- **GitHub Issues:** [Your GitHub URL]
- **Documentation:** See docs/ folder
- **Logs:** Logs/YYYY-MM-DD_*.log
- **Audit:** Logs/YYYY-MM-DD_audit.json

---

**Version:** Gold Tier 1.0
**Last Updated:** 2026-03-16
**Status:** Production Ready ✅

**Print this page for quick reference!**
