#!/usr/bin/env python3
"""
Extract image attachments from iMessage database for year-in-review website.
"""
import sqlite3
import os
import shutil
import json
import yaml
from pathlib import Path


def load_config():
    """Load configuration from config.yaml"""
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config.yaml')
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


config = load_config()
CHAT_ID = config['imessage']['chat_id']
PERSON1 = config['people']['person1']['name']
PERSON2 = config['people']['person2']['name']

IMESSAGE_DB = os.path.expanduser(config['imessage']['db_path'])
LOCAL_DB = config['imessage'].get('output_db', 'messages.db')
OUTPUT_DIR = 'public/images'
MANIFEST_PATH = os.path.join(os.path.dirname(__file__), '..', 'src', 'data', 'images.json')


def get_attachments_from_imessage():
    """Query iMessage database for attachments in conversation."""
    if not os.path.exists(IMESSAGE_DB):
        print(f"Error: iMessage database not found at {IMESSAGE_DB}")
        return []

    print(f"Connecting to {IMESSAGE_DB}...")
    conn = sqlite3.connect(IMESSAGE_DB)
    cursor = conn.cursor()

    # Query attachments for this chat
    cursor.execute("""
        SELECT
            a.ROWID,
            a.filename,
            a.mime_type,
            a.total_bytes,
            m.date,
            m.is_from_me,
            m.ROWID as message_id
        FROM attachment a
        JOIN message_attachment_join maj ON a.ROWID = maj.attachment_id
        JOIN message m ON maj.message_id = m.ROWID
        JOIN chat_message_join cmj ON m.ROWID = cmj.message_id
        WHERE cmj.chat_id = ?
        AND a.mime_type LIKE 'image/%'
        ORDER BY m.date ASC
    """, (CHAT_ID,))

    attachments = []
    for row in cursor.fetchall():
        row_id, filename, mime_type, total_bytes, date, is_from_me, message_id = row

        if filename:
            # Convert Apple timestamp to readable date
            from datetime import datetime
            APPLE_EPOCH = 978307200
            if date:
                unix_ts = (date / 1_000_000_000) + APPLE_EPOCH
                readable_date = datetime.fromtimestamp(unix_ts).strftime('%Y-%m-%d %H:%M:%S')
            else:
                readable_date = None

            # Remove tilde prefix and resolve full path
            if filename.startswith('~'):
                full_path = os.path.expanduser(filename)
            else:
                full_path = filename

            attachments.append({
                'id': row_id,
                'filename': os.path.basename(full_path),
                'path': full_path,
                'mime_type': mime_type,
                'size': total_bytes,
                'date': readable_date,
                'sender': PERSON1 if is_from_me else PERSON2,
                'message_id': message_id
            })

    conn.close()
    print(f"Found {len(attachments)} image attachments")
    return attachments

def copy_images(attachments):
    """Copy image files to project directory."""
    # Create output directory
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    copied = []
    failed = []

    for i, att in enumerate(attachments):
        src_path = att['path']

        if not os.path.exists(src_path):
            print(f"  ⚠ File not found: {src_path}")
            failed.append(att)
            continue

        # Create unique filename with index
        ext = os.path.splitext(att['filename'])[1]
        dest_filename = f"img_{i:04d}{ext}"
        dest_path = os.path.join(OUTPUT_DIR, dest_filename)

        try:
            shutil.copy2(src_path, dest_path)
            print(f"  ✓ Copied {dest_filename}")

            copied.append({
                'filename': dest_filename,
                'original_path': src_path,
                'date': att['date'],
                'sender': att['sender'],
                'size': att['size']
            })

        except Exception as e:
            print(f"  ✗ Failed to copy {src_path}: {e}")
            failed.append(att)

    return copied, failed

def main():
    print("Extracting images from iMessage database...\n")

    # Validate chat ID
    if CHAT_ID == "REPLACE_WITH_CHAT_ID_FROM_FIND_CHAT_PY":
        print("Error: Please run 'python scripts/find_chat.py' and update chat_id in config.yaml")
        return

    # Get attachments
    attachments = get_attachments_from_imessage()

    if not attachments:
        print("\nNo images found or unable to access database.")
        print("Make sure you have Full Disk Access granted.")
        return

    print(f"\nCopying {len(attachments)} images to {OUTPUT_DIR}...")
    copied, failed = copy_images(attachments)

    # Create manifest
    manifest = {
        'total': len(attachments),
        'copied': len(copied),
        'failed': len(failed),
        'images': copied
    }

    print(f"\nWriting manifest to {MANIFEST_PATH}...")
    with open(MANIFEST_PATH, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, indent=2)

    print("\n✓ Image extraction complete!")
    print(f"\nSummary:")
    print(f"  Total images found: {len(attachments)}")
    print(f"  Successfully copied: {len(copied)}")
    print(f"  Failed: {len(failed)}")
    print(f"  Images saved to: {OUTPUT_DIR}/")
    print(f"  Manifest saved to: {MANIFEST_PATH}")

    if failed:
        print(f"\n⚠ {len(failed)} images could not be copied (files may have been deleted)")

if __name__ == '__main__':
    main()
