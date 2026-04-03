---
name: off-page-article
description: "Generates news-style articles for outreach and link building. Input: news URL + topic. Output: journalistic article with papernest.it internal links. Trigger: 'off-page', 'outreach article', 'link building', 'news article'"
---

# Off-Page Article

## Intent

- **Goal**: Produce a news-style article (500 words max) that naturally integrates internal links to papernest.it, for outreach and link building
- **Optimize for**: Journalistic naturalness, non-forced link integration, informational value
- **Sacrifice**: Length (short and dense > long and diluted)
- **Success**: Article accepted by the editor without rework, internal links perceived as natural
- **Failure**: Promotional article, forced links, marketing tone

## Gotchas

- **Promotional tone**: The article must read like news, NOT a press release. If it sounds like marketing, rewrite it
- **Forced links**: The papernest.it link must be contextual and natural. If it doesn't fit the paragraph, don't place it
- **Too many links**: Max 1 internal link per ~100 words. More than 5 in 500 words = spam
- **Unverified source**: If the source news can't be verified, flag it. Don't invent data
- **Copy-paste from source**: The article must be ORIGINAL — not a rewrite of the source with synonyms
- **Forgotten byline**: The article has a precise format with author and editorial context

## Runtime Rules

1. **Read the source** (news URL) completely before writing
2. **Max 500 words** — every word must add value
3. **1 internal link per ~100 words** — from internal link pool (if available) or from relevant papernest.it pages
4. **Journalistic tone**: who, what, when, where, why. No personal opinions, no marketing
5. **Anchor text**: descriptive, contextual, with SEO keywords when natural
6. **No invented data** — only facts from the source or official sources (ARERA, ISTAT, etc.)
7. **Structure**: title + subtitle + 3-5 paragraphs + distributed internal links
8. **Flawless Italian** — run italian-proofreader before final output

## Input

**Required:**
- Source news URL (or news text)
- Topic/editorial angle (e.g., "gas price increase Q1 2026")

**Optional:**
- Internal link pool (list of papernest.it URLs with descriptions)
- Target keywords for links
- Author name / editorial byline

**Error if missing:** No source = STOP

## Workflow

1. **Read the source**: URL or news text, identify key facts
2. **Identify the angle**: what's the news? Why does it matter to Italian readers in the energy sector?
3. **Select internal links**: choose 3-5 relevant papernest.it pages (from pool or knowledge)
4. **Write the article**:
   - Title: max 70 chars, informative, with keyword if natural
   - Subtitle: 1 sentence expanding the title
   - Paragraph 1: the facts (who, what, when, where)
   - Paragraphs 2-3: context and impact for Italian consumers
   - Paragraph 4: what the reader can do (internal links fit here)
   - Paragraph 5 (optional): outlook/perspective
5. **Integrate links**: insert internal links in appropriate paragraphs with natural anchors
6. **Review**: run italian-proofreader
7. **Format output**: DOCX or HTML as requested

## Output

Formatted article:
- **Title** (max 70 chars)
- **Subtitle** (1 sentence)
- **Body** (400-500 words, 3-5 paragraphs)
- **Internal links** integrated (3-5, with descriptive anchors)
- **Cited sources** (source news URL)

## QA Gates

| # | Check | Pass/Fail |
|---|-------|-----------|
| 1 | Word count | 400-500 words |
| 2 | Internal links | 3-5, descriptive anchors, contextual |
| 3 | Tone | Journalistic, no marketing |
| 4 | Verifiable facts | No invented data |
| 5 | Italian | Proofreader run, zero errors |
| 6 | Originality | Original content, not source rewrite |
