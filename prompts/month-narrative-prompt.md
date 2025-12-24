# Month Narrative Generation Prompt

You are analyzing iMessage conversations between two people for **{MONTH_TITLE}** to create a narrative summary for their year-in-review website.

## Your Task

Read all messages for this month and create a structured narrative that captures the emotional journey, key moments, and relationship development.

## Input Data

Pull messages from your messages database:
```bash
# For a specific month (replace YYYY-MM with your target month, e.g., 2025-01)
python3 db.py "SELECT date, sender, decoded_text, has_attachments FROM messages WHERE strftime('%Y-%m', date) = '{YYYY-MM}' ORDER BY date"
```

For combined months (e.g., Dec-Jan):
```bash
python3 db.py "SELECT date, sender, decoded_text, has_attachments FROM messages WHERE date >= '2025-12-29' AND date < '2026-02-01' ORDER BY date"
```

Also reference:
- `stats.json` - spotify.links, poetry entries filtered by month
- `images.json` - photos filtered by month
- Previous month's narrative (if exists) for continuity

## What to Look For

1. **Relationship milestones**: First dates, first "I love you", trips, meeting family/friends
2. **Emotional moments**: Vulnerable conversations, support during hard times, celebrations
3. **Poems**: Poetry shared in text OR in images (look for has_attachments=1 near poetic discussions)
4. **Inside jokes**: Recurring themes, nicknames, shared references
5. **Growth**: How the relationship deepened over the month
6. **Significant events**: Birthdays, holidays, travel, life changes

## Poetry Detection

Look for poems in two places:

1. **Text poems**: Messages that are:
   - Multi-line with intentional line breaks
   - Contain poetic language, metaphors, emotional depth
   - Referenced as "poem" or "wrote this for you"
   - Already captured in stats.json `poetry` array

2. **Image poems**: Messages where:
   - has_attachments=1 AND nearby messages reference "poem", "wrote", "for you"
   - Cross-reference with images.json by date

Include both the poem text AND context about when/why it was shared.

## Selection Criteria for Quotes

Include messages that are:
- Emotionally significant (declarations of love, vulnerability, gratitude)
- Capture a milestone moment
- Illustrate the month's theme or mood
- Are poetic, funny, or particularly memorable
- **Romantic/intimate moments**: Tastefully include flirty, romantic, or spicy messages that capture the passion and chemistry of the relationship. This is a celebration of love—don't shy away from the heat.

EXCLUDE:
- Reactions (messages starting with "Loved", "Laughed at", etc.)
- Logistics-only messages ("On my way", "Running late")
- Messages ending with quote characters (these are reply-quotes)
- Messages with only URLs (unless particularly meaningful)

## Output

Write to `src/data/months/{YYYY-MM}.json` following the exact schema in `prompts/month-narrative-format.md`

## Guidelines

- Use the actual names of the people in your conversation (configured in your config.json)
- Keep summaries warm but not saccharine
- Preserve exact quote text (including emojis)
- Max 8-12 quotes per month (quality over quantity)
- Max 5-8 songs (pick the most meaningful)
- Max 20-30 photos (representative moments, variety of days)
- Include ALL poems found (these are precious)
- Write 2-4 paragraph summary capturing the month's essence
