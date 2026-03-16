# Gold Tier: Ralph Wiggum Loop

## Hackathon Requirement #10: Autonomous Multi-Step Task Completion

The Ralph Wiggum Loop enables Claude to work autonomously on multi-step tasks, self-supervising until completion without human intervention.

## Quick Start

```bash
# Process items in Needs_Action folder
python ralph_loop.py "Use process-needs-action skill" --completion-promise "NEEDS_ACTION_COMPLETE" --max-iterations 5

# Generate CEO briefing autonomously
python ralph_loop.py "Use generate-ceo-briefing skill" --completion-promise "CEO_BRIEFING_COMPLETE" --max-iterations 3

# Process WhatsApp messages
python ralph_loop.py "Process all WhatsApp messages" --check-done-folder --max-iterations 10
```

## How It Works

The Ralph Wiggum pattern (from Anthropic docs):
1. **Execute** - Give Claude a task
2. **Check** - Look for `<promise>TAG</promise>` or files in /Done
3. **Continue** - If not complete, re-inject prompt
4. **Repeat** - Until complete or max iterations

## Command Options

```bash
python ralph_loop.py "PROMPT" [OPTIONS]

Options:
  --completion-promise TAG    Promise tag to detect (e.g., "TASK_COMPLETE")
  --max-iterations N          Max loops before giving up (default: 10)
  --check-done-folder         Monitor /Done for new files
  --resume                    Resume from saved state
  --clear-state               Clear state and exit
```

## State Management

State saved to `/Temp/ralph_state.json`:
- Current prompt
- Iteration count
- Max iterations
- Completion criteria
- Timestamps

Resume interrupted loops:
```bash
python ralph_loop.py --resume
```

## Integration with Skills

Works with all existing skills:

**process-needs-action**
```bash
python ralph_loop.py "Use process-needs-action skill" \
  --completion-promise "NEEDS_ACTION_COMPLETE" \
  --max-iterations 5
```

**generate-ceo-briefing**
```bash
python ralph_loop.py "Use generate-ceo-briefing skill" \
  --completion-promise "CEO_BRIEFING_COMPLETE" \
  --max-iterations 3
```

**process-whatsapp-message**
```bash
python ralph_loop.py "Use process-whatsapp-message skill" \
  --check-done-folder \
  --max-iterations 10
```

**post-linkedin**
```bash
python ralph_loop.py "Use post-linkedin skill" \
  --completion-promise "LINKEDIN_POST_COMPLETE" \
  --max-iterations 5
```

## Example: Autonomous Daily Workflow

```bash
# Morning routine - process everything autonomously
python ralph_loop.py "Process all items in /Needs_Action" --check-done-folder --max-iterations 10
python ralph_loop.py "Generate CEO briefing" --completion-promise "CEO_BRIEFING_COMPLETE"
python ralph_loop.py "Draft LinkedIn post about recent wins" --completion-promise "LINKEDIN_POST_COMPLETE"
```

## Monitoring

**View logs:**
```bash
# Today's log
tail -f Logs/$(date +%Y-%m-%d)_ralph_loop.log

# All Ralph logs
ls -lt Logs/*ralph_loop.log
```

**Check state:**
```bash
cat Temp/ralph_state.json
```

## Error Handling

**Max iterations reached:**
- Logs warning
- Saves state for resume
- Exits with code 1
- Human intervention required

**Command timeout:**
- 5-minute timeout per iteration
- Logs error
- Continues to next iteration

**Keyboard interrupt (Ctrl+C):**
- Saves state gracefully
- Can resume later with `--resume`

## Testing

**Test 1: Empty Needs_Action (should complete quickly)**
```bash
python ralph_loop.py "Use process-needs-action skill" \
  --completion-promise "NEEDS_ACTION_COMPLETE" \
  --max-iterations 3
```
Expected: Completes in 1-2 iterations

**Test 2: CEO Briefing (should complete in 1 iteration)**
```bash
python ralph_loop.py "Use generate-ceo-briefing skill" \
  --completion-promise "CEO_BRIEFING_COMPLETE" \
  --max-iterations 3
```
Expected: Generates briefing and completes

**Test 3: Done Folder Monitoring**
```bash
python ralph_loop.py "Create test file" \
  --check-done-folder \
  --max-iterations 5
```
Expected: Detects new file in /Done

## Best Practices

1. **Start small** - Test with max-iterations=3 first
2. **Use promise tags** - More reliable than folder monitoring
3. **Monitor logs** - Check during first runs
4. **Set limits** - Don't set max-iterations too high
5. **Handle interrupts** - Use Ctrl+C, then --resume

## Architecture

```
ralph_loop.py
├── Command-line interface (argparse)
├── State management (JSON)
├── Completion detection
│   ├── Promise tag regex
│   └── Done folder monitoring
├── Execution engine
│   ├── Claude CLI integration
│   └── Python fallback
├── Error handling
│   ├── Timeouts
│   ├── Max iterations
│   └── Keyboard interrupts
└── Logging system
```

## Performance

- **Simple task**: 30-60 seconds per iteration
- **Medium task**: 2-3 minutes per iteration
- **Complex task**: 5-10 minutes per iteration
- **Resource usage**: <50MB memory, low CPU

## Security

- State file may contain sensitive prompts
- Logs may contain task details
- Both stored in vault (add to .gitignore)
- No external network calls except Claude API

## Full Documentation

See `README_RALPH_WIGGUM.md` for complete documentation.

---

**Status:** ✅ Production Ready
**Hackathon Requirement:** #10 - Autonomous Multi-Step Task Completion
**Tier:** Gold
**Implementation:** ralph_loop.py

---

*True autonomous AI operation - Claude working independently until tasks are complete.*
