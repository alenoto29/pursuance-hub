# CLAUDE.md — x or Y

Confronti fornitori energia (es. "Enel o Edison?") con output HTML WP-ready. 9 pagine attive.

## Workflow

RTF sorgente → conversione testo → generazione HTML (INTRO + TESTO) con carousel recensioni → audit pre-pubblicazione → WP paste-in.

## Struttura per pagina

Ogni confronto ha la sua cartella (es. `enel-o-edison/`):
```
WP_METADATA.md          → H1, title tag, meta desc, focus keyword
{CONFRONTO}.rtf         → contenuto sorgente
{CONFRONTO}_INTRO.html  → radar chart + methodology + CTA
{CONFRONTO}_TESTO.html  → contenuto principale + carousel
FINAL_INTRO.html        → versione approvata
FINAL_TESTO.html        → versione approvata
AUDIT_REPORT.md         → verdict pre-pub (READY >= 80/100 o NOT READY)
exports/                → CSV Ahrefs/GSC + competitive analysis
```

## Skill

1. **xy-review-carousel** (`skills/xy-review-carousel/SKILL.md`) — genera TESTO per tutte le 8 pagine automaticamente
   - Script: `scripts/generate_all.py` (1 esecuzione = 9 file)
   - Dati: `data/reviews.json` (10 fornitori × 4-5 recensioni reali da YouTube/Reddit/Facebook/X)
   - Output: `output/{SUPPLIER_A}-O-{SUPPLIER_B}_TESTO.html`

2. **xy-prepub-audit** (`skills/xy-prepub-audit/SKILL.md`) — audit SEO pre-pubblicazione calibrato su core update marzo 2026
   - 5 dimensioni: Keyword (20%), Content Quality (25%), Information Gain (25%), E-E-A-T (15%), Humanization (15%)
   - Threshold: >= 80/100 per READY, CRITICAL finding = NOT READY indipendentemente dal punteggio

## Pagine attive

enel-o-edison, enel-o-hera, enel-o-estra, acea-o-enel, enel-o-iren, enel-o-dolomiti, a2a-o-hera, eni-o-sorgenia, eni-o-enel

## Regole

- **Template trap**: 8 pagine condividono struttura → Google filtra pattern ripetitivi. Ogni pagina DEVE avere >= 3 elementi unici
- Recensioni da `reviews.json` — **mai inventare recensioni**
- Placeholder `$IT_*$` preservati (variabili CMS)
- Link deal: `/luce-gas/fornitori-energia-elettrica/{slug}/offerte/`
- No inline JS handler — wrap in `setTimeout` + `try/catch`
- Design System CAT obbligatorio → `work/design-system/CLAUDE.md`
- CTA dedicate: componenti CTA (stile simulatore) creati per embedding cross-page in altre pagine papernest.it
