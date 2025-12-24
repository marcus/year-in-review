# Year in Review: Complete Setup Guide

This guide provides detailed step-by-step instructions for setting up Year in Review on your macOS system.

## Table of Contents

1. [System Requirements](#system-requirements)
2. [Grant Full Disk Access](#grant-full-disk-access)
3. [Find Your iMessage Chat ID](#find-your-imessage-chat-id)
4. [Configure the Project](#configure-the-project)
5. [Install Dependencies](#install-dependencies)
6. [Extract and Analyze Messages](#extract-and-analyze-messages)
7. [Add Your Hero Photo](#add-your-hero-photo)
8. [Preview Your Year in Review](#preview-your-year-in-review)
9. [Build for Production](#build-for-production)
10. [Customization Options](#customization-options)
11. [Troubleshooting](#troubleshooting)

---

## System Requirements

Before starting, ensure you have:

- **macOS** (required for iMessage access)
- **Node.js 18 or higher** ([Download](https://nodejs.org/))
- **Python 3.9 or higher** (pre-installed on most macOS systems)
- **Terminal app** (or any terminal emulator)
- **Spotify Developer account** (optional, only if you want song metadata)

### Check Your Current Versions

```bash
# Check Node.js version
node --version

# Check Python version
python3 --version

# Check npm version
npm --version
```

---

## Grant Full Disk Access

Year in Review needs to read your iMessage database, which is in a protected location. You must grant Full Disk Access to Terminal.

### Step-by-Step Instructions

1. **Open System Settings**
   - Click the Apple menu → System Settings (or System Preferences on older macOS)

2. **Navigate to Privacy & Security**
   - Select "Privacy & Security" in the left sidebar

3. **Open Full Disk Access**
   - Scroll down and click "Full Disk Access"
   - Click the lock icon at the bottom left to unlock settings (enter your password if prompted)

4. **Add Terminal**
   - Click the "+" button at the bottom of the Full Disk Access list
   - Navigate to Applications → Utilities → Terminal
   - Click "Open"
   - Terminal should now appear in the Full Disk Access list

5. **Lock the settings** (optional but recommended)
   - Click the lock icon to prevent accidental changes

### Verify Permission

You should now see something like:
```
✓ Terminal
```

in the Full Disk Access list.

---

## Find Your iMessage Chat ID

The chat ID uniquely identifies your conversation in the iMessage database.

### Running the Chat Finder

1. **Open Terminal** in the project directory:
   ```bash
   cd /path/to/year-in-review
   ```

2. **Run the find_chat script:**
   ```bash
   python3 scripts/find_chat.py
   ```

3. **Output will look like:**
   ```
   Found 12 conversations:

   ID: 123456789 | Name: John Doe | Messages: 5,234
   ID: 987654321 | Name: Jane Smith | Messages: 8,102
   ...
   ```

4. **Note the chat ID** for the conversation you want to analyze

### If No Conversations Are Found

- Verify Full Disk Access is granted to Terminal (see previous section)
- Restart Terminal and try again
- Ensure you have messages in the iMessage database

---

## Configure the Project

### Step 1: Copy the Example Config

```bash
cp config.example.yaml config.yaml
```

### Step 2: Edit config.yaml

Open `config.yaml` in your preferred text editor:

```bash
nano config.yaml
# or use any editor you prefer (vim, VS Code, etc.)
```

### Step 3: Update Required Fields

**PEOPLE SECTION** - Update with your names:
```yaml
people:
  person1:
    name: "Your Name"          # Your actual name
    short_name: "You"          # Short version for display
    color: "#007AFF"           # Blue for you
  person2:
    name: "Other Person"       # Their actual name
    short_name: "Them"         # Short version for display
    color: "#FF2D55"           # Pink for them
```

**IMESSAGE SECTION** - Add your chat_id:
```yaml
imessage:
  chat_id: "YOUR_CHAT_ID_HERE"  # Replace with the ID from find_chat.py
  db_path: "~/Library/Messages/chat.db"  # Usually correct, don't change
  output_db: "messages.db"       # Where to save extracted data
```

**DATES SECTION** - Set your date range:
```yaml
dates:
  start: "2024-01-01"            # First day to include
  end: "2024-12-31"              # Last day to include
  title: "2024"                  # Year to display
  display_range: "January 1 - December 31, 2024"  # For display
```

**HERO SECTION** - Customize the main page:
```yaml
hero:
  title: "{person1.name} & {person2.name} in 2024"  # Use template variables
  subtitle: "A year in messages"
  photo: "hero.jpg"              # Must be in public/images/
  alt_text: "Photo of [names]"   # Accessibility text
```

### Step 4: Review Other Settings (Optional)

The config file includes many optional settings for customizing sections, colors, and Spotify integration. Most defaults work well, but you can adjust:

- **Sections**: Enable/disable specific sections in `sections.enabled`
- **Theme**: Customize colors in the `theme` section
- **Spotify**: Set `enabled: true` if you want song metadata (requires API credentials)

### Step 5: Save and Close

Save the file (Ctrl+X then Y in nano, or your editor's save command).

---

## Install Dependencies

### Node.js Dependencies

Install JavaScript packages:

```bash
npm install
```

This reads `package.json` and installs all required packages to `node_modules/`.

### Python Dependencies

Install Python packages:

```bash
pip install -r scripts/requirements.txt
```

This installs packages needed for data extraction and analysis.

### Check Installation

Verify everything installed correctly:

```bash
npm list react
python3 -c "import sqlite3; print('✓ Python dependencies OK')"
```

---

## Extract and Analyze Messages

Run these scripts in order. Each one builds on the previous step.

### Step 1: Extract Messages

```bash
python3 scripts/extract_messages.py
```

**What it does:**
- Reads your iMessage database
- Filters messages by the date range in config.yaml
- Creates `messages.db` with all messages from that period
- Extracts attachments and media

**Expected output:**
```
Starting extract from iMessage database...
Found 2,345 messages
Extracted 156 images
Extracted 78 video files
Messages saved to messages.db
✓ Complete
```

### Step 2: Analyze Messages

```bash
python3 scripts/analyze_messages.py
```

**What it does:**
- Analyzes message patterns
- Calculates statistics (word frequency, emoji usage, etc.)
- Identifies top conversation topics
- Generates `src/data/messages.json` with analysis results

**Expected output:**
```
Analyzing 2,345 messages...
✓ Found 1,234 unique words
✓ Found 89 unique emojis
✓ Calculated daily patterns
Analysis complete: src/data/messages.json
```

### Step 3: Extract Images

```bash
python3 scripts/extract_images.py
```

**What it does:**
- Extracts images and videos from messages
- Creates thumbnails for the photo gallery
- Saves to `public/images/gallery/`

**Expected output:**
```
Extracting media files...
✓ Extracted 156 images
✓ Created 156 thumbnails
✓ Extracted 78 videos
Media files ready: public/images/gallery/
```

### Step 4: Build Config

```bash
python3 scripts/build_config.py
```

**What it does:**
- Validates your config.yaml
- Converts it to JSON format
- Saves to `src/data/config.json` for use by the React app
- Applies theme colors and section settings

**Expected output:**
```
Building configuration...
✓ Validated all required fields
✓ Applied theme colors
✓ Built section configuration
Config ready: src/data/config.json
```

---

## Add Your Hero Photo

The hero image is the main background photo for your year in review.

### Step 1: Prepare Your Photo

Choose a high-quality photo of both people. Recommended:
- **Format:** JPG, PNG, or WebP
- **Size:** At least 1200×800 pixels
- **Aspect ratio:** 16:9 or wider

### Step 2: Copy to Project

```bash
cp /path/to/your-photo.jpg public/images/hero.jpg
```

Replace `/path/to/your-photo.jpg` with the actual path to your photo file.

**Example:**
```bash
cp ~/Desktop/our-photo.jpg public/images/hero.jpg
```

### Step 3: Verify

Check that the file exists:
```bash
ls -lh public/images/hero.jpg
```

You should see something like:
```
-rw-r--r-- 1 user staff 2.5M Dec 23 12:00 public/images/hero.jpg
```

---

## Preview Your Year in Review

Now you can see your year in review locally.

### Step 1: Start Development Server

```bash
npm run dev
```

You'll see output like:
```
  ➜  Local:   http://localhost:5173/
  ➜  press h to show help
```

### Step 2: Open in Browser

Click the link or open http://localhost:5173/ in your web browser.

### Step 3: Review and Test

- Scroll through all sections
- Check that images appear correctly
- Verify names and colors are correct
- Check that the date range is accurate

### Step 4: Make Changes (Optional)

If you want to adjust something:
- Edit `config.yaml`
- Run `python3 scripts/build_config.py` to regenerate config
- Refresh your browser (Cmd+R or Ctrl+R)

### Step 5: Stop the Server

Press `Ctrl+C` in Terminal to stop the development server.

---

## Build for Production

Once you're happy with your year in review, build it for deployment.

### Step 1: Create Production Build

```bash
npm run build
```

This creates a `dist/` folder with optimized, minified files ready for deployment.

**Output:**
```
✓ 234 modules transformed
✓ built in 12.5s
dist/index.html
dist/assets/index.abc123.js (150 KB)
dist/assets/index.def456.css (25 KB)
```

### Step 2: Deploy

Upload the `dist/` folder to any static hosting provider:

- **Netlify:** Drag and drop the `dist/` folder
- **Vercel:** Connect your GitHub repository
- **GitHub Pages:** Upload `dist/` files to your repo
- **AWS S3:** Upload files with public-read permissions
- **Your own server:** Copy `dist/` to your web server

### Step 3: Share

Once deployed, share the URL with the other person to see your year in review together!

---

## Customization Options

### Toggle Sections

Edit `config.yaml` and modify `sections.enabled`:

```yaml
sections:
  enabled:
    - timeline           # Show timeline
    - message_stats      # Show statistics
    - emoji_usage        # Show emoji section
    # - word_frequency    # Comment out to hide
    # - shared_music      # Comment out to hide
```

Then run: `python3 scripts/build_config.py`

### Add Curated Content

Create custom sections with highlighted moments:

1. **Firsts** (first messages, moments):
   ```bash
   cp examples/curated-content/firsts.example.json curated-content/firsts.json
   # Edit to add your own firsts
   ```

2. **Monthly highlights**:
   ```bash
   cp examples/curated-content/months/YYYY-MM.example.json curated-content/months/2024-01.json
   # Add highlights for January 2024
   ```

3. **Poetry/quotes**:
   ```bash
   cp examples/curated-content/poetry.example.json curated-content/poetry.json
   # Add your favorite quotes or poetry
   ```

### Change Colors

Edit the `theme` section in `config.yaml`:

```yaml
theme:
  bg_primary: "#FFFFFF"      # Main background
  text_primary: "#000000"    # Main text
  accent_primary: "#007AFF"  # Primary color (usually person1)
  accent_secondary: "#FF2D55"  # Secondary color (usually person2)
  accent_tertiary: "#34C759"  # Accent color
```

Then run: `python3 scripts/build_config.py`

### Create Custom Sections

See `templates/README.md` for instructions on creating completely custom sections.

---

## Troubleshooting

### Common Issues and Solutions

#### "Permission denied" when accessing chat.db

**Problem:** Script can't read your iMessage database.

**Solution:**
1. Verify Full Disk Access is granted to Terminal (see [Grant Full Disk Access](#grant-full-disk-access))
2. Restart Terminal completely (quit and reopen)
3. Try the script again

#### "No messages found" after extraction

**Problem:** The extraction script found 0 messages.

**Checklist:**
1. Run `python3 scripts/find_chat.py` and verify you have the correct chat_id
2. Check that the date range in config.yaml matches when you had conversations
3. Verify Full Disk Access is enabled
4. Try a wider date range (e.g., 2023-01-01 to 2025-12-31)

#### Images not showing in preview

**Problem:** Photos don't appear in the photo gallery.

**Solution:**
1. Run `python3 scripts/extract_images.py` again
2. Check that `public/images/gallery/` has files: `ls public/images/gallery/`
3. Ensure the hero.jpg exists: `ls public/images/hero.jpg`
4. Restart the dev server: `npm run dev`

#### Spotify tracks not loading

**Problem:** Music section shows "loading" or blank.

**Solution:**
1. Spotify integration is optional; you can disable it by setting `spotify.enabled: false` in config.yaml
2. To enable it, create a `.env` file in the project root:
   ```bash
   SPOTIFY_CLIENT_ID=your_client_id
   SPOTIFY_CLIENT_SECRET=your_client_secret
   ```
3. Get credentials from https://developer.spotify.com/dashboard/
4. Run `python3 scripts/fetch_spotify_tracks.py`

#### Weird characters in names or messages

**Problem:** Non-English characters (emoji, accents) appear incorrectly.

**Solution:**
1. Ensure config.yaml is saved as UTF-8 (not ANSI)
2. In nano: press Ctrl+T, then Ctrl+X to check encoding
3. Try re-running the analysis: `python3 scripts/analyze_messages.py`

#### Development server won't start

**Problem:** `npm run dev` gives an error.

**Solution:**
1. Delete `node_modules/` and reinstall:
   ```bash
   rm -rf node_modules
   npm install
   ```
2. Clear npm cache: `npm cache clean --force`
3. Try again: `npm run dev`

#### Build produces errors

**Problem:** `npm run build` fails.

**Solution:**
1. Check that all data files exist:
   ```bash
   ls src/data/messages.json
   ls src/data/config.json
   ```
2. If missing, re-run the Python scripts:
   ```bash
   python3 scripts/extract_messages.py
   python3 scripts/analyze_messages.py
   python3 scripts/build_config.py
   ```

### Getting Help

If you encounter other issues:

1. **Check the README.md** for a quick reference
2. **Review config.yaml** to ensure all settings are correct
3. **Check console errors** in the browser (open Developer Tools with F12)
4. **Review script output** for error messages

---

## Next Steps

Once your year in review is live:

- **Share the URL** with the other person
- **Customize further** by editing curated content
- **Export a PDF** by using your browser's print function
- **Update annually** by changing the date range in config.yaml

Enjoy your year in review! 🎉
