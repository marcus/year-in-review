# Year in Review

Create a beautiful, animated retrospective of your relationship from iMessage conversations.

## What It Creates

A Spotify Wrapped-style website celebrating your relationship, featuring:
- 📊 Message statistics and patterns
- 😊 Top emojis used
- 🎵 Shared Spotify songs
- 📸 Photo gallery
- 📝 Curated moments and poetry
- 📅 Month-by-month timeline

## Prerequisites

- **macOS** (required for iMessage access)
- **Full Disk Access** permission for Terminal
- **Node.js 18+**
- **Python 3.9+**
- **Spotify Developer account** (optional, for song metadata)

## Quick Start

### 1. Grant Full Disk Access

System Preferences → Security & Privacy → Privacy → Full Disk Access → Add Terminal

### 2. Find Your Chat ID

```bash
python3 scripts/find_chat.py
```

### 3. Configure

```bash
cp config.example.yaml config.yaml
# Edit config.yaml with your names, chat_id, and dates
```

### 4. Extract & Analyze Data

```bash
pip install -r scripts/requirements.txt
python3 scripts/extract_messages.py
python3 scripts/analyze_messages.py
python3 scripts/extract_images.py
python3 scripts/build_config.py
```

### 5. Add Your Hero Photo

```bash
cp /path/to/your-photo.jpg public/images/hero.jpg
```

### 6. Preview

```bash
npm install
npm run dev
```

### 7. Build for Production

```bash
npm run build
# Deploy the dist/ folder to your hosting provider
```

## Configuration

See `config.example.yaml` for full documentation of all options.

## Customization

- **Toggle sections**: Edit `sections.enabled` in config.yaml
- **Curate content**: Add JSON files to `examples/curated-content/`
- **Create new sections**: See `templates/README.md`
- **Change colors**: Edit `theme` in config.yaml

## Troubleshooting

### "No messages found"
- Verify you have the correct `chat_id` (run `find_chat.py`)
- Check Full Disk Access is granted

### "Permission denied" on chat.db
- System Preferences → Security & Privacy → Full Disk Access → Add Terminal

### Spotify tracks not loading
- Create `.env` with your Spotify credentials
- Run `python3 scripts/fetch_spotify_tracks.py`

## Next Steps

For more detailed setup instructions, see [SETUP_GUIDE.md](./SETUP_GUIDE.md).
