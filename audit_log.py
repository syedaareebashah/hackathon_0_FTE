#!/usr/bin/env python3
"""
Comprehensive Audit Logging System
Logs all AI Employee actions to JSON files for complete audit trail.

Features:
- Structured JSON logging
- Action type classification
- Approval status tracking
- Performance metrics
- Error tracking
- Daily log rotation
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any

# Configuration
VAULT_ROOT = Path(__file__).parent
LOGS_DIR = VAULT_ROOT / "Logs"
LOGS_DIR.mkdir(exist_ok=True)


class AuditLogger:
    """Centralized audit logging for all AI Employee actions"""

    def __init__(self):
        self.vault_root = VAULT_ROOT
        self.logs_dir = LOGS_DIR

    def _get_log_file(self) -> Path:
        """Get today's audit log file"""
        today = datetime.now().strftime("%Y-%m-%d")
        return self.logs_dir / f"{today}_audit.json"

    def _append_log_entry(self, entry: Dict[str, Any]):
        """Append entry to today's audit log"""
        log_file = self._get_log_file()

        # Read existing entries
        entries = []
        if log_file.exists():
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    entries = json.load(f)
            except json.JSONDecodeError:
                entries = []

        # Append new entry
        entries.append(entry)

        # Write back
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(entries, f, indent=2, ensure_ascii=False)

    def log_action(
        self,
        action_type: str,
        action_name: str,
        result: str,
        details: Optional[Dict[str, Any]] = None,
        approval_status: Optional[str] = None,
        duration_ms: Optional[int] = None,
        error: Optional[str] = None
    ):
        """
        Log an action to the audit trail.

        Args:
            action_type: Type of action (email, whatsapp, file, skill, social, business)
            action_name: Specific action name (e.g., "process-whatsapp-message")
            result: Result status (success, failure, pending, skipped)
            details: Additional context (file names, recipients, amounts, etc.)
            approval_status: Approval status (approved, pending, rejected, not_required)
            duration_ms: Action duration in milliseconds
            error: Error message if failed
        """
        entry = {
            "timestamp": datetime.now().isoformat(),
            "action_type": action_type,
            "action_name": action_name,
            "result": result,
            "approval_status": approval_status or "not_required",
            "duration_ms": duration_ms,
            "details": details or {},
            "error": error
        }

        self._append_log_entry(entry)

    def log_watcher_event(self, watcher_name: str, event_type: str, details: Optional[Dict] = None):
        """Log watcher events (started, stopped, crashed, restarted)"""
        self.log_action(
            action_type="watcher",
            action_name=watcher_name,
            result=event_type,
            details=details
        )

    def log_skill_execution(
        self,
        skill_name: str,
        result: str,
        duration_ms: int,
        input_file: Optional[str] = None,
        output_file: Optional[str] = None,
        error: Optional[str] = None
    ):
        """Log skill execution"""
        self.log_action(
            action_type="skill",
            action_name=skill_name,
            result=result,
            details={
                "input_file": input_file,
                "output_file": output_file
            },
            duration_ms=duration_ms,
            error=error
        )

    def log_approval_action(
        self,
        approval_type: str,
        action: str,
        filename: str,
        approved_by: str = "human"
    ):
        """Log approval workflow actions"""
        self.log_action(
            action_type="approval",
            action_name=approval_type,
            result=action,
            details={
                "filename": filename,
                "approved_by": approved_by
            },
            approval_status=action
        )

    def log_social_post(
        self,
        platform: str,
        result: str,
        post_id: Optional[str] = None,
        engagement: Optional[Dict] = None,
        error: Optional[str] = None
    ):
        """Log social media posts"""
        self.log_action(
            action_type="social",
            action_name=f"post_{platform}",
            result=result,
            details={
                "platform": platform,
                "post_id": post_id,
                "engagement": engagement
            },
            error=error
        )

    def log_email_action(
        self,
        action: str,
        result: str,
        email_id: Optional[str] = None,
        subject: Optional[str] = None,
        recipient: Optional[str] = None,
        error: Optional[str] = None
    ):
        """Log email actions"""
        self.log_action(
            action_type="email",
            action_name=action,
            result=result,
            details={
                "email_id": email_id,
                "subject": subject,
                "recipient": recipient
            },
            error=error
        )

    def log_whatsapp_action(
        self,
        action: str,
        result: str,
        chat_name: Optional[str] = None,
        message_preview: Optional[str] = None,
        error: Optional[str] = None
    ):
        """Log WhatsApp actions"""
        self.log_action(
            action_type="whatsapp",
            action_name=action,
            result=result,
            details={
                "chat_name": chat_name,
                "message_preview": message_preview[:100] if message_preview else None
            },
            error=error
        )

    def log_ceo_briefing(
        self,
        result: str,
        revenue: Optional[float] = None,
        tasks_completed: Optional[int] = None,
        bottlenecks: Optional[int] = None,
        error: Optional[str] = None
    ):
        """Log CEO briefing generation"""
        self.log_action(
            action_type="business",
            action_name="generate_ceo_briefing",
            result=result,
            details={
                "revenue": revenue,
                "tasks_completed": tasks_completed,
                "bottlenecks": bottlenecks
            },
            error=error
        )

    def get_today_summary(self) -> Dict[str, Any]:
        """Get summary of today's audit log"""
        log_file = self._get_log_file()

        if not log_file.exists():
            return {
                "total_actions": 0,
                "by_type": {},
                "by_result": {},
                "errors": 0
            }

        with open(log_file, 'r', encoding='utf-8') as f:
            entries = json.load(f)

        summary = {
            "total_actions": len(entries),
            "by_type": {},
            "by_result": {},
            "errors": 0
        }

        for entry in entries:
            # Count by type
            action_type = entry.get("action_type", "unknown")
            summary["by_type"][action_type] = summary["by_type"].get(action_type, 0) + 1

            # Count by result
            result = entry.get("result", "unknown")
            summary["by_result"][result] = summary["by_result"].get(result, 0) + 1

            # Count errors
            if entry.get("error"):
                summary["errors"] += 1

        return summary

    def get_stuck_tasks(self, threshold_minutes: int = 30) -> list:
        """Find tasks that have been pending for too long"""
        log_file = self._get_log_file()

        if not log_file.exists():
            return []

        with open(log_file, 'r', encoding='utf-8') as f:
            entries = json.load(f)

        stuck_tasks = []
        now = datetime.now()

        for entry in entries:
            if entry.get("result") == "pending":
                timestamp = datetime.fromisoformat(entry["timestamp"])
                age_minutes = (now - timestamp).total_seconds() / 60

                if age_minutes > threshold_minutes:
                    stuck_tasks.append({
                        "action": entry.get("action_name"),
                        "age_minutes": int(age_minutes),
                        "details": entry.get("details", {})
                    })

        return stuck_tasks


# Global instance
audit_logger = AuditLogger()


# Convenience functions
def log_action(*args, **kwargs):
    """Convenience function for logging actions"""
    audit_logger.log_action(*args, **kwargs)


def log_watcher_event(*args, **kwargs):
    """Convenience function for logging watcher events"""
    audit_logger.log_watcher_event(*args, **kwargs)


def log_skill_execution(*args, **kwargs):
    """Convenience function for logging skill execution"""
    audit_logger.log_skill_execution(*args, **kwargs)


def get_today_summary():
    """Get today's audit summary"""
    return audit_logger.get_today_summary()


def get_stuck_tasks(threshold_minutes: int = 30):
    """Get stuck tasks"""
    return audit_logger.get_stuck_tasks(threshold_minutes)


if __name__ == "__main__":
    # Test the audit logger
    print("Testing Audit Logger...")

    # Test various log types
    audit_logger.log_watcher_event("gmail", "started", {"pid": 12345})
    audit_logger.log_skill_execution("process-whatsapp-message", "success", 2500, "WHATSAPP_123.md", "Done/WHATSAPP_123.md")
    audit_logger.log_social_post("linkedin", "success", "post_123", {"likes": 45, "comments": 3})
    audit_logger.log_email_action("send", "success", "email_456", "Meeting reminder", "client@example.com")
    audit_logger.log_ceo_briefing("success", revenue=15000.0, tasks_completed=12, bottlenecks=2)

    # Get summary
    summary = audit_logger.get_today_summary()
    print("\nToday's Summary:")
    print(json.dumps(summary, indent=2))

    print(f"\nAudit log saved to: {audit_logger._get_log_file()}")
