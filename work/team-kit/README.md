# Papernest SEO Team Kit

Kit portabile di workflow agentici per il team SEO & Digital Marketing di Papernest (mercato italiano, papernest.it, settore energia luce/gas).

Funziona identico su **Claude Code**, **Antigravity (Gemini)** e **Codex (OpenAI)**: ogni skill è una specifica markdown (SKILL.md) che l'agente legge ed esegue, senza interpretazioni.

> **Per umani**: questo è il file da aprire per primo. Spiega cosa è il kit, come installarlo nel tuo workspace e come dare feedback.
> **Per agenti AI**: leggere `CLAUDE.md` (istruzioni operative) + `architettura-reference.md` + `contesto_team.md`.

## Quick Start

1. **Scarica** la cartella `team-kit/` (o clona il repo)
2. **Aprila** nel tuo workspace (vedi *Setup per piattaforma* sotto)
3. **Identifica la skill** che ti serve nella tabella *Skill disponibili*
4. **Lancia il workflow** come indicato per la tua piattaforma
5. **Prepara l'input** secondo la sezione `## Input` della SKILL.md

## Setup per piattaforma

### Claude Code
1. Copia `team-kit/` nel root del tuo progetto (o usalo come progetto a sé)
2. Claude Code legge `CLAUDE.md` automaticamente all'avvio
3. Lancia: `Esegui skills/[nome-skill]/SKILL.md` + dai l'input

### Antigravity (Gemini)
1. Apri il workspace e crea una nuova chat
2. Copia il contenuto di `CLAUDE.md` nelle **System Instructions**
3. Allega come contesto: la `SKILL.md` della skill scelta + tutti i file in `references/` e `guardrails/` di quella skill
4. Per output HTML/CSS: allega anche `design-system/CLAUDE.md` + `design-system/design_tokens.css`
5. Dai l'input

### Codex (OpenAI)
1. Metti la cartella `team-kit/` nel workspace
2. Lancia: `Leggi CLAUDE.md e esegui skills/[nome-skill]/SKILL.md`
3. Dai l'input

## Skill disponibili

| Skill | Path | Quando usarla | Input |
|---|---|---|---|
| **content-revamp** | `skills/content-revamp/` | Revamp pagina o migrazione contenuto | Brief SEO + HTML esistente (opz.) |
| **ppn-design-system** | `skills/ppn-design-system/` | Pre-step obbligatorio per qualsiasi HTML/CSS papernest.it | Output da validare |
| **italian-proofreader** | `skills/italian-proofreader/` | Ultimo step prima di pubblicare | File con testo italiano |
| **page-checker** | `skills/page-checker/` | Audit pagina migrata (heading spam/AI, fact-check, italiano) | URL pagina papernest.it |
| **off-page-skill** | `skills/off-page-skill/` | Articolo notizia per outreach/link building | URL notizia + topic |
| **prompt-optimizer** | `skills/prompt-optimizer/` | Prompt vago o complesso | Il prompt da ottimizzare |
| **problem-solver** | `skills/problem-solver/` | Diagnosi problema poco chiaro | Descrizione problema + contesto |
| **llm-query** | `skills/llm-query/` | Query LLM batch su input cartella | CSV/MD in `input/` |
| **arera-comparator** | `skills/arera-comparator/` | Confronto offerte ARERA | Snapshot ARERA in `input/` |
| **seo-audit-bundle** | `skills/seo-audit-bundle/seo-audit/` | Audit SEO completo (orchestrator + 4 sub-skill) | Query, URL o CSV (3 modalità) |
| **ui-ux-pro-max** | `skills/ui-ux-pro-max/` | UI/UX (templates + scripts + data) | Vedi SKILL.md |
| **skill-builder** | `skills/skill-builder/` | Creare/migliorare una skill seguendo l'anatomia canonica | Descrizione skill da costruire |
| **papernest-review-page-builder** | `reviews/` | Pagina recensioni fornitore energia (template Octopus) | Nome fornitore + commenti per cluster |

`seo-audit-bundle` è composta: entry point `seo-audit/` (orchestratore) → coordina `serp-analyzer`, `page-analyzer`, `data-analyzer`, `gap-finder`.

## Workflow tipico: Content Revamp

```
Brief SEO validato
       |
 1. content-revamp (analisi + generazione)
       |
 2. ppn-design-system (gate Design System CAT)
       |
 3. italian-proofreader (revisione lingua)
       |
 HTML pronto per WordPress Gutenberg
```

## Cosa c'è in questa cartella

```
team-kit/
├── README.md                  ← questo file (umano-facing)
├── CLAUDE.md                  ← istruzioni per agenti AI
├── CHANGELOG.md               ← versioni skill + ultimo update
├── contesto_team.md           ← chi siamo, processo, regole qualità
├── architettura-reference.md  ← spec-driven, anatomia SKILL.md, pattern L4
├── design-system/             ← Design System CAT (palette, typo, componenti)
├── skills/                    ← 12 skill condivise
├── reviews/                   ← skill recensioni + template intro/body
├── acquisizione/              ← scratch (placeholder)
└── numero_verde/              ← scratch (placeholder)
```

## Versioning & contribution loop

Il kit cambia. Ogni skill ha una versione (`v0.1` = sperimentale, da stabilizzare dopo 3-5 usi reali; `v1.0+` = stabile). Vedi `CHANGELOG.md` per data ultimo update di ogni skill.

### Come dare feedback (loop obbligatorio)

Se trovi un problema o un edge case durante l'esecuzione di una skill:

1. **Annota subito** (memoria fresca): cosa hai chiesto, cosa l'agente ha sbagliato, cosa speravi
2. **Aggiorna la sezione `## Gotchas`** della SKILL.md con l'evidenza concreta (non ipotesi)
3. **Se hai accesso al repo**: commit con prefisso `update: [skill] gotcha — [descrizione breve]` + bump versione in `CHANGELOG.md`
4. **Se non hai accesso al repo**: scrivi su Slack #seo-team taggando il maintainer (Alessandro) con la modifica proposta

Questo loop è il motore del kit. Senza Gotchas reali le skill non migliorano.

### Quando ri-scaricare il kit

Su Claude Code con `git pull` automatico → mai (sei sempre aggiornato).
Su Antigravity / Codex / kit copiato manualmente → controllare `CHANGELOG.md` ogni 2 settimane. Se la skill che usi ha un bump versione → ri-scarica la cartella di quella skill.

## Vincoli non negoziabili (HTML papernest.it)

| Vincolo | Regola |
|---|---|
| JS inline | VIETATO `onclick`/`onchange` — solo `addEventListener` |
| JS wrapping | Sempre `setTimeout(fn, 300)` + `try/catch` |
| Radio/checkbox | Dentro `<div>` wrapper, mai figli diretti del root |
| Classi CSS | Prefisso obbligatorio (es. `.ckq-`, `.tk-`, `.ppn-`) |
| Plugin | Zero — non si possono installare plugin |
| Font | Solo quelli del tema, non caricare font esterni |

Dettagli design (palette, typography, spacing, componenti CAT): `design-system/CLAUDE.md`.

## Contesto

- **Paese**: Italia | **Settore**: energia luce/gas | **Target**: consumatori domestici
- **CMS**: WordPress Gutenberg (`ppn-deal`, `ppn-cta`, `ppn-callout`, `ppn-cta-block-double`)
- **Stack**: HTML/CSS puro (no framework, no plugin), Ahrefs, Google Search Console
- **Lingua**: italiano per contenuti, inglese per codice e termini tecnici

## Maintainer

Alessandro Noto (intern SEO & Digital Marketing, sede Barcellona).
Issues e proposte: Slack #seo-team o direttamente sul repo.
