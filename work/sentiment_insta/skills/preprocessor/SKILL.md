---
name: preprocessor
description: "Cleaning and filtering of scraped Instagram comments. Filters by language (French only), removes spam/duplicates/too-short comments, enriches with metadata. Input: raw_data/*.json. Output: processed_data/cleaned_comments.csv. Activate after scraping or when the user says 'clean the data', 'cleaning', 'prepare comments'."
---

# Comment Cleaner

Transforms raw JSON files from scraping into a clean, structured CSV, filtering for French language, removing spam and duplicates, ready for sentiment analysis.

## Intent

- **Goal:** produce `processed_data/cleaned_comments.csv` with relevant comment retention rate >= 60% and zero records with empty or malformed fields
- **Optimize for:** quality of retained comments > quantity
- **Sacrifice:** volume — better to lose some valid comments than keep spam
- **Success:** the CSV contains only French, meaningful, deduplicated comments ready for analysis
- **Failure:** spam passing filters, valid comments discarded in bulk, empty fields in CSV

## Gotchas
- **Code-switching comments**: many French users mix French and Arabic/English. The language filter can discard valid comments with some foreign words. Keep if >60% of text is French.
- **Non-identical duplicates**: users who rewrite the same comment with small variations. Use >90% similarity as threshold, not just exact match.
- **Emoji as content**: a comment "😤😤😤 franchement" has valid emotional content. Discard ONLY comments that are purely emoji with no text.

## Runtime Rules

1. Read only from `raw_data/` — never modify raw files
2. Check `processed_data/registry.json` to avoid re-processing
3. French comments only — everything else is discarded
4. Comments < 5 words → discarded
5. Emoji-only comments → discarded
6. UTF-8 encoding mandatory (French characters: e, e, e, c, a, u, o, i, u, e, i, u, ae, oe)
7. Cleaning report printed to console + saved in `processed_data/cleaning_report.json`
8. Create `processed_data/` if it doesn't exist

## Test Prompt

### Test 1 — Standard cleaning
Input: 3 JSON files in `raw_data/` with ~200 comments each.
Expected behavior: produces `cleaned_comments.csv` with ~360-480 comments (60-80% retention). Report shows breakdown by applied filter.

### Test 2 — Multilingual comments
Input: JSON file with 50% French, 30% English, 20% other comments.
Expected behavior: keeps only the 50% French. Report shows language distribution.

### Test 3 — Already processed file
Input: `raw_data/` with 2 files, 1 already in `registry.json`.
Expected behavior: processes only the new one, appends comments to existing CSV.

## Input

- **Source:** `raw_data/{postid}_{YYYYMMDD}.json`
- **Format:** JSON produced by the scraper
- **Expected structure:** each file contains `comments[]` with `id`, `text`, `username`, `timestamp`, `likes`

## Workflow

### Step 1 — Loading and inventory

1. List all `*.json` in `raw_data/`
2. Load `processed_data/registry.json` (if it exists)
3. Exclude already processed files
4. If no new files → log "No new files to process" → stop

### Step 2 — Extract comments into flat structure

For each JSON file:
1. Parse the JSON
2. Extract each comment as an individual record
3. Add metadata from the file: `post_url`, `source_account`, `scraped_date`
4. Generate unique `comment_id` if not present

### Step 3 — Text cleaning

Apply in sequence:

| Operation | Detail |
|---|---|
| URL removal | Eliminate links (`http://`, `https://`, `www.`) |
| Mention removal | Remove `@mention` from text, preserve in `mentions` field |
| Excess whitespace removal | Collapse multiple spaces, newlines, tabs into single space |
| Unicode normalization | NFC normalization for French accented characters |
| Trim | Remove leading and trailing whitespace |

**NOTE:** Emojis are NOT removed or converted to labels. They are kept in the original text but don't count toward word count for the length filter.

### Step 4 — Language detection

Use `langdetect` to identify each comment's language:
- **Keep:** only comments with detected language = `fr`
- **Discard:** everything else
- **Edge case:** comments too short for reliable language detection (< 10 characters) → keep if they contain common French words

### Step 5 — Quality filters

| Filter | Criterion | Action |
|--------|----------|--------|
| Length | < 5 words (excluding emoji) | Discard |
| Emoji only | No text after emoji removal | Discard |
| FR spam | "suivez-moi", "lien dans ma bio", "DM pour", "abonnez-vous", "code promo" | Discard |
| EN spam | "follow me", "check my page", "DM for collab", "link in bio" | Discard |
| Excessive hashtags | > 3 hashtags | Discard |
| Excessive mentions | > 3 mentions | Discard |
| Repeated patterns | Same identical text from same user on different posts | Discard |

### Step 6 — Deduplication

Remove comments with identical text (case-insensitive, after cleaning). Keep the first occurrence.

### Step 7 — Enrichment

Add computed fields:

| Field | Type | Description |
|---|---|---|
| `word_count` | int | Words in cleaned text |
| `has_question` | bool | Contains `?` |
| `has_exclamation` | bool | Contains `!` |

### Step 8 — Save

1. If `cleaned_comments.csv` already exists → append new comments (no duplicates)
2. If it doesn't exist → create from scratch
3. UTF-8 encoding, comma separator
4. Update `registry.json` with just-processed files

### Step 9 — Cleaning report

Print and save in `processed_data/cleaning_report.json`:

```json
{
  "files_processed": 3,
  "total_comments_raw": 600,
  "removed_by_language": 120,
  "removed_by_length": 45,
  "removed_by_spam": 18,
  "removed_by_dedup": 12,
  "removed_emoji_only": 5,
  "comments_retained": 400,
  "retention_rate": 0.667,
  "language_breakdown": {"fr": 480, "en": 80, "ar": 25, "other": 15},
  "per_file_stats": [
    {"file": "ABC123_20260324.json", "raw": 200, "clean": 135, "retention": 0.675}
  ]
}
```

## Output

### CSV schema: `processed_data/cleaned_comments.csv`

| Column | Type | Nullable | Description |
|---------|------|----------|-------------|
| `comment_id` | string | No | Unique ID |
| `post_url` | string | No | Instagram post URL |
| `source_account` | string | No | Instagram handle |
| `username` | string | No | Comment author |
| `text_original` | string | No | Original text |
| `text_clean` | string | No | Text after cleaning |
| `mentions` | string | Yes | Extracted mentions, comma-separated |
| `word_count` | int | No | Words in cleaned text |
| `has_question` | bool | No | Contains `?` |
| `has_exclamation` | bool | No | Contains `!` |
| `scraped_date` | date | No | Scraping date |

## Validation

Before saving:
1. No empty `text_clean`
2. All non-nullable fields present
3. `word_count` consistent with `len(text_clean.split())`
4. No residual duplicates
5. Correct UTF-8 encoding

## Failure Modes

| Scenario | Behavior |
|----------|--------------|
| Malformed JSON file | Log error, skip, continue |
| Empty JSON file / 0 comments | Log warning, no CSV contribution |
| `langdetect` not available | Fallback: keep all comments, flag in report |
| All comments from a post discarded | Log warning, annotate in report |
| Disk full | Log critical error, stop, report successfully saved files |
| `raw_data/` empty | Message: "No raw files found. Run scraping first." — stop |
