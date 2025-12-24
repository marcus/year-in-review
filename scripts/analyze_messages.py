#!/usr/bin/env python3
"""
Analyze iMessage conversation data and extract statistics for year-in-review website.
"""
import sqlite3
import json
import re
import yaml
import os
from collections import Counter, defaultdict
from datetime import datetime
from urllib.parse import urlparse


def load_config():
    """Load configuration from config.yaml"""
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config.yaml')
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


config = load_config()
PERSON1 = config['people']['person1']['name']
PERSON2 = config['people']['person2']['name']
DB_PATH = config['imessage'].get('output_db', 'messages.db')
OUTPUT_PATH = os.path.join(os.path.dirname(__file__), '..', 'src', 'data', 'stats.json')

# Quote characters to detect (ASCII and Unicode curly quotes)
QUOTE_CHARS = '"\'""\u201c\u201d\u2018\u2019'


def clean_text(text):
    """Clean message text of common artifacts."""
    if not text:
        return text

    # Remove trailing iMessage metadata
    text = re.sub(r'\s*&?__kIM[^\s]*.*$', '', text)

    # Remove leading punctuation/symbols that are artifacts (but keep quotes, dashes, etc.)
    text = re.sub(r'^[)(\[\]{}*+#@$%^&_=|\\/<>~`]+', '', text)

    # Remove leading single-letter artifacts from iMessage encoding
    # Patterns detected:
    # - lowercase + uppercase: "dOMG" -> "OMG"
    # - uppercase + lowercase (NOT common words): "Tget" -> "get", "Hmake" -> "make"
    # - any letter + "http": "Ohttps://" -> "https://"
    # - any letter + "i " or "i'": "Ci believe" -> "i believe"
    # BUT NOT: uppercase + uppercase: "OMG" stays "OMG"
    # BUT NOT: Common sentence starters: "Can", "Because", "Old", etc.

    # Common words that should not have first letter removed
    preserve_words = {
        'can', 'could', 'will', 'would', 'should', 'must', 'may', 'might',
        'do', 'did', 'does', 'has', 'have', 'had', 'is', 'was', 'were', 'are',
        'the', 'this', 'that', 'these', 'those', 'there', 'then',
        'because', 'but', 'and', 'or', 'so', 'if', 'when', 'where', 'who', 'what', 'which',
        'my', 'your', 'his', 'her', 'our', 'their',
        'old', 'new', 'big', 'small', 'good', 'bad', 'nice', 'great',
        'bus', 'car', 'yes', 'no', 'not', 'all', 'any', 'some',
        'just', 'only', 'also', 'even', 'still', 'now', 'here',
        'one', 'two', 'first', 'last', 'next',
        'ok', 'okay', 'oh', 'um', 'uh', 'wow'
    }

    if len(text) > 2 and text[0].isalpha():
        second_char = text[1]
        rest = text[1:]

        # Case 1: lowercase followed by uppercase (e.g., "dOMG")
        if text[0].islower() and second_char.isupper():
            text = rest
        # Case 2: uppercase followed by lowercase (e.g., "Tget", "Hmake")
        # But preserve common sentence-starting words
        elif text[0].isupper() and second_char.islower():
            # Check if this looks like a common word that should be preserved
            # Extract potential word (up to first space or punctuation)
            word_match = re.match(r'^([A-Za-z]+)', text)
            if word_match:
                potential_word = word_match.group(1).lower()
                # Only remove first letter if it's NOT a common word
                if potential_word not in preserve_words:
                    text = rest
        # Case 3: any letter followed by "http" (e.g., "Ohttps://")
        elif rest[:4].lower() == 'http':
            text = rest
        # Case 4: any letter followed by "i " or "i'" (e.g., "Ci believe", "Ci'm")
        # Include both ASCII apostrophe and Unicode quotes
        elif second_char == 'i' and len(text) > 2 and text[2] in " '\u2018\u2019":
            text = rest
        # Case 5: any letter followed by "I " or "I'" (e.g., "JI was", "OI'll")
        # Include both ASCII apostrophe and Unicode quotes
        elif second_char == 'I' and len(text) > 2 and text[2] in " '\u2018\u2019":
            text = rest

    return text.strip()


def is_reaction_message(text):
    """Check if message is a reaction (Loved, Laughed at, etc.)."""
    if not text:
        return False
    return bool(re.match(r'^(Reacted|Loved|Laughed|Emphasized|Disliked|Questioned|Liked)\s', text))


def is_quoted_message(text):
    """Check if message ends with a quote (usually quoting someone)."""
    if not text:
        return False
    stripped = text.rstrip()
    if not stripped:
        return False
    last_char = stripped[-1]
    return last_char in QUOTE_CHARS


def load_messages():
    """Load all messages from database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, date, timestamp, sender, text, has_media, media_type
        FROM messages
        WHERE text IS NOT NULL
        ORDER BY timestamp
    """)

    messages = []
    for row in cursor.fetchall():
        text = row[4]
        # Apply text cleaning
        text = clean_text(text)

        messages.append({
            'id': row[0],
            'date': row[1],
            'date_unix': row[2],
            'sender': row[3],
            'text': text,
            'has_attachments': row[5],
            'media_type': row[6],
            'is_reaction': is_reaction_message(text),
            'is_quote': is_quoted_message(text)
        })

    conn.close()
    return messages


def extract_emojis(text):
    """
    Extract all emojis from text, properly handling compound emojis.

    Compound emojis like ❤️‍🔥 (heart on fire) are made of multiple code points
    joined by Zero Width Joiner (ZWJ, U+200D) and variation selectors.
    This function extracts them as complete units.
    """
    if not text:
        return []

    emojis = []
    i = 0
    while i < len(text):
        # Check if current char could start an emoji
        code = ord(text[i])

        # Emoji ranges (simplified - covers most common emojis)
        is_emoji_start = (
            0x1F300 <= code <= 0x1F9FF or  # Misc symbols, emoticons, etc
            0x1FA00 <= code <= 0x1FAFF or  # Extended symbols
            0x2600 <= code <= 0x26FF or    # Misc symbols
            0x2700 <= code <= 0x27BF or    # Dingbats
            0x231A <= code <= 0x231B or    # Watch, hourglass
            0x23E9 <= code <= 0x23F3 or    # Various symbols
            0x23F8 <= code <= 0x23FA or    # Various symbols
            0x25AA <= code <= 0x25AB or    # Squares
            0x25B6 == code or              # Play button
            0x25C0 == code or              # Reverse button
            0x25FB <= code <= 0x25FE or    # Squares
            0x2614 <= code <= 0x2615 or    # Umbrella, coffee
            0x2648 <= code <= 0x2653 or    # Zodiac
            0x267F == code or              # Wheelchair
            0x2693 == code or              # Anchor
            0x26A1 == code or              # High voltage
            0x26AA <= code <= 0x26AB or    # Circles
            0x26BD <= code <= 0x26BE or    # Soccer, baseball
            0x26C4 <= code <= 0x26C5 or    # Snowman, sun
            0x26CE == code or              # Ophiuchus
            0x26D4 == code or              # No entry
            0x26EA == code or              # Church
            0x26F2 <= code <= 0x26F3 or    # Fountain, golf
            0x26F5 == code or              # Sailboat
            0x26FA == code or              # Tent
            0x26FD == code or              # Fuel pump
            0x2702 == code or              # Scissors
            0x2705 == code or              # Check mark
            0x2708 <= code <= 0x270D or    # Airplane through writing hand
            0x270F == code or              # Pencil
            0x2712 == code or              # Black nib
            0x2714 == code or              # Check mark
            0x2716 == code or              # X mark
            0x271D == code or              # Latin cross
            0x2721 == code or              # Star of David
            0x2728 == code or              # Sparkles
            0x2733 <= code <= 0x2734 or    # Eight spoked asterisk
            0x2744 == code or              # Snowflake
            0x2747 == code or              # Sparkle
            0x274C == code or              # Cross mark
            0x274E == code or              # Cross mark
            0x2753 <= code <= 0x2755 or    # Question marks
            0x2757 == code or              # Exclamation mark
            0x2763 <= code <= 0x2764 or    # Heart exclamation, red heart
            0x2795 <= code <= 0x2797 or    # Plus, minus, divide
            0x27A1 == code or              # Right arrow
            0x27B0 == code or              # Curly loop
            0x27BF == code or              # Double curly loop
            0x2934 <= code <= 0x2935 or    # Arrows
            0x2B05 <= code <= 0x2B07 or    # Arrows
            0x2B1B <= code <= 0x2B1C or    # Squares
            0x2B50 == code or              # Star
            0x2B55 == code or              # Circle
            0x3030 == code or              # Wavy dash
            0x303D == code or              # Part alternation mark
            0x3297 == code or              # Circled ideograph congratulation
            0x3299 == code or              # Circled ideograph secret
            0x1F004 == code or             # Mahjong
            0x1F0CF == code or             # Joker
            0x1F170 <= code <= 0x1F171 or  # A, B buttons
            0x1F17E <= code <= 0x1F17F or  # O, P buttons
            0x1F18E == code or             # AB button
            0x1F191 <= code <= 0x1F19A or  # Various buttons
            0x1F1E0 <= code <= 0x1F1FF     # Regional indicators (flags)
        )

        if is_emoji_start:
            # Start building the complete emoji
            emoji = text[i]
            j = i + 1

            # Continue collecting while we have:
            # - Variation selectors (FE0E, FE0F)
            # - Zero Width Joiner (200D)
            # - Skin tone modifiers (1F3FB-1F3FF)
            # - More emoji characters (for ZWJ sequences)
            while j < len(text):
                next_code = ord(text[j])

                # Variation selector
                if next_code in (0xFE0E, 0xFE0F):
                    emoji += text[j]
                    j += 1
                # Zero Width Joiner - include it and the next emoji
                elif next_code == 0x200D:
                    emoji += text[j]
                    j += 1
                    # Get the next emoji component
                    if j < len(text):
                        emoji += text[j]
                        j += 1
                # Skin tone modifier
                elif 0x1F3FB <= next_code <= 0x1F3FF:
                    emoji += text[j]
                    j += 1
                # Keycap combining (for #️⃣ etc)
                elif next_code == 0x20E3:
                    emoji += text[j]
                    j += 1
                # Regional indicator (for flags, always come in pairs)
                elif 0x1F1E0 <= next_code <= 0x1F1FF and 0x1F1E0 <= code <= 0x1F1FF:
                    emoji += text[j]
                    j += 1
                else:
                    break

            emojis.append(emoji)
            i = j
        else:
            i += 1

    return emojis

def analyze_emojis(messages):
    """Analyze emoji usage by sender."""
    person1_emojis = []
    person2_emojis = []

    for msg in messages:
        emojis = extract_emojis(msg['text'])
        if msg['sender'] == PERSON1:
            person1_emojis.extend(emojis)
        else:
            person2_emojis.extend(emojis)

    person1_counter = Counter(person1_emojis)
    person2_counter = Counter(person2_emojis)

    # Use lowercase person names for UI compatibility
    person1_key = PERSON1.lower()
    person2_key = PERSON2.lower()

    return {
        person1_key: {
            'total': len(person1_emojis),
            'top_10': [{'emoji': emoji, 'count': count} for emoji, count in person1_counter.most_common(10)]
        },
        person2_key: {
            'total': len(person2_emojis),
            'top_10': [{'emoji': emoji, 'count': count} for emoji, count in person2_counter.most_common(10)]
        }
    }

def extract_spotify_links(messages):
    """Extract and analyze Spotify links."""
    spotify_links = []

    for msg in messages:
        if not msg['text']:
            continue

        # Find spotify URLs
        urls = re.findall(r'https?://[^\s]+', msg['text'])
        for url in urls:
            if 'spotify.com' in url or 'open.spotify' in url:
                spotify_links.append({
                    'url': url,
                    'date': msg['date'],
                    'sender': msg['sender']
                })

    # Count by sender
    person1_count = sum(1 for link in spotify_links if link['sender'] == PERSON1)
    person2_count = sum(1 for link in spotify_links if link['sender'] == PERSON2)

    # Use lowercase person names for UI compatibility
    person1_key = f"{PERSON1.lower()}_shared"
    person2_key = f"{PERSON2.lower()}_shared"

    return {
        'total': len(spotify_links),
        person1_key: person1_count,
        person2_key: person2_count,
        'links': spotify_links  # Include all links for timeline chart
    }

def count_voice_memos(messages):
    """Count voice memos (messages with audio attachments)."""
    voice_memo_indicators = [
        'audio message',
        'voice message',
        '[Audio Message]',
        'sent an audio message'
    ]

    person1_count = 0
    person2_count = 0

    for msg in messages:
        is_voice = False

        if msg['text']:
            text_lower = msg['text'].lower()
            if any(indicator.lower() in text_lower for indicator in voice_memo_indicators):
                is_voice = True

        if is_voice:
            if msg['sender'] == PERSON1:
                person1_count += 1
            else:
                person2_count += 1

    # Use lowercase person names for UI compatibility
    person1_key = PERSON1.lower()
    person2_key = PERSON2.lower()

    return {
        'total': person1_count + person2_count,
        person1_key: person1_count,
        person2_key: person2_count
    }

def analyze_word_frequency(messages):
    """Analyze most common words (excluding stopwords), overall and per person."""
    stopwords = {
        'the', 'be', 'to', 'of', 'and', 'a', 'in', 'that', 'have', 'i', 'it', 'for',
        'not', 'on', 'with', 'he', 'as', 'you', 'do', 'at', 'this', 'but', 'his',
        'by', 'from', 'they', 'we', 'say', 'her', 'she', 'or', 'an', 'will', 'my',
        'one', 'all', 'would', 'there', 'their', 'what', 'so', 'up', 'out', 'if',
        'about', 'who', 'get', 'which', 'go', 'me', 'when', 'make', 'can', 'like',
        'time', 'no', 'just', 'him', 'know', 'take', 'people', 'into', 'year',
        'your', 'good', 'some', 'could', 'them', 'see', 'other', 'than', 'then',
        'now', 'look', 'only', 'come', 'its', 'over', 'think', 'also', 'back',
        'after', 'use', 'two', 'how', 'our', 'work', 'first', 'well', 'way', 'even',
        'new', 'want', 'because', 'any', 'these', 'give', 'day', 'most', 'us', 'is',
        'was', 'are', 'been', 'has', 'had', 'were', 'said', 'did', 'having', 'may',
        'im', 'dont', 'yeah', 'oh', 'haha', 'lol', 'yes', 'ok', 'okay'
    }

    all_words = []
    person1_words = Counter()
    person2_words = Counter()

    for msg in messages:
        if not msg['text']:
            continue

        # Skip reactions
        if msg.get('is_reaction'):
            continue

        # Remove URLs
        text = re.sub(r'https?://[^\s]+', '', msg['text'])

        # Remove punctuation and convert to lowercase
        words = re.findall(r'\b[a-z]+\b', text.lower())

        # Filter out stopwords and short words
        words = [w for w in words if w not in stopwords and len(w) > 2]
        all_words.extend(words)

        # Count per person
        if msg['sender'] == PERSON1:
            person1_words.update(words)
        else:
            person2_words.update(words)

    word_counter = Counter(all_words)

    # Use lowercase person names for UI compatibility
    person1_key = PERSON1.lower()
    person2_key = PERSON2.lower()

    return {
        'total_words': len(all_words),
        'unique_words': len(word_counter),
        'top_20': [{'word': word, 'count': count} for word, count in word_counter.most_common(20)],
        f'{person1_key}_top_30': [{'word': word, 'count': count} for word, count in person1_words.most_common(30)],
        f'{person2_key}_top_30': [{'word': word, 'count': count} for word, count in person2_words.most_common(30)]
    }

def detect_poetry(messages):
    """Find messages that might be poetry."""
    poetry_keywords = ['poem', 'wrote', 'writing', 'verse', 'poetry', 'stanza']
    potential_poetry = []

    for msg in messages:
        if not msg['text']:
            continue

        text_lower = msg['text'].lower()

        # Check for poetry keywords
        has_keyword = any(keyword in text_lower for keyword in poetry_keywords)

        # Check for long messages (>500 chars) - might be poetry
        is_long = len(msg['text']) > 500

        # Check for multiple line breaks (common in poetry)
        has_line_breaks = msg['text'].count('\n') > 3

        if has_keyword or (is_long and has_line_breaks):
            potential_poetry.append({
                'date': msg['date'],
                'sender': msg['sender'],
                'text': msg['text'][:500] + '...' if len(msg['text']) > 500 else msg['text'],
                'full_text': msg['text'],
                'reason': 'keyword' if has_keyword else 'long_formatted'
            })

    return {
        'total_found': len(potential_poetry),
        'poems': potential_poetry[:20]  # Return first 20
    }

def analyze_messaging_patterns(messages):
    """Analyze when messages are sent, streaks, response times."""
    if not messages:
        return {}

    # Messages by hour of day
    hours = defaultdict(int)
    days_of_week = defaultdict(int)

    # Who texts first
    conversation_starters = {PERSON1: 0, PERSON2: 0}

    # Daily message counts for streak calculation
    daily_counts = defaultdict(int)

    prev_sender = None
    prev_timestamp = None

    for msg in messages:
        if not msg['date']:
            continue

        try:
            dt = datetime.strptime(msg['date'], '%Y-%m-%d %H:%M:%S')

            # Hour of day
            hours[dt.hour] += 1

            # Day of week (0=Monday, 6=Sunday)
            days_of_week[dt.weekday()] += 1

            # Daily count
            date_key = dt.strftime('%Y-%m-%d')
            daily_counts[date_key] += 1

            # Detect conversation starters (first message after 3+ hour gap)
            if prev_timestamp:
                time_gap = (dt.timestamp() - prev_timestamp) / 3600  # hours
                if time_gap >= 3 and prev_sender != msg['sender']:
                    conversation_starters[msg['sender']] += 1

            prev_sender = msg['sender']
            prev_timestamp = dt.timestamp()

        except ValueError:
            continue

    # Calculate longest streak
    sorted_dates = sorted(daily_counts.keys())
    max_streak = 0
    current_streak = 0

    if sorted_dates:
        prev_date = datetime.strptime(sorted_dates[0], '%Y-%m-%d')
        current_streak = 1

        for date_str in sorted_dates[1:]:
            curr_date = datetime.strptime(date_str, '%Y-%m-%d')
            day_diff = (curr_date - prev_date).days

            if day_diff == 1:
                current_streak += 1
            else:
                max_streak = max(max_streak, current_streak)
                current_streak = 1

            prev_date = curr_date

        max_streak = max(max_streak, current_streak)

    # Convert hours to list format
    hours_list = [{'hour': h, 'count': hours[h]} for h in range(24)]

    # Convert days to list
    day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    days_list = [{'day': day_names[d], 'count': days_of_week[d]} for d in range(7)]

    return {
        'by_hour': hours_list,
        'by_day': days_list,
        'longest_streak_days': max_streak,
        'conversation_starters': conversation_starters,
        'total_days_with_messages': len(daily_counts),
        'average_messages_per_day': sum(daily_counts.values()) / len(daily_counts) if daily_counts else 0
    }

def detect_milestones(messages):
    """Search for key milestone moments."""
    milestones = {
        'first_i_love_you': [],
        'first_meeting': [],
        'trips': [],
        'anniversaries': [],
        'other_firsts': []
    }

    # Reaction prefixes to skip (straight quote, left curly, right curly)
    reaction_prefixes = (
        'Loved "', 'Loved \u201c', 'Loved \u201d',
        'Liked "', 'Liked \u201c', 'Liked \u201d',
        'Disliked "', 'Disliked \u201c', 'Disliked \u201d',
        'Laughed at "', 'Laughed at \u201c', 'Laughed at \u201d',
        'Emphasized "', 'Emphasized \u201c', 'Emphasized \u201d',
        'Questioned "', 'Questioned \u201c', 'Questioned \u201d',
        'Reacted '
    )

    for msg in messages:
        if not msg['text']:
            continue

        # Skip reaction messages
        if msg['text'].startswith(reaction_prefixes):
            continue

        text_lower = msg['text'].lower()

        # First "I love you"
        if re.search(r'\bi love you\b', text_lower) or re.search(r'\blove you\b', text_lower):
            milestones['first_i_love_you'].append({
                'date': msg['date'],
                'sender': msg['sender'],
                'text': msg['text']
            })

        # First meeting references
        meeting_keywords = ['meet you', 'see you', 'in person', 'first time', 'when we met']
        if any(keyword in text_lower for keyword in meeting_keywords):
            milestones['first_meeting'].append({
                'date': msg['date'],
                'sender': msg['sender'],
                'text': msg['text']
            })

        # Trip mentions
        trip_keywords = ['trip', 'travel', 'vacation', 'flight', 'airport', 'hotel', 'visit']
        if any(keyword in text_lower for keyword in trip_keywords):
            milestones['trips'].append({
                'date': msg['date'],
                'sender': msg['sender'],
                'text': msg['text']
            })

        # Anniversary mentions
        anniversary_keywords = ['month', 'anniversary', 'year ago', 'since we']
        if any(keyword in text_lower for keyword in anniversary_keywords):
            milestones['anniversaries'].append({
                'date': msg['date'],
                'sender': msg['sender'],
                'text': msg['text']
            })

        # Other firsts
        if 'first' in text_lower and len(msg['text']) > 20:
            milestones['other_firsts'].append({
                'date': msg['date'],
                'sender': msg['sender'],
                'text': msg['text']
            })

    # Limit results
    return {
        'first_i_love_you': milestones['first_i_love_you'][:5],
        'first_meeting': milestones['first_meeting'][:5],
        'trips': milestones['trips'][:20],
        'anniversaries': milestones['anniversaries'][:10],
        'other_firsts': milestones['other_firsts'][:15]
    }

def analyze_response_times(messages):
    """Calculate average response time for each person."""
    person1_response_times = []
    person2_response_times = []

    prev_msg = None
    for msg in messages:
        if not msg['date'] or not prev_msg or not prev_msg['date']:
            prev_msg = msg
            continue

        # Skip if same sender (not a response)
        if msg['sender'] == prev_msg['sender']:
            prev_msg = msg
            continue

        try:
            curr_dt = datetime.strptime(msg['date'], '%Y-%m-%d %H:%M:%S')
            prev_dt = datetime.strptime(prev_msg['date'], '%Y-%m-%d %H:%M:%S')

            diff_minutes = (curr_dt - prev_dt).total_seconds() / 60

            # Only count responses within 24 hours (ignore overnight gaps)
            if 0 < diff_minutes < 1440:
                if msg['sender'] == PERSON1:
                    person1_response_times.append(diff_minutes)
                else:
                    person2_response_times.append(diff_minutes)
        except ValueError:
            pass

        prev_msg = msg

    # Use lowercase person names for UI compatibility
    person1_key = PERSON1.lower()
    person2_key = PERSON2.lower()

    return {
        f'{person1_key}_avg_minutes': round(sum(person1_response_times) / len(person1_response_times), 1) if person1_response_times else 0,
        f'{person2_key}_avg_minutes': round(sum(person2_response_times) / len(person2_response_times), 1) if person2_response_times else 0,
        f'{person1_key}_median_minutes': round(sorted(person1_response_times)[len(person1_response_times)//2], 1) if person1_response_times else 0,
        f'{person2_key}_median_minutes': round(sorted(person2_response_times)[len(person2_response_times)//2], 1) if person2_response_times else 0,
        f'total_responses_{person1_key}': len(person1_response_times),
        f'total_responses_{person2_key}': len(person2_response_times)
    }


def analyze_message_length_evolution(messages):
    """Track average message length by month for each person."""
    monthly_lengths = defaultdict(lambda: {'person1': [], 'person2': []})

    for msg in messages:
        if not msg['text'] or not msg['date']:
            continue

        # Skip reactions and very short messages
        if msg.get('is_reaction') or len(msg['text']) < 3:
            continue

        try:
            dt = datetime.strptime(msg['date'], '%Y-%m-%d %H:%M:%S')
            month_key = dt.strftime('%Y-%m')

            if msg['sender'] == PERSON1:
                monthly_lengths[month_key]['person1'].append(len(msg['text']))
            else:
                monthly_lengths[month_key]['person2'].append(len(msg['text']))
        except ValueError:
            continue

    # Calculate averages
    # Use lowercase person names for UI compatibility
    person1_key = PERSON1.lower()
    person2_key = PERSON2.lower()

    result = []
    for month_key in sorted(monthly_lengths.keys()):
        data = monthly_lengths[month_key]
        person1_avg = sum(data['person1']) / len(data['person1']) if data['person1'] else 0
        person2_avg = sum(data['person2']) / len(data['person2']) if data['person2'] else 0

        dt = datetime.strptime(month_key, '%Y-%m')
        result.append({
            'month': month_key,
            'label': dt.strftime('%b %y'),
            person1_key: round(person1_avg),
            person2_key: round(person2_avg)
        })

    return result


def analyze_unique_words(messages):
    """Find words unique to each person (used frequently by one, rarely/never by other)."""
    stopwords = {
        'the', 'be', 'to', 'of', 'and', 'a', 'in', 'that', 'have', 'i', 'it', 'for',
        'not', 'on', 'with', 'he', 'as', 'you', 'do', 'at', 'this', 'but', 'his',
        'by', 'from', 'they', 'we', 'say', 'her', 'she', 'or', 'an', 'will', 'my',
        'one', 'all', 'would', 'there', 'their', 'what', 'so', 'up', 'out', 'if',
        'about', 'who', 'get', 'which', 'go', 'me', 'when', 'make', 'can', 'like',
        'time', 'no', 'just', 'him', 'know', 'take', 'people', 'into', 'year',
        'your', 'good', 'some', 'could', 'them', 'see', 'other', 'than', 'then',
        'now', 'look', 'only', 'come', 'its', 'over', 'think', 'also', 'back',
        'after', 'use', 'two', 'how', 'our', 'work', 'first', 'well', 'way', 'even',
        'new', 'want', 'because', 'any', 'these', 'give', 'day', 'most', 'us', 'is',
        'was', 'are', 'been', 'has', 'had', 'were', 'said', 'did', 'having', 'may',
        'im', 'dont', 'yeah', 'oh', 'haha', 'lol', 'yes', 'ok', 'okay', 'gonna',
        'really', 'very', 'more', 'got', 'something', 'much', 'too', 'here', 'still',
        'going', 'things', 'being', 'thing', 'right', 'little', 'wanna', 'today',
        'maybe', 'kind', 'didn', 'feel', 'feeling', 'love', 'reacted', 'message', 'loved', 'aloved', 'morning', 'night', 'https', 'com', 'www'
    }

    person1_words = Counter()
    person2_words = Counter()

    for msg in messages:
        if not msg['text']:
            continue

        # Skip reactions
        if msg.get('is_reaction'):
            continue

        # Remove URLs and extract words
        text = re.sub(r'https?://[^\s]+', '', msg['text'])
        words = re.findall(r'\b[a-z]+\b', text.lower())
        words = [w for w in words if w not in stopwords and len(w) > 3]

        if msg['sender'] == PERSON1:
            person1_words.update(words)
        else:
            person2_words.update(words)

    # Find words that are unique or heavily skewed to one person
    person1_unique = []
    person2_unique = []

    # Words person1 uses much more than person2 (3x ratio)
    for word, count in person1_words.most_common(500):
        person2_count = person2_words.get(word, 0)
        if count >= 15 and (person2_count == 0 or count / max(person2_count, 1) > 3):
            person1_unique.append({'word': word, 'count': count, 'other_count': person2_count})
            if len(person1_unique) >= 15:
                break

    # Words person2 uses much more than person1 (3x ratio)
    for word, count in person2_words.most_common(500):
        person1_count = person1_words.get(word, 0)
        if count >= 15 and (person1_count == 0 or count / max(person1_count, 1) > 3):
            person2_unique.append({'word': word, 'count': count, 'other_count': person1_count})
            if len(person2_unique) >= 15:
                break

    # Use lowercase person names for UI compatibility
    person1_key = PERSON1.lower()
    person2_key = PERSON2.lower()

    return {
        person1_key: person1_unique,
        person2_key: person2_unique
    }


def analyze_greetings_and_love(messages):
    """Track morning greetings and 'love' mentions over time."""
    morning_patterns = [
        r'\bgood morning\b',
        r'\bmorning!\b',
        r'\bmorning gorgeous\b',
        r'\bmorning beautiful\b',
        r'\bmorning love\b',
        r'\bgm\b'
    ]

    greetings_by_month = defaultdict(int)
    love_by_month = defaultdict(int)
    total_greetings = 0
    total_love = 0

    for msg in messages:
        if not msg['text'] or not msg['date']:
            continue

        # Skip reactions
        if msg.get('is_reaction'):
            continue

        text_lower = msg['text'].lower()

        try:
            dt = datetime.strptime(msg['date'], '%Y-%m-%d %H:%M:%S')
            month_key = dt.strftime('%Y-%m')

            # Check for morning greetings
            for pattern in morning_patterns:
                if re.search(pattern, text_lower):
                    greetings_by_month[month_key] += 1
                    total_greetings += 1
                    break

            # Count "love" mentions (not "loved" reactions)
            love_matches = len(re.findall(r'\blove\b', text_lower))
            if love_matches > 0:
                love_by_month[month_key] += love_matches
                total_love += love_matches

        except ValueError:
            continue

    # Convert to sorted lists
    greetings_list = []
    love_list = []

    all_months = sorted(set(greetings_by_month.keys()) | set(love_by_month.keys()))
    for month_key in all_months:
        dt = datetime.strptime(month_key, '%Y-%m')
        label = dt.strftime('%b %y')
        greetings_list.append({'month': month_key, 'label': label, 'count': greetings_by_month.get(month_key, 0)})
        love_list.append({'month': month_key, 'label': label, 'count': love_by_month.get(month_key, 0)})

    return {
        'greetings': {
            'total': total_greetings,
            'by_month': greetings_list
        },
        'love': {
            'total': total_love,
            'by_month': love_list
        }
    }


def analyze_late_night_messages(messages):
    """Find late night messages (11pm-4am)."""
    late_night_messages = []
    late_night_count = 0
    by_hour = defaultdict(int)

    for msg in messages:
        if not msg['text'] or not msg['date']:
            continue

        # Skip reactions and short messages
        if msg.get('is_reaction') or len(msg['text']) < 10:
            continue

        try:
            dt = datetime.strptime(msg['date'], '%Y-%m-%d %H:%M:%S')
            hour = dt.hour

            # 11pm (23), midnight (0), 1am, 2am, 3am, 4am
            if hour >= 23 or hour <= 4:
                late_night_count += 1
                by_hour[hour] += 1

                # Collect sample messages (interesting ones)
                if len(msg['text']) > 30 and len(late_night_messages) < 20:
                    late_night_messages.append({
                        'date': msg['date'],
                        'time': dt.strftime('%I:%M %p'),
                        'sender': msg['sender'],
                        'text': msg['text'][:200] + ('...' if len(msg['text']) > 200 else '')
                    })
        except ValueError:
            continue

    return {
        'total': late_night_count,
        'by_hour': [{'hour': h, 'count': by_hour.get(h, 0)} for h in [23, 0, 1, 2, 3, 4]],
        'messages': late_night_messages
    }


def extract_first_messages(messages, count=12):
    """
    Extract the first meaningful messages of the conversation.

    Filters out:
    - Reactions (Loved, Laughed at, etc.)
    - Quoted messages (ending with quotes)
    - System messages (__kIM...)
    - Duplicate content
    - Spotify Wrapped share links (not actual tracks)
    """
    seen_texts = set()
    first_msgs = []

    for msg in messages:
        text = msg['text']

        if not text or len(text) < 5:
            continue

        # Skip reactions
        if msg.get('is_reaction'):
            continue

        # Skip system messages
        if text.startswith('__kIM'):
            continue

        # Skip messages that look like encoded data (lots of $ or special chars)
        special_char_count = sum(1 for c in text if c in '$*@#%^&|\\{}<>')
        if special_char_count > 3 or (len(text) < 50 and special_char_count > 2):
            continue

        # Skip quoted messages
        if msg.get('is_quote'):
            continue

        # Skip wrapped/share links (not actual tracks)
        if 'wrapped/share' in text:
            continue

        # Dedup by normalized first 50 chars
        text_normalized = re.sub(r'["\'\.,!?]', '', text.lower()[:50]).strip()
        if text_normalized in seen_texts:
            continue
        seen_texts.add(text_normalized)

        # Extract Spotify track URL if present
        spotify_url = None
        spotify_match = re.search(r'https://open\.spotify\.com/track/([a-zA-Z0-9]+)', text)
        if spotify_match:
            spotify_url = f'https://open.spotify.com/track/{spotify_match.group(1)}'

        first_msgs.append({
            'sender': msg['sender'],
            'text': text,
            'date': msg['date'],
            'spotify_url': spotify_url
        })

        if len(first_msgs) >= count:
            break

    return first_msgs


def main():
    print("Loading messages from database...")
    messages = load_messages()
    print(f"Loaded {len(messages)} messages")

    stats = {}

    print("\nExtracting first messages...")
    stats['first_messages'] = extract_first_messages(messages)

    print("Analyzing emojis...")
    stats['emojis'] = analyze_emojis(messages)

    print("Extracting Spotify links...")
    stats['spotify'] = extract_spotify_links(messages)

    print("Counting voice memos...")
    stats['voice_memos'] = count_voice_memos(messages)

    print("Analyzing word frequency...")
    stats['words'] = analyze_word_frequency(messages)

    print("Detecting poetry...")
    stats['poetry'] = detect_poetry(messages)

    print("Analyzing messaging patterns...")
    stats['patterns'] = analyze_messaging_patterns(messages)

    print("Detecting milestones...")
    stats['milestones'] = detect_milestones(messages)

    print("Analyzing response times...")
    stats['response_times'] = analyze_response_times(messages)

    print("Analyzing message length evolution...")
    stats['message_length'] = analyze_message_length_evolution(messages)

    print("Analyzing unique words...")
    stats['unique_words'] = analyze_unique_words(messages)

    print("Analyzing greetings and love mentions...")
    greetings_love = analyze_greetings_and_love(messages)
    stats['greetings'] = greetings_love['greetings']
    stats['love_over_time'] = greetings_love['love']

    print("Analyzing late night messages...")
    stats['late_night'] = analyze_late_night_messages(messages)

    # Add basic stats
    person1_count = sum(1 for m in messages if m['sender'] == PERSON1)
    person2_count = sum(1 for m in messages if m['sender'] == PERSON2)
    attachments_count = sum(1 for m in messages if m['has_attachments'])

    # Use lowercase person names for UI compatibility
    person1_key = PERSON1.lower()
    person2_key = PERSON2.lower()

    stats['basic'] = {
        'total_messages': len(messages),
        f'{person1_key}_sent': person1_count,
        f'{person2_key}_sent': person2_count,
        'messages_with_attachments': attachments_count,
        'date_range': {
            'start': messages[0]['date'] if messages else None,
            'end': messages[-1]['date'] if messages else None
        }
    }

    print(f"\nWriting results to {OUTPUT_PATH}...")
    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(stats, f, indent=2, ensure_ascii=False)

    print("\n✓ Analysis complete!")
    print(f"\nSummary:")
    print(f"  Total messages: {stats['basic']['total_messages']}")
    # Use the dynamic person keys for emoji totals
    emoji_total = sum(data['total'] for data in stats['emojis'].values() if isinstance(data, dict) and 'total' in data)
    print(f"  Emojis found: {emoji_total}")
    print(f"  Spotify links: {stats['spotify']['total']}")
    print(f"  Potential poetry: {stats['poetry']['total_found']}")
    print(f"  Unique words: {stats['words']['unique_words']}")
    print(f"  Longest streak: {stats['patterns']['longest_streak_days']} days")

if __name__ == '__main__':
    main()
