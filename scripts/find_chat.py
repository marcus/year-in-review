#!/usr/bin/env python3
"""
Find iMessage chat IDs for the year-in-review project.

This script helps users discover their chat_id by listing all iMessage
conversations with their chat ID, message count, and date range.
"""

import sqlite3
import argparse
import os
from datetime import datetime
from pathlib import Path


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


def find_chats(db_path, search_term=None, limit=20):
    """
    Query the iMessage database for all chats.

    Args:
        db_path: Path to the iMessage database
        search_term: Optional search term to filter by name
        limit: Maximum number of chats to return (default 20)

    Returns:
        List of tuples: (chat_id, message_count, first_date, last_date, identifier)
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
            c.display_name as identifier
        FROM chat c
        LEFT JOIN chat_message_join cmj ON c.ROWID = cmj.chat_id
        LEFT JOIN message m ON cmj.message_id = m.ROWID
        """

        params = []

        if search_term:
            query += " WHERE c.display_name LIKE ?"
            params.append(f"%{search_term}%")

        query += " GROUP BY c.ROWID ORDER BY message_count DESC LIMIT ?"
        params.append(limit)

        cursor.execute(query, params)
        rows = cursor.fetchall()

        # Convert Apple timestamps to datetime
        results = []
        for row in rows:
            chat_id, msg_count, first_ts, last_ts, identifier = row
            first_date = datetime.fromtimestamp(apple_to_datetime(first_ts)) if first_ts else None
            last_date = datetime.fromtimestamp(apple_to_datetime(last_ts)) if last_ts else None
            results.append((chat_id, msg_count, first_date, last_date, identifier))

        conn.close()
        return results

    except sqlite3.DatabaseError as e:
        raise RuntimeError(f"Database error: {e}")


def format_date(date_obj):
    """Format a datetime object for display."""
    if date_obj is None:
        return "N/A"
    return date_obj.strftime("%Y-%m-%d")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Find iMessage chat IDs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python find_chat.py
  python find_chat.py --search "John"
  python find_chat.py --limit 50
        """
    )

    parser.add_argument(
        "--db",
        default="~/Library/Messages/chat.db",
        help="Path to iMessage database (default: ~/Library/Messages/chat.db)"
    )
    parser.add_argument(
        "--search",
        help="Search for chats by name/phone number"
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help="Maximum number of chats to display (default: 20)"
    )

    args = parser.parse_args()

    try:
        chats = find_chats(args.db, args.search, args.limit)

        if not chats:
            print("No chats found.")
            return

        # Print header
        print("\n" + "=" * 100)
        print(f"{'CHAT_ID':<12} {'MESSAGES':<12} {'DATE RANGE':<35} {'NAME/IDENTIFIER':<40}")
        print("-" * 100)

        # Print rows
        for chat_id, msg_count, first_date, last_date, identifier in chats:
            date_range = f"{format_date(first_date)} to {format_date(last_date)}"
            display_name = identifier or "(No name)"
            # Truncate long names
            if len(display_name) > 40:
                display_name = display_name[:37] + "..."

            print(f"{chat_id:<12} {msg_count:<12} {date_range:<35} {display_name:<40}")

        print("=" * 100 + "\n")

    except FileNotFoundError as e:
        print(f"Error: {e}", flush=True)
        print("Make sure you have the Messages app installed on macOS.")
        exit(1)
    except Exception as e:
        print(f"Error: {e}")
        exit(1)


if __name__ == "__main__":
    main()
