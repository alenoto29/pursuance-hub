---
name: italian-proofreader
description: "Professional Italian linguistic review (Treccani standard) pre-publication. Trigger: 'review', 'proofreading', 'check Italian', 'pre-publish', last step before publishing"
---

# Italian Proofreader

## Intent

- **Goal**: Every visible text 100% correct in Italian — accents, grammar, syntax, register
- **Optimize for**: Linguistic correctness, readability, consistent tone
- **Sacrifice**: Nothing — linguistic errors damage credibility and SEO
- **Success**: Zero linguistic errors in published output
- **Failure**: Wrong accent, incorrect agreement, or mixed register (tu/Lei) in production

## Gotchas

- **Grave vs acute accents**: The most common error. `perche` requires acute accent, `cioe` grave. ALWAYS check the accent list
- **HTML entity trap**: In HTML, accents can be entities (`&agrave;`, `&eacute;`) — verify they're correct, not just visually fine
- **Technical content**: DO NOT correct brand names (Enel, Iren, A2A), abbreviations (kWh, PSV, PUN), URLs, or numeric values
- **Structure modification**: This skill corrects ONLY language — don't touch HTML, CSS, JS, links, prices, numbers
- **Mixed register**: papernest.it uses informal "tu" — verify there are no "Lei" or impersonal forms

## Runtime Rules

1. **Read all HTML**, extract only visible text (headings, paragraphs, labels, placeholders, alt, title, card content)
2. **Ignore**: CSS classes, technical attributes, JS, pure numbers, URLs, brand names
3. **Check order**: accents -> grammar -> conjugations -> syntax -> readability
4. **Always cite**: original + error + correction (with line number if possible)
5. **Apply corrections** directly in the file
6. **Don't add text** — corrections to existing only
7. **Re-read after corrections** to verify they were applied correctly
8. **Consistent "tu" register** throughout the document

## Accent Checklist (highest priority)

| Correct | Common error | Rule |
|----------|---------------|--------|
| e (conjunction) | e' | No accent |
| e' (verb essere) | e | Grave accent |
| perche' | perche | Acute |
| cioe' | cioe | Grave |
| poiche' | poiche | Acute |
| pero' | pero | Grave |
| puo' | puo | Grave |
| stabilita', qualita' | stabilita, qualita | Grave |
| verra' | verra | Grave |

## Grammar Checklist

- Subject-verb agreement (singular/plural)
- Adjective-noun agreement (gender + number)
- Correct articles (il/lo/la/i/gli/le)
- Prepositional articles (del/dello/della/dei/degli/delle)

## Verb Checklist

- Correct conjugation (person, tense, mood)
- Temporal consistency (don't jump between present and past)
- Prefer active > passive (for clarity)

## Syntax Checklist

- Sentences > 30 words -> consider splitting
- Clear subject in every sentence
- No ambiguous pronoun reference
- Consistent "tu" register (no "Lei", no mixed impersonal)

## Input

HTML file with Italian content to review.

**Error if missing:** No file provided = STOP

## Workflow

1. Read the entire HTML file
2. Extract all visible text (ignore markup, JS, CSS)
3. Scan following checklists in order (accents FIRST)
4. For each error found: note line, original, error type, correction
5. Apply all corrections in the file
6. Re-read corrected sections to verify
7. Confirm completion with report of errors found/corrected

## Output

- HTML file corrected in-place
- Text report: number of errors found, type, corrections applied

## QA Gates

| # | Check | Pass/Fail |
|---|-------|-----------|
| 1 | Accents | All correct (grave/acute, HTML entities) |
| 2 | Verbs | No conjugation errors |
| 3 | Agreements | Subject-verb, adjective-noun correct |
| 4 | Syntax | Clear sentences, no ambiguity |
| 5 | Register | Consistent "tu", no "Lei" |
| 6 | No non-linguistic changes | HTML/CSS/JS/links/prices/numbers intact |
