# Month Narrative JSON Schema

## File Location
`src/data/months/{YYYY-MM}.json`

## Schema

```json
{
  "month": "YYYY-MM",
  "title": "Month Name YYYY",
  "subtitle": "Optional subtitle or combined month label",
  "theme": "2-5 word theme for the month",
  "summary": "2-4 paragraph narrative summary. Use \\n\\n for paragraph breaks.",
  "stats": {
    "message_count": 1234,
    "marcus_sent": 600,
    "bonnie_sent": 634,
    "voice_memos": 45,
    "photos_shared": 89,
    "songs_shared": 12
  },
  "quotes": [
    {
      "date": "YYYY-MM-DD HH:MM:SS",
      "sender": "Person1Name | Person2Name",
      "text": "Exact message text with emojis",
      "context": "Optional 1-sentence context for why this quote matters"
    }
  ],
  "poems": [
    {
      "date": "YYYY-MM-DD HH:MM:SS",
      "sender": "Person1Name | Person2Name",
      "text": "Full poem text with line breaks preserved",
      "title": "Optional title if known",
      "type": "text | image",
      "image_filename": "img_0123.heic (only if type=image)",
      "context": "Context about when/why this poem was shared"
    }
  ],
  "songs": [
    {
      "url": "https://open.spotify.com/track/...",
      "date": "YYYY-MM-DD HH:MM:SS",
      "sender": "Person1Name | Person2Name",
      "context": "Optional context about why this song was shared"
    }
  ],
  "photos": [
    {
      "filename": "img_0123.heic",
      "date": "YYYY-MM-DD HH:MM:SS",
      "sender": "Person1Name | Person2Name",
      "caption": "Optional caption describing the photo"
    }
  ],
  "milestones": [
    {
      "date": "YYYY-MM-DD",
      "type": "first_date | trip | milestone | event | celebration",
      "title": "Short title",
      "description": "1-2 sentence description"
    }
  ],
  "top_emojis": [
    { "emoji": "...", "count": 123 }
  ]
}
```

## Field Details

### poems[]
- **Include ALL poems found** - these are precious
- Preserve exact line breaks in text
- For image poems, include both filename and transcribed text if available
- `type`: "text" for inline poems, "image" for photo attachments

### quotes[]
- **Max 12 quotes per month**
- Order chronologically by date
- `context` is optional - only include if the quote needs explanation

### songs[]
- **Max 8 songs per month**
- Include only tracks (not playlists, albums, or wrapped shares)

### photos[]
- **Max 20-30 photos per month**
- Prioritize photos with recognizable moments over screenshots
- Include variety across different days of the month
- Exclude photos that ARE poems (those go in poems[] with type=image)

### milestones[]
- Only include significant events
- Types: `first_date`, `trip`, `milestone`, `event`, `celebration`

### top_emojis[]
- Top 5 emojis used this month by both people combined
