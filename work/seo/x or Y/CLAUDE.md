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

1. **xy-page-builder** (`skills/xy-page-builder/SKILL.md`) — **PRIMARIA** per creare nuove pagine X-or-Y da zero
   - Input: 2 nomi fornitori + slug + focus keyword
   - Output: INTRO + TESTO + WP_METADATA con offerte reali estratte dai siti fornitori, stime mensili calcolate, struttura template-based identica a `enel-o-edison/FINAL_*.html`
   - Codifica TUTTI i pattern editoriali validati nel ciclo aprile 2026 (no FAQ, no calc box, no SEO-internal data, citazioni utenti solo nel carousel, ecc.)
   - Riferimenti: `references/template_specs.md` (struttura canonica), `references/stima_mensile_formula.md` (formula stima)

2. **xy-review-carousel** (`skills/xy-review-carousel/SKILL.md`) — genera SOLO il blocco carousel recensioni per pagine esistenti
   - Script: `scripts/generate_all.py`
   - Dati: `data/reviews.json` (10 fornitori × 2-5 recensioni reali da YouTube/Reddit/Facebook/X)
   - Output: blocchi carousel da iniettare in pagine già create

3. **xy-prepub-audit** (`skills/xy-prepub-audit/SKILL.md`) — audit SEO pre-pubblicazione calibrato su core update marzo 2026
   - 5 dimensioni: Keyword (20%), Content Quality (25%), Information Gain (25%), E-E-A-T (15%), Humanization (15%)
   - Threshold: >= 80/100 per READY, CRITICAL finding = NOT READY indipendentemente dal punteggio

## Pagine attive

enel-o-edison, enel-o-hera, enel-o-estra, acea-o-enel, enel-o-iren, enel-o-dolomiti, a2a-o-hera, eni-o-sorgenia, eni-o-enel, eni-o-acea, enel-o-a2a (11 totali)

## Regole

- **Template trap**: 8 pagine condividono struttura → Google filtra pattern ripetitivi. Ogni pagina DEVE avere >= 3 elementi unici
- Recensioni da `reviews.json` — **mai inventare recensioni**
- Placeholder `$IT_*$` preservati (variabili CMS). Costante CTA fullwidth canonica: `$IT_NRJ_CTA_fullwidth_general_nrj0$` (sostituisce vecchia `$IT_NRJ0_MLluce_fullwidth_convenienti$` dal 2026-05-04). Posizione: dopo tabella pros/cons, prima H2 confronto offerte
- Link deal: `/luce-gas/fornitori-energia-elettrica/{slug}/offerte/`
- **Doppia CTA card offerte** (post 2026-05-04): ogni `<ppn-deal>` deve avere `cta-left` "Scopri l'offerta" (`secondary-reverse`) + `cta-right` "Chiama per trovare l'offerta più adatta a te" → `tel:0282953724` (`color="primary"` viola, `is-cta-right-displayed=""` obbligatorio)
- Subtitle card senza "Fonte: ..." (rimosso dal pattern canonico)
- No inline JS handler — wrap in `setTimeout` + `try/catch`
- Design System CAT obbligatorio → `work/design-system/CLAUDE.md`
- CTA dedicate: componenti CTA (stile simulatore) creati per embedding cross-page in altre pagine papernest.it

## Internal linking — fonte autorevole

**Database canonico**: [`work/internal-linking-database.md`](../internal-linking-database.md) (664 pagine papernest.it, aggiornato 17 aprile 2026).

Per ogni link interno nel TESTO, consultare il database. NON inventare URL, NON hardcodare nuovi link senza verifica nel database. Anchor text scegliere dalle 6 alternative suggerite per pagina (varia cross-page per evitare anchor stuffing).

Target minimo **6 link interni** in-body distribuiti su categorie diverse (mercato, operazioni, trasloco, contatore).

## Pre-pub workflow obbligatorio (post 2026-04-28)

Ogni pagina nuova X-or-Y deve passare 4 check prima di consegnare:

1. **xy-page-builder** genera INTRO + TESTO + WP_METADATA
2. **score_headings.py** su H1+H2 → page_verdict GREEN, page_avg_ai < 20
   ```bash
   echo '{"h1":"...","h2s":["..."],"primary_keyword":"a o b"}' | python3 work/team-kit/skills/page-checker/scripts/score_headings.py
   ```
3. **compute_gulpease.py** su 3+ paragrafi corposi → media in 55-70
4. **italian-proofreader** scan: registro tu, accenti, no doppi spazi, frasi < 25 parole
5. **xy-prepub-audit** → score >= 80, 0 CRITICAL

Se uno fallisce → fix nel config, rebuild, ri-verifica.

### Pattern H2/H3 canonico

| Heading | Pattern | Esempio |
|---|---|---|
| H2 #1 | `{A} o {B}: il verdetto` | "A2A o Sorgenia: il verdetto" |
| H2 #2 | `Le offerte luce e gas a confronto` | (fisso) |
| H3 luce | `Luce: {offerta A} vs {offerta B}` | "Luce: A2A Click vs Sorgenia Next Energy Smart" |
| H3 gas | `Gas: {offerta A} vs {offerta B}` | "Gas: A2A Click vs Sorgenia Next Energy Smart" |
| H3 reviews | `Recensioni e opinioni reali dei clienti` | (fisso) |

VIETATO: "Confronto offerte luce e gas, recensioni e convenienza" (spam_score alto), "Conviene di pi&ugrave; X o Y? Offerte luce e gas a confronto", vague intensifier nei heading.
