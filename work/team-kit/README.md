# Papernest SEO Toolkit

Kit di workflow agentici per il team SEO Papernest — pronto all'uso su qualsiasi piattaforma AI (Antigravity, Codex, Claude Code).

## Quick Start

1. **Scarica** questa cartella (o clona il repo)
2. **Aprila** nel tuo IDE o piattaforma agentica
3. **L'agente legge `CLAUDE.md`** automaticamente e sa cosa fare
4. **Lancia un workflow**: "Esegui skills/content-revamp/SKILL.md" + allega il brief

## Struttura

```
├── CLAUDE.md                    — Istruzioni agente (letto automaticamente)
├── contesto_team.md             — Chi siamo, cosa facciamo, stack, processo
├── design-system/
│   ├── DESIGN_SYSTEM_SPEC.md    — Spec completa Design System CAT (da Figma)
│   └── design_tokens.css        — CSS variables pronte all'uso
└── skills/
    ├── content-revamp/          — Brief SEO → HTML WordPress-ready
    ├── ppn-design-system/       — Gate conformità Design System CAT
    ├── italian-proofreader/     — Revisione linguistica pre-pubblicazione
    ├── seo-page-audit/          — Audit SEO on-page (9 aree di check)
    ├── off-page-article/        — Articoli notizia per link building
    ├── prompt-optimizer/        — Ottimizza prompt ambigui
    └── wp-page-builder/         — HTML compatibile WordPress Gutenberg
```

## Skill disponibili

| Skill | Quando usarla | Input |
|-------|--------------|-------|
| **content-revamp** | Revamp pagina o migrazione contenuto | Brief SEO + HTML esistente (opz.) |
| **ppn-design-system** | Qualsiasi output HTML/CSS per papernest.it | Nessuno (si attiva come pre-step) |
| **italian-proofreader** | Ultimo step prima di pubblicare | File HTML con testo italiano |
| **seo-page-audit** | Analisi SEO di una pagina | HTML pagina + brief (opz.) |
| **off-page-article** | Articolo notizia per outreach | URL notizia + topic |
| **prompt-optimizer** | Richiesta vaga o complessa | Il prompt da ottimizzare |
| **wp-page-builder** | Creare/modificare HTML per WP | Contenuto + indicazioni |

## Come funziona su ogni piattaforma

### Google Antigravity (Gemini)
1. Copia il contenuto di `CLAUDE.md` nelle **system instructions**
2. Allega i file della skill come contesto
3. Dai l'input (brief, HTML, URL...)

### OpenAI Codex
1. Metti la cartella nel workspace
2. Codex legge i file automaticamente
3. Scrivi: "Leggi CLAUDE.md e esegui [nome skill]"

### Claude Code
1. Metti la cartella nella root del progetto
2. Claude Code legge `CLAUDE.md` automaticamente
3. Scrivi: "Esegui skills/[nome-skill]/SKILL.md"

## Workflow principale: Content Revamp

Il workflow più usato. Trasforma un brief SEO validato in HTML pronto per WordPress.

```
Brief SEO validato
       ↓
 1. Analisi brief (keyword, struttura, intent)
       ↓
 2. Analisi pagina esistente (se revamp)
       ↓
 3. Design System check (ppn-design-system)
       ↓
 4. Generazione contenuto ottimizzato
       ↓
 5. Ottimizzazione SEO (meta, keyword, link)
       ↓
 6. Revisione linguistica (italian-proofreader)
       ↓
 HTML copia-incolla su WordPress Gutenberg
```

**Input necessario**: brief con main keyword, secondary KW, user intent, struttura heading (H1-H3), PAA.

**Output**: `codice_intro.html` + `codice_testo.html` + meta tag suggeriti.

## Design System CAT

Ogni output HTML/CSS per papernest.it deve rispettare il Design System.

| Elemento | Valore |
|----------|--------|
| Primary | `#5a52ff` |
| Navy | `#212430` |
| Teal | `#02c5ae` |
| Success | `#00bc7d` |
| Error | `#ff2056` |
| Font heading | Avenir |
| Font system | Inter |
| Font display | Exo |

Spec completa in `design-system/DESIGN_SYSTEM_SPEC.md`.

## Vincoli WordPress

- **Zero** `onclick`/`onchange` inline — solo `addEventListener`
- **JS** wrappato in `setTimeout(fn, 300)` + `try/catch`
- **Classi CSS** con prefisso: `.ckq-`, `.tk-`, `.ppn-`
- **Radio/checkbox** sempre dentro `<div>` wrapper
- **No plugin**, no font esterni, no dipendenze
