# Gold Tier Architecture Documentation

## System Overview

The AI Employee Vault is a fully autonomous, cross-domain AI assistant that manages personal and business tasks with minimal human intervention.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         GOLD TIER AI EMPLOYEE VAULT                          │
│                         Autonomous Cross-Domain System                       │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                    ┌─────────────────┴─────────────────┐
                    │   ORCHESTRATOR (orchestrator.py)   │
                    │   Central Coordination Hub         │
                    │   - Watcher Management             │
                    │   - Skill Dispatch                 │
                    │   - Health Monitoring              │
                    │   - Scheduling                     │
                    └─────────────────┬─────────────────┘
                                      │
        ┌─────────────────────────────┼─────────────────────────────┐
        │                             │                             │
        ▼                             ▼                             ▼
┌───────────────┐            ┌───────────────┐            ┌───────────────┐
│   WATCHERS    │            │  FILE QUEUE   │            │  SCHEDULERS   │
│               │            │               │            │               │
│ • Gmail       │───────────▶│ Needs_Action/ │◀───────────│ • CEO Brief   │
│   (2 min)     │            │               │            │   (Sun 8PM)   │
│               │            │  Event-based  │            │               │
│ • WhatsApp    │───────────▶│  processing   │            │ • Social      │
│   (30 sec)    │            │  queue        │            │   (Mon/Wed/   │
│               │            │               │            │    Fri)       │
│ • Filesystem  │───────────▶│               │            │               │
│   (realtime)  │            │               │            │ • Dashboard   │
│               │            │               │            │   (5 min)     │
└───────────────┘            └───────┬───────┘            └───────────────┘
                                     │
                                     ▼
                          ┌──────────────────┐
                          │  SKILL DISPATCH  │
                          │                  │
                          │ File Type Router │
                          │                  │
                          │ EMAIL_*.md    ──▶│ triage-email
                          │ WHATSAPP_*.md ──▶│ process-whatsapp-message
                          │ FILE_*.md     ──▶│ process-needs-action
                          │ LINKEDIN_*.md ──▶│ post-linkedin
                          └──────────┬───────┘
                                     │
                                     ▼
                          ┌──────────────────┐
                          │  RALPH WIGGUM    │
                          │  LOOP            │
                          │                  │
                          │ Autonomous       │
                          │ multi-step       │
                          │ execution with   │
                          │ self-correction  │
                          │                  │
                          │ Max 7 iterations │
                          │ State persistence│
                          └──────────┬───────┘
                                     │
                ┌────────────────────┼────────────────────┐
                │                    │                    │
                ▼                    ▼                    ▼
        ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
        │   PERSONAL   │    │   BUSINESS   │    │   SOCIAL     │
        │   DOMAIN     │    │   DOMAIN     │    │   DOMAIN     │
        │              │    │              │    │              │
        │ • Email      │    │ • LinkedIn   │    │ • Facebook   │
        │ • WhatsApp   │    │ • CEO Brief  │    │ • Instagram  │
        │ • Files      │    │ • Accounting │    │ • Twitter/X  │
        │              │    │ • Invoices   │    │              │
        └──────┬───────┘    └──────┬───────┘    └──────┬───────┘
               │                   │                   │
               └───────────────────┼───────────────────┘
                                   │
                                   ▼
                        ┌──────────────────┐
                        │  APPROVAL LAYER  │
                        │  (HITL)          │
                        │                  │
                        │ Pending_Approval/│
                        │       ↓          │
                        │ Human Review     │
                        │       ↓          │
                        │ Approved/        │
                        └──────────┬───────┘
                                   │
                ┌──────────────────┼──────────────────┐
                │                  │                  │
                ▼                  ▼                  ▼
        ┌──────────────┐   ┌──────────────┐   ┌──────────────┐
        │  MCP SERVERS │   │  EXECUTION   │   │  AUDIT LOG   │
        │              │   │              │   │              │
        │ • Email      │   │ • Send Email │   │ JSON logs    │
        │ • LinkedIn   │   │ • Post Social│   │ All actions  │
        │ • WhatsApp   │   │ • Send Msg   │   │ Timestamps   │
        │ • FB/IG      │   │ • Create Doc │   │ Results      │
        │ • Twitter    │   │              │   │ Errors       │
        └──────────────┘   └──────┬───────┘   └──────────────┘
                                  │
                                  ▼
                           ┌──────────────┐
                           │     DONE     │
                           │   (Archive)  │
                           │              │
                           │ Completed    │
                           │ tasks with   │
                           │ full audit   │
                           │ trail        │
                           └──────────────┘
```

## Component Details

### 1. Orchestrator (orchestrator.py)
**Purpose:** Central coordination hub for all AI Employee operations

**Responsibilities:**
- Start and monitor all watcher processes
- Detect new files in Needs_Action queue
- Route files to appropriate skills
- Schedule recurring tasks (CEO briefing, social posts)
- Health monitoring with auto-restart
- Audit logging integration

**Key Features:**
- Retry logic (3 attempts with 60s delay)
- Graceful degradation (continues if one watcher fails)
- Alert generation for stuck watchers
- Dashboard updates every 5 minutes
- Stuck task detection (30-minute threshold)

### 2. Watchers
**Purpose:** Monitor external systems and create actionable items

#### Gmail Watcher (gmail_watcher.py)
- Polls Gmail API every 2 minutes
- Filters important/urgent emails
- Creates EMAIL_*.md files in Needs_Action
- OAuth2 authentication with token refresh

#### WhatsApp Watcher (whatsapp_watcher.py)
- Polls WhatsApp Web every 30 seconds
- Detects unread messages with keywords
- Creates WHATSAPP_*.md files in Needs_Action
- Playwright browser automation

#### Filesystem Watcher (filesystem_watcher.py)
- Real-time monitoring of Inbox folder
- Instant detection (<1 second)
- Creates FILE_*.md files in Needs_Action
- Watchdog library for file events

### 3. Ralph Wiggum Loop (ralph_loop.py)
**Purpose:** Autonomous multi-step task execution with self-correction

**Features:**
- Executes skills autonomously until completion
- Detects completion via promise tags or file monitoring
- State persistence for resume capability
- Maximum 7 iterations before escalation
- Timeout protection (5 minutes per iteration)

**Workflow:**
1. Execute skill with Claude CLI
2. Check for completion signal
3. If incomplete, re-inject prompt with context
4. Repeat until complete or max iterations
5. Save state for manual intervention if needed

### 4. Skills (Agent_Skills/)
**Purpose:** Specialized capabilities for specific tasks

**Personal Domain:**
- `triage-email` - Process and draft email replies
- `process-whatsapp-message` - Handle WhatsApp messages
- `process-needs-action` - Generic file processing

**Business Domain:**
- `generate-ceo-briefing` - Weekly executive summary
- `post-linkedin` - LinkedIn content generation

**Social Domain:**
- `post-facebook` - Facebook post generation
- `post-instagram` - Instagram post with images
- `post-twitter` - Twitter/X post (280 char)
- `generate-social-summary` - Weekly analytics

**Execution Skills:**
- `send-approved-email` - Execute approved emails
- `send-approved-whatsapp` - Send WhatsApp messages
- `send-approved-linkedin-post` - Post to LinkedIn
- `send-approved-facebook-post` - Post to Facebook
- `send-approved-instagram-post` - Post to Instagram
- `send-approved-twitter-post` - Post to Twitter/X

### 5. MCP Servers
**Purpose:** Provide authenticated access to external services

#### Email MCP (mcp/email/)
- Gmail API integration
- Draft and send emails
- OAuth2 authentication

#### LinkedIn MCP (mcp/browser-linkedin/)
- Browser automation with Playwright
- Session persistence
- DRY_RUN mode

#### WhatsApp MCP (mcp/whatsapp-mcp/)
- WhatsApp Web automation
- Message sending
- Chat detection

#### Facebook/Instagram MCP (mcp/browser-fb-ig/)
- Unified FB/IG posting
- Image upload support
- Shared session

#### Twitter MCP (mcp/browser-twitter/)
- Twitter/X posting
- 280 character validation
- Media upload

### 6. Audit Logging (audit_log.py)
**Purpose:** Comprehensive tracking of all system actions

**Features:**
- Structured JSON logging
- Action type classification
- Approval status tracking
- Performance metrics (duration_ms)
- Error tracking with stack traces
- Daily log rotation
- Stuck task detection

**Log Entry Structure:**
```json
{
  "timestamp": "2026-03-16T14:30:00",
  "action_type": "email|whatsapp|skill|social|business|watcher",
  "action_name": "specific_action",
  "result": "success|failure|pending|timeout",
  "approval_status": "approved|pending|rejected|not_required",
  "duration_ms": 2500,
  "details": {},
  "error": null
}
```

### 7. Approval Workflow (HITL)
**Purpose:** Human-in-the-loop for sensitive actions

**Workflow:**
1. Skill generates action → Pending_Approval/
2. Human reviews content
3. Move to Approved/ to execute
4. Move to Rejected/ to cancel
5. Execution skill processes approved items
6. Result logged, file moved to Done/

**Approval Required For:**
- Email sending
- WhatsApp messages
- Social media posts
- Payments > $100
- Legal/sensitive content

## Data Flow

### Example: Email Arrives → Auto-Reply

```
[00:00] Gmail API detects important email
[00:01] gmail_watcher.py creates EMAIL_19c5db.md → Needs_Action/
[00:02] Orchestrator detects new file (filesystem monitor)
[00:03] Determines file type: EMAIL
[00:04] Triggers: ralph_loop.py "Use triage-email skill"
[00:15] Ralph loop: Reads email, analyzes content
[00:25] Ralph loop: Drafts reply → Pending_Approval/
[00:26] Ralph loop: Moves EMAIL_*.md → Done/
[00:27] Orchestrator: Updates Dashboard
[00:28] Audit log: Records skill execution (success, 24000ms)
[Manual] Human reviews draft reply
[Manual] Moves approval file → Approved/
[05:00] Orchestrator detects approved file
[05:01] Triggers: send-approved-email skill
[05:10] Email sent via Gmail API
[05:11] Approval file → Done/
[05:12] Dashboard updated
[05:13] Audit log: Records email send (success)
```

## Error Recovery Strategy

### Watcher Failures
1. Health check detects crashed watcher (every 1 minute)
2. Retry up to 3 times with 60-second delay
3. Log each attempt to audit trail
4. After 3 failures, create alert in Pending_Approval/
5. Continue operating with remaining watchers

### Skill Execution Failures
1. Timeout after 10 minutes
2. Log error to audit trail with stack trace
3. File remains in Needs_Action for retry
4. Dashboard shows failure count
5. Manual intervention if repeated failures

### Stuck Tasks
1. Check every 15 minutes for tasks pending > 30 minutes
2. Log warning with task details
3. Alert in orchestrator logs
4. Human can investigate via audit logs

### Graceful Degradation
- System continues if one watcher fails
- Non-critical skills can be disabled
- Cached data used when APIs unavailable
- Safe mode: only core functions active

## Performance Metrics

### Response Times
- Email detection: ~2 minutes (Gmail API polling)
- WhatsApp detection: ~30 seconds (WhatsApp polling)
- File drop detection: <1 second (real-time)
- Skill execution: 10-60 seconds (varies)
- End-to-end: 2-5 minutes (detection → approval)

### Resource Usage
- Orchestrator: ~50 MB RAM, <1% CPU
- Gmail watcher: ~30 MB RAM, <1% CPU
- WhatsApp watcher: ~200 MB RAM, 2-5% CPU
- Filesystem watcher: ~20 MB RAM, <1% CPU
- Total: ~300 MB RAM, <10% CPU

### Reliability
- Auto-restart: 3 retries with 60s delay
- Health checks: Every 1 minute
- Stuck task detection: Every 15 minutes
- State persistence: Ralph loop saves state
- Uptime target: 99.5% (excluding planned maintenance)

## Security Features

### Authentication
- OAuth2 for Gmail (token refresh)
- Session persistence for social media
- Credentials in .env (never hardcoded)
- Passwords never logged

### Approval Workflow
- All sensitive actions require human approval
- Payments > $100 flagged
- New recipients require approval
- Legal/sensitive content reviewed

### Audit Trail
- All actions logged to JSON
- Timestamps and results tracked
- Error messages captured
- Approval status recorded
- 90-day retention policy

### DRY_RUN Mode
- Test all workflows without execution
- Simulated responses for testing
- Safe for development
- Enabled by default for new MCPs

## Scalability Considerations

### Current Limits
- 1 orchestrator instance
- 3 watcher processes
- ~100 files/day processing capacity
- ~50 social posts/week

### Future Scaling
- Multiple orchestrator instances (load balancing)
- Distributed queue (Redis/RabbitMQ)
- Horizontal scaling of watchers
- Database for audit logs (PostgreSQL)
- Caching layer (Redis)

## Technology Stack

### Core
- Python 3.12+
- FastAPI (MCP servers)
- Pydantic v2 (data validation)

### Automation
- Playwright (browser automation)
- Watchdog (filesystem monitoring)
- Schedule (task scheduling)

### APIs
- Gmail API (email)
- WhatsApp Web (messaging)
- Meta Graph API (FB/IG)
- Twitter API v2 (X)
- LinkedIn (browser automation)

### Storage
- JSON files (audit logs)
- Markdown files (queue/archive)
- Local filesystem (no database)

### AI
- Claude 3.5 Sonnet (via Claude CLI)
- MCP protocol (tool integration)

## Deployment

### Requirements
- Python 3.12+
- Node.js 18+ (for MCP servers)
- Chrome/Chromium (for Playwright)
- 2GB RAM minimum
- 10GB disk space

### Installation
```bash
# Install Python dependencies
pip install -r requirements.txt

# Install Node dependencies
cd mcp/browser-linkedin && npm install
cd ../browser-fb-ig && npm install
cd ../browser-twitter && npm install
cd ../whatsapp-mcp && npm install

# Install Playwright browsers
npx playwright install chromium
```

### Configuration
1. Copy `.env.example` to `.env`
2. Configure Gmail OAuth credentials
3. Set up social media accounts
4. Register MCP servers in `.claude.json`
5. Test with DRY_RUN=true

### Running
```bash
# Start orchestrator
python orchestrator.py

# Or use helper scripts
./start_orchestrator.sh  # Linux/Mac
start_orchestrator.bat   # Windows
```

## Monitoring & Maintenance

### Daily Tasks
- Check Dashboard.md for activity
- Review Pending_Approval/ for items
- Monitor orchestrator logs

### Weekly Tasks
- Review CEO briefing
- Check social media summary
- Verify audit logs
- Clear Done/ folder (archive old files)

### Monthly Tasks
- Update dependencies
- Review error patterns
- Optimize performance
- Backup audit logs

## Troubleshooting

### Orchestrator Won't Start
- Check Python version (3.12+)
- Verify all dependencies installed
- Check logs for errors
- Ensure no port conflicts

### Watcher Keeps Crashing
- Check credentials (Gmail, WhatsApp)
- Verify API access
- Review watcher logs
- Check network connectivity

### Skills Not Executing
- Verify Ralph loop is working
- Check Claude CLI installation
- Review skill definitions
- Check file permissions

### No Files in Needs_Action
- Verify watchers are running
- Check watcher logs
- Test manually (drop file in Inbox)
- Verify folder permissions

## Future Enhancements

### Phase 1 (Next 3 months)
- [ ] Web dashboard UI (React)
- [ ] Mobile notifications (Telegram bot)
- [ ] Voice message transcription
- [ ] Multi-language support (Urdu)

### Phase 2 (6 months)
- [ ] Slack integration
- [ ] Calendar integration (Google Calendar)
- [ ] Email sentiment analysis
- [ ] Automated testing suite

### Phase 3 (12 months)
- [ ] Multi-user support
- [ ] Role-based access control
- [ ] API for external integrations
- [ ] Cloud deployment (Docker/K8s)

---

**Version:** 1.0 Gold Tier
**Last Updated:** 2026-03-16
**Status:** Production Ready
