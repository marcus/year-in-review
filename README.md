# Year in Review

Create a Spotify Wrapped-style retrospective from iMessage conversations.

## Overview

Year in Review transforms years of iMessage conversations into an interactive web experience. Extract message data, analyze patterns, curate highlights, and generate a personalized multimedia retrospective with stats, timelines, media galleries, and moment selection.

**Key features:**
- Extract and analyze iMessage messages with Python data pipeline
- Configurable section rendering and themeing
- React-based interactive frontend with Framer Motion animations
- YAML configuration for users, dates, theme, and enabled sections
- Support for Spotify integration and image galleries

## Quick Start

### Prerequisites

- Node.js 16+
- Python 3.8+
- macOS with iMessage database access (Full Disk Access required)

### Setup

1. **Clone and install dependencies:**
   ```bash
   cd year-in-review
   npm install
   pip install -r scripts/requirements.txt
   ```

2. **Configure:**
   ```bash
   cp config.example.yaml config.yaml
   cp .env.example .env
   ```
   Edit `config.yaml` with your names, dates, colors, and preferences. Set Spotify credentials in `.env` if desired.

3. **Find your chat ID:**
   ```bash
   python scripts/find_chat.py
   ```
   Look for the conversation and note the `CHAT_ID`. Update `config.yaml`.

4. **Extract and analyze messages:**
   ```bash
   python scripts/extract_messages.py
   python scripts/analyze_messages.py
   python scripts/build_config.py
   ```

5. **Extract images (optional):**
   ```bash
   python scripts/extract_images.py
   ```

6. **Fetch Spotify tracks (optional):**
   ```bash
   python scripts/fetch_spotify_tracks.py
   ```

7. **Build and run:**
   ```bash
   npm run build
   npm run preview
   ```

## Installation

### Node Modules

```bash
npm install
```

Installs React, Vite, Framer Motion, and React Intersection Observer.

### Python Dependencies

```bash
pip install -r scripts/requirements.txt
```

Required packages:
- `pyyaml` – Config loading
- `python-dotenv` – Environment variables
- `requests` – Spotify API calls (optional)

### Environment

Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

Add your Spotify credentials:
```
SPOTIFY_CLIENT_ID=your_client_id
SPOTIFY_CLIENT_SECRET=your_client_secret
```

## Usage

### Data Pipeline

All scripts read from `config.yaml` and output to `src/data/`:

```bash
# Discover your iMessage chat ID
python scripts/find_chat.py [--search "name"] [--limit 20]

# Extract messages from iMessage (requires Full Disk Access)
python scripts/extract_messages.py

# Analyze messages and generate stats
python scripts/analyze_messages.py

# Convert config.yaml to config.json for frontend
python scripts/build_config.py

# Extract image attachments from chat
python scripts/extract_images.py

# Fetch Spotify metadata for shared tracks
python scripts/fetch_spotify_tracks.py
```

### Frontend

```bash
# Development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

## Architecture

**Data Flow:**

```
iMessage DB → extract_messages.py → messages.db
            → analyze_messages.py → stats.json
                                 → images.json
                                 → spotify_tracks.json

config.yaml → build_config.py → config.json
                             ↓
                          React App
                          (useConfig, useSectionEnabled)
```

**Core Modules:**

- **`scripts/`** – Python data pipeline
  - `find_chat.py` – Chat discovery utility
  - `extract_messages.py` – Query and filter iMessage database
  - `analyze_messages.py` – Message statistics and insights
  - `extract_images.py` – Copy attachments to public/images/
  - `fetch_spotify_tracks.py` – Enrich Spotify links with metadata
  - `build_config.py` – Resolve placeholders and generate config.json

- **`src/config/`** – Configuration loader
  - `config.js` – Exports config accessors and helpers

- **`src/context/`** – React context
  - `ConfigContext.jsx` – Provides config to components via hooks

- **`src/components/`** – Feature components
  - `Hero.jsx` – Title, subtitle, photo, date range
  - `App.jsx` – Main layout with conditional section rendering

- **`public/`** – Static assets
  - `robots.txt` – Search engine blocking
  - `images/` – Extracted photos from iMessage

- **`src/data/`** – Generated data
  - `config.json` – Resolved configuration
  - `stats.json` – Message analysis results
  - `images.json` – Image manifest
  - `spotify_tracks.json` – Track metadata (optional)
  - `months/` – Curated monthly content

## Development Setup

### Build Environment

```bash
# Install dependencies
npm install
pip install -r scripts/requirements.txt

# Create .env and config.yaml
cp .env.example .env
cp config.example.yaml config.yaml
```

### Project Structure

```
year-in-review/
├── config.example.yaml       # Configuration template
├── .env.example              # Environment variables template
├── package.json              # Node dependencies
├── vite.config.js            # Vite configuration
├── index.html                # HTML entry point
│
├── scripts/                  # Python data pipeline
│   ├── find_chat.py
│   ├── extract_messages.py
│   ├── analyze_messages.py
│   ├── extract_images.py
│   ├── fetch_spotify_tracks.py
│   ├── build_config.py
│   ├── db.py
│   └── requirements.txt
│
├── src/
│   ├── main.jsx              # React entry point
│   ├── App.jsx               # Main component
│   ├── index.css             # Global styles
│   ├── config/
│   │   └── config.js         # Configuration loader
│   ├── context/
│   │   └── ConfigContext.jsx # React context
│   ├── components/           # Feature components
│   │   ├── Hero.jsx
│   │   └── Hero.css
│   ├── data/                 # Generated data (not committed)
│   │   ├── config.json
│   │   ├── stats.json
│   │   ├── images.json
│   │   └── months/
│   └── animations/           # Animation utilities
│
├── public/
│   ├── robots.txt
│   └── images/               # Extracted photos
│
├── examples/                 # Example data
│   └── curated-content/months/
│
└── templates/                # Custom section templates
```

### Development Workflow

1. **Update config:**
   ```bash
   # Edit config.yaml with user data
   vim config.yaml
   ```

2. **Run data pipeline:**
   ```bash
   python scripts/find_chat.py
   python scripts/extract_messages.py
   python scripts/analyze_messages.py
   python scripts/build_config.py
   ```

3. **Start dev server:**
   ```bash
   npm run dev
   ```

4. **Test in browser:**
   ```
   http://localhost:5173
   ```

### Configuration

Edit `config.yaml` to customize:

```yaml
people:
  person1:
    name: Your Name
    short_name: You
    color: "#007AFF"
  person2:
    name: Partner Name
    short_name: Them
    color: "#FF2D55"

dates:
  start: "2024-01-01"
  end: "2024-12-31"
  title: "2024"
  display_range: "January 1 - December 31, 2024"

hero:
  title: "{person1.name} & {person2.name} in {dates.title}"
  subtitle: "A year in messages"
  photo: "hero.jpg"
  alt_text: "Photo of person1 and person2"

sections:
  enabled:
    - hero
    - by_the_numbers
    - first_messages
    - firsts
    - emoji_section
    - word_cloud
    - message_patterns
    - conversation_insights
    - voice_and_poetry
    - shared_music
    - month_timeline
    - photo_gallery
    - looking_forward

  config:
    # Section-specific settings
    emoji_section:
      limit: 15
    word_frequency:
      exclude_stopwords: true

theme:
  bg_primary: "#0A0E27"
  text_primary: "#FFFFFF"
  accent_primary: "#007AFF"
```

## Tests & Quality Checks

### Data Validation

Verify extracted data:

```bash
# Check message extraction
python scripts/db.py "SELECT COUNT(*) FROM messages"

# Verify stats.json structure
python -c "import json; json.load(open('stats.json'))"
```

### Frontend Build

```bash
# Build and check for errors
npm run build

# Preview production build
npm run preview
```

### Manual Testing

1. Verify all sections render correctly
2. Test section toggling via `config.yaml`
3. Check responsive design on mobile
4. Validate image loading from `public/images/`
5. Test Spotify track display (if integrated)

## Next Steps

- **Component Implementation** – Build remaining feature components (ByTheNumbers, Firsts, EmojiSection, etc.)
- **Custom Sections** – Add support for user-defined sections via templates
- **Month Curation** – Implement monthly narrative editor
- **Deployment** – Configure for static hosting (Vercel, Netlify, GitHub Pages)
- **Advanced Analysis** – Add machine learning for sentiment, topic detection

## Documentation

- `SETUP_GUIDE.md` – Detailed setup and troubleshooting
- `IMPLEMENTATION_PLAN.md` – Complete feature and component specifications
- Config schema and section types in `config.example.yaml`
