#!/usr/bin/env python3
"""
Extract iMessage messages for the year-in-review project.

This script extracts messages from the iMessage database based on the
configuration in config.yaml and saves them to a new SQLite database.
"""

import sqlite3
import os
import yaml
import struct
from datetime import datetime
from pathlib import Path


def load_config():
    """Load configuration from config.yaml"""
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config.yaml')
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def decode_attributed_body(data):
    """
    Decode NSAttributedString from attributedBody column.

    This is a simplified decoder that extracts just the text content.
    The attributedBody contains binary plist data with NSAttributedString.
    """
    if not data:
        return None

    try:
        # Try to find the NSString data in the binary blob
        # Look for common text patterns after the "NSString" marker
        data_str = data.decode('utf-8', errors='ignore')

        # Find text between null bytes (common in NSKeyedArchiver)
        # Skip header/metadata, look for actual message content
        parts = data_str.split('\x00')

        # Filter out empty parts and metadata keys
        text_parts = []
        skip_keys = ['NSAttributedString', 'NSString', 'NSNumber', 'NSMutableString', 'streamtyped']

        for part in parts:
            # Skip empty, too short, or metadata keys
            if not part or len(part) < 2:
                continue
            if any(key in part for key in skip_keys):
                continue
            # Skip parts that are all non-printable
            if not any(c.isprintable() and c not in '\n\r\t' for c in part):
                continue

            # Clean up the part
            cleaned = part.strip()
            if cleaned and len(cleaned) > 1:
                text_parts.append(cleaned)

        # Return the longest part (usually the actual message)
        if text_parts:
            return max(text_parts, key=len)

        return None
    except Exception:
        return None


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
            date_str = date_obj.strftime("%Y-%m-%d")

            # Filter by date range
            if date_str < start_date or date_str > end_date:
                continue

            # Determine sender
            sender = person1_name if is_from_me == 1 else person2_name

            # Extract text - try plain text first, then decode attributedBody
            message_text = text if text else None
            if not message_text and attributed_body:
                message_text = decode_attributed_body(attributed_body)
            if not message_text:
                message_text = ""

            # Insert into target database
            target_cursor.execute("""
                INSERT INTO messages (timestamp, date, sender, text, has_media)
                VALUES (?, ?, ?, ?, ?)
            """, (int(timestamp * 1000), date_str, sender, message_text, 1 if has_attachments else 0))

            inserted_count += 1

        target_conn.commit()
        source_conn.close()
        target_conn.close()

        print(f"Successfully extracted {inserted_count} messages to {target_db}")

    except sqlite3.DatabaseError as e:
        print(f"Database error: {e}")
        exit(1)


if __name__ == "__main__":
    extract_messages()
