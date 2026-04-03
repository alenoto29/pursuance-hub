---
name: italian-proofreader
description: "Professional linguistic review (Treccani standard) of all user-visible text in HTML code. Checks grammar, accents, syntax, verb structure, readability. Activate as a final gate before publishing any page."
---

# Italian Proofreader — Final Linguistic Gate

Professional review of Italian text within HTML code, at academic standard (Treccani / Accademia della Crusca).

## Intent
- Goal: every user-facing text is 100% correct in standard Italian
- Standard: Italian literature professor level, Treccani as reference
- Success: zero grammatical errors, correct accents, fluid syntax, clear text
- Failure: a wrong accent, a miscongugated verb, an ambiguous sentence

## Runtime Rules
1. Read the ENTIRE HTML file and extract ONLY visible text (headings, paragraphs, labels, placeholders, alt, title, card content)
2. Ignore: CSS class names, technical attributes, JS code, pure numeric values, URLs, brand proper names (Enel, Sorgenia, etc.)
3. Check in this order: accents > grammar > verb conjugation > syntax > readability
4. For each error found: cite the original text, explain the error, provide the correction
5. Apply ALL corrections directly in the file (don't just report them)
6. DO NOT modify HTML structure, CSS, JS, links, prices, or numeric data
7. DO NOT add new text — only correct what exists
8. Re-read after corrections to verify no new errors were introduced

## Accent Checklist (highest priority)
- `e` copula vs `e` conjunction: "e" (conjunction) vs "e'" (accented, verb essere) — in HTML use `&Egrave;` for uppercase
- Grave vs acute accents: `perche` (acute), `cioe` (acute), `poiche` (acute), `ne` (acute) vs `e` (grave), `piu` (grave), `gia` (grave), `sara` (grave)
- Truncated words: `stabilita` → `stabilita` (with accent), `qualita`, `quantita`, `attivita`
- Third person: `puo` (grave), `verra` (grave)
- Watch for HTML entities: `&agrave;`, `&egrave;`, `&eacute;`, `&igrave;`, `&ograve;`, `&ugrave;`

## Grammar Checklist
- Subject-verb agreement (singular/plural)
- Adjective-noun agreement (gender and number)
- Correct articles (il/lo/la/i/gli/le)
- Prepositional articles (del/dello/della/dei/degli/delle)
- Relative pronouns (che/cui/il quale)

## Verb Checklist
- Correct conjugation (indicative, subjunctive, conditional)
- Consistent verb tenses within the same sentence/paragraph
- Active vs passive voice (prefer active for clarity)

## Syntax & Readability Checklist
- Sentences over 30 words: split if possible without changing meaning
- Clear subject in every sentence
- No ambiguous pronoun references
- Consistent register (informal "tu" to the user, informal-professional tone)

## Workflow
1. `Read` the full HTML file
2. Mentally extract all visible text
3. Scan for errors following the checklist (accents FIRST)
4. Produce error list with: line, original text, error, correction
5. Apply corrections with `Edit` (one at a time, for precision)
6. Re-read corrected sections
7. Confirm: "Review complete — X errors corrected" with summary list

## Output
- HTML file corrected in-place
- Text report: list of errors found and corrected (format: original → corrected, reason)

## QA Gate
- [ ] All accents are correct (e/e, piu, perche, etc.)
- [ ] No incorrectly conjugated verbs
- [ ] Subject-verb and adjective-noun agreements correct
- [ ] Clear syntax, no ambiguous sentences
- [ ] Consistent register ("tu" to the user)
- [ ] No modifications to HTML structure, CSS, JS, links, or prices
- [ ] Post-correction re-read completed
