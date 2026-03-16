"""
Gmail Watcher - Watches for new important emails and creates action items
"""
import os
import json
import time
import base64
import pickle
import logging
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.exceptions import RefreshError
import html2text

# Setup logging
def setup_logging():
    log_dir = "Logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    log_filename = f"{log_dir}/{datetime.now().strftime('%Y-%m-%d')}_gmail_watcher.log"
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_filename),
            logging.StreamHandler()
        ]
    )

    # Suppress googleapiclient discovery_cache warnings
    logging.getLogger('googleapiclient.discovery_cache').setLevel(logging.ERROR)

def authenticate_gmail():
    """Authenticate with Gmail API using OAuth2"""
    creds = None
    credentials_path = os.getenv('GMAIL_CREDENTIALS_PATH', 'secure/credentials.json')
    token_path = 'secure/token.json'

    # Load existing token if available
    if os.path.exists(token_path):
        with open(token_path, 'rb') as token:
            creds = pickle.load(token)

    # If there are no valid credentials, request authorization
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except RefreshError:
                logging.warning("Token refresh failed, re-authenticating...")
                # Delete the expired token file to force re-authentication
                if os.path.exists(token_path):
                    os.remove(token_path)
                creds = None

        if not creds:
            if not os.path.exists(credentials_path):
                raise FileNotFoundError(f"Credentials file not found at {credentials_path}")

            scopes = ['https://www.googleapis.com/auth/gmail.readonly',
                     'https://www.googleapis.com/auth/gmail.send']
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, scopes)
            creds = flow.run_local_server(port=0)

        # Save the credentials for the next run
        os.makedirs(os.path.dirname(token_path), exist_ok=True)
        with open(token_path, 'wb') as token:
            pickle.dump(creds, token)

    return build('gmail', 'v1', credentials=creds)

def load_processed_ids():
    """Load previously processed message IDs from file"""
    processed_file = 'secure/processed_ids.json'
    if os.path.exists(processed_file):
        with open(processed_file, 'r') as f:
            return set(json.load(f))
    return set()

def save_processed_ids(processed_ids):
    """Save processed message IDs to file"""
    processed_file = 'secure/processed_ids.json'
    os.makedirs(os.path.dirname(processed_file), exist_ok=True)
    with open(processed_file, 'w') as f:
        json.dump(list(processed_ids), f)

def decode_body(data):
    """Decode email body from base64"""
    if data:
        decoded_bytes = base64.urlsafe_b64decode(data)
        return decoded_bytes.decode('utf-8', errors='ignore')
    return ""

def extract_email_content(message):
    """Extract email content including headers and body"""
    headers = {}
    payload = message.get('payload', {})

    # Extract headers
    for header in payload.get('headers', []):
        name = header.get('name', '').lower()
        value = header.get('value', '')
        headers[name] = value

    # Extract body
    body_text = ""
    payload = message.get('payload', {})

    # Look for plain text or HTML parts
    if 'parts' in payload:
        for part in payload['parts']:
            if part.get('mimeType') == 'text/plain':
                body_text = decode_body(part.get('body', {}).get('data'))
                break
            elif part.get('mimeType') == 'text/html' and not body_text:
                html_content = decode_body(part.get('body', {}).get('data'))
                h = html2text.HTML2Text()
                h.ignore_links = True
                body_text = h.handle(html_content)
    else:
        # Single part email
        body_data = payload.get('body', {}).get('data')
        if body_data:
            body_text = decode_body(body_data)

    # Fallback to snippet if body is still empty
    if not body_text:
        body_text = message.get('snippet', '')

    return {
        'from': headers.get('from', ''),
        'subject': headers.get('subject', ''),
        'date': headers.get('date', ''),
        'body': body_text
    }

def determine_priority(subject, body):
    """Determine email priority based on keywords"""
    high_priority_keywords = [
        'urgent', 'asap', 'immediately', 'critical', 'emergency',
        'invoice', 'payment', 'overdue', 'due today', 'deadline',
        'meeting', 'time-sensitive', 'action required'
    ]

    text = f"{subject} {body}".lower()

    for keyword in high_priority_keywords:
        if keyword in text:
            return 'high'

    medium_priority_keywords = [
        'important', 'follow up', 'remind', 'schedule', 'proposal',
        'request', 'question', 'feedback', 'meeting', 'project'
    ]

    for keyword in medium_priority_keywords:
        if keyword in text:
            return 'medium'

    return 'low'

def create_action_item(message_id, email_data):
    """Create an action item markdown file for the email"""
    folder = "Needs_Action"
    if not os.path.exists(folder):
        os.makedirs(folder)

    filename = f"{folder}/EMAIL_{message_id}.md"

    priority = determine_priority(email_data['subject'], email_data['body'])

    content = f"""---
type: email
from: {email_data['from']}
subject: {email_data['subject']}
received: {email_data['date']}
priority: {priority}
status: pending
---
## Email Content
{email_data['body'][:500]}{'...' if len(email_data['body']) > 500 else ''}

## Suggested Actions
- [ ] Reply
- [ ] Archive
- [ ] Flag for follow-up
"""

    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)

    logging.info(f"Created action item for email: {email_data['subject']}")

def exponential_backoff_retry(func, max_retries=3):
    """Retry function with exponential backoff"""
    import random
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            if attempt == max_retries - 1:
                logging.error(f"Failed after {max_retries} attempts: {str(e)}")
                raise e
            wait_time = (2 ** attempt) + random.uniform(0, 1)
            logging.warning(f"Attempt {attempt + 1} failed: {str(e)}. Retrying in {wait_time:.2f}s...")
            time.sleep(wait_time)

    return None

def main():
    setup_logging()
    logging.info("Starting Gmail Watcher...")

    # Load processed message IDs
    processed_ids = load_processed_ids()
    logging.info(f"Loaded {len(processed_ids)} previously processed message IDs")
    logging.info(f"DEBUG: Processed IDs: {list(processed_ids)[:10]}...")  # Show first 10

    # TEMPORARY: Force reprocess for testing (set to True to ignore processed_ids)
    FORCE_REPROCESS = False

    service = None

    while True:
        try:
            # Authenticate with Gmail API
            if service is None:
                service = exponential_backoff_retry(authenticate_gmail)

            # Get new unread important emails
            results = exponential_backoff_retry(
                lambda: service.users().messages().list(
                    userId='me',
                    q='is:unread is:important'
                ).execute()
            )

            messages = results.get('messages', [])

            # DEBUG: Print raw messages
            logging.info(f"DEBUG: Raw messages from API: {messages}")
            logging.info(f"DEBUG: Currently processed IDs count: {len(processed_ids)}")

            if not messages:
                logging.info("No unread important emails found in mailbox")
            else:
                logging.info(f"Found {len(messages)} unread important emails in mailbox")

                # DEBUG: Show which IDs we found
                message_ids = [msg['id'] for msg in messages]
                logging.info(f"DEBUG: Message IDs found: {message_ids}")

                # Check which are already processed
                for msg_id in message_ids:
                    if msg_id in processed_ids:
                        logging.info(f"DEBUG: Message {msg_id} is ALREADY in processed_ids")
                    else:
                        logging.info(f"DEBUG: Message {msg_id} is NEW (not in processed_ids)")

                # Filter new messages (or force reprocess if flag is set)
                if FORCE_REPROCESS:
                    new_messages = messages
                    logging.info(f"DEBUG: FORCE_REPROCESS enabled - processing all {len(new_messages)} messages")
                else:
                    new_messages = [msg for msg in messages if msg['id'] not in processed_ids]
                    logging.info(f"DEBUG: After filtering, {len(new_messages)} are new (not in processed_ids)")

                if not new_messages:
                    logging.info("All emails already processed (no action needed)")

                for msg in new_messages:
                    message_id = msg['id']
                    logging.info(f"DEBUG: Processing new message ID: {message_id}")

                    try:
                        # Get full message details
                        message = exponential_backoff_retry(
                            lambda: service.users().messages().get(
                                userId='me',
                                id=message_id,
                                format='full'
                            ).execute()
                        )

                        # Extract email content
                        email_data = extract_email_content(message)

                        # Create action item
                        create_action_item(message_id, email_data)

                        # Mark as processed and save immediately
                        processed_ids.add(message_id)
                        save_processed_ids(processed_ids)
                        logging.info(f"DEBUG: Added {message_id} to processed_ids and saved to file")

                    except Exception as e:
                        logging.error(f"Error processing message {message_id}: {str(e)}")
                        continue

            # Wait before next poll (120 seconds)
            logging.info("Waiting 120 seconds before next check...")
            time.sleep(120)

        except KeyboardInterrupt:
            logging.info("Gmail Watcher stopped by user")
            break
        except Exception as e:
            logging.error(f"Error in main loop: {str(e)}")
            logging.info("Retrying in 60 seconds...")
            time.sleep(60)
            # Reset service to force re-authentication
            service = None

if __name__ == "__main__":
    # Install dependencies comment
    """
    To install dependencies:
    pip install --upgrade google-api-python-client google-auth-httplib2 google-auth-oauthlib google-auth html2text

    To run in background:
    python gmail_watcher.py &
    """
    main()