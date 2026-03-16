"""
Filesystem Watcher for AI Employee Vault

Monitors the /Inbox folder for new files and moves them to /Needs_Action
with appropriate metadata.

To run:
pip install watchdog
python filesystem_watcher.py &
"""

import os
import json
import shutil
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class InboxHandler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory:
            self.process_new_file(event.src_path)

    def on_moved(self, event):
        if not event.is_directory:
            self.process_new_file(event.dest_path)

    def process_new_file(self, file_path):
        try:
            # Get file information
            file_name = os.path.basename(file_path)
            file_size = os.path.getsize(file_path)

            # Create markdown file with metadata in Needs_Action
            md_content = f"""---
type: file_drop
original_name: "{file_name}"
size: {file_size}
created: "{datetime.now().isoformat()}"
---
# {file_name}

Content of the dropped file goes here.
"""

            # Write to Needs_Action folder
            new_file_path = os.path.join("Needs_Action", f"FILE_{file_name}.md")
            with open(new_file_path, 'w', encoding='utf-8') as f:
                f.write(md_content)

            print(f"Processed file: {file_name} -> {new_file_path}")

            # Log the action
            log_entry = {
                "timestamp": datetime.now().isoformat(),
                "action": "file_processed",
                "original_file": file_name,
                "destination": new_file_path
            }

            log_file = f"Logs/{datetime.now().strftime('%Y-%m-%d')}.json"
            os.makedirs("Logs", exist_ok=True)

            # Append to log file
            log_data = []
            if os.path.exists(log_file):
                with open(log_file, 'r') as f:
                    try:
                        log_data = json.load(f)
                    except json.JSONDecodeError:
                        log_data = []

            log_data.append(log_entry)

            with open(log_file, 'w') as f:
                json.dump(log_data, f, indent=2)

            print(f"Logged action to: {log_file}")

        except Exception as e:
            print(f"Error processing file {file_path}: {str(e)}")


def main():
    inbox_path = "Inbox"

    # Create necessary directories if they don't exist
    os.makedirs(inbox_path, exist_ok=True)
    os.makedirs("Needs_Action", exist_ok=True)

    event_handler = InboxHandler()
    observer = Observer()
    observer.schedule(event_handler, inbox_path, recursive=False)

    print(f"Starting file watcher for {inbox_path}/ folder...")
    observer.start()

    try:
        # Keep the script running
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("\nFile watcher stopped.")

    observer.join()


if __name__ == "__main__":
    main()