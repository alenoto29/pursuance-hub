# Proposal: optimize-report-outreach-discovery

## Why

La fase di discovery di `report-outreach` (FASE 3, oggi modello che usa WebSearch + WebFetch nativi) brucia compute in modo insostenibile. Misurato sull'eval A/C/D (24 run, `skills/report-outreach/runs/*/cost.json`):

- Lo stage `fetch` domina il costo: ogni `WebFetch` riversa l'HTML completo della pagina **nel contesto del modello**. L'HTML resta in contesto e viene riletto come `cache_read` a OGNI turno successivo → crescita **quadratica**.
- Run D `consumo-condizionatori` (fetch=Sonnet): **296 messaggi, 24,78M token cache_read, $11,70 di solo fetch, ~40 min**. Ha consumato quasi l'intero limite 5h di Alessandro per UN report.
- Stesso report con fetch=Haiku: 82 msg, 4,78M cache_read, $1,00 — meno disastroso ma stessa patologia.

La causa NON è il web: è **cosa vive nel contesto del modello**. Le ~300 pagine fetchate servono solo per estrarre 4 campi per articolo (nome, url, data, byline); il 99% dell'HTML è rumore pagato per sempre. La skill è destinata al team off-page che la eseguirà in autonomia: serve una soluzione permanente, gratuita, che non possa rigenerare il blowup.

Vincolo assoluto emerso in grill-me (2026-06-16): **tutto gratis, nessuna API key a pagamento**, esecuzione locale in Claude Code (via Desktop app), nessun backend, manutenzione su Alessandro.

## What Changes

- **Discovery spostata FUORI dal contesto del modello.** Il fetch+estrazione delle pagine diventa uno step Python deterministico (harvester con `crawl4ai`): scarica le pagine, estrae byline/data/titolo/url, scrive un JSON compatto. Le pagine HTML non entrano MAI nel token stream. Il modello legge solo il JSON compatto, una volta.
- **Hybrid search**: la reach resta quella di **WebSearch nativo** (free, in Claude Code, miglior recall), ma la discovery raccoglie **solo URL** — `WebFetch` è vietato in discovery. La lista URL passa all'harvester.
- **Guard strutturale**: la discovery gira in un subagent con tool allowlist **`[WebSearch, Write]`** — `WebFetch` rimosso. Il blowup in-context diventa **impossibile per costruzione**, non solo sconsigliato.
- **Nuovo tool** `tools/00c_harvest.py` (crawl4ai: URL → JSON estratto, cache su disco, schema CSS + trim BM25, zero token modello).
- **Judge model = variabile dell'eval**: lo step `complete` (giudizio on_topic/headline/authority su JSON compatto) è l'unico costo modello rimasto. Default Sonnet, si prova Haiku head-to-head; vince il più economico che tiene la quality bar.
- **Eval + finetuning + deploy**: 6 report × {Haiku, Sonnet} = 12 run; gate metrico + review qualitativa umana di Alessandro che guida i fix; re-eval; deploy nella SKILL.md.

## Capabilities

### New Capabilities
- `report-outreach-discovery`: harvesting deterministico fuori-contesto + hybrid search URLs-only + guard strutturale (tool allowlist) + ceiling di costo. Formalizza la fase di discovery che prima era implicita e in-context.

### Modified Capabilities
(nessuna modifica ai contratti `report-outreach-scoring` / `-contacts` / `-output`: i tool Python 01→08 e lo schema `candidates.json` restano invariati. Cambia solo COME `candidates.json` viene prodotto.)

## Impact

- Nuovo tool `skills/report-outreach/tools/00c_harvest.py` + `requirements.txt` (crawl4ai + playwright).
- Dipendenza nuova: **crawl4ai** (Apache-2.0, free, no key) + **playwright** (browser headless, `playwright install` one-time). Documentata in SKILL.md per l'handover team.
- Prompt discovery riscritto URLs-only; orchestrazione spawna il subagent discovery con allowlist `[WebSearch, Write]`.
- Gotcha nuova in SKILL.md: "WebFetch vietato in discovery — l'harvester è l'unico path di fetch".
- Nessun costo monetario, nessuna API key, nessun backend. Riusa l'eval harness esistente (`eval/`, `runs/`, `ratings.json`, `dashboard.html`).
- Phase 2 (fuori scope qui): article-evidence corpus cache (#5) — rinviato finché il volume non lo giustifica; il DB dashboard fornisce già il corpus contatti.
- Atteso: fetch stage $11,70 → ~$0 (modello), pipeline totale a centesimi/report. Target ≤ $0,50/report.
