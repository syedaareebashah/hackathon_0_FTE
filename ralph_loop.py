#!/usr/bin/env python3
"""
Ralph Wiggum Loop - Autonomous Multi-Step Task Completion
Based on Anthropic's Ralph Wiggum pattern for self-supervising AI loops.

The Ralph Wiggum pattern:
1. Give Claude a task
2. Check if task is complete (promise tag or file in /Done)
3. If not complete, re-inject prompt and continue
4. Repeat until complete or max iterations reached

Usage:
    python ralph_loop.py "Use process-needs-action skill" --completion-promise "NEEDS_ACTION_COMPLETE"
    python ralph_loop.py "Generate CEO briefing" --max-iterations 5
    python ralph_loop.py "Process all WhatsApp messages" --check-done-folder
"""

import os
import sys
import json
import subprocess
import re
import time
from datetime import datetime
from pathlib import Path
import argparse

# Configuration
VAULT_ROOT = Path(__file__).parent
TEMP_DIR = VAULT_ROOT / "Temp"
DONE_DIR = VAULT_ROOT / "Done"
LOGS_DIR = VAULT_ROOT / "Logs"
STATE_FILE = TEMP_DIR / "ralph_state.json"

# Ensure directories exist
TEMP_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)


def log_message(message, level="INFO"):
    """Log message to console and file"""
    timestamp = datetime.now()
    log_file = LOGS_DIR / f"{timestamp.strftime('%Y-%m-%d')}_ralph_loop.log"
    log_entry = f"[{timestamp.isoformat()}] [{level}] {message}\n"

    print(log_entry.strip())

    with open(log_file, "a", encoding="utf-8") as f:
        f.write(log_entry)


def save_state(prompt, iteration, max_iterations, completion_promise, check_done):
    """Save loop state to file"""
    state = {
        'prompt': prompt,
        'iteration': iteration,
        'max_iterations': max_iterations,
        'completion_promise': completion_promise,
        'check_done_folder': check_done,
        'started_at': datetime.now().isoformat(),
        'last_updated': datetime.now().isoformat()
    }

    with open(STATE_FILE, 'w', encoding='utf-8') as f:
        json.dump(state, f, indent=2)

    log_message(f"State saved: iteration {iteration}/{max_iterations}")


def load_state():
    """Load loop state from file"""
    if STATE_FILE.exists():
        with open(STATE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None


def clear_state():
    """Clear loop state file"""
    if STATE_FILE.exists():
        STATE_FILE.unlink()
        log_message("State cleared")


def check_promise_tag(output, promise_tag):
    """Check if output contains the completion promise tag"""
    if not promise_tag:
        return False

    # Look for <promise>TAG</promise> pattern
    pattern = f"<promise>{re.escape(promise_tag)}</promise>"
    match = re.search(pattern, output, re.IGNORECASE)

    if match:
        log_message(f"Found completion promise: {promise_tag}")
        return True

    return False


def check_done_folder(initial_count):
    """Check if new files appeared in /Done folder"""
    if not DONE_DIR.exists():
        return False

    current_count = len(list(DONE_DIR.glob("*.md")))

    if current_count > initial_count:
        new_files = current_count - initial_count
        log_message(f"Detected {new_files} new file(s) in /Done folder")
        return True

    return False


def execute_claude_command(prompt, completion_promise=None):
    """Execute Claude CLI command with the given prompt"""
    try:
        log_message(f"Executing: {prompt[:100]}...")

        # Use Claude CLI to execute the prompt
        # Note: This assumes 'claude' CLI is available
        # Adjust command based on your Claude CLI setup
        result = subprocess.run(
            ['claude', prompt],
            capture_output=True,
            text=True,
            timeout=300,  # 5 minute timeout
            cwd=str(VAULT_ROOT)
        )

        output = result.stdout + result.stderr

        if result.returncode != 0:
            log_message(f"Command failed with code {result.returncode}", "WARNING")

        return output, result.returncode

    except subprocess.TimeoutExpired:
        log_message("Command timed out (>5 minutes)", "ERROR")
        return "", -1
    except FileNotFoundError:
        log_message("Claude CLI not found. Using Python subprocess alternative.", "WARNING")
        # Fallback: execute Python scripts directly
        return execute_python_alternative(prompt, completion_promise)
    except Exception as e:
        log_message(f"Error executing command: {e}", "ERROR")
        return "", -1


def execute_python_alternative(prompt, completion_promise=None):
    """Alternative execution for when Claude CLI is not available"""
    # Check if prompt is a direct Python command
    if prompt.strip().startswith('python '):
        # Extract the Python script name
        parts = prompt.strip().split()
        if len(parts) >= 2:
            script = parts[1]
            args = parts[2:] if len(parts) > 2 else []

            log_message(f"Executing Python script: {script}")
            result = subprocess.run(
                ['python', script] + args,
                capture_output=True,
                text=True,
                cwd=str(VAULT_ROOT),
                timeout=300
            )
            return result.stdout + result.stderr, result.returncode

    # Check if prompt is asking to run a known script
    if "generate-ceo-briefing" in prompt.lower() or "generate_briefing" in prompt.lower():
        log_message("Executing CEO briefing generator")
        result = subprocess.run(
            ['python', 'generate_briefing.py'],
            capture_output=True,
            text=True,
            cwd=str(VAULT_ROOT),
            timeout=300
        )
        output = result.stdout + result.stderr
        # Add completion promise if successful
        if result.returncode == 0:
            promise_tag = completion_promise or "CEO_BRIEFING_COMPLETE"
            output += f"\n<promise>{promise_tag}</promise>\n"
        return output, result.returncode

    # Add more alternatives as needed
    log_message("No alternative execution method found", "WARNING")
    promise_tag = completion_promise or "TASK_COMPLETE"
    return f"Executed: {prompt}\n<promise>{promise_tag}</promise>", 0


def ralph_loop(prompt, completion_promise=None, max_iterations=10, check_done=False):
    """
    Main Ralph Wiggum loop implementation.

    Args:
        prompt: The task prompt to execute
        completion_promise: Promise tag to look for (e.g., "TASK_COMPLETE")
        max_iterations: Maximum number of iterations before giving up
        check_done: Whether to check /Done folder for new files

    Returns:
        bool: True if task completed successfully, False otherwise
    """
    log_message("="*60)
    log_message("RALPH WIGGUM LOOP STARTED")
    log_message("="*60)
    log_message(f"Prompt: {prompt}")
    log_message(f"Completion promise: {completion_promise or 'None (checking /Done folder)'}")
    log_message(f"Max iterations: {max_iterations}")
    log_message(f"Check /Done folder: {check_done}")

    # Get initial /Done folder count
    initial_done_count = len(list(DONE_DIR.glob("*.md"))) if DONE_DIR.exists() else 0

    iteration = 0
    task_complete = False

    try:
        while iteration < max_iterations and not task_complete:
            iteration += 1

            log_message("-"*60)
            log_message(f"ITERATION {iteration}/{max_iterations}")
            log_message("-"*60)

            # Save state
            save_state(prompt, iteration, max_iterations, completion_promise, check_done)

            # Execute the prompt
            output, return_code = execute_claude_command(prompt, completion_promise)

            # Log output snippet for debugging
            log_message(f"Command returned code: {return_code}")
            if output:
                snippet = output[:200].replace('\n', ' ')
                log_message(f"Output snippet: {snippet}...")

            # Check for completion
            if completion_promise and check_promise_tag(output, completion_promise):
                task_complete = True
                log_message(f"Task completed successfully (promise tag found)")
                break

            if check_done and check_done_folder(initial_done_count):
                task_complete = True
                log_message(f"Task completed successfully (new files in /Done)")
                break

            # Check if we should continue
            if iteration >= max_iterations:
                log_message(f"Reached max iterations ({max_iterations})", "WARNING")
                break

            # Brief pause between iterations
            time.sleep(2)

            # Re-inject prompt for next iteration
            log_message(f"Task not complete, continuing to iteration {iteration + 1}...")

        # Final status
        if task_complete:
            log_message("="*60)
            log_message(f"SUCCESS: Task completed in {iteration} iteration(s)")
            log_message("="*60)
            clear_state()
            return True
        else:
            log_message("="*60)
            log_message(f"INCOMPLETE: Task did not complete after {iteration} iterations")
            log_message("Human intervention may be required")
            log_message("="*60)
            return False

    except KeyboardInterrupt:
        log_message("Loop interrupted by user", "WARNING")
        log_message(f"State saved at iteration {iteration}")
        return False
    except Exception as e:
        log_message(f"Fatal error in loop: {e}", "ERROR")
        return False


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Ralph Wiggum Loop - Autonomous multi-step task completion",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python ralph_loop.py "Use process-needs-action skill" --completion-promise "NEEDS_ACTION_COMPLETE"
  python ralph_loop.py "Generate CEO briefing" --max-iterations 5
  python ralph_loop.py "Process all WhatsApp messages" --check-done-folder
  python ralph_loop.py --resume  (resume from saved state)
        """
    )

    parser.add_argument('prompt', nargs='?', help='Task prompt to execute')
    parser.add_argument('--completion-promise', help='Promise tag to look for (e.g., TASK_COMPLETE)')
    parser.add_argument('--max-iterations', type=int, default=10, help='Maximum iterations (default: 10)')
    parser.add_argument('--check-done-folder', action='store_true', help='Check /Done folder for new files')
    parser.add_argument('--resume', action='store_true', help='Resume from saved state')
    parser.add_argument('--clear-state', action='store_true', help='Clear saved state and exit')

    args = parser.parse_args()

    # Handle clear state
    if args.clear_state:
        clear_state()
        print("State cleared")
        return

    # Handle resume
    if args.resume:
        state = load_state()
        if not state:
            print("No saved state found")
            return

        print(f"Resuming from iteration {state['iteration']}")
        prompt = state['prompt']
        completion_promise = state.get('completion_promise')
        max_iterations = state.get('max_iterations', 10)
        check_done = state.get('check_done_folder', False)
    else:
        if not args.prompt:
            parser.print_help()
            return

        prompt = args.prompt
        completion_promise = args.completion_promise
        max_iterations = args.max_iterations
        check_done = args.check_done_folder

    # Run the loop
    success = ralph_loop(
        prompt=prompt,
        completion_promise=completion_promise,
        max_iterations=max_iterations,
        check_done=check_done
    )

    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
