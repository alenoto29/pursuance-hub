---
name: scraper
description: "Scrapes comments from Instagram posts via Apify (apify/instagram-comment-scraper). Input: posts.json with specific URLs. Output: JSON per post in raw_data/. Activate when the user provides Instagram post links or says 'scrape', 'collect comments', 'add these links'."
---

# Instagram Comment Scraper

Collects comments from specific Instagram posts using `apify/instagram-comment-scraper`, producing structured JSON files ready for the cleaning phase.

## Intent

- **Goal:** scrape all comments (max 500 per post) from specific URLs provided by the user, saving them as structured JSON in `raw_data/`
- **Optimize for:** completeness of collected comments > speed
- **Sacrifice:** speed — better to respect rate limits than lose data
- **Success:** every post in `posts.json` has its JSON in `raw_data/`, with >= 90% of available comments actually collected
- **Failure:** missing JSON files without a log explaining why, or incomplete data without notification

## Gotchas
- **Apify free tier exhausted mid-scrape**: there's no preventive warning. The job fails silently. Check remaining credits BEFORE launching large batches.
- **Post with disabled comments**: Apify returns an empty list, not an error. The JSON file will have `comments: []` — distinguish this from an actual failure in the log.
- **Ambiguous shortcodes**: URLs with `/reel/` vs `/p/` have shortcodes in the same format but are different content types. Accept both but log the type.
- **Silent rate limiting**: Apify can throttle without returning 429. If results per post suddenly drop below 50% of the average, it's likely throttling.

## Runtime Rules

1. ALWAYS read from `posts.json` — never hardcode URLs
2. Check `raw_data/` before scraping: if the file already exists, skip (no duplicates)
3. Every error is logged but doesn't stop execution — skip and continue
4. Output only in `raw_data/` — naming: `{postid}_{YYYYMMDD}.json`
5. Max 500 comments per post — if there are more, truncate
6. API keys loaded from `.env` via `python-dotenv` — never hardcoded
7. Sleep between Apify requests to respect rate limits
8. Session log in `logs/session_{YYYYMMDD}.log`

## Test Prompt

### Test 1 — Standard execution
Input: `posts.json` with 3 Instagram URLs.
Expected behavior: produces 3 JSON files in `raw_data/`. Final log reports comments collected per post, errors, total time.

### Test 2 — Already scraped post
Input: `posts.json` with 2 URLs, 1 already present in `raw_data/`.
Expected behavior: scrapes only the missing post. Log: "Post {url} already scraped — skipped".

### Test 3 — Unreachable post
Input: `posts.json` with 1 valid URL and 1 removed/private post URL.
Expected behavior: unreachable post is logged as error, the other is scraped normally.

## Input

### Required file: `posts.json`

```json
{
  "posts": [
    {
      "url": "https://www.instagram.com/p/ABC123/",
      "source_account": "macsf_officiel",
      "topic_hint": "post about refunds",
      "added_date": "2025-01-15"
    }
  ]
}
```

If the file doesn't exist or is malformed: specific error and stop.
If a URL is empty or null: skip and log warning.
The URL must be a valid Instagram link (`instagram.com/p/` or `instagram.com/reel/`).

## Workflow

### Step 1 — Setup and validation

1. Load API keys from `.env` (`APIFY_TOKEN`)
2. Read and validate `posts.json`
3. Create `raw_data/` and `logs/` if they don't exist
4. Load the list of files already present in `raw_data/` to avoid duplicates
5. Initialize the log with start timestamp

### Step 2 — For each post

1. Extract `postid` (shortcode) from the Instagram URL
2. Build the expected filename: `{postid}_{YYYYMMDD}.json`
3. If the file already exists in `raw_data/` → log "already scraped" → next post
4. Launch `apify/instagram-comment-scraper` with parameters:
   - Post URL
   - Max results: 500
   - Comments only (no heavy metadata)
5. Wait for actor completion
6. Save result to `raw_data/{postid}_{YYYYMMDD}.json`
8. Sleep 2-5 seconds before next post

### Step 3 — Final log

```
=== SCRAPING COMPLETE ===
Total time: X min Y sec
Posts processed: N/M
  - ABC123: 234 comments
  - DEF456: 89 comments
  - GHI789: ALREADY SCRAPED — skipped
  - JKL012: ERROR — post unreachable
Errors: K (details in log)
Output: raw_data/
```

### Step 4 — Output validation

For each generated JSON file:
1. Verify it's valid JSON
2. Verify it contains the `comments` field with at least 1 element
3. Verify each comment has `text` and `id`
4. If a file has 0 comments: log warning

## Output

### File: `raw_data/{postid}_{YYYYMMDD}.json`

```json
{
  "post_url": "https://www.instagram.com/p/ABC123/",
  "source_account": "macsf_officiel",
  "scraped_at": "2026-03-24T14:30:00Z",
  "comments_count": 234,
  "comments": [
    {
      "id": "comment_001",
      "text": "Franchement leur remboursement c'est une blague...",
      "username": "user123",
      "timestamp": "2025-01-10T09:30:00Z",
      "likes": 12
    }
  ]
}
```

## Error Handling

| Error | Action |
|--------|--------|
| `posts.json` not found | Critical error — stop |
| `APIFY_TOKEN` missing in `.env` | Critical error — stop |
| Unreachable post (removed/private) | Log warning, skip, continue |
| Apify timeout | Retry 1x after 30 sec, then skip |
| Apify rate limit | Pause 60 sec, retry 1x |
| JSON write fails | Critical error — stop |
| Malformed URL in `posts.json` | Log warning, skip |

## Failure Modes

1. **Apify free tier exhausted** — Notify user with clear message. Suggest waiting for monthly reset or upgrading to paid plan
2. **Post with thousands of comments** — The 500 cap limits volume. Most recent comments have priority
3. **Apify API change** — Pin the actor version in `requirements.txt`
4. **Instagram post with disabled comments** — Apify returns empty list, not error. The JSON file will have `comments: []`

## Dependencies

```bash
pip install apify-client python-dotenv
```

## QA Gates

- Every `raw_data/*.json` file is valid and parseable JSON
- Every comment has at least `id` and `text`
- The final log reports consistent numbers
- No file with 0 comments without a log warning
- No duplicate posts in `raw_data/`
