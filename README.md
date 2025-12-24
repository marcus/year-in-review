# Year in Review

Create a beautiful, animated retrospective of your relationship from iMessage conversations.

A Spotify Wrapped-style website celebrating your relationship with message statistics, emoji patterns, shared Spotify songs, photo galleries, curated moments, and month-by-month timelines.

## Screenshots

### Hero Section
![Hero Section](public/screenshots/hero.png)

### Messaging Rhythm
![Messaging Rhythm](public/screenshots/messaging-rhythm.png)

### Conversation Insights
![Conversation Insights](public/screenshots/conversation-insights.png)

## Prerequisites

- **macOS** (required for iMessage access)
- **Full Disk Access** permission for Terminal (Technical requirement to read the local iMessage database)
- **Node.js 18+**
- **Python 3.9+**
- **Spotify Developer account** (optional, for song metadata)

## Quick Start

### 1. Grant Full Disk Access

System Preferences → Security & Privacy → Privacy → Full Disk Access → Add Terminal

> [!NOTE]
> **Why is this needed?** macOS protects your iMessage database (`~/Library/Messages/chat.db`) with strict sandbox permissions. Full Disk Access is required for the Python scripts to read this local file. **No data is ever sent to a server;** everything is processed locally on your machine.

### 2. Run Setup Wizard

```bash
# Install dependencies
pip install -r scripts/requirements.txt

# Run interactive setup wizard
python3 scripts/setup.py

# Or use demo mode (no iMessage access needed)
python3 scripts/setup.py --demo

# Or quick setup with defaults
python3 scripts/setup.py --quick
```

The setup wizard will guide you through:
- Finding your chat ID
- Configuring names and dates
- Extracting messages and images
- Analyzing conversation data
- Building your site configuration

### 3. Add Your Hero Photo

```bash
cp /path/to/your-photo.jpg public/images/hero.jpg
```

### 4. Preview

```bash
npm install
npm run dev
```

### 5. Build for Production

```bash
npm run build
# Deploy the dist/ folder to your hosting provider
```

## Manual Setup (Alternative)

If you prefer manual control over the setup process:

### Find Your Chat ID

```bash
python3 scripts/find_chat.py
```

### Configure

```bash
cp config.example.yaml config.yaml
# Edit config.yaml with your names, chat_id, and dates
```

### Extract & Analyze Data

```bash
python3 scripts/extract_messages.py
python3 scripts/analyze_messages.py
python3 scripts/extract_images.py
python3 scripts/build_config.py
```

## Configuration

The `config.yaml` file controls all aspects of your Year in Review:

- **Personal information**: Names, chat ID, date ranges
- **Sections**: Toggle individual sections on/off via `sections.enabled`
- **Theme**: Color scheme customization
- **Content**: Curated moments, poetry, custom messages

See `config.example.yaml` for full documentation of all available options.

## Customization

### Toggle Sections

Edit `sections.enabled` in config.yaml to show/hide:
- Message statistics
- Emoji patterns
- Spotify integration
- Photo gallery
- Curated moments
- Monthly timeline

### Add Curated Content

Create JSON files in `examples/curated-content/`:
- `moments.json` - Special conversation highlights
- `poetry.json` - Custom poems or quotes
- `playlists.json` - Spotify playlist metadata

### Create Custom Sections

See `templates/README.md` for instructions on building new section types.

### Customize Theme

Edit the `theme` section in config.yaml:
- Primary and accent colors
- Font families
- Animation speeds
- Layout preferences

## What It Creates

Your Year in Review website includes:

- **📊 Message Statistics**: Total messages, daily averages, conversation patterns
- **😊 Top Emojis**: Most-used emojis with usage counts
- **🎵 Shared Spotify Songs**: Songs you listened to together (requires Spotify API)
- **📸 Photo Gallery**: Images from your conversations
- **📝 Curated Moments**: Hand-picked conversation highlights
- **📅 Month-by-Month Timeline**: Relationship milestones and patterns

## Spotify Integration (Optional)

To include Spotify tracks:

1. Create a Spotify Developer account at [developer.spotify.com](https://developer.spotify.com)
2. Create a new app and get your Client ID and Client Secret
3. Create `.env` file:

```bash
SPOTIFY_CLIENT_ID=your_client_id
SPOTIFY_CLIENT_SECRET=your_client_secret
```

4. Run the Spotify fetch script:

```bash
python3 scripts/fetch_spotify_tracks.py
```

## Troubleshooting

### "No messages found"

- Verify you have the correct `chat_id` by running `python3 scripts/find_chat.py`
- Ensure you're searching for the right phone number or contact name
- Check that Full Disk Access is granted to Terminal

### "Permission denied" on chat.db

- System Preferences → Security & Privacy → Privacy → Full Disk Access
- Add Terminal to the allowed applications
- Restart Terminal after granting access

### Spotify tracks not loading

- Verify `.env` file exists with valid credentials
- Check Spotify Developer dashboard for API quota limits
- Run `python3 scripts/fetch_spotify_tracks.py` manually to see error messages

### Setup wizard crashes

- Ensure all dependencies are installed: `pip install -r scripts/requirements.txt`
- Check Python version is 3.9 or higher: `python3 --version`
- Run with `--demo` flag to test without iMessage access

## Project Structure

```
year-in-review/
├── scripts/          # Python data extraction and analysis
│   ├── setup.py      # Interactive setup wizard
│   ├── extract_messages.py
│   ├── analyze_messages.py
│   └── ...
├── src/              # React/TypeScript frontend
├── public/           # Static assets
├── templates/        # Section templates
├── config.yaml       # Your configuration
└── data/             # Generated data files
```

## Development

### Run Development Server

```bash
npm install
npm run dev
```

### Build for Production

```bash
npm run build
```

### Type Checking

```bash
npm run type-check
```

### Linting

```bash
npm run lint
```

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

When contributing:
- Follow existing code style and conventions
- Add tests for new features
- Update documentation as needed
- Keep commits focused and atomic

## License

MIT License

Copyright (c) 2025 Marcus Vorwaller

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
