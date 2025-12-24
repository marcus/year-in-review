"""Generate sample/demo data for Year in Review."""

import json
import random
from datetime import datetime
from pathlib import Path

from .utils import get_project_root


def generate_sample_stats(person1: str, person2: str, year: int) -> dict:
    """Generate realistic sample statistics."""
    p1_lower = person1.lower()
    p2_lower = person2.lower()

    total = random.randint(8000, 15000)
    p1_sent = random.randint(int(total * 0.35), int(total * 0.55))
    p2_sent = total - p1_sent

    return {
        "basic": {
            "total_messages": total,
            f"{p1_lower}_sent": p1_sent,
            f"{p2_lower}_sent": p2_sent,
            "total_days": 365,
            "date_range": {"start": f"{year}-01-01", "end": f"{year}-12-31"},
        },
        "first_messages": [
            {
                "sender": person1,
                "text": "Hey, how are you doing?",
                "date": f"{year}-01-01T09:15:00",
                "spotify_url": None,
            },
            {
                "sender": person2,
                "text": "Good! Just woke up",
                "date": f"{year}-01-01T09:16:00",
                "spotify_url": None,
            },
            {
                "sender": person1,
                "text": "Great, want to grab coffee?",
                "date": f"{year}-01-01T09:17:00",
                "spotify_url": None,
            },
        ],
        "patterns": generate_patterns(person1, person2),
        "milestones": {
            "first_i_love_you": [
                {
                    "sender": person1,
                    "text": "I love you",
                    "date": f"{year}-06-20T20:15:00",
                }
            ],
            "first_meeting": [
                {
                    "sender": person1,
                    "text": "Can't wait to see you in person!",
                    "date": f"{year}-02-10T18:30:00",
                }
            ],
            "anniversaries": [
                {
                    "sender": person2,
                    "text": f"Happy anniversary! ❤️",
                    "date": f"{year}-01-15T08:00:00",
                }
            ],
        },
        "greetings": generate_greetings(),
        "emojis": generate_emojis(person1, person2),
        "words": generate_words(person1, person2),
        "spotify": generate_spotify(person1, person2, year),
        "voice_memos": {"total": 0, person1: 0, person2: 0},
        "poetry": {"total_found": 0, "poems": []},
        "months": generate_months_summary(year),
        "late_night": generate_late_night(person1),
        "love_over_time": generate_love_over_time(),
        "response_times": {
            f"{p1_lower}_median_minutes": random.randint(2, 8),
            f"{p2_lower}_median_minutes": random.randint(2, 8),
        },
        "message_length": generate_message_length(person1, person2),
        "unique_words": generate_unique_words(person1, person2),
    }


def generate_patterns(person1: str, person2: str) -> dict:
    """Generate message patterns data."""
    by_hour = [{"hour": h, "count": random.randint(50, 1500)} for h in range(24)]
    by_hour[20]["count"] = max(c["count"] for c in by_hour) + random.randint(100, 300)

    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    by_day = [{"day": d, "count": random.randint(1200, 1700)} for d in days]

    months = [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December"
    ]
    by_month = [{"month": m, "count": random.randint(700, 1200)} for m in months]

    return {
        "total_days_with_messages": random.randint(300, 350),
        "longest_streak_days": random.randint(50, 150),
        "average_messages_per_day": round(random.uniform(20, 40), 1),
        "busiest_hour": 20,
        "busiest_day": "Friday",
        "conversation_starters": {
            person1: random.randint(1000, 1500),
            person2: random.randint(1000, 1500),
        },
        "by_hour": by_hour,
        "by_day": by_day,
        "by_month": by_month,
    }


def generate_greetings() -> dict:
    """Generate greetings data."""
    months = [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December"
    ]
    by_month = [{"month": m, "count": random.randint(25, 45)} for m in months]
    return {"total": sum(m["count"] for m in by_month), "by_month": by_month}


def generate_emojis(person1: str, person2: str) -> dict:
    """Generate emoji usage data."""
    emojis = ["❤️", "😂", "🔥", "😍", "👍", "😎", "🙌", "😄", "💯", "🎉"]

    def make_top_10():
        result = []
        base = random.randint(200, 350)
        for i, emoji in enumerate(emojis):
            count = max(10, base - i * random.randint(15, 30))
            result.append({"emoji": emoji, "count": count})
        return result

    p1_top = make_top_10()
    p2_top = make_top_10()

    return {
        person1: {"total": sum(e["count"] for e in p1_top), "top_10": p1_top},
        person2: {"total": sum(e["count"] for e in p2_top), "top_10": p2_top},
    }


def generate_words(person1: str, person2: str) -> dict:
    """Generate word frequency data."""
    words = [
        "love", "time", "good", "night", "day", "really", "think", "just",
        "feel", "want", "make", "know", "year", "amazing", "beautiful",
        "forever", "happy", "smile", "together", "always"
    ]

    top_20 = [{"word": w, "count": random.randint(50, 500)} for w in words]
    top_20.sort(key=lambda x: x["count"], reverse=True)

    p1_lower = person1.lower()
    p2_lower = person2.lower()

    return {
        "total_words": random.randint(50000, 80000),
        "unique_words": random.randint(4000, 6000),
        "top_20": top_20,
        f"{p1_lower}_top_30": [{"word": w, "count": random.randint(20, 200)} for w in words + ["heart", "light", "dream", "true", "care", "hope", "life", "moment", "sweet", "perfect"]],
        f"{p2_lower}_top_30": [{"word": w, "count": random.randint(20, 200)} for w in words + ["heart", "light", "dream", "true", "care", "hope", "life", "moment", "sweet", "perfect"]],
    }


def generate_spotify(person1: str, person2: str, year: int) -> dict:
    """Generate Spotify data."""
    tracks = [
        ("Perfect Song", "Great Artist"),
        ("Love Song", "Amazing Band"),
        ("Happy Day", "Feel Good Band"),
        ("Together", "Duo Artists"),
        ("Forever", "Romantic Singer"),
    ]

    p1_shared = random.randint(15, 25)
    p2_shared = random.randint(15, 25)

    top_tracks = []
    for i, (title, artist) in enumerate(tracks):
        sender = person1 if i % 2 == 0 else person2
        month = (i * 2) + 1
        top_tracks.append({
            "title": title,
            "artist": artist,
            "shared_by": sender,
            "date": f"{year}-{month:02d}-{random.randint(1, 28):02d}",
        })

    links = []
    for i in range(10):
        sender = person1 if i % 2 == 0 else person2
        month = i + 1
        links.append({
            "url": f"https://open.spotify.com/track/{i+1}",
            "date": f"{year}-{month:02d}-{random.randint(1, 28):02d}",
            "sender": sender,
        })

    return {
        "total": p1_shared + p2_shared,
        f"{person1.lower()}_shared": p1_shared,
        f"{person2.lower()}_shared": p2_shared,
        "top_tracks": top_tracks,
        "links": links,
    }


def generate_months_summary(year: int) -> dict:
    """Generate monthly summary data."""
    highlights = [
        "New Year conversations", "Valentine's Day", "Spring planning",
        "Easter weekend", "Summer begins", "Beach trips",
        "Vacation adventures", "August fun", "Fall planning",
        "Halloween", "Thanksgiving", "Holiday cheer"
    ]
    result = {}
    for month in range(1, 13):
        key = f"{year}-{month:02d}"
        result[key] = {
            "messages": random.randint(700, 1200),
            "images": random.randint(30, 120),
            "highlights": highlights[month - 1],
        }
    return result


def generate_late_night(person1: str) -> dict:
    """Generate late night messaging data."""
    by_hour = [
        {"hour": 23, "count": random.randint(60, 100)},
        {"hour": 0, "count": random.randint(100, 180)},
        {"hour": 1, "count": random.randint(70, 120)},
        {"hour": 2, "count": random.randint(50, 90)},
        {"hour": 3, "count": random.randint(40, 70)},
        {"hour": 4, "count": random.randint(30, 60)},
    ]
    return {
        "total": sum(h["count"] for h in by_hour),
        "by_hour": by_hour,
        "messages": [
            {
                "time": "2:47am",
                "sender": person1,
                "text": "Can't sleep, thinking about you 🌙",
            }
        ],
    }


def generate_love_over_time() -> dict:
    """Generate love mentions over time."""
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    by_month = [{"label": m, "count": random.randint(25, 60)} for m in months]
    return {"total": sum(m["count"] for m in by_month), "by_month": by_month}


def generate_message_length(person1: str, person2: str) -> list:
    """Generate message length over time."""
    p1_lower = person1.lower()
    p2_lower = person2.lower()
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    return [
        {
            "label": m,
            f"{p1_lower}_avg": random.randint(40, 65),
            f"{p2_lower}_avg": random.randint(45, 70),
        }
        for m in months
    ]


def generate_unique_words(person1: str, person2: str) -> dict:
    """Generate unique words per person."""
    words1 = ["definitely", "honestly", "literally", "seriously", "actually", "basically", "totally", "incredibly"]
    words2 = ["honestly", "absolutely", "actually", "literally", "definitely", "truly", "really", "simply"]

    return {
        person1: [{"word": w, "count": random.randint(30, 100)} for w in words1],
        person2: [{"word": w, "count": random.randint(30, 100)} for w in words2],
    }


def generate_monthly_data(person1: str, person2: str, year: int) -> list:
    """Generate 12 monthly data files."""
    themes = [
        ("🎆", "New Year, New Beginnings", "The year started with excitement and new possibilities."),
        ("💕", "Growing Closer", "Love bloomed as we deepened our connection."),
        ("🌸", "Spring Awakening", "New adventures and fresh starts filled our days."),
        ("🌷", "April Showers", "Rainy days meant more cozy conversations."),
        ("☀️", "Summer Dreams", "Warm days and exciting plans ahead."),
        ("🏖️", "Beach Days", "Sun, sand, and endless laughter together."),
        ("🌴", "Adventures", "Exploring new places and making memories."),
        ("🌅", "Golden Days", "Long summer evenings filled with joy."),
        ("🍂", "Fall Colors", "Cozy sweater weather and pumpkin spice."),
        ("🎃", "Spooky Season", "Halloween fun and autumn adventures."),
        ("🦃", "Gratitude", "Thankful for every moment together."),
        ("🎄", "Holiday Magic", "Celebrating the season with love and joy."),
    ]

    months = []
    for month in range(1, 13):
        theme, subtitle, summary = themes[month - 1]
        month_name = datetime(year, month, 1).strftime("%B %Y")

        months.append({
            "month": f"{year}-{month:02d}",
            "theme": theme,
            "title": month_name,
            "subtitle": subtitle,
            "summary": f"{summary}\n\nEvery message brought us closer together.",
            "stats": {
                "message_count": random.randint(600, 1200),
                "voice_memos": random.randint(0, 5),
                "songs_shared": random.randint(1, 8),
                "photos_shared": random.randint(5, 30),
            },
            "quotes": [
                {
                    "text": f"Here's to us and the month ahead",
                    "sender": person1,
                    "date": f"{year}-{month:02d}-01",
                },
                {
                    "text": f"I'm excited to spend this month with you",
                    "sender": person2,
                    "date": f"{year}-{month:02d}-03",
                },
            ],
            "poems": [],
            "milestones": [
                {
                    "title": f"{month_name} memories",
                    "date": f"{year}-{month:02d}-15",
                    "description": f"Another wonderful month together",
                }
            ],
            "photos": [],
            "songs": [
                {
                    "url": f"https://open.spotify.com/track/{month}",
                    "sender": person1 if month % 2 else person2,
                    "context": "Perfect song for the month",
                }
            ],
            "top_emojis": [
                {"emoji": "❤️", "count": random.randint(15, 40)},
                {"emoji": "😊", "count": random.randint(10, 25)},
                {"emoji": theme, "count": random.randint(5, 15)},
            ],
        })

    return months


def generate_config(person1: str, person2: str, year: int, color1: str = "#007AFF", color2: str = "#FF2D55") -> dict:
    """Generate full config.json."""
    return {
        "people": {
            "person1": {"name": person1, "short_name": person1, "color": color1},
            "person2": {"name": person2, "short_name": person2, "color": color2},
        },
        "dates": {
            "start": f"{year}-01-01",
            "end": f"{year}-12-31",
            "title": str(year),
            "display_range": f"January 1 - December 31, {year}",
        },
        "hero": {
            "title": f"{person1} & {person2} in {year}",
            "subtitle": "A year in messages",
            "photo": "default-hero.png",
            "alt_text": f"Photo of {person1} and {person2}",
        },
        "sections": {
            "enabled": [
                "hero",
                "by_the_numbers",
                "first_messages",
                "firsts",
                "emoji_section",
                "word_cloud",
                "message_patterns",
                "conversation_insights",
                "voice_and_poetry",
                "shared_music",
                "month_timeline",
                "photo_gallery",
                "looking_forward",
            ],
            "config": {
                "timeline": {"highlight_count": 10},
                "message_stats": {"show_daily_average": True, "show_totals": True},
                "word_frequency": {"min_frequency": 5},
                "emoji_usage": {"limit": 15},
            },
        },
        "theme": {
            "bg_primary": "#FFFFFF",
            "bg_secondary": "#F5F5F5",
            "bg_accent": "#E8E8E8",
            "bg_tertiary": "#D9D9D9",
            "text_primary": "#000000",
            "text_secondary": "#666666",
            "accent_primary": color1,
            "accent_secondary": color2,
            "accent_tertiary": "#34C759",
            "border_radius": "12px",
            "font_family": "system-ui, -apple-system, sans-serif",
            "transition_duration": "300ms",
        },
        "spotify": {"enabled": False},
    }


def generate_images_manifest() -> dict:
    """Generate images.json manifest."""
    return {"total": 0, "images": []}


def generate_spotify_tracks() -> list:
    """Generate spotify_tracks.json."""
    return [
        {
            "id": str(i),
            "name": f"Sample Song {i}",
            "artist": f"Sample Artist {i}",
            "album": f"Sample Album {i}",
            "album_art": "/images/placeholder.jpg",
            "spotify_url": f"https://open.spotify.com/track/{i}",
        }
        for i in range(1, 11)
    ]


def write_sample_data(person1: str, person2: str, year: int, color1: str = "#007AFF", color2: str = "#FF2D55"):
    """Write all sample data files to the project."""
    root = get_project_root()
    data_dir = root / "src" / "data"
    months_dir = data_dir / "months"

    data_dir.mkdir(parents=True, exist_ok=True)
    months_dir.mkdir(parents=True, exist_ok=True)

    # Write config.json
    config = generate_config(person1, person2, year, color1, color2)
    with open(data_dir / "config.json", "w") as f:
        json.dump(config, f, indent=2)

    # Write stats.json
    stats = generate_sample_stats(person1, person2, year)
    with open(data_dir / "stats.json", "w") as f:
        json.dump(stats, f, indent=2)

    # Write monthly files
    monthly_data = generate_monthly_data(person1, person2, year)
    for month_data in monthly_data:
        month_key = month_data["month"]
        with open(months_dir / f"{month_key}.json", "w") as f:
            json.dump(month_data, f, indent=2)

    # Write images.json
    images = generate_images_manifest()
    with open(data_dir / "images.json", "w") as f:
        json.dump(images, f, indent=2)

    # Write spotify_tracks.json
    spotify = generate_spotify_tracks()
    with open(data_dir / "spotify_tracks.json", "w") as f:
        json.dump(spotify, f, indent=2)

    # Write stickers.json (empty)
    with open(data_dir / "stickers.json", "w") as f:
        json.dump([], f)

    return {
        "config": str(data_dir / "config.json"),
        "stats": str(data_dir / "stats.json"),
        "months": str(months_dir),
        "images": str(data_dir / "images.json"),
        "spotify": str(data_dir / "spotify_tracks.json"),
    }
