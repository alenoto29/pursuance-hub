# SKILL.md — Off-Page Article Generator

## Intent

Given a web page URL, generate a max 500-word off-page SEO article packaged as a DOCX ready for Papernest outreach. The article is journalistic, fact-based from the source, with naturally integrated papernest.it internal links.

## Gotchas
- **Stale link pool**: links in `link_pool.md` can become 404. If a link seems obsolete or the domain doesn't respond, flag it and use another link from the pool.
- **Source with paywall/cookie wall**: the fetch fails silently and the agent invents content. If the fetch returns fewer than 200 useful words, STOP — do not proceed.
- **Word count misaligned**: the outreach wrapper (Teresa intro + footer) does NOT count toward the 500 words. Only the body between START and END.
- **Repetitive anchor text**: "learn more", "read here" are not descriptive anchors. Every anchor must contain keywords relevant to the linked page's topic.

## Runtime Rules

1. **Never exceed 500 words** in the article body (from START OF TEXT to END OF TEXT, title excluded)
2. **Never invent data** — figures, dates, names, percentages come ONLY from the source page
3. **Exactly 3 H2s** — different subtopics, descriptive names, never generic
4. **5 internal links** from `work/spec_offerte_ready/references/link_pool.md` — 1 per ~100 words, all different, descriptive anchor text (never "click here")
5. **Fixed name**: Teresa Monaco, Papernest editor
6. **No images** — never
7. **Mandatory delimiters**: `<<<<< INIZIO DEL TESTO` before the title, `<<<<< FINE DEL TESTO` after the last paragraph
8. **If the source is inaccessible or lacks sufficient content**: immediate STOP, ask the user

## Test Prompt

> Generate an off-page article from this link: [energy news URL]

Expected result: DOCX with unsubscribe header → Teresa Monaco intro → START → H1 + 3×H2 (<=500 words) with 5 internal links from link_pool.md → END → source → unsubscribe footer. Zero data not present in the source.

## Input

| Field | Type | Required | Source |
|-------|------|:---:|-------|
| Web page URL | string | yes | Provided by user |
| Link pool | file | yes | `work/spec_offerte_ready/references/link_pool.md` |

## Workflow

### Phase 1 — Fetch and analyze source

1. Fetch the web page from the provided URL
2. Extract from the content:
   - Main topic
   - Key data: figures, percentages, dates, names
   - 3 subtopics for H2 sections
3. **Gate**: if the page is inaccessible or content is insufficient → STOP

### Phase 2 — Internal link selection

1. Read `work/spec_offerte_ready/references/link_pool.md`
2. Select 5 URLs semantically relevant to the article topic
3. For each URL, define a natural and descriptive anchor text
4. Verify: all 5 URLs are different from each other

### Phase 3 — Article writing

1. Write the **H1 title**: journalistic, punchy, with the topic's main keyword
2. Write **3 H2 sections**:
   - H2 #1: main subtopic (data, numbers, facts)
   - H2 #2: second subtopic (context, causes, reactions)
   - H2 #3: perspective/consumer impact
   - Each section: 150-180 words
3. Integrate the 5 internal links distributed across the 3 sections
4. Apply **bold** to: key figures, percentages, relevant proper names
5. **Gate**: body word count <= 500

### Phase 4 — Full document composition

Assemble in this exact order:

```
Per cancellarsi, clicca qui.
                                          ← blank line
Buongiorno, {{Pix}}
Sono Teresa Monaco, redattrice di Papernest, e editor della sezione del blog
che si occupa delle informazioni e dei temi legati all'energia, alle nuove
tendenze e alla sostenibilità.
Crediamo che potrebbe interessarti il nostro articolo più recente su
[PITCH: 1-2 lines describing the topic adapted from the source news].
Ti inviamo questo articolo pensando che potrebbe essere interessante per te
e per i tuoi lettori. Puoi pubblicarlo così com'è o modificarlo a tuo
piacimento in base alle tue necessità editoriali. Se hai bisogno di immagini
aggiuntive, non esitare a contattarci.
Chiediamo solo che venga specificata la nostra fonte con la seguente
annotazione per motivi di diritti d'autore.
                                          ← blank line
<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< INIZIO DEL TESTO
                                          ← blank line
[H1 TITLE]
                                          ← blank line
[H2 #1]
[Paragraph with data + internal links]
                                          ← blank line
[H2 #2]
[Paragraph with data + internal links]
                                          ← blank line
[H2 #3]
[Paragraph with data + internal links]
                                          ← blank line
<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< FINE DEL TESTO
                                          ← blank line
Fonte: papernest.it
                                          ← blank line
Se non desideri più ricevere email da Papernest, clicca qui o rispondi a
questa email. Ti rimuoveremo direttamente dalla nostra lista di contatti.
Grazie in anticipo per la tua risposta.
```

Fixed parts (never modify):
- Header: `Per cancellarsi, clicca qui.` → hyperlink to https://www.papernest.it/confidenzialita/
- Intro: everything except the PITCH sentence (which varies by topic)
- Footer: identical text every time → "clicca qui" hyperlink to https://www.papernest.it/confidenzialita/
- `{{Pix}}`: stays as placeholder
- `Fonte: papernest.it` → hyperlink to https://www.papernest.it

### Phase 5 — DOCX generation

1. Create the DOCX file with `python-docx` (install if needed: `pip install python-docx`)
2. Formatting:
   - H1 title: bold, larger font size
   - H2: bold
   - Inline bold on key figures and names
   - Active hyperlinks for: "clicca qui" (header/footer), internal links in the body, "papernest.it" in the source
3. Save in `work/off-page/output/` with a descriptive topic-based name (e.g., `prezzi-gasolio-italia.docx`)

## Output

| Deliverable | Format | Destination |
|-------------|---------|-------------|
| Complete off-page article | DOCX | `work/off-page/output/[topic-slug].docx` |

## QA Gates

1. **Word count**: article body (START → END) <= 500 words
2. **Structure**: exactly H1 + 3 H2
3. **Internal links**: 5 links from link_pool.md, all different, descriptive anchors
4. **Verifiable data**: every figure/datum is traceable to the source page
5. **DOCX format**: active hyperlinks, bold applied, correct spacing
6. **Structure completeness**: header → Teresa Monaco intro → START → article → END → source → footer
7. **Name**: Teresa Monaco (never anyone else)
