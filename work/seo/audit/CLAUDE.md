# CLAUDE.md — audit

Audit SEO pagine comparatore energia papernest.it. Due sotto-progetti indipendenti.

## audit podi/

8 brief SEO per revamp pagine WordPress (offerte luce 6kW, gas PLACET, dual, servizi clienti, ecc.).

- `briefs/INDEX.md` — entry point, stato di ogni brief
- `briefs/brief_01..08_*.md` — un brief per pagina con: score, posizione SERP, fix prioritari, heading analysis, link interni
- `html podi/` — dati ARERA (XML/CSV) + HTML estratti dalle pagine + output elaborati
- `report_seo_dashboard.html` — dashboard SEO visuale

**Stato**: brief completi (2026-03-23), in attesa dati offerte + expert picks da Alessandro.

## migliori gas/

Audit + revamp della pagina "migliori offerte gas". Pipeline: audit → HTML extraction → skill chain.

- `audit_20260323_migliori-offerte-gas.md` (in output/) — report dettagliato (posizione ~9-15, CTR 0.31%, 1392 parole vs 4500+ competitor)
- `competitor_seo_analysis.md` — analisi competitor
- Dati SEO: `Pages.csv`, `Queries.csv`, `Keyword Stats*.csv` (export GSC/Ahrefs)
- `output/` — HTML output WP-ready (codice_intro.html, codice_testo.html, tabella_gas_filtrabile.html)

### Skill chain (3 skill sequenziali)

1. **wp-page-modifier** (`skills/wp-page-modifier/SKILL.md`) — produce HTML safe per WP paste-and-go. Preserva placeholder `$IT_*$`, `$italy_*$`
2. **ppn-ux-reviewer** (`skills/ppn-ux-reviewer/SKILL.md`) — valida UX mobile-first (65%+ traffico è mobile)
3. **ppn-fe-validator** (`skills/ppn-fe-validator/SKILL.md`) — valida correttezza tecnica (componenti ppn-*, placeholder, media query)

## Regole

- Output HTML sempre diviso in 2 blocchi: INTRO + TESTO (campi WP separati)
- Placeholder `$IT_*$` / `$italy_*$` sono variabili CMS dinamiche — **mai modificarli**
- Gas: unità = Smc (non kWh), indice = PSV (non PUN)
- Design System CAT obbligatorio per qualsiasi modifica HTML → `work/seo/design-system/CLAUDE.md`
