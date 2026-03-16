# Ralph Wiggum Loop - Gold Tier Feature

## Overview

The **Ralph Wiggum Loop** is a Gold tier autonomous task completion system based on Anthropic's self-supervising AI pattern. It enables Claude to work on multi-step tasks autonomously, checking its own progress and continuing until completion without human intervention.

## The Ralph Wiggum Pattern

Named after the Simpsons character, this pattern implements a self-supervising loop:

1. **Execute**: Give Claude a task
2. **Check**: Verify if task is complete (promise tag or file in /Done)
3. **Continue**: If not complete, re-inject prompt and continue
4. **Repeat**: Until complete or max iterations reached

This enables true autonomous operation where Claude can:
- Work through multi-step processes
- Self-assess completion
- Continue without human intervention
- Gracefully handle failures

## Installation

No additional dependencies required. Uses existing Python installation.

## Usage

### Basic Command

```bash
python ralph_loop.py "PROMPT" [OPTIONS]
```

### Options

- `--completion-promise TAG` - Promise tag to look for (e.g., "TASK_COMPLETE")
- `--max-iterations N` - Maximum iterations before giving up (default: 10)
- `--check-done-folder` - Check /Done folder for new files as completion signal
- `--resume` - Resume from saved state
- `--clear-state` - Clear saved state and exit

### Examples

**1. Process Needs Action Items**
```bash
python ralph_loop.py "Use process-needs-action skill" --completion-promise "NEEDS_ACTION_COMPLETE" --max-iterations 5
```

**2. Generate CEO Briefing**
```bash
python ralph_loop.py "Use generate-ceo-briefing skill" --completion-promise "CEO_BRIEFING_COMPLETE"
```

**3. Process WhatsApp Messages**
```bash
python ralph_loop.py "Process all WhatsApp messages in /Needs_Action" --check-done-folder --max-iterations 10
```

**4. Resume Interrupted Loop**
```bash
python ralph_loop.py --resume
```

## How It Works

### Completion Detection

The loop checks for completion in two ways:

**1. Promise Tags**
Claude outputs a promise tag when done:
```
<promise>TASK_COMPLETE</promise>
```

The loop detects this and exits successfully.

**2. Done Folder Monitoring**
The loop monitors `/Done` folder for new files. When files appear, task is considered complete.

### State Management

State is saved to `/Temp/ralph_state.json`:
```json
{
  "prompt": "Use process-needs-action skill",
  "iteration": 3,
  "max_iterations": 10,
  "completion_promise": "NEEDS_ACTION_COMPLETE",
  "check_done_folder": false,
  "started_at": "2026-02-17T19:00:00",
  "last_updated": "2026-02-17T19:05:00"
}
```

This enables:
- Resume after interruption
- Progress tracking
- Debugging failed loops

### Error Handling

**Max Iterations Reached**
- Logs warning
- Saves state
- Exits with code 1
- Human intervention required

**Command Timeout**
- 5-minute timeout per iteration
- Logs error
- Continues to next iteration

**Keyboard Interrupt**
- Saves state
- Graceful exit
- Can resume later

## Integration with Existing Skills

The Ralph Wiggum loop works seamlessly with all existing skills:

### Process Needs Action
```bash
python ralph_loop.py "Use process-needs-action skill for all files in /Needs_Action" \
  --completion-promise "NEEDS_ACTION_COMPLETE" \
  --max-iterations 5
```

### Generate CEO Briefing
```bash
python ralph_loop.py "Use generate-ceo-briefing skill" \
  --completion-promise "CEO_BRIEFING_COMPLETE" \
  --max-iterations 3
```

### WhatsApp Processing
```bash
python ralph_loop.py "Use process-whatsapp-message skill for all WHATSAPP_*.md files" \
  --check-done-folder \
  --max-iterations 10
```

### LinkedIn Posting
```bash
python ralph_loop.py "Use post-linkedin skill to create and approve post" \
  --completion-promise "LINKEDIN_POST_COMPLETE" \
  --max-iterations 5
```

## Monitoring

### Check Logs
```bash
# View today's log
tail -f Logs/$(date +%Y-%m-%d)_ralph_loop.log

# View all Ralph loop logs
ls -lt Logs/*ralph_loop.log
```

### Check State
```bash
# View current state
cat Temp/ralph_state.json

# Clear state
python ralph_loop.py --clear-state
```

## Advanced Usage

### Custom Completion Logic

You can combine promise tags and folder monitoring:

```bash
python ralph_loop.py "Complex multi-step task" \
  --completion-promise "TASK_COMPLETE" \
  --check-done-folder \
  --max-iterations 20
```

This checks BOTH conditions - task completes when either is met.

### Chaining Loops

Run multiple loops in sequence:

```bash
# Process emails
python ralph_loop.py "Process all emails" --completion-promise "EMAIL_COMPLETE"

# Then process WhatsApp
python ralph_loop.py "Process all WhatsApp" --completion-promise "WHATSAPP_COMPLETE"

# Then generate briefing
python ralph_loop.py "Generate CEO briefing" --completion-promise "BRIEFING_COMPLETE"
```

### Background Execution

Run loop in background:

```bash
# Windows
start /B python ralph_loop.py "Long running task" --max-iterations 50

# Linux/Mac
nohup python ralph_loop.py "Long running task" --max-iterations 50 &
```

## Testing

### Test 1: Empty Needs Action
```bash
# Should complete quickly (0-1 iterations)
python ralph_loop.py "Use process-needs-action skill" \
  --completion-promise "NEEDS_ACTION_COMPLETE" \
  --max-iterations 3
```

Expected: Completes in 1-2 iterations, logs "No files to process"

### Test 2: CEO Briefing Generation
```bash
# Should complete in 1 iteration
python ralph_loop.py "Use generate-ceo-briefing skill" \
  --completion-promise "CEO_BRIEFING_COMPLETE" \
  --max-iterations 3
```

Expected: Generates briefing, outputs promise tag, completes

### Test 3: Done Folder Monitoring
```bash
# Create a test file manually during loop
python ralph_loop.py "Create a test file in /Done" \
  --check-done-folder \
  --max-iterations 5
```

Expected: Detects new file, completes successfully

## Troubleshooting

### Loop Never Completes

**Symptom:** Reaches max iterations without completion

**Solutions:**
1. Check if promise tag is being output correctly
2. Verify /Done folder is being updated
3. Increase max iterations
4. Check logs for errors
5. Run task manually to verify it works

### State File Corruption

**Symptom:** Cannot resume, JSON errors

**Solution:**
```bash
python ralph_loop.py --clear-state
```

### Claude CLI Not Found

**Symptom:** "Claude CLI not found" error

**Solution:**
The script falls back to Python execution for known tasks (CEO briefing, etc.). For full functionality, ensure Claude CLI is installed and in PATH.

## Best Practices

1. **Start Small**: Test with max-iterations=3 first
2. **Use Promise Tags**: More reliable than folder monitoring
3. **Monitor Logs**: Check logs during first few runs
4. **Set Reasonable Limits**: Don't set max-iterations too high
5. **Handle Interrupts**: Use Ctrl+C to stop, then --resume to continue

## Integration with Orchestrator

The Ralph Wiggum loop can be integrated into the orchestrator:

```python
# In orchestrator.py
from ralph_loop import ralph_loop

# Run autonomous task
ralph_loop(
    prompt="Use process-needs-action skill",
    completion_promise="NEEDS_ACTION_COMPLETE",
    max_iterations=10
)
```

## Performance

**Typical Iteration Times:**
- Simple task (CEO briefing): 30-60 seconds
- Medium task (process 5 files): 2-3 minutes
- Complex task (multi-step workflow): 5-10 minutes

**Resource Usage:**
- CPU: Low (mostly waiting for Claude)
- Memory: <50MB
- Disk: Minimal (logs and state file)

## Security Considerations

- State file may contain sensitive prompts
- Logs may contain task details
- Both stored in vault (should be in .gitignore)
- No external network calls (except Claude API)

## Future Enhancements

- Web dashboard for monitoring loops
- Email notifications on completion/failure
- Parallel loop execution
- Dynamic max-iterations based on task complexity
- Integration with scheduling system

---

**Status:** Production Ready ✅
**Hackathon Requirement:** #10 - Autonomous Multi-Step Task Completion
**Tier:** Gold

---

*The Ralph Wiggum loop represents the pinnacle of autonomous AI operation - Claude working independently until tasks are truly complete.*
