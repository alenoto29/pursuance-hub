# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Cosa è team-kit

Kit portabile per il team SEO & Digital Marketing di Papernest (mercato italiano, papernest.it, settore energia luce/gas).
Contiene le **skill condivise** (spec markdown), il **Design System CAT** e i **template recensioni** che il team riusa su qualsiasi piattaforma agentica (Claude Code, Antigravity/Gemini, Codex). Pensato per essere copiato as-is dentro un altro workspace — l'agente legge `CLAUDE.md` dalla root e sa come operare.

Profilo team + processo standard end-to-end → `contesto_team.md`. Architettura spec-driven (Skill / Tool / Pipeline / Gate, pattern L4) → `architettura-reference.md`. Leggere entrambi alla prima esposizione al kit.

## Struttura

```
team-kit/
├── CLAUDE.md                       ← questo file
├── contesto_team.md                ← chi siamo, processo, regole qualità contenuto
├── architettura-reference.md       ← spec-driven, anatomia SKILL.md, pattern L4, Output Contract
├── design-system/                  ← Design System CAT (gate HTML/CSS) — ha CLAUDE.md proprio
├── skills/                         ← skill condivise (vedi tabella sotto)
├── reviews/                        ← skill `papernest-review-page-builder` + template intro/body
├── costante recensioni madre/      ← skill `papernest-provider-review-summary` (blocco H2 recensioni, pattern Enel)
├── creazione_articoli_da_brief/    ← skill pagina numero-verde/contatti fornitore da brief (README + SKILL.md)
├── unique-content/                 ← skill angoli editoriali unici per pagina fornitore (SKILL.md)
├── PR/                             ← skill outreach giornalisti (db-expander, db-sport-expander, email-finder) — ha README proprio
├── pulizia 4xx/                    ← tool fix link interni 404 (CSV WP export + Screaming Frog → output) — ha CLAUDE.md proprio
├── page-checker/                   ← audit pagina migrata (Script pyton/ + references/ + scratch/)
├── recensioni-sentiment/           ← progetto sentiment recensioni (path con spazio interno assente, OK)
├── Caveman/                        ← skill plugin "caveman mode" vendored (compressione token) — repo proprio, non operativo
├── AAA_before start/               ← scratch onboarding (grillme.md, write a skill.md, skills-lock.json)
├── acquisizione/                   ← scratch (placeholder)
└── numero_verde/                   ← scratch (placeholder)
```

`design-system/CLAUDE.md` è la fonte autorevole per palette, typography, spacing, componenti CAT, Do's & Don'ts del design team. Leggere SEMPRE prima di scrivere HTML/CSS per papernest.it.

## Architettura: spec-driven

Skill = SPEC eseguibile in markdown con anatomia fissa:

```
Intent → Gotchas → Runtime Rules (max 8) → Test Prompt → Input → Workflow → Output → QA Gates
```

- **Gotchas** obbligatoria fra Intent e Runtime Rules. Si popola solo con evidenze da usi reali (3-5 prima della stabilizzazione). Feedback loop non negoziabile: `errore → Gotcha update → fix → commit insieme`.
- **Output Contract** obbligatorio fra skill in pipeline (campi attesi + formato + esempio minimo). Skill ricevente valida PRIMA di partire.
- **Pattern L4**: Pipeline (sequenziale + checkpoint in `.tmp/`), Fan-out (parallelo → merge), Gate (handoff con approvazione umana).

Dettagli completi → `architettura-reference.md`.

## Skill disponibili

| Skill | Path | Cosa fa |
|---|---|---|
| content-revamp | `skills/content-revamp/SKILL.md` | Pipeline brief SEO validato → HTML WordPress-ready |
| ppn-design-system | `skills/ppn-design-system/SKILL.md` | **Gate obbligatorio** per qualsiasi output HTML/CSS papernest.it |
| italian-proofreader | `skills/italian-proofreader/SKILL.md` | Revisione linguistica italiana pre-pubblicazione |
| page-checker | `skills/page-checker/SKILL.md` | Audit pagina migrata su 3 pilastri: heading spam/AI, fact-check, italiano (benchmark Paisà). Ha CLAUDE.md proprio + `references/` |
| off-page-skill | `skills/off-page-skill/SKILL.md` | Generazione articoli notizia per outreach/link building |
| prompt-optimizer | `skills/prompt-optimizer/SKILL.md` | Ottimizza prompt ambigui prima di eseguire |
| problem-solver | `skills/problem-solver/SKILL.md` | Diagnosi problemi + proposta soluzioni strutturate |
| llm-query | `skills/llm-query/SKILL.md` | Esecuzione query LLM su input batch (cartelle `input/`, `output/`) |
| arera-comparator | `skills/arera-comparator/SKILL.md` | Confronto offerte ARERA (Python: `scripts/arera_comparator.py`) |
| seo-audit-bundle | `skills/seo-audit-bundle/{seo-audit,page-analyzer,serp-analyzer,gap-finder,data-analyzer}/` | **Bundle 5 sub-skill** per audit SEO completo (orchestrator + analyzer) |
| ui-ux-pro-max | `skills/ui-ux-pro-max/SKILL.md` | UI/UX (templates, scripts, data) — include LICENSE propria |
| skill-builder | `skills/skill-builder/SKILL.md` | Crea/migliora skill seguendo l'anatomia canonica |
| component-inserter | `skills/component-inserter/SKILL.md` | Inserisce componenti riusabili dalla libreria in pagine WP — Scenario A (brief → HTML) e B (Content esistente → Content modificato). Nome componente in italiano, markup byte-identico al donor |
| content-dedup-cluster-kit | `skills/content-dedup-cluster-kit/SKILL.md` | Dedup + clustering contenuti (anti-cannibalizzazione) |
| papernest-italian-final-check | `skills/papernest-italian-final-check/SKILL.md` | Proofreading italiano pre-pubblicazione su HTML/URL (2 fasi + gate umano). Solo lingua, MAI dati/prezzi/link/markup |
| grill-me | `skills/grill-me/SKILL.md` | Interview/stress-test piano o insight (pure interview, non scrive doc) |
| pr-db-expander | `skills/pr-db-expander/` + `PR/pr-db-expander/` | Espande DB giornalisti per outreach (vedi `PR/README.md`) |
| pr-db-sport-expander | `skills/pr-db-sport-expander/` + `PR/pr-db-sport-expander/` | Variante sport del db-expander |
| pr-email-finder | `skills/pr-email-finder/` + `PR/pr-email-finder/` | Trova email redazionali giornali Small senza contatto |
| papernest-provider-review-summary | `costante recensioni madre/SKILL.md` | Blocco H2 review-summary fornitore (score, ranking, social cards, CTA) — pattern Enel |
| unique-content | `unique-content/SKILL.md` | Angoli editoriali unici per pagina fornitore (cosa né fornitore né competitor dicono) |
| creazione-articoli-da-brief | `creazione_articoli_da_brief/SKILL.md` | Pagina numero-verde/contatti fornitore da brief, pronta WordPress |
| papernest-review-page-builder | `reviews/SKILL.md` | Pagine recensioni fornitori energia (replica template Octopus) — usa `assets/templates/`, `references/`, `guardrails/` |

### Routing (in ordine)

1. Prompt lungo/ambiguo → **prompt-optimizer** prima di tutto
2. Task HTML/CSS papernest.it → **ppn-design-system** come pre-step obbligatorio (leggere `design-system/CLAUDE.md`)
3. Diagnosi problema poco chiaro → **problem-solver**
4. Produzione contenuto da brief → **content-revamp**
5. Articolo off-page/outreach → **off-page-skill**
6. Audit SEO pagina → **seo-audit-bundle** (entry point: `seo-audit/`)
7. Check pagina migrata → **page-checker**
8. Pagina recensioni fornitore → **reviews/** (`papernest-review-page-builder`)
9. Confronto offerte ARERA → **arera-comparator**
10. Revisione finale italiano → **italian-proofreader**
11. Creare/migliorare una skill → **skill-builder**

## Design System CAT (gate non negoziabile)

Tutti gli output HTML/CSS per papernest.it DEVONO rispettare il Design System CAT. Punto d'ingresso: `design-system/CLAUDE.md` (ha quick reference completa di palette, typo, spacing, radius, shadow, componenti, Do's & Don'ts).

Riferimenti operativi:
- `design-system/DESIGN_SYSTEM_SPEC.md` — 82KB raw extraction Figma
- `design-system/design_tokens.css` — CSS custom properties pronte
- `design-system/SEO_GUIDELINES.md` — Do's & Don'ts ufficiali del design team
- `design-system/FIGMA/` — 24 PNG export componenti (mappa numerata in `design-system/CLAUDE.md`)

### Quick reference colori core

| Token | Hex | Uso |
|---|---|---|
| primary 500 | `#5a52ff` | Bottoni, link, accenti |
| navy | `#212430` | Testo principale, heading |
| teal 500 | `#02c5ae` | Badge, input success alt |
| success 500 | `#00bc7d` | Conferme, CTA secondaria |
| destructive 500 | `#ff2056` | Errori, alert |
| warning 500 | `#fd9a00` | Attenzione, input warning |

Font: **Avenir** (heading/body, weight 800/500/400/350), **Inter** (system/UI), **Exo** (display/numeri), **Lucide** (solo icone outline).

## Vincoli WordPress (non negoziabili)

Validi per QUALSIASI output HTML destinato a papernest.it (Gutenberg).

| Vincolo | Regola |
|---|---|
| JS inline | VIETATO `onclick`/`onchange` — solo `addEventListener` |
| JS wrapping | Sempre `setTimeout(fn, 300)` + `try/catch` |
| Radio/checkbox | Dentro `<div>` wrapper, mai figli diretti del root |
| Classi CSS | Prefisso obbligatorio (es. `.ckq-`, `.tk-`, `.ppn-`) — no classi generiche |
| Selettore `~` | Funziona solo tra siblings diretti dello stesso parent |
| Plugin | Zero — non si possono installare plugin |
| Font external | Non caricare font esterni — usare quelli già nel tema |

## Trigger automatico: component-inserter

La skill si attiva automaticamente quando il messaggio contiene:
- Le parole **mettimi**, **inserisci componente**, **aggiungi componente**
- Il nome di un componente dalla lista (es. "Lista passaggi stilizzata con numeri", "Tabella comparativa stilizzata", "Box callout bordo viola", ...)

In questi casi: leggi `skills/component-inserter/SKILL.md` prima di rispondere.
Guida completa → `skills/component-inserter/GUIDE.md`

## Brief SEO (input principale di content-revamp)

| Campo | Descrizione |
|---|---|
| Main Keyword | Keyword principale + volume |
| User Intent | Cosa vuole ottenere l'utente |
| Secondary KW | Da SERP, Ahrefs Explorer, Provider, Competitor |
| Struttura | Tag heading: `<h1>`, `<h2>`, `<h3>`, `<callout>`, `FAQ` |
| PAA | People Also Ask — domande correlate da Google |
| Featured Snippet | Opportunità snippet (paragraph, list, table, N/A) |

## Convenzioni output

- **HTML papernest.it**: un file per blocco WP — `codice_intro.html` (H1 + intro), `codice_testo.html` (corpo). Wrapper Gutenberg `<!-- wp:paragraph -->`, `<!-- wp:heading -->`. Nessun tag non supportato.
- **Italiano**: registro "tu" coerente, tono informativo-pratico, NO marketing aggressivo, NO filler, NO keyword stuffing. Density 1-2% main, 0.5-1% secondary. Min 3 link interni contestuali. FAQ con `<details><summary>`.
- **Pipeline**: checkpoint in `.tmp/` (non committare). Se step N fallisce, riparte dallo step N. Script con prefisso numerico (`00_*.py` → `09_*.py`).
- **Git** (se usato): commit in inglese, formato `type: description`. Non committare `.tmp/`, `__pycache__/`, `.env`.

## Come invocare le skill (cross-platform)

Il kit è progettato per funzionare identico su agenti diversi:

| Piattaforma | Come |
|---|---|
| **Claude Code** | Cartella nel workspace → CLAUDE.md letto automaticamente. Invoca: "Esegui skills/[nome-skill]/SKILL.md" |
| **Antigravity (Gemini)** | Carica CLAUDE.md come system instruction, allega SKILL.md + file della skill come contesto, dai l'input |
| **Codex (OpenAI)** | Cartella nel workspace, lancia: "Leggi CLAUDE.md e esegui [nome skill]" |

## Contesto: mercato di riferimento

- **Paese**: Italia | **Settore**: energia luce/gas | **Target**: consumatori domestici
- **Competitor**: Selectra, Luce-Gas.it, comparatori energia
- **Fonti affidabili per fact-check**: siti ufficiali fornitori (enel.it, eni.it, a2a.it, iren.it, ...), ARERA (`arera.it`), Portale Offerte ARERA (`ilportaleofferte.it`), papernest.it
- **NON affidabili**: Google generico, forum, blog terzi, comparatori non istituzionali