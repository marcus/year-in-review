#!/usr/bin/env python3
"""
Generate monthly timeline JSON files from message data.

Creates detailed monthly files with real quotes, stats, poems, and milestones.
"""

import sqlite3
import json
import os
import random
from datetime import datetime
from collections import defaultdict
from pathlib import Path


def load_config():
    """Load configuration from config.yaml"""
    import yaml
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config.yaml')
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def load_stats():
    """Load existing stats.json"""
    stats_path = os.path.join(os.path.dirname(__file__), '..', 'src', 'data', 'stats.json')
    with open(stats_path, 'r') as f:
        return json.load(f)


def get_monthly_quotes(messages, year, month, limit=5):
    """Extract interesting quotes from messages for a specific month."""
    monthly_messages = [
        msg for msg in messages
        if msg['date'] and msg['date'].startswith(f'{year}-{month:02d}')
        and msg['text'] and len(msg['text']) > 20 and len(msg['text']) < 200
    ]

    # Sort by length (prefer medium-length messages) and randomly sample
    monthly_messages.sort(key=lambda x: abs(len(x['text']) - 80))

    quotes = []
    for msg in monthly_messages[:limit * 3]:  # Sample from top candidates
        quotes.append({
            'text': msg['text'],
            'sender': msg['sender'],
            'date': msg['date'].split()[0]  # Just the date part
        })

    # Return random sample
    return random.sample(quotes, min(limit, len(quotes)))


def get_monthly_stats(messages, spotify_links, poems, year, month):
    """Calculate stats for a specific month."""
    month_key = f'{year}-{month:02d}'

    message_count = sum(1 for msg in messages if msg['date'] and msg['date'].startswith(month_key))
    voice_memo_count = 0  # TODO: Extract from messages with voice memo indicators
    songs_shared = sum(1 for link in spotify_links if link['date'].startswith(month_key))
    photos_shared = sum(1 for msg in messages
                       if msg['date'] and msg['date'].startswith(month_key) and msg.get('has_media'))

    return {
        'message_count': message_count,
        'voice_memos': voice_memo_count,
        'songs_shared': songs_shared,
        'photos_shared': photos_shared
    }


def get_monthly_poems(poems, year, month):
    """Get poems from a specific month."""
    month_key = f'{year}-{month:02d}'
    monthly_poems = [
        {
            'text': p['text'][:200] + '...' if len(p['text']) > 200 else p['text'],
            'sender': p['sender'],
            'date': p['date'].split()[0]
        }
        for p in poems
        if p.get('date', '').startswith(month_key)
    ]
    return monthly_poems[:3]  # Max 3 poems per month


def get_monthly_songs(spotify_links, year, month):
    """Get Spotify songs from a specific month."""
    month_key = f'{year}-{month:02d}'
    monthly_songs = [
        {
            'url': link['url'],
            'sender': link['sender'],
            'context': f"Shared in {month_key}"
        }
        for link in spotify_links
        if link['date'].startswith(month_key)
    ]
    return monthly_songs[:5]  # Max 5 songs per month


def get_monthly_milestones(milestones_data, year, month):
    """Extract milestones for a specific month."""
    month_key = f'{year}-{month:02d}'
    monthly_milestones = []

    for category, items in milestones_data.items():
        if not isinstance(items, list):
            continue
        for item in items:
            if item.get('date', '').startswith(month_key):
                monthly_milestones.append({
                    'title': category.replace('_', ' ').title(),
                    'date': item['date'].split()[0],
                    'description': item['text'][:100] + '...' if len(item['text']) > 100 else item['text']
                })

    return monthly_milestones[:3]  # Max 3 milestones per month


def generate_monthly_files():
    """Generate all monthly JSON files from message data."""
    config = load_config()
    stats = load_stats()

    year = int(config['dates']['start'].split('-')[0])
    db_path = config['imessage'].get('output_db', 'messages.db')

    if not os.path.exists(db_path):
        print(f"Error: Database not found at {db_path}")
        exit(1)

    # Load messages from database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT timestamp, date, sender, text, has_media FROM messages ORDER BY timestamp")

    messages = []
    for row in cursor.fetchall():
        messages.append({
            'timestamp': row[0],
            'date': row[1],
            'sender': row[2],
            'text': row[3],
            'has_media': row[4]
        })
    conn.close()

    # Get data from stats
    spotify_links = stats.get('spotify', {}).get('links', [])
    poems = stats.get('poetry', {}).get('poems', [])
    milestones_data = stats.get('milestones', {})

    # Create output directory
    output_dir = Path(__file__).parent / '..' / 'src' / 'data' / 'months'
    output_dir.mkdir(exist_ok=True, parents=True)

    month_names = [
        'January', 'February', 'March', 'April', 'May', 'June',
        'July', 'August', 'September', 'October', 'November', 'December'
    ]

    for month in range(1, 13):
        month_data = {
            'month': f'{year}-{month:02d}',
            'theme': '🎉',  # Users can customize
            'title': f'{month_names[month-1]} {year}',
            'subtitle': f'Our {month_names[month-1]} together',
            'summary': f'Highlights from {month_names[month-1]} {year}',
            'stats': get_monthly_stats(messages, spotify_links, poems, year, month),
            'quotes': get_monthly_quotes(messages, year, month),
            'poems': get_monthly_poems(poems, year, month),
            'milestones': get_monthly_milestones(milestones_data, year, month),
            'photos': [],  # TODO: Extract actual photo references
            'songs': get_monthly_songs(spotify_links, year, month),
            'top_emojis': []  # Could extract from monthly emoji data if available
        }

        output_file = output_dir / f'{year}-{month:02d}.json'
        with open(output_file, 'w') as f:
            json.dump(month_data, f, indent=2, ensure_ascii=False)

        print(f"Generated {output_file.name} - {month_data['stats']['message_count']} messages")

    print(f"\n✓ Generated 12 monthly files in {output_dir}")
    print("\nNote: Users can manually edit these files to:")
    print("  - Add custom themes, subtitles, and summaries")
    print("  - Curate specific quotes and milestones")
    print("  - Add photo references")


if __name__ == '__main__':
    generate_monthly_files()
