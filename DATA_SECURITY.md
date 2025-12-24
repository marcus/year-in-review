# Data Security & Sanitization Guide

This document outlines how this project protects real iMessage data and prevents accidental leakage of sensitive information.

## Overview

The Year in Review project processes real iMessage conversation data, but commits only anonymized/generic data to version control. Real conversation data stays on the user's machine.

## File Protection

### Files That Should NEVER Be Committed

```
/stats.json                 # Generated from real messages (root)
/images.json                # Generated from real images (root)
config.yaml                 # Contains real names and chat_id
src/data/stats.local.json   # Real message statistics
src/data/images.local.json  # Real image metadata
public/images/*            # Photos that may show real people
```

These files are protected in `.gitignore`.

### Files That Are Safe to Commit

```
src/data/stats.json        # Anonymized template
src/data/images.json       # Anonymized template
src/data/config.json       # Example config structure (no real data)
src/components/            # Component code
scripts/                   # Processing scripts
src/utils/                 # Utility functions
```

## Configuration Management

### Production Setup

Create a local configuration file with real data (not committed):

```bash
cp config.yaml config.local.yaml
# Edit config.local.yaml with real names and chat_id
```

In `config.local.yaml`:
```yaml
people:
  person1:
    name: "Alice"           # Real name
    short_name: "Alice"
    color: "#007AFF"
  person2:
    name: "Bob"             # Real name
    short_name: "Bob"
    color: "#FF2D55"

imessage:
  chat_id: 123             # Real chat ID from find_chat.py
  db_path: "~/Library/Messages/chat.db"
  output_db: "messages.db"  # Will be created from real data
```

## Data Pipeline

1. **Extract Phase** (Local Only)
   ```bash
   python scripts/find_chat.py              # Find chat ID
   python scripts/extract_messages.py       # Extract to messages.db
   ```
   These create `messages.db` which is `.gitignored`.

2. **Analyze Phase** (Local Only)
   ```bash
   python scripts/analyze_messages.py       # Generate stats.json
   ```
   This creates real `stats.json` with actual conversation data.

3. **Anonymize Phase** (Before Git)
   The real `stats.json` is replaced with anonymized version:
   - Same message counts (preserved accuracy)
   - Generic/example message text
   - Real emoji patterns and statistics
   - No actual conversation content

4. **Deploy Phase**
   Commit only:
   - Anonymized `stats.json`
   - Component code
   - Configuration structure
   - Build outputs

## Auditing for Real Data

### Automated Audit

Before committing, run the audit script:

```bash
python scripts/audit_sensitive_data.py
```

This checks for:
- Real names (Marcus, Joe, Alice, Bob, etc.)
- Phone numbers and email addresses
- Chat IDs and identifiers
- Long conversation text fragments

### Pre-commit Hook (Optional)

Create `.git/hooks/pre-commit`:

```bash
#!/bin/sh
python scripts/audit_sensitive_data.py
if [ $? -ne 0 ]; then
    echo "❌ Commit blocked: Sensitive data detected"
    echo "Run: python scripts/audit_sensitive_data.py"
    exit 1
fi
```

Make executable:
```bash
chmod +x .git/hooks/pre-commit
```

## What Real Data Exists (Not in Git)

- **messages.db**: SQLite database with 9,762+ real messages
  - Message text, timestamps, sender information
  - Attachments metadata
  - Created only during extraction, never committed

- **Extracted messages**: In-memory during analysis
  - Processed to extract statistics
  - Never saved to raw form in committed files

- **config.yaml**: Local copy with real names
  - chat_id for identifying the conversation
  - Person names as they appear in messages
  - Not committed (in `.gitignore`)

## What Gets Committed (Anonymized)

- **stats.json**: Statistical aggregates only
  - Message counts by hour/day/month (real but aggregated)
  - Emoji frequencies (real data)
  - Word frequencies (generic stop-words)
  - Example message snippets (never real content)

- **config.json**: Configuration structure example
  - Shows format, not real values
  - Safe to commit

## Security Best Practices

1. **Never commit** raw message text
   ```
   ❌ WRONG: "text": "Hey, I love you so much..."
   ✅ RIGHT: "text": "Example message"
   ```

2. **Aggregate sensitive data**
   ```
   ❌ WRONG: User IDs, real names in data files
   ✅ RIGHT: Anonymous person1/person2 labels, counts
   ```

3. **Use local-only files** for real configuration
   ```
   ✅ config.yaml → .gitignored locally
   ✅ messages.db → .gitignored locally
   ✅ stats.json → .gitignored (after generating real version)
   ```

4. **Protect images**
   ```
   ❌ WRONG: Commit hero.jpg with faces
   ✅ RIGHT: Placeholder or anonymized image
   ```

### Automatic Data Fallback

The project uses a Vite plugin (`dataFallback`) to handle the decoupling of real user data from the codebase:

1.  **Imports**: Components import data normally: `import stats from '../data/stats.json'`.
2.  **Fallback**: At build/dev time, Vite checks if `src/data/stats.json` exists.
3.  **Redirection**: If missing, Vite automatically redirects the import to `src/data/stats.example.json`.
4.  **Security**: `src/data/*.json` (except `*.example.json`) is ignored by Git, ensuring personal data generated by scripts is never committed.

### Verification Checklist

Before each commit:

- [ ] Run `python scripts/audit_sensitive_data.py`
- [ ] Verify no new `.db` files are in staging
- [ ] Check that `config.yaml` is in `.gitignore`
- [ ] Confirm `stats.json` contains only generic example data
- [ ] Review `messages.db` is not in git history

## Cleanup Commands

If real data was accidentally committed:

```bash
# Remove from git history (careful!)
git filter-branch --tree-filter 'rm -f messages.db config.yaml stats.json' HEAD

# Or use BFG Repo-Cleaner (recommended)
bfg --delete-files messages.db

# Verify removal
git log --all --full-history -- messages.db
```

## Questions?

This project balances functionality with privacy. The goal is:
- Users can build their own year-in-review with real data
- Version control remains free of sensitive information
- Audit trails exist to prevent accidental leaks
- Example data allows development without real conversations

For questions about data handling, see this file.
