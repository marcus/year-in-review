#!/usr/bin/env python3
"""
Find iMessage chat IDs for the year-in-review project.

This script helps users discover their chat_id by listing all iMessage
conversations with their chat ID, message count, and date range.

Usage:
  python find_chat.py                    # List top 20 chats by message count
  python find_chat.py --search "name"    # Search by name or phone
  python find_chat.py --limit 50         # Show top 50 chats
  python find_chat.py --recent           # Sort by most recent instead of message count
"""

import sqlite3
import argparse
import os
import re
from datetime import datetime
from pathlib import Path


def normalize_phone(phone_str):
    """
    Normalize phone number by removing all non-digit characters.

    Examples:
      "(555) 010-9999" -> "5550109999"
      "+1-555-010-9999" -> "15550109999"
      "555.010.9999" -> "5550109999"
    """
    if not phone_str:
        return phone_str
    # Keep only digits
    normalized = ''.join(c for c in phone_str if c.isdigit())
    return normalized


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


def find_chats(db_path, search_term=None, limit=20, sort_by_recent=False):
    """
    Query the iMessage database for all chats.

    Args:
        db_path: Path to the iMessage database
        search_term: Optional search term to filter by name or phone number
        limit: Maximum number of chats to return (default 20)
        sort_by_recent: Sort by most recent message instead of message count

    Returns:
        List of tuples: (chat_id, message_count, first_date, last_date, identifier, chat_identifier)
    """
    expanded_path = os.path.expanduser(db_path)

    if not os.path.exists(expanded_path):
        raise FileNotFoundError(f"Database not found: {expanded_path}")

    try:
        conn = sqlite3.connect(expanded_path)
        cursor = conn.cursor()

        # Query to get chat info with message counts and date ranges
        query = """
        SELECT
            c.ROWID as chat_id,
            COUNT(m.ROWID) as message_count,
            MIN(m.date) as first_message_timestamp,
            MAX(m.date) as last_message_timestamp,
            c.display_name as display_name,
            c.chat_identifier as chat_identifier
        FROM chat c
        LEFT JOIN chat_message_join cmj ON c.ROWID = cmj.chat_id
        LEFT JOIN message m ON cmj.message_id = m.ROWID
        """

        params = []

        if search_term:
            # Normalize search term in case it's a phone number
            normalized_search = normalize_phone(search_term)

            # If search term contains only digits (after normalization),
            # search by normalized phone number. Otherwise search by name.
            if normalized_search and normalized_search.isdigit():
                # Search in both formatted and non-formatted phone numbers
                query += " WHERE c.display_name LIKE ? OR REPLACE(REPLACE(REPLACE(REPLACE(c.chat_identifier, '(', ''), ')', ''), ' ', ''), '-', '') LIKE ?"
                params.append(f"%{search_term}%")  # Still allow name search
                params.append(f"%{normalized_search}%")  # Normalized phone search
            else:
                # Regular text search in display_name
                query += " WHERE c.display_name LIKE ?"
                params.append(f"%{search_term}%")

        query += " GROUP BY c.ROWID ORDER BY "
        if sort_by_recent:
            query += "MAX(m.date) DESC"
        else:
            query += "message_count DESC"

        query += " LIMIT ?"
        params.append(limit)

        cursor.execute(query, params)
        rows = cursor.fetchall()

        # Convert Apple timestamps to datetime
        results = []
        for row in rows:
            chat_id, msg_count, first_ts, last_ts, display_name, chat_identifier = row
            first_date = datetime.fromtimestamp(apple_to_datetime(first_ts)) if first_ts else None
            last_date = datetime.fromtimestamp(apple_to_datetime(last_ts)) if last_ts else None
            results.append((chat_id, msg_count, first_date, last_date, display_name, chat_identifier))

        conn.close()
        return results

    except sqlite3.DatabaseError as e:
        raise RuntimeError(f"Database error: {e}")


def format_date(date_obj):
    """Format a datetime object for display."""
    if date_obj is None:
        return "N/A"
    return date_obj.strftime("%Y-%m-%d")


def update_config_yaml(chat_id):
    """Update config.yaml with the new chat_id."""
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config.yaml')

    try:
        # Read the current config
        with open(config_path, 'r') as f:
            content = f.read()

        # Replace the chat_id value, keeping it as a number (not quoted)
        # Match: chat_id: "REPLACE_WITH_CHAT_ID_FROM_FIND_CHAT_PY"
        #    or: chat_id: <any_value>
        pattern = r'chat_id:\s+("[^"]*"|[0-9]+)'
        replacement = rf'chat_id: {chat_id}'
        updated_content = re.sub(pattern, replacement, content)

        # Write back to config.yaml
        with open(config_path, 'w') as f:
            f.write(updated_content)

        print(f"✓ Updated config.yaml with chat_id: {chat_id}\n")

    except Exception as e:
        print(f"Error updating config.yaml: {e}")
        print(f"Please manually update config.yaml with: chat_id: {chat_id}\n")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Find iMessage chat IDs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python find_chat.py                         # Top 20 chats by message count
  python find_chat.py --search "John"         # Search by name or phone
  python find_chat.py --search "555-1234"     # Search by phone number
  python find_chat.py --limit 50              # Show top 50 chats
  python find_chat.py --recent                # Sort by most recent messages
        """
    )

    parser.add_argument(
        "--db",
        default="~/Library/Messages/chat.db",
        help="Path to iMessage database (default: ~/Library/Messages/chat.db)"
    )
    parser.add_argument(
        "--search",
        help="Search by contact name or phone number"
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help="Maximum number of chats to display (default: 20)"
    )
    parser.add_argument(
        "--recent",
        action="store_true",
        help="Sort by most recent messages instead of message count"
    )

    args = parser.parse_args()

    try:
        chats = find_chats(args.db, args.search, args.limit, args.recent)

        if not chats:
            print("\nNo chats found.")
            if args.search:
                print(f"Try searching without filters or with a different term.\n")
            return

        # Print header
        print("\n" + "=" * 120)
        sort_label = "Most Recent" if args.recent else "Messages"
        print(f"{'CHAT_ID':<10} {sort_label:<12} {'DATE RANGE':<38} {'NAME':<25} {'PHONE/IDENTIFIER':<35}")
        print("-" * 120)

        # Print rows
        for chat_id, msg_count, first_date, last_date, display_name, chat_identifier in chats:
            date_range = f"{format_date(first_date)} to {format_date(last_date)}"
            name = display_name or "(No name)"
            phone = chat_identifier or "(No number)"

            # Truncate long values
            if len(name) > 25:
                name = name[:22] + "..."
            if len(phone) > 35:
                phone = phone[:32] + "..."

            print(f"{chat_id:<10} {msg_count:<12} {date_range:<38} {name:<25} {phone:<35}")

        print("=" * 120)
        if args.search:
            print(f"\n✓ Found {len(chats)} matching chat(s)")

        # If exactly one chat found, offer to update config
        if len(chats) == 1:
            chat_id = chats[0][0]
            print(f"\nExactly one chat found! Update config.yaml with chat_id: {chat_id}")
            response = input("Would you like me to update config.yaml? (y/n): ").strip().lower()

            if response == 'y' or response == 'yes':
                update_config_yaml(chat_id)
            else:
                print(f"To use this chat, manually update config.yaml with: chat_id: {chat_id}\n")
        else:
            print(f"\nTo use a chat, update config.yaml with: chat_id: <CHAT_ID>\n")

    except FileNotFoundError as e:
        print(f"Error: {e}", flush=True)
        print("Make sure you have the Messages app installed on macOS.")
        exit(1)
    except Exception as e:
        print(f"Error: {e}")
        exit(1)


if __name__ == "__main__":
    main()
