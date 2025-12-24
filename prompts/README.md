# Generating "Our Year Together" Monthly Narratives

These prompts help you create rich, narrative monthly summaries for the "Our Year Together" section of your Year in Review.

## Overview

The monthly narrative files (`src/data/months/*.json`) contain:
- Thematic summaries of each month
- Selected meaningful quotes from your conversations
- Poems shared between you
- Spotify songs with context
- Photos and milestones
- Emoji usage statistics

## How to Generate Monthly Narratives

### Prerequisites

1. Complete the main setup wizard first (`python scripts/setup.py`)
2. Have your messages extracted to a local database
3. Install Claude Code or have access to Claude via the API

### Step-by-Step Process

#### 1. Prepare Your Data

Make sure you have run the extraction scripts and have:
- `messages.db` - Your extracted messages database
- `src/data/stats.json` - Statistics from your conversations
- `src/data/images.json` - Extracted images metadata
- `src/data/spotify_tracks.json` - Spotify links from messages

#### 2. Use the Prompts with Claude

For each month you want to generate (e.g., 2025-01, 2025-02, etc.):

**Option A: Using Claude Code (Recommended)**

```bash
# Open Claude Code in your project directory
claude

# Then send the following prompt to Claude:
```

**Prompt to send:**
```
I need help generating a monthly narrative for [MONTH YYYY] (e.g., January 2025).

Please read the files:
1. prompts/month-narrative-prompt.md
2. prompts/month-narrative-format.md

Then follow the instructions in the prompt file to:
1. Query my messages database for messages from [YYYY-MM]
2. Analyze the conversations for that month
3. Generate a narrative JSON file following the schema
4. Save it to src/data/months/[YYYY-MM].json

Use the names from my config.json file (found in src/data/config.json).
```

**Option B: Manual Process**

1. Read both prompt files (`month-narrative-prompt.md` and `month-narrative-format.md`)
2. Query your messages database for the target month:
   ```bash
   python3 db.py "SELECT date, sender, decoded_text, has_attachments FROM messages WHERE strftime('%Y-%m', date) = '2025-01' ORDER BY date"
   ```
3. Provide the query results to Claude along with the prompt instructions
4. Ask Claude to generate the monthly narrative JSON
5. Save the output to `src/data/months/2025-01.json`

#### 3. Repeat for All Months

Generate narratives for all months in your date range. For a full year, you'll create 12 files:
- 2025-01.json
- 2025-02.json
- ... through ...
- 2025-12.json

#### 4. Verify the Output

Each generated file should:
- Follow the exact JSON schema in `month-narrative-format.md`
- Use the correct names from your `config.json`
- Have meaningful quotes, summaries, and context
- Include all poems found (if any)
- List top songs and photos for the month

## Tips for Best Results

1. **Be Patient**: Each month takes 5-10 minutes to generate properly
2. **Review and Edit**: Claude's initial output is a starting point - review and refine the summaries
3. **Add Context**: If Claude misses important context, add it manually to the JSON
4. **Preserve Quotes**: Make sure to keep the exact message text, including emojis
5. **Privacy**: These files will be in your Year in Review site - only include content you're comfortable sharing

## Troubleshooting

**Q: Claude can't access my messages database**
- Make sure `messages.db` exists in your project root
- Check that you have Full Disk Access enabled for Terminal
- Verify the database isn't corrupted: `sqlite3 messages.db "SELECT COUNT(*) FROM messages;"`

**Q: The generated JSON has schema errors**
- Compare against the example files in `src/data/months/`
- Validate the JSON syntax: `python -m json.tool src/data/months/2025-01.json`
- Review the schema requirements in `month-narrative-format.md`

**Q: Narratives feel too generic**
- Provide Claude with more context about your relationship
- Point out specific events or inside jokes to include
- Edit the generated files to add personal touches

## Example Workflow

```bash
# 1. Start Claude Code
claude

# 2. For each month, send:
"Generate monthly narrative for January 2025 using the prompts in /prompts/"

# 3. Claude will:
#    - Read the prompt files
#    - Query your messages
#    - Analyze conversations
#    - Generate the JSON file
#    - Save to src/data/months/2025-01.json

# 4. Review and refine the output
cat src/data/months/2025-01.json

# 5. Repeat for remaining months
```

## What Makes a Good Monthly Narrative?

- **Authentic**: Uses real quotes and captures the genuine mood of the month
- **Thematic**: Has a clear emotional or experiential thread
- **Selective**: 8-12 best quotes, not every message
- **Contextual**: Explains why moments mattered
- **Balanced**: Shows both people's voices
- **Personal**: Includes inside jokes, nicknames, unique relationship elements

---

**Need Help?** If you're stuck, check the example monthly files in `src/data/months/` to see the expected format and style.
