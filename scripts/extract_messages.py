#!/usr/bin/env python3
"""
Extract iMessage messages for the year-in-review project.

This script extracts messages from the iMessage database based on the
configuration in config.yaml and saves them to a new SQLite database.
"""

import sqlite3
import os
import yaml
import re
from datetime import datetime
from pathlib import Path


def load_config():
    """Load configuration from config.yaml"""
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config.yaml')
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def decode_attributed_body(data):
    """
    Decode typedstream attributedBody format to extract text.

    This is a simplified decoder that extracts just the text content.
    The attributedBody contains binary plist data with NSAttributedString.
    """
    if not data:
        return None

    try:
        # typedstream format - decode as UTF-8 and extract text
        text = data.decode('utf-8', errors='ignore')

        # Split on null bytes and control chars
        parts = re.split(r'[\x00-\x1f]+', text)

        # Find the longest human-readable part (actual message content)
        best = ""
        for part in parts:
            # Skip obvious metadata markers
            if any(x in part for x in ['streamtyped', 'NSAttributedString', 'NSString',
                                        'NSObject', 'NSDictionary', 'NSMutable', 'NSNumber',
                                        'NSValue', 'NSArray', 'WHttpURL']):
                continue
            # Check if mostly printable and longer than current best
            if len(part) > len(best) and len(part) > 2:
                printable = sum(1 for c in part if c.isprintable())
                if printable / len(part) > 0.8:
                    best = part

        return best.strip() if best else None
    except:
        return None


def clean_message(text):
    """
    Clean message artifacts from decoded text.

    Removes iMessage encoding artifacts, metadata, and special characters
    that can appear when decoding attributedBody fields.
    """
    if not text:
        return text

    # Replace object replacement character (marks images)
    text = text.replace('\ufffc', '[image]')

    # Remove non-printable characters except newlines, tabs
    text = ''.join(c for c in text if c.isprintable() or c in '\n\r\t')

    # Remove leading format codes
    text = re.sub(r'^[\+\*\!\.\,\;\#\%\`\~\^\&\@\$\s]+', '', text)

    # Remove trailing NSDictionary artifacts
    text = re.sub(r'\s*NSDictionary\s*$', '', text)
    text = re.sub(r'\s*NSMutable[A-Za-z]+\s*$', '', text)

    # Remove trailing iMessage metadata (e.g., &__kIMBaseWritingDirection...)
    text = re.sub(r'\s*&?__kIM[^\s]*.*$', '', text)

    # Remove trailing iMessage metadata
    text = re.sub(r'[ij]I[^\s]*$', '', text)

    # Remove leading digit artifact
    text = re.sub(r'^[0-9](?=[a-zA-Z])', '', text)

    # Remove leading single-letter artifacts from iMessage encoding
    # Patterns detected:
    # - lowercase + uppercase: "dOMG" -> "OMG"
    # - any letter + "http": "Ohttps://" -> "https://"
    # - any letter + "i " or "i'": "Ci believe" -> "i believe"
    # BUT NOT: uppercase + uppercase: "OMG" stays "OMG"
    if len(text) > 2 and text[0].isalpha():
        second_char = text[1]
        rest = text[1:]

        # Case 1: lowercase followed by uppercase (e.g., "dOMG")
        if text[0].islower() and second_char.isupper():
            text = rest
        # Case 2: any letter followed by "http" (e.g., "Ohttps://")
        elif rest[:4].lower() == 'http':
            text = rest
        # Case 3: any letter followed by "i " or "i'" (e.g., "Ci believe", "Ci'm")
        elif second_char == 'i' and len(text) > 2 and text[2] in " '":
            text = rest

    return text.strip()


def apple_to_datetime(apple_timestamp):
    """
    Convert Apple timestamp (nanoseconds since 2001-01-01) to datetime.

    Args:
        apple_timestamp: Apple timestamp in nanoseconds

    Returns:
        datetime object or None if timestamp is invalid
    """
    if apple_timestamp is None or apple_timestamp == 0:
        return None

    try:
        # Apple epoch: 2001-01-01 00:00:00 UTC
        apple_epoch = datetime(2001, 1, 1)
        # Convert nanoseconds to seconds
        seconds = apple_timestamp / 1_000_000_000
        return apple_epoch.replace(tzinfo=None).timestamp() + seconds
    except (ValueError, OverflowError):
        return None


def create_target_db(target_path):
    """Create the target database schema, clearing any existing data."""
    # Remove existing database if it exists
    if os.path.exists(target_path):
        os.remove(target_path)
        print(f"Cleared existing database: {target_path}")

    conn = sqlite3.connect(target_path)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE messages (
            id INTEGER PRIMARY KEY,
            timestamp INTEGER,
            date TEXT,
            sender TEXT,
            text TEXT,
            has_media INTEGER,
            media_type TEXT,
            reactions TEXT
        )
    """)

    conn.commit()
    conn.close()


def extract_messages():
    """Extract messages from iMessage database."""
    config = load_config()

    # Load configuration values
    chat_id = config['imessage']['chat_id']
    if chat_id == "REPLACE_WITH_CHAT_ID_FROM_FIND_CHAT_PY":
        print("Error: Please run 'python scripts/find_chat.py' and update chat_id in config.yaml")
        exit(1)

    source_db = os.path.expanduser(config['imessage']['db_path'])
    target_db = config['imessage'].get('output_db', 'messages.db')
    start_date = config['dates']['start']
    end_date = config['dates']['end']
    person1_name = config['people']['person1']['name']
    person2_name = config['people']['person2']['name']

    if not os.path.exists(source_db):
        print(f"Error: Source database not found at {source_db}")
        exit(1)

    # Create target database
    create_target_db(target_db)
    target_conn = sqlite3.connect(target_db)
    target_cursor = target_conn.cursor()

    # Connect to source database
    try:
        source_conn = sqlite3.connect(source_db)
        source_cursor = source_conn.cursor()

        # Query messages from the iMessage database
        query = """
        SELECT
            m.ROWID,
            m.date,
            m.text,
            m.attributedBody,
            m.is_from_me,
            COUNT(CASE WHEN a.ROWID IS NOT NULL THEN 1 END) as has_attachments
        FROM message m
        LEFT JOIN chat_message_join cmj ON m.ROWID = cmj.message_id
        LEFT JOIN chat c ON cmj.chat_id = c.ROWID
        LEFT JOIN message_attachment_join maj ON m.ROWID = maj.message_id
        LEFT JOIN attachment a ON maj.attachment_id = a.ROWID
        WHERE c.ROWID = ?
        GROUP BY m.ROWID
        ORDER BY m.date ASC
        """

        source_cursor.execute(query, (chat_id,))
        messages = source_cursor.fetchall()

        inserted_count = 0
        for msg_id, apple_timestamp, text, attributed_body, is_from_me, has_attachments in messages:
            # Convert timestamp
            timestamp = apple_to_datetime(apple_timestamp)
            if timestamp is None:
                continue

            date_obj = datetime.fromtimestamp(timestamp)
            date_str = date_obj.strftime("%Y-%m-%d %H:%M:%S")

            # Filter by date range (compare just the date part)
            date_only = date_obj.strftime("%Y-%m-%d")
            if date_only < start_date or date_only > end_date:
                continue

            # Determine sender
            sender = person1_name if is_from_me == 1 else person2_name

            # Extract text - try plain text first, then decode attributedBody
            message_text = text if text else None
            if not message_text and attributed_body:
                message_text = decode_attributed_body(attributed_body)

            # Clean the message text to remove iMessage artifacts
            if message_text:
                message_text = clean_message(message_text)

            if not message_text:
                message_text = ""

            # Insert into target database
            target_cursor.execute("""
                INSERT INTO messages (timestamp, date, sender, text, has_media)
                VALUES (?, ?, ?, ?, ?)
            """, (int(timestamp * 1000), date_str, sender, message_text, 1 if has_attachments else 0))

            inserted_count += 1

            # Progress reporting
            if inserted_count % 1000 == 0:
                print(f"  Processed {inserted_count} messages...")

        target_conn.commit()
        source_conn.close()
        target_conn.close()

        print(f"Successfully extracted {inserted_count} messages to {target_db}")

    except sqlite3.DatabaseError as e:
        print(f"Database error: {e}")
        exit(1)


if __name__ == "__main__":
    extract_messages()
