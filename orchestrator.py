#!/usr/bin/env python3
"""
Gold Tier Cross-Domain Orchestrator
Coordinates all watchers, skills, and automation loops for the AI Employee Vault.

Architecture:
    Watchers → Needs_Action → Skills → Approval → Action

Features:
- Runs all watchers (Gmail, WhatsApp, file drop)
- Auto-triggers skills based on file type
- Uses Ralph Wiggum loop for autonomous execution
- Schedules weekly CEO briefing (Sunday 8 PM PKT)
- Cross-domain monitoring (Personal + Business)
"""

import os
import sys
import json
import subprocess
import time
import schedule
from datetime import datetime
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import threading
from audit_log import audit_logger

# Configuration
VAULT_ROOT = Path(__file__).parent
NEEDS_ACTION_DIR = VAULT_ROOT / "Needs_Action"
LOGS_DIR = VAULT_ROOT / "Logs"
TEMP_DIR = VAULT_ROOT / "Temp"
DASHBOARD_FILE = VAULT_ROOT / "Dashboard.md"

# Ensure directories exist
NEEDS_ACTION_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)

# Watcher processes and retry tracking
watcher_processes = {}
watcher_retry_count = {}
MAX_RETRIES = 3
RETRY_DELAY = 60  # seconds


def log_message(message, level="INFO"):
    """Log message to console and file"""
    timestamp = datetime.now()
    log_file = LOGS_DIR / f"{timestamp.strftime('%Y-%m-%d')}_orchestrator.log"
    log_entry = f"[{timestamp.isoformat()}] [{level}] {message}\n"

    print(log_entry.strip())

    with open(log_file, "a", encoding="utf-8") as f:
        f.write(log_entry)


def start_watcher(name, script_path):
    """Start a watcher process in the background with retry logic"""
    try:
        log_message(f"Starting {name} watcher...")
        process = subprocess.Popen(
            [sys.executable, str(script_path)],
            cwd=str(VAULT_ROOT),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        watcher_processes[name] = process
        watcher_retry_count[name] = 0  # Reset retry count on successful start
        log_message(f"{name} watcher started (PID: {process.pid})")
        audit_logger.log_watcher_event(name, "started", {"pid": process.pid})
        return True
    except Exception as e:
        log_message(f"Failed to start {name} watcher: {e}", "ERROR")
        audit_logger.log_watcher_event(name, "failed_to_start", {"error": str(e)})
        return False


def stop_all_watchers():
    """Stop all running watcher processes"""
    log_message("Stopping all watchers...")
    for name, process in watcher_processes.items():
        try:
            process.terminate()
            process.wait(timeout=5)
            log_message(f"{name} watcher stopped")
        except Exception as e:
            log_message(f"Error stopping {name} watcher: {e}", "WARNING")
            try:
                process.kill()
            except:
                pass


def check_watcher_health():
    """Check if all watchers are still running and restart with retry logic"""
    for name, process in list(watcher_processes.items()):
        if process.poll() is not None:
            exit_code = process.returncode
            log_message(f"{name} watcher died (exit code: {exit_code})", "WARNING")
            audit_logger.log_watcher_event(name, "crashed", {"exit_code": exit_code})

            # Check retry count
            retry_count = watcher_retry_count.get(name, 0)

            if retry_count < MAX_RETRIES:
                watcher_retry_count[name] = retry_count + 1
                log_message(f"Restarting {name} watcher (attempt {retry_count + 1}/{MAX_RETRIES})...")

                # Restart the watcher
                script_map = {
                    "gmail": VAULT_ROOT / "gmail_watcher.py",
                    "whatsapp": VAULT_ROOT / "whatsapp_watcher.py",
                    "filesystem": VAULT_ROOT / "filesystem_watcher.py"
                }
                if name in script_map:
                    time.sleep(RETRY_DELAY)  # Wait before retry
                    if start_watcher(name, script_map[name]):
                        audit_logger.log_watcher_event(name, "restarted", {"retry_count": retry_count + 1})
            else:
                log_message(f"{name} watcher failed {MAX_RETRIES} times. Manual intervention required.", "ERROR")
                audit_logger.log_watcher_event(name, "max_retries_exceeded", {"retry_count": retry_count})
                # Alert user (could send email/notification here)
                alert_stuck_watcher(name)


def get_file_type(filename):
    """Determine file type from filename"""
    if filename.startswith("EMAIL_"):
        return "email"
    elif filename.startswith("WHATSAPP_"):
        return "whatsapp"
    elif filename.startswith("FILE_"):
        return "file"
    elif filename.startswith("LINKEDIN_"):
        return "linkedin"
    return "unknown"


def trigger_skill_for_file(filepath):
    """Trigger appropriate skill based on file type with error recovery"""
    filename = filepath.name
    file_type = get_file_type(filename)

    log_message(f"Processing {filename} (type: {file_type})")

    # Map file types to skills
    skill_map = {
        "email": "triage-email",
        "whatsapp": "process-whatsapp-message",
        "file": "process-needs-action",
        "linkedin": "post-linkedin"
    }

    skill = skill_map.get(file_type, "process-needs-action")

    # Use Ralph Wiggum loop for autonomous execution
    start_time = time.time()

    try:
        log_message(f"Triggering skill: {skill}")
        result = subprocess.run(
            [
                sys.executable,
                str(VAULT_ROOT / "ralph_loop.py"),
                f"Use {skill} skill to process {filename}",
                "--completion-promise", "TASK_COMPLETE",
                "--max-iterations", "3",
                "--check-done-folder"
            ],
            cwd=str(VAULT_ROOT),
            capture_output=True,
            text=True,
            timeout=600  # 10 minute timeout
        )

        duration_ms = int((time.time() - start_time) * 1000)

        if result.returncode == 0:
            log_message(f"Successfully processed {filename}")
            update_dashboard_activity(file_type, filename, "processed")
            audit_logger.log_skill_execution(
                skill_name=skill,
                result="success",
                duration_ms=duration_ms,
                input_file=filename,
                output_file=None
            )
        else:
            log_message(f"Failed to process {filename}: {result.stderr}", "WARNING")
            audit_logger.log_skill_execution(
                skill_name=skill,
                result="failure",
                duration_ms=duration_ms,
                input_file=filename,
                error=result.stderr[:500]
            )

    except subprocess.TimeoutExpired:
        duration_ms = int((time.time() - start_time) * 1000)
        log_message(f"Timeout processing {filename}", "ERROR")
        audit_logger.log_skill_execution(
            skill_name=skill,
            result="timeout",
            duration_ms=duration_ms,
            input_file=filename,
            error="Execution timeout after 10 minutes"
        )
    except Exception as e:
        duration_ms = int((time.time() - start_time) * 1000)
        log_message(f"Error processing {filename}: {e}", "ERROR")
        audit_logger.log_skill_execution(
            skill_name=skill,
            result="error",
            duration_ms=duration_ms,
            input_file=filename,
            error=str(e)
        )


class NeedsActionHandler(FileSystemEventHandler):
    """Handler for monitoring Needs_Action folder"""

    def __init__(self):
        self.processing = set()

    def on_created(self, event):
        if event.is_directory:
            return

        filepath = Path(event.src_path)

        # Only process .md files
        if filepath.suffix != ".md":
            return

        # Avoid duplicate processing
        if str(filepath) in self.processing:
            return

        self.processing.add(str(filepath))

        # Small delay to ensure file is fully written
        time.sleep(1)

        # Trigger skill in a separate thread to avoid blocking
        thread = threading.Thread(target=trigger_skill_for_file, args=(filepath,))
        thread.daemon = True
        thread.start()


def update_dashboard_activity(activity_type, filename, action):
    """Update Dashboard.md with recent activity"""
    try:
        if not DASHBOARD_FILE.exists():
            return

        with open(DASHBOARD_FILE, 'r', encoding='utf-8') as f:
            content = f.read()

        # Create activity entry
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        emoji_map = {
            "email": "📧",
            "whatsapp": "📱",
            "file": "📄",
            "linkedin": "💼",
            "social": "📱",
            "business": "📊"
        }
        emoji = emoji_map.get(activity_type, "🎯")

        activity_line = f"- [{timestamp}] {emoji} {action.capitalize()} {filename}\n"

        # Insert after "## Recent Activity" line
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if line.strip() == "## Recent Activity":
                lines.insert(i + 1, activity_line)
                break

        with open(DASHBOARD_FILE, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))

        log_message(f"Dashboard updated with {activity_type} activity")

    except Exception as e:
        log_message(f"Failed to update dashboard: {e}", "WARNING")


def generate_ceo_briefing():
    """Generate weekly CEO briefing (scheduled for Sunday 8 PM PKT)"""
    log_message("Generating weekly CEO briefing...")
    try:
        result = subprocess.run(
            [
                sys.executable,
                str(VAULT_ROOT / "ralph_loop.py"),
                "Use generate-ceo-briefing skill",
                "--completion-promise", "CEO_BRIEFING_COMPLETE",
                "--max-iterations", "5"
            ],
            cwd=str(VAULT_ROOT),
            capture_output=True,
            text=True,
            timeout=600
        )

        if result.returncode == 0:
            log_message("CEO briefing generated successfully")
            update_dashboard_activity("business", "CEO_Briefing", "generated")
        else:
            log_message(f"CEO briefing generation failed: {result.stderr}", "ERROR")

    except Exception as e:
        log_message(f"Error generating CEO briefing: {e}", "ERROR")


def generate_social_summary():
    """Generate weekly social media summary (scheduled for Sunday 8 PM PKT)"""
    log_message("Generating weekly social media summary...")
    try:
        result = subprocess.run(
            [
                sys.executable,
                str(VAULT_ROOT / "ralph_loop.py"),
                "Use generate-social-summary skill",
                "--completion-promise", "SOCIAL_SUMMARY_COMPLETE",
                "--max-iterations", "5"
            ],
            cwd=str(VAULT_ROOT),
            capture_output=True,
            text=True,
            timeout=600
        )

        if result.returncode == 0:
            log_message("Social media summary generated successfully")
            update_dashboard_activity("social", "Social_Summary", "generated")
        else:
            log_message(f"Social media summary generation failed: {result.stderr}", "ERROR")

    except Exception as e:
        log_message(f"Error generating social media summary: {e}", "ERROR")


def post_to_facebook():
    """Generate and post to Facebook (scheduled weekly)"""
    log_message("Generating Facebook post...")
    try:
        result = subprocess.run(
            [
                sys.executable,
                str(VAULT_ROOT / "ralph_loop.py"),
                "Use post-facebook skill",
                "--completion-promise", "FACEBOOK_POST_COMPLETE",
                "--max-iterations", "3"
            ],
            cwd=str(VAULT_ROOT),
            capture_output=True,
            text=True,
            timeout=600
        )

        if result.returncode == 0:
            log_message("Facebook post generated successfully")
            update_dashboard_activity("social", "Facebook_Post", "generated")
        else:
            log_message(f"Facebook post generation failed: {result.stderr}", "ERROR")

    except Exception as e:
        log_message(f"Error generating Facebook post: {e}", "ERROR")


def post_to_instagram():
    """Generate and post to Instagram (scheduled weekly)"""
    log_message("Generating Instagram post...")
    try:
        result = subprocess.run(
            [
                sys.executable,
                str(VAULT_ROOT / "ralph_loop.py"),
                "Use post-instagram skill",
                "--completion-promise", "INSTAGRAM_POST_COMPLETE",
                "--max-iterations", "3"
            ],
            cwd=str(VAULT_ROOT),
            capture_output=True,
            text=True,
            timeout=600
        )

        if result.returncode == 0:
            log_message("Instagram post generated successfully")
            update_dashboard_activity("social", "Instagram_Post", "generated")
        else:
            log_message(f"Instagram post generation failed: {result.stderr}", "ERROR")

    except Exception as e:
        log_message(f"Error generating Instagram post: {e}", "ERROR")


def post_to_twitter():
    """Generate and post to Twitter/X (scheduled weekly)"""
    log_message("Generating Twitter/X post...")
    try:
        result = subprocess.run(
            [
                sys.executable,
                str(VAULT_ROOT / "ralph_loop.py"),
                "Use post-twitter skill",
                "--completion-promise", "TWITTER_POST_COMPLETE",
                "--max-iterations", "3"
            ],
            cwd=str(VAULT_ROOT),
            capture_output=True,
            text=True,
            timeout=600
        )

        if result.returncode == 0:
            log_message("Twitter/X post generated successfully")
            update_dashboard_activity("social", "Twitter_Post", "generated")
        else:
            log_message(f"Twitter/X post generation failed: {result.stderr}", "ERROR")

    except Exception as e:
        log_message(f"Error generating Twitter/X post: {e}", "ERROR")


def alert_stuck_watcher(watcher_name):
    """Alert user about stuck watcher (create alert file)"""
    try:
        alert_file = VAULT_ROOT / "Pending_Approval" / f"ALERT_WATCHER_{watcher_name}_{int(time.time())}.md"
        alert_content = f"""---
type: alert
severity: high
watcher: {watcher_name}
timestamp: {datetime.now().isoformat()}
---

# Watcher Alert: {watcher_name}

The {watcher_name} watcher has crashed {MAX_RETRIES} times and requires manual intervention.

## Action Required
1. Check logs: `Logs/{datetime.now().strftime('%Y-%m-%d')}_orchestrator.log`
2. Investigate the issue
3. Restart manually: `python {watcher_name}_watcher.py`
4. Delete this alert file after resolving

## Troubleshooting
- Check if required services are running
- Verify credentials and permissions
- Review error messages in logs
"""
        with open(alert_file, 'w', encoding='utf-8') as f:
            f.write(alert_content)

        log_message(f"Alert created: {alert_file.name}")
    except Exception as e:
        log_message(f"Failed to create alert: {e}", "ERROR")


def check_stuck_tasks():
    """Check for tasks stuck in processing"""
    try:
        stuck = audit_logger.get_stuck_tasks(threshold_minutes=30)
        if stuck:
            log_message(f"Found {len(stuck)} stuck tasks", "WARNING")
            for task in stuck:
                log_message(f"  - {task['action']} (stuck for {task['age_minutes']} minutes)", "WARNING")
    except Exception as e:
        log_message(f"Error checking stuck tasks: {e}", "WARNING")


def update_dashboard_summary():
    """Update Dashboard.md with cross-domain summary and audit stats"""
    try:
        # Count files in various folders
        needs_action_count = len(list(NEEDS_ACTION_DIR.glob("*.md"))) if NEEDS_ACTION_DIR.exists() else 0
        inbox_count = len(list((VAULT_ROOT / "Inbox").glob("*"))) if (VAULT_ROOT / "Inbox").exists() else 0
        pending_approval_count = len(list((VAULT_ROOT / "Pending_Approval").glob("*.md"))) if (VAULT_ROOT / "Pending_Approval").exists() else 0

        # Count by type
        email_count = len(list(NEEDS_ACTION_DIR.glob("EMAIL_*.md"))) if NEEDS_ACTION_DIR.exists() else 0
        whatsapp_count = len(list(NEEDS_ACTION_DIR.glob("WHATSAPP_*.md"))) if NEEDS_ACTION_DIR.exists() else 0

        # Get audit summary
        audit_summary = audit_logger.get_today_summary()

        log_message(f"Dashboard summary: {needs_action_count} needs action, {email_count} emails, {whatsapp_count} WhatsApp, {audit_summary['total_actions']} actions today")

        # Check for stuck tasks
        check_stuck_tasks()

    except Exception as e:
        log_message(f"Error updating dashboard summary: {e}", "WARNING")


def start_needs_action_monitor():
    """Start monitoring Needs_Action folder for new files"""
    log_message("Starting Needs_Action folder monitor...")

    event_handler = NeedsActionHandler()
    observer = Observer()
    observer.schedule(event_handler, str(NEEDS_ACTION_DIR), recursive=False)
    observer.start()

    log_message("Needs_Action monitor started")
    return observer


def main():
    """Main orchestrator loop"""
    log_message("="*60)
    log_message("GOLD TIER ORCHESTRATOR STARTING")
    log_message("="*60)

    # Start all watchers
    watchers = {
        "gmail": VAULT_ROOT / "gmail_watcher.py",
        "whatsapp": VAULT_ROOT / "whatsapp_watcher.py",
        "filesystem": VAULT_ROOT / "filesystem_watcher.py"
    }

    for name, script in watchers.items():
        if script.exists():
            start_watcher(name, script)
        else:
            log_message(f"Watcher script not found: {script}", "WARNING")

    # Start Needs_Action folder monitor
    needs_action_observer = start_needs_action_monitor()

    # Schedule CEO briefing (Sunday 8 PM PKT = 15:00 UTC)
    schedule.every().sunday.at("15:00").do(generate_ceo_briefing)
    log_message("CEO briefing scheduled for Sunday 8 PM PKT")

    # Schedule social media summary (Sunday 8 PM PKT = 15:00 UTC)
    schedule.every().sunday.at("15:00").do(generate_social_summary)
    log_message("Social media summary scheduled for Sunday 8 PM PKT")

    # Schedule social media posts (3x per week)
    # Monday 10 AM PKT = 05:00 UTC
    schedule.every().monday.at("05:00").do(post_to_facebook)
    schedule.every().monday.at("05:00").do(post_to_instagram)
    schedule.every().monday.at("05:00").do(post_to_twitter)

    # Wednesday 2 PM PKT = 09:00 UTC
    schedule.every().wednesday.at("09:00").do(post_to_facebook)
    schedule.every().wednesday.at("09:00").do(post_to_twitter)

    # Friday 4 PM PKT = 11:00 UTC
    schedule.every().friday.at("11:00").do(post_to_instagram)
    schedule.every().friday.at("11:00").do(post_to_twitter)

    log_message("Social media posts scheduled: Mon/Wed/Fri")

    # Schedule dashboard updates every 5 minutes
    schedule.every(5).minutes.do(update_dashboard_summary)

    # Schedule watcher health checks every minute
    schedule.every(1).minutes.do(check_watcher_health)

    # Schedule stuck task checks every 15 minutes
    schedule.every(15).minutes.do(check_stuck_tasks)

    log_message("Orchestrator running. Press Ctrl+C to stop.")
    log_message("Health checks: Every 1 minute")
    log_message("Stuck task checks: Every 15 minutes")
    log_message("Dashboard updates: Every 5 minutes")

    try:
        while True:
            schedule.run_pending()
            time.sleep(1)

    except KeyboardInterrupt:
        log_message("Orchestrator stopped by user")
    finally:
        # Cleanup
        log_message("Shutting down...")
        needs_action_observer.stop()
        needs_action_observer.join()
        stop_all_watchers()
        log_message("Orchestrator stopped")


if __name__ == "__main__":
    main()
