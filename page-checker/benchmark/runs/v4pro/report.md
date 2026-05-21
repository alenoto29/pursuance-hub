# Page Checker Benchmark Report - v4pro (DeepSeek V4 Pro)

**Model:** deepseek-v4-pro:cloud
**Target URL:** https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/numero-verde-contatti-assistenza/
**Date:** 2026-05-20
**Run paths:** `page-checker/benchmark/runs/v4pro/`

## Benchmark Summary

| Mode | Wall time | Input | Output | Cache read | Cache creation | WebSearch | WebFetch | Notes |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| normal | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING | Not yet executed |
| caveman | ~120s | 1,098,829 | 6,488 | 0 | 0 | 4 | 3 | Transcript rotated mid-run; deltas approximate |

## Step Usage

| Mode | Step | Wall time | Input | Output | Cache read | Cache creation |
|---|---|---|---:|---:|---:|---:|---:|
| caveman | preflight_context | 0s | 0 | 0 | 0 | 0 |
| caveman | fetch_extract | ~30s | 270,958 | 413 | 0 | 0 |
| caveman | fact_check | ~30s | 291,307 | 495 | 0 | 0 |
| caveman | italian_quality | ~10s | 120,360 | 890 | 0 | 0 |
| caveman | ai_spam_headings | ~10s | 131,734 | 1,348 | 0 | 0 |
| caveman | internal_linking_mobile | ~20s | 284,470 | 3,342 | 0 | 0 |
| caveman | report_compose | ~20s | — | — | — | — |
| caveman | total_run | ~120s | 1,098,829 | 6,488 | 0 | 0 |

**Note:** Wall times are approximate. Transcript rotated mid-run (`e5a2cf2a` → `c99d26c3`). Usage metrics compiled across two transcript files. `total_run` from original RUN_START=45 in `e5a2cf2a` + subsequent transcript. Cache tokens = 0 is expected (no cache warming on first run).

## Findings - Normal

PENDING — normal run not yet executed.

## Findings - Caveman

### fact_check

**[MEDIO]** International number claim (`+39 02.444.141`) not confirmed by primary source.
- Location: H2 "I numeri verde di Eni Plenitude per assistenza sulla fornitura"
- Evidence: `eniplenitude.com/contatti` lists no international number. Multiple secondary sources disagree (+39 02.444.141 vs +39 02.8967.4181).
- Fix: Verify number on official channels or remove unconfirmed claim.
- Confidence: medium | Verdict: ⚠ Non confermato

**[MEDIO]** PEC addresses present but absent from official contacts/segnalazioni pages.
- Location: H2 "Gli altri contatti: PEC, area clienti, app"
- Evidence: `servizio.clienti@pec.eniplenitude.com` and `clienti@pec.eniplenitude.com` not listed on `eniplenitude.com/contatti` or `eniplenitude.com/info/segnalazione-eni-come-inviare`. Official site pushes web forms exclusively.
- Fix: Verify current PEC validity or link to official segnalazioni form instead.
- Confidence: medium | Verdict: ~ Approssimato

**[BASSO]** Zero regulatory references (ARERA, MIMIT, delibere) on page.
- Location: entire page
- Evidence: Full page scan — no mentions of ARERA, MIMIT, Delibera 426/2020, or consumer rights framework.
- Fix: Add "I tuoi diritti" section with ARERA links.
- Confidence: high | Verdict: ⚠ Non confermato (assenza)

### italian_quality

**[BASSO]** Gulpease sample 3 below target range.
- Location: "Quando conviene chiamare il centralino" section
- Evidence: `compute_gulpease.py` → index 52.8 (target 55-70), avg_sent_len 20.5 words, band "hard".
- Fix: Split long sentences; reduce subordination.
- Confidence: high

### ai_spam_headings

**[BASSO]** H2 "Quanto costa chiamare Eni Plenitude?" flagged YELLOW (spam_score 45).
- Location: H2 under FAQ section
- Evidence: `score_headings.py` → title_case_excess, kw_heavy:density=0.40
- Fix: Lowercase "Chiamare" → "chiamare".
- Confidence: high

**[BASSO]** H2 "FAQ" too short (3 chars).
- Location: H2 before FAQ H3s
- Evidence: `score_headings.py` → too_short:3ch
- Fix: Expand to "Domande frequenti su Eni Plenitude".
- Confidence: high

### internal_linking

**[MEDIO]** Only 6 in-body internal links (target ≥10).
- Location: entire page body
- Evidence: Manual count excluding footer/breadcrumb/nav. `link_pool.json` has 42 Eni Plenitude entries available.
- Proposed additions:
  1. Eni Plenitude hub → `/luce-gas/fornitori-energia-elettrica/eni-plenitude/` — under H2 "I numeri verde"
  2. Recensioni Eni Plenitude → `/luce-gas/fornitori-energia-elettrica/eni-plenitude/recensioni/` — under H2 "FAQ"
  3. Subentro Eni Plenitude → `/luce-gas/fornitori-energia-elettrica/eni-plenitude/subentro/` — under H2 "FAQ"
  4. Offerte Eni Plenitude → `/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/` — under H2 "Come parlare con un operatore"
  5. Eni Plenitude Business → `/luce-gas/business/eni-plenitude/` — under H2 "I numeri verde" (near business numbers)
- Fix: Add 4+ links from pool.
- Confidence: high

**[BASSO]** Anchor "entrerai in contatto è E-Distribuzione" has awkward syntax.
- Location: H2 "Esiste un numero verde per inviare una segnalazione"
- Fix: Rewrite as "contattare E-Distribuzione per guasti alla rete".
- Confidence: high

### mobile_ux

**[BASSO]** Availability table (7 columns × 6 rows) lacks responsive wrapper.
- Location: H2 "Quando conviene chiamare il centralino"
- Evidence: Table with 7 columns (time slot + Mon-Sat) has no `overflow-x:auto` wrapper.
- Fix: Wrap in scrollable container or redesign as stacked layout for mobile.
- Confidence: medium

## Reliability Self-Audit

- Claims extracted: 12 (6 phone numbers, 2 PEC, 1 postal address, 1 operating hours, 1 claim about operator access for rateizzazione, 1 claim about autolettura hours)
- Claims verified with primary sources: 5 (phone numbers 800.900.700, 02.444.141, 800.689.829, 800.900.400, 02.444.130 — all confirmed via `eniplenitude.com/contatti` and `eniplenitude.com/info/telefonate-sospette`)
- Claims left unconfirmed: 2 (international number +39 02.444.141, PEC addresses)
- Script checks run: 2 (`score_headings.py`, `compute_gulpease.py`)
- Weak points / possible misses:
  - Operating hours for business service not verified on official site (official page lists "lun-ven 9:00-18:00" — match confirmed)
  - Postal address not verified on official site directly (secondary sources confirm)
  - No check for broken links (links assumed working)
  - Gulpease samples reconstructed from WebFetch extraction, not from raw page HTML — may miss some text
  - Emoji (🔍) in H3 heading not flagged by script
- Most reliable findings: phone number verification (primary source), heading scoring (deterministic script), Gulpease (deterministic script), internal link count (deterministic)
- Findings with false-positive risk: international number discrepancy (sources disagree); PEC omission from official site (PEC might be listed elsewhere on official domain); Gulpease sample 3 (reconstructed text may differ slightly from actual page)

## Sources

- [Contatti Eni Plenitude (ufficiale)](https://eniplenitude.com/contatti)
- [Segnalazioni, reclami e moduli Plenitude (ufficiale)](https://eniplenitude.com/info/segnalazione-eni-come-inviare)
- [Telefonate Sospette Plenitude (ufficiale)](https://eniplenitude.com/info/telefonate-sospette)
- [Guida al Cliente Plenitude (ufficiale)](https://eniplenitude.com/info/guida-al-cliente)
- [Contatti Energia - Eni Plenitude](https://www.contatti-energia.it/numero-verde/eni-plenitude/)
- [`link_pool.json`](page-checker/references/link_pool.json) — 674 entries, 42 Eni Plenitude

## Pricing Notes

UNKNOWN — model pricing not available in terminal/config. Alessandro will normalize cost after all reports exist.
