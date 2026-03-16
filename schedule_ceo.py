#!/usr/bin/env python3
"""
CEO Briefing Scheduler
Automatically generates CEO briefings on schedule (Sunday 8 PM PKT).

Installation:
    pip install schedule pytz

Usage:
    python schedule_ceo.py

Run in background:
    nohup python schedule_ceo.py &  (Linux/Mac)
    start /B python schedule_ceo.py  (Windows)
"""

import schedule
import time
import subprocess
import logging
from datetime import datetime
from pathlib import Path
import pytz

# Configuration
VAULT_ROOT = Path(__file__).parent
LOGS_DIR = VAULT_ROOT / "Logs"
LOGS_DIR.mkdir(exist_ok=True)

# Timezone
PKT = pytz.timezone('Asia/Karachi')

# Setup logging
log_file = LOGS_DIR / "ceo_briefing_scheduler.log"
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)


def generate_briefing_job():
    """Job to generate CEO briefing"""
    try:
        logging.info("="*60)
        logging.info("SCHEDULED CEO BRIEFING GENERATION")
        logging.info("="*60)

        # Run the briefing generator
        result = subprocess.run(
            ['python', 'generate_briefing.py'],
            cwd=str(VAULT_ROOT),
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )

        if result.returncode == 0:
            logging.info("✓ Briefing generated successfully")
            logging.info(result.stdout)
        else:
            logging.error("✗ Briefing generation failed")
            logging.error(result.stderr)

    except subprocess.TimeoutExpired:
        logging.error("✗ Briefing generation timed out (>5 minutes)")
    except Exception as e:
        logging.error(f"✗ Error running briefing job: {e}")


def test_briefing_now():
    """Test function to generate briefing immediately"""
    logging.info("Running test briefing generation...")
    generate_briefing_job()


def main():
    """Main scheduler loop"""
    logging.info("CEO Briefing Scheduler started")
    logging.info(f"Timezone: Pakistan Standard Time (PKT)")
    logging.info(f"Schedule: Every Sunday at 8:00 PM PKT")
    logging.info(f"Log file: {log_file}")
    logging.info("-"*60)

    # Schedule the job
    # Sunday 8 PM PKT
    schedule.every().sunday.at("20:00").do(generate_briefing_job)

    # Optional: Also run on Monday morning as backup
    schedule.every().monday.at("06:00").do(generate_briefing_job)

    logging.info("Scheduler is running. Press Ctrl+C to stop.")
    logging.info("Next run: " + str(schedule.next_run()))

    try:
        while True:
            # Run pending jobs
            schedule.run_pending()

            # Sleep for 1 minute
            time.sleep(60)

    except KeyboardInterrupt:
        logging.info("Scheduler stopped by user")
    except Exception as e:
        logging.error(f"Scheduler error: {e}")


if __name__ == "__main__":
    import sys

    # Check for test flag
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        print("Running test briefing generation...")
        test_briefing_now()
    else:
        main()
