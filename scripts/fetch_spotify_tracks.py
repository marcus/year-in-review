#!/usr/bin/env python3
"""Fetch Spotify track metadata for all shared songs."""

import json
import re
import base64
import urllib.request
import urllib.parse
import time
import os

# Load from .env file
def load_env():
    env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                if '=' in line and not line.startswith('#'):
                    key, val = line.strip().split('=', 1)
                    os.environ[key] = val

load_env()
CLIENT_ID = os.environ.get("SPOTIFY_CLIENT_ID")
CLIENT_SECRET = os.environ.get("SPOTIFY_CLIENT_SECRET")

def get_access_token():
    """Get Spotify access token using client credentials flow."""
    if not CLIENT_ID or not CLIENT_SECRET:
        raise ValueError("Missing SPOTIFY_CLIENT_ID or SPOTIFY_CLIENT_SECRET in .env file")

    credentials = base64.b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode()

    data = urllib.parse.urlencode({"grant_type": "client_credentials"}).encode()
    req = urllib.request.Request(
        "https://accounts.spotify.com/api/token",
        data=data,
        headers={
            "Authorization": f"Basic {credentials}",
            "Content-Type": "application/x-www-form-urlencoded"
        }
    )

    with urllib.request.urlopen(req) as response:
        return json.loads(response.read())["access_token"]

def get_track_info(track_id, token):
    """Fetch track metadata from Spotify API."""
    req = urllib.request.Request(
        f"https://api.spotify.com/v1/tracks/{track_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read())
            return {
                "id": track_id,
                "name": data["name"],
                "artist": ", ".join(a["name"] for a in data["artists"]),
                "album": data["album"]["name"],
                "album_art": data["album"]["images"][1]["url"] if len(data["album"]["images"]) > 1 else data["album"]["images"][0]["url"],
                "album_art_small": data["album"]["images"][-1]["url"],
                "preview_url": data.get("preview_url"),
                "spotify_url": data["external_urls"]["spotify"]
            }
    except Exception as e:
        print(f"  Error fetching {track_id}: {e}")
        return None

def extract_track_id(url):
    """Extract track ID from Spotify URL."""
    match = re.search(r'track/([a-zA-Z0-9]+)', url)
    return match.group(1) if match else None

def main():
    print("Loading stats.json...")
    stats_path = os.path.join(os.path.dirname(__file__), '..', 'src', 'data', 'stats.json')

    if not os.path.exists(stats_path):
        print(f"Error: stats.json not found at {stats_path}")
        print("Please run analyze_messages.py first")
        return

    with open(stats_path) as f:
        stats = json.load(f)

    # Get unique track IDs
    track_ids = set()
    for link in stats.get("spotify", {}).get("links", []):
        if "/track/" in link["url"] and "wrapped" not in link["url"]:
            track_id = extract_track_id(link["url"])
            if track_id:
                track_ids.add(track_id)

    print(f"Found {len(track_ids)} unique tracks")

    if not track_ids:
        print("No Spotify tracks found in stats")
        return

    print("Getting access token...")
    try:
        token = get_access_token()
    except ValueError as e:
        print(f"Error: {e}")
        return

    print("Fetching track metadata...")
    tracks = []
    for i, track_id in enumerate(track_ids):
        if i > 0 and i % 10 == 0:
            print(f"  {i}/{len(track_ids)}...")

        info = get_track_info(track_id, token)
        if info:
            tracks.append(info)

        # Rate limiting - Spotify allows ~100 req/s but let's be gentle
        time.sleep(0.05)

    # Sort by name for consistent ordering
    tracks.sort(key=lambda t: t["name"].lower())

    print(f"\nFetched {len(tracks)} tracks")
    print(f"Tracks with previews: {sum(1 for t in tracks if t['preview_url'])}")

    output_path = os.path.join(os.path.dirname(__file__), '..', 'src', 'data', 'spotify_tracks.json')
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w") as f:
        json.dump(tracks, f, indent=2)

    print(f"Saved to {output_path}")

if __name__ == "__main__":
    main()
