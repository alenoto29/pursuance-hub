# CLAUDE.md — off-page

Production of off-page SEO articles for Papernest's link building strategy (project "Whale").
Each article is a journalistic piece of 500 words max, packaged in a DOCX ready for email outreach.

---

## Workflow

```
News URL → content scraping → article writing → internal link integration → DOCX packaging
```

The agent receives a link to a web page (news, report, press release) and produces a complete DOCX with article + Teresa Monaco outreach wrapper.

---

## Skill

### `skills/off-page-skill/SKILL.md` — Off-Page Article Generator
- **Trigger**: Alessandro passes a web page URL
- **Input**: URL of the source news article
- **Output**: formatted DOCX file ready for outreach sending
- **Internal links**: sourced from `work/spec_offerte_ready/references/link_pool.md` — 1 every ~100 words, descriptive anchor text, relevant to the topic

---

## DOCX output structure

The final document follows this exact order:

1. `Per cancellarsi, clicca qui.` (link: https://www.papernest.it/confidenzialita/)
2. Teresa Monaco outreach intro (semi-fixed, only the topic sentence varies)
3. `<< INIZIO DEL TESTO`
4. **H1 Title** of the article
5. **3 sections with H2** — article body (500 words max total)
6. `<< FINE DEL TESTO`
7. `Fonte: papernest.it`
8. Unsubscribe footer

---

## Guardrails

- **NEVER exceed 500 words** in the article body (from INIZIO to FINE)
- **NEVER insert images**
- **NEVER fabricate data, figures, or dates** — everything must come from the source
- **Fixed name**: Teresa Monaco, Papernest editor
- **Internal links**: only from `link_pool.md`, never external links except the source
- **Anchor text**: descriptive, never "click here"
- If the source doesn't have enough content for 500 words: STOP and ask Alessandro

---

## Reference files

- `references/link_pool.md` → pool of 633+ internal papernest.it URLs (in `work/spec_offerte_ready/references/`). Format: one line per link with URL + description
- Example article: "Prezzi gasolio" DOCX (reference structure and tone)
- Writing TIPS: formatting rules and checklist

## Error handling

- Source unreachable / 403 → STOP, ask Alessandro
- Source too short (< 200 useful words) → STOP, ask for another source
- Topic not relevant to energy/telco → flag before proceeding
