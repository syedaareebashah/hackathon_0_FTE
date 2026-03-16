# Ralph Wiggum Loop - Quick Start Examples

## Test 1: CEO Briefing Generation (Recommended First Test)

This test uses the autonomous CEO briefing generator, which we know works:

```bash
python ralph_loop.py "python generate_briefing.py" \
  --completion-promise "CEO_BRIEFING_COMPLETE" \
  --max-iterations 3
```

**Expected Result:**
- Iteration 1: Generates briefing
- Detects completion (briefing file created)
- Exits successfully

## Test 2: Empty Needs Action (Quick Test)

Test with empty /Needs_Action folder:

```bash
python ralph_loop.py "Check /Needs_Action for files to process" \
  --check-done-folder \
  --max-iterations 3
```

**Expected Result:**
- Iteration 1: Checks folder, finds nothing
- Iteration 2: Re-checks, still nothing
- Exits after 2-3 iterations

## Test 3: Resume Functionality

Interrupt a loop and resume:

```bash
# Start a loop
python ralph_loop.py "Long running task" --max-iterations 10

# Press Ctrl+C to interrupt

# Resume
python ralph_loop.py --resume
```

## Test 4: State Management

Check and clear state:

```bash
# View current state
cat Temp/ralph_state.json

# Clear state
python ralph_loop.py --clear-state
```

## Integration Examples

### With Process Needs Action Skill

```bash
# Process all files in /Needs_Action
python ralph_loop.py "Use process-needs-action skill" \
  --completion-promise "NEEDS_ACTION_COMPLETE" \
  --max-iterations 5
```

### With WhatsApp Processing

```bash
# Process WhatsApp messages
python ralph_loop.py "Use process-whatsapp-message skill for all WHATSAPP_*.md files" \
  --check-done-folder \
  --max-iterations 10
```

### With LinkedIn Posting

```bash
# Create and approve LinkedIn post
python ralph_loop.py "Use post-linkedin skill" \
  --completion-promise "LINKEDIN_POST_COMPLETE" \
  --max-iterations 5
```

## Monitoring Active Loops

### Check Logs
```bash
# View today's Ralph loop log
tail -f Logs/$(date +%Y-%m-%d)_ralph_loop.log

# View all Ralph logs
ls -lt Logs/*ralph_loop.log
```

### Check State
```bash
# View current state
cat Temp/ralph_state.json | python -m json.tool
```

### Monitor /Done Folder
```bash
# Watch for new files
watch -n 2 'ls -lt Done/ | head -10'
```

## Troubleshooting

### Loop Doesn't Start
**Issue:** "Claude CLI not found"
**Solution:** The script falls back to Python execution for known tasks. For CEO briefing, it works automatically.

### Loop Never Completes
**Issue:** Reaches max iterations without completion
**Solution:**
1. Check if promise tag is correct
2. Verify task actually completes
3. Increase max-iterations
4. Check logs for errors

### State File Issues
**Issue:** Cannot resume, JSON errors
**Solution:**
```bash
python ralph_loop.py --clear-state
```

## Production Usage

### Background Execution

**Windows:**
```bash
start /B python ralph_loop.py "Task" --max-iterations 20
```

**Linux/Mac:**
```bash
nohup python ralph_loop.py "Task" --max-iterations 20 &
```

### Scheduled Execution

Add to cron (Linux/Mac):
```bash
# Run every hour
0 * * * * cd /path/to/vault && python ralph_loop.py "Hourly task" --max-iterations 5
```

Add to Task Scheduler (Windows):
```powershell
# Create scheduled task
schtasks /create /tn "RalphLoop" /tr "python C:\path\to\ralph_loop.py 'Task'" /sc hourly
```

## Best Practices

1. **Start with low max-iterations** (3-5) for testing
2. **Use promise tags** when possible (more reliable)
3. **Monitor logs** during first few runs
4. **Test manually first** - ensure task works before looping
5. **Set reasonable timeouts** - don't let loops run forever

## Success Indicators

✅ **Loop is working correctly if:**
- Completes in expected iterations
- Logs show clear progress
- Promise tag detected or files appear in /Done
- State file updates properly
- Graceful exit on completion

⚠️ **Loop needs attention if:**
- Always reaches max iterations
- No progress in logs
- State file not updating
- Errors in logs
- Task never completes

---

**Quick Test Command:**
```bash
# Test with CEO briefing (should work immediately)
python ralph_loop.py "python generate_briefing.py" --max-iterations 3
```

This should complete in 1 iteration and demonstrate the loop working correctly.
