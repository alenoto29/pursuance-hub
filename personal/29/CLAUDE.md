# CLAUDE.md — 29

Workspace contenuti SEO per papernest.it. HTML/CSS puro per WordPress.

## Design System (gate obbligatorio)

**Prima di scrivere qualsiasi HTML/CSS**: leggere `work/seo/design-system/CLAUDE.md` (entry point Design System CAT).

Reference rapido:
- `work/seo/design-system/design_tokens.css` — CSS variables pronte all'uso
- `work/seo/design-system/DESIGN_SYSTEM_SPEC.md` — spec completa (82KB Figma export)
- Skill gate: `personal/skills/ppn-design-system/SKILL.md`

Colori core: primary `#5a52ff`, navy `#212430`, teal `#02c5ae`, success `#00bc7d`, error `#ff2056`.
Font: Avenir (heading/body), Inter (system), Exo (display). Radius base: 8px.

## Tech Stack

- HTML/CSS puro (flexbox > grid per compatibilità WP)
- Componenti custom WP: `<ppn-deal>`, `<ppn-cta>`, `<ppn-callout>`
- Placeholder CMS: `$IT_*$`, `$italy_*$` — mai modificarli

## Task principali

- Creazione/modifica pagine comparatore energia (HTML WP-ready)
- Output diviso in 2 blocchi: INTRO (CSS/JS) + TESTO (contenuto) — campi WP separati
- Revisione contenuti SEO esistenti

## Progetti collegati

- `work/seo/landing-risparmio/` — landing page con tool interattivi
- `work/seo/audit/` — audit pagine esistenti
- `work/seo/x or Y/` — confronti fornitori
- `work/seo/spec_offerte_ready/` — generazione schede offerta

## Convenzioni

- Comunicazione: italiano. Codice e termini tecnici: inglese
- Qualità production-ready su ogni output
