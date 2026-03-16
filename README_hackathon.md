# AI Employee Hackathon - Bronze Tier

Bronze tier achieved successfully!

## Setup Instructions

1. Install dependencies:
   ```
   pip install watchdog
   ```

2. The vault structure is already created with all required folders:
   - Inbox
   - Needs_Action
   - Done
   - Plans
   - Pending_Approval
   - Approved
   - Rejected
   - Logs
   - Accounting

## How to Run Watcher

1. Start the filesystem watcher:
   ```
   python filesystem_watcher.py &
   ```

2. Place any file in the /Inbox folder to trigger processing

3. The watcher will:
   - Detect new files in /Inbox
   - Create a markdown version in /Needs_Action
   - Add YAML metadata to the file
   - Log the action to the appropriate log file

## Next Steps for Silver

- Add AI processing capabilities
- Implement email integration
- Add more sophisticated action planning
- Connect to external APIs
- Add notification systems