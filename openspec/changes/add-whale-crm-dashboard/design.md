# Design — WHALE CRM dashboard

## Context

Il repo contiene gia' un sistema outreach-publishers maturo:

```
work/seo/new-off-page/outreach-publishers/
  backend/      Flask + SQLite REST API, auth token, import/export CSV, audit log
  dashboard/    SPA vanilla JS con Home, Database, Publishers, Entita', Knowledge Graph, Storico
  tools/        normalize/enrich/build graph
```

Il nuovo obiettivo non e' sostituire immediatamente quel sistema, ma costruire una dashboard
CRM per il workspace `work/seo/new-off-page/`, con split alto livello `PR` / `WHALE`.
L'MVP deve essere completo per WHALE e lasciare PR come sezione navigabile ma non rifatta.

## Twenty reference

Fonti ufficiali consultate:
- Twenty "Why Twenty": CRM open-source, self-hostable, React/TypeScript, pensato come
  piattaforma customizzabile.
- Twenty Data Model: tutto ruota attorno a objects, fields e relations; oggetti custom
  ricevono viste, API, permessi e workflow.
- Twenty Dashboards: dashboards = tabs + widgets; widget correnti includono bar, pie,
  line, aggregate, iframe e rich text; export/share esterni, gauge e tables sono ancora
  limitati.
- Twenty Apps: app TypeScript con custom objects, logic functions, front components,
  views/navigation e agents; app/front components sono sandboxed.
- Twenty Quick Start: richiede Node 24+, Yarn 4 e Docker per un server locale; sviluppo
  via `npx create-twenty-app` + `yarn twenty dev`.

### Implicazione

Twenty e' una buona **reference architetturale e UX**. Non e' automaticamente la base MVP:
importa stack e operativita' (Node 24, Yarn 4, Docker, server Twenty, app alpha, dashboards
beta) che possono rallentare il bisogno immediato: CSV manuali + dashboard WHALE usabile.

Decisione raccomandata per la proposal:
- **Phase 0 spike**: valutare Twenty con un micro-oggetto `Campaign` + `Report`.
- Se lo spike passa i gate, costruire WHALE come Twenty app.
- Se non passa, costruire MVP con Flask/SQLite + frontend dedicato ispirato ai pattern
  Twenty, riusando parti locali dell'attuale dashboard solo dove conviene.

## Recommended architecture

### Layering

```
work/seo/new-off-page/
  dashboard/ or WHALE/dashboard/        # UI CRM, route PR/WHALE
  WHALE/
    data/
      raw/                              # CSV/report input manuali
      processed/                        # JSON/SQLite export derivati
    tools/
      00_profile_inputs.py              # profila CSV sconosciuti
      01_import_batch.py                # import con mapping + validation
      02_compute_metrics.py             # KPI e time series
      03_export_payload.py              # payload dashboard/API
    dashboard/                          # se MVP static/local-first
    backend/                            # se serve CRUD SQLite/API
```

La scelta `dashboard/` centrale vs `WHALE/dashboard/` resta task di design dopo lo spike:
la navigazione e' cross-progetto, ma i dati WHALE vivono in `WHALE/`.

### Data model

Core objects:

| Object | Purpose | Key relations |
|---|---|---|
| `Project` | PR/WHALE top-level section | has many Campaigns |
| `Campaign` | iniziativa off-page su tema/report | belongs to Project; has Reports, Sends, Placements |
| `Report` | artefatto prodotto/inviato | belongs to Campaign; has files, status, generated_at |
| `Publisher` | testata/sito | has Contacts, Sends, Placements |
| `Contact` | giornalista/editor/referente | belongs to Publisher; has Sends |
| `OutreachSend` | invio o tentativo di outreach | links Campaign, Report, Contact/Publisher |
| `Placement` | pubblicazione/backlink ottenuto | links Campaign, Report, Publisher |
| `MetricSnapshot` | KPI temporali importati/calcolati | links Project/Campaign/Report/Publisher |
| `ImportBatch` | import manuale tracciato | records source CSV, mapping, row counts, errors |

Derived metrics:
- report prodotti
- report inviati
- publisher contattati
- contatti unici
- response rate
- placement rate
- backlink/placement count
- coverage per topic/campaign
- time-to-publication, se date disponibili
- DR/tier distribution, se presenti nei CSV
- open tasks / missing fields / stale campaigns

### Navigation

Top level:
- `Overview`
- `PR`
- `WHALE`
- `Imports`
- `Settings` (mapping CSV, data dictionary)

WHALE section:
- `WHALE Overview`: KPI, trend, latest activity, campaign health table.
- `Campaigns`: filterable table/kanban of campaigns.
- `Campaign Detail`: summary, reports, sends, publishers, placements, timeline.
- `Reports`: report library with status, file path/link, associated campaigns.
- `Publishers & Contacts`: CRM table with filters and record detail.
- `Placements`: published articles/backlinks and outcomes.
- `Analytics`: charts and pivot-like breakdowns.
- `History`: import batches, generated reports, manual edits/audit trail.

### Import flow

Manual update loop:

1. Alessandro drops CSV/report files into `WHALE/data/raw/<batch-date>/`.
2. `00_profile_inputs.py` reads headers/sample rows and proposes a mapping.
3. Human confirms or edits mapping in config.
4. `01_import_batch.py` validates rows, dedups records, writes normalized store.
5. `02_compute_metrics.py` recomputes analytics.
6. Dashboard reload shows new batch + warns about errors/missing fields.

Validation rules:
- no silent overwrite without `ImportBatch`;
- dedup by stable keys: campaign slug, report id/path, publisher domain, contact email,
  placement URL;
- invalid dates/statuses go to review queue, not dropped;
- unknown columns preserved in `raw_extra` JSON for traceability;
- every metric must trace back to an import batch or derived computation.

### UX principles

- Papernest-branded, operational, dense enough for repeated use.
- Non-expert labels: "Report inviati", "Pubblicazioni ottenute", "Da verificare" instead
  of schema jargon.
- Every KPI is clickable and drills down to the rows behind it.
- Filters are global within WHALE and visible as removable chips.
- Campaign detail must answer: "cosa abbiamo fatto, a chi, con che risultato, cosa manca".
- Empty states should say what input file/action is missing, not expose stack details.

## Options considered

### Option A — Fork/adapt Twenty directly

Pros:
- CRM primitives already exist.
- Custom objects/relations align with WHALE domain.
- Strong long-term path if this becomes a team CRM.

Cons:
- Heavy stack for current repo: Node 24, Yarn 4, Docker, Twenty server/app lifecycle.
- Twenty apps are alpha; dashboards are beta.
- Forking the repo creates long-term maintenance burden.
- Native dashboards currently miss table widgets/export/share needs relevant to analytics.

Use only if spike proves the model and DX are faster than local implementation.

### Option B — Build a Twenty app, not a fork

Pros:
- Keeps Twenty upgrade path cleaner.
- Custom objects/views/front components match the CRM need.
- Better than copying the whole repository.

Cons:
- Still depends on running Twenty locally/self-hosted.
- Requires app packaging and workspace sync before simple CSV dashboard is useful.

Good long-term candidate, not guaranteed MVP.

### Option C — Extend current Flask/SQLite + custom dashboard

Pros:
- Matches existing repo skill and deployed outreach-publishers architecture.
- CSV import, audit log, filters, live payload are already solved locally.
- Fastest path to WHALE MVP.

Cons:
- We must design CRM UX ourselves.
- Could drift from Twenty if not disciplined.

Recommended default if Twenty spike fails or feels heavier than the MVP.

## Decisions for this change

- Build the OpenSpec around the domain model and UX, not around a chosen framework.
- Require a Twenty spike before implementation commits to stack.
- Do not touch `papernest-outreach.fly.dev` in this change.
- Keep PR and WHALE conceptually separate, with a shared shell/navigation only.
- Manual CSV import is part of MVP; automated external integrations are explicitly later.

## Risks

- WHALE input CSVs are not present yet, so the import schema may need adjustment after
  real samples arrive.
- A too-generic CRM will become another database instead of an off-page operations tool.
- Twenty adoption could become the project instead of solving the dashboard problem.
- Existing dashboard has one-note visual/pattern debt; reusing it blindly may preserve
  awkward UX.

## Validation strategy

- Spike validates Twenty feasibility with one `Campaign`, one `Report`, one CSV import.
- Parser tests validate CSV mapping, dedup and invalid-row handling.
- Dashboard smoke validates navigation, filters, drill-down and empty states.
- Golden sample validates KPI math from a small hand-checked dataset.
