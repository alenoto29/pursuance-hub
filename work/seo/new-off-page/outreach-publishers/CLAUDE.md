# CLAUDE.md — outreach-publishers

Pipeline outreach per giornalisti energia: entity DB (2036 giornalisti unique, 1264 publisher, 3 mercati, 14 campagne) → enrichment articoli → knowledge graph → ranking → email personalizzate.

**🌐 PROD LIVE (2026-04-17)**: https://papernest-outreach.fly.dev — 3 utenti concorrenti, Flask+SQLite backend su Fly.io, backup real-time Litestream→Cloudflare R2.

## Struttura

```
backend/        → Flask REST API (deployato Fly.io) — vedi backend/CLAUDE.md nested
                  - app.py, routes/, auth.py, db.py (SQLite canonical)
                  - 58 tests (black-box + fuzz)
                  - Dockerfile, fly.toml, litestream.yml in parent
input/          → 18 CSV sorgente (3 General DB + 15 campagna per IT/ES/FR)
                  [legacy seed, backend DB ora canonical]
entities/       → JSON per publisher, arricchiti con articoli scrapati
                  IT: 94 file, 28 giornalisti enriched, 321 articoli
                  ES: 150 file, 126 giornalisti enriched, 1237 articoli
                  FR: 83 file, 8 giornalisti enriched, 52 articoli
tools/          → pipeline Python (normalize → enrich → build_knowledge_graph)
                  [legacy, da refactor Fase 5 per leggere da API invece di data.json]
dashboard/      → single-page app con 6 tab (Home, Database, Publishers, Entità, Knowledge Graph, Storico)
                  api.js           → bootstrap fetch /api/export/json + login modal + polling 30s
                  forms.js         → modal CRUD giornalisti/publisher/campagne
                  data.js          → LEGACY (non più caricato, sostituito da api.js)
                  data.json        → LEGACY (generato da normalize_csv.py, non più fonte live)
                  graph.js         → grafo NetworkX serializzato (var GRAPH_DATA)
                  graph.json       → stessi dati grafo, formato JSON
                  planner_results.js → output skill outreach-planner
                  outreach_history.js → storico campagne outreach
Dockerfile      → build container prod (parent-level, NON in backend/)
fly.toml        → config Fly.io app `papernest-outreach`
.dockerignore   → esclude tests/, entities/, input/, .env
references/     → Brief.xlsx, workflow_library.xlsx, workflow_offpage.md (decision tree + regole operative)
skills/         → outreach-planner (popolato)
```

## Architettura attuale (post Fase 4)

```
[Dashboard browser]
      ↓ fetch /api/export/json (polling 30s)
      ↓
[Flask REST API on Fly.io]  ← POST/PATCH/DELETE da UI forms.js
      ↓
[SQLite /data/db.sqlite]  (WAL mode, soft delete, audit_log)
      ↓ replica continua
[Litestream]
      ↓ S3 API
[Cloudflare R2 bucket `papernest-outreach-backup`]
```

**Accesso team**: token condiviso URL (`?k=<token>`) + header `X-User-Name` self-declared. 3 utenti concorrenti, polling 30s.
**Ruoli**: `alessandro` = admin (da `ADMIN_NAMES` env var). Altri = editor. Hard delete + audit log solo admin.

## Pipeline completa

```
[18 CSV] → normalize_csv.py → data.json + data.js
                                    ↓
                           enrich_journalists.py → entities/*.json (articoli, bio, topic inferiti)
                                    ↓                       ↓
                           data.json (aggiornato)    build_knowledge_graph.py
                                    ↓                       ↓
                           dashboard/index.html     graph.js + graph.json
                                                         ↓
                                                 Knowledge Graph (tab nella dashboard)
```

### Step 1: Normalizzazione CSV

```bash
python3 tools/normalize_csv.py
```

- Parsa 3 General DB (parser posizionali, dati più completi) + 15 CSV campagna (parser header-based flessibile)
- Dedup per email: General DB vince, campagne arricchiscono con tag campagna
- **Merge enrichment**: rilegge `entities/*.json` e riapplica enrichment data a data.json (sopravvive a re-run)
- Campi extra: `weeks_since_contact`, `linkedin_conversation`, `contact_count`, `authority`
- Output: 2795 contatti, 1320 publisher, 14 campagne, 216 topic, ~200 enriched
- Ogni entry ha campo `campaigns: []`

### Step 2: Enrichment giornalisti

```bash
python3 tools/enrich_journalists.py                         # 50/market, top DR
python3 tools/enrich_journalists.py --market IT --limit 20  # singolo mercato
python3 tools/enrich_journalists.py --dry-run               # preview
python3 tools/enrich_journalists.py --force                 # ri-scrapa già arricchiti
```

- Seleziona top N giornalisti per DR (con nome + dominio)
- Scopre author page: prova pattern URL comuni (/author/, /autore/, /auteur/, /autor/)
- Scrapa articoli recenti: 3 strategie (tag `<article>`, heading+link, ld+json)
- Estrae bio, topic inferiti da keyword matching multilingua (IT/ES/FR)
- Salva in `entities/{market}/{publisher_slug}.json`
- Rate limiting: 1.5s tra richieste, polite User-Agent

### Step 3: Knowledge Graph

```bash
python3 tools/build_knowledge_graph.py                          # grafo completo
python3 tools/build_knowledge_graph.py --enriched-only          # solo giornalisti arricchiti (demo)
python3 tools/build_knowledge_graph.py --market IT              # singolo mercato
python3 tools/build_knowledge_graph.py --min-dr 50              # filtro DR
python3 tools/build_knowledge_graph.py --top journalist         # top per connessioni
python3 tools/build_knowledge_graph.py --path "Nome1" "Nome2"   # shortest path
python3 tools/build_knowledge_graph.py --connections "Nome"     # connessioni di un nodo
```

**Nodi** (5 tipi):
- `journalist` — nome, email, publisher, DR, campagne, topic, bio, articoli
- `publisher` — nome, dominio, DR, mercato
- `topic` — nome (da CSV + inferiti da articoli)
- `campaign` — nome campagna
- `region` — nome regione

**Archi** (9 tipi):
- `WRITES_FOR` — giornalista → publisher
- `COVERS` — giornalista → topic (da CSV)
- `COVERS_INFERRED` — giornalista → topic (da articoli scrapati)
- `IN_CAMPAIGN` — giornalista → campagna
- `BASED_IN` — giornalista → regione
- `COLLEAGUE` — giornalista ↔ giornalista (stessa testata)
- `CO_CAMPAIGN` — giornalista ↔ giornalista (stessa campagna)
- `SHARED_TOPICS` — publisher ↔ publisher (≥2 topic in comune tra i loro giornalisti)
- `SHARED_CAMPAIGN` — publisher ↔ publisher (campagna in comune)

**Stack**: NetworkX (grafo + algoritmi), pyvis (standalone HTML), vis-network (integrato nella dashboard)

## Dashboard

`dashboard/index.html` — single-page app vanilla JS. **Post Fase 3a-3c**: legge da API live, polling 30s, editabile da UI.

**Accesso**: https://papernest-outreach.fly.dev
- Modal login al primo accesso: nome utente + token condiviso
- Token memorizzato in `localStorage` → login persistente
- Banner rosso se backend offline
- Logout da console: `PPN_API.logout()`

**Ops comandi veloci**:
```bash
fly -a papernest-outreach status       # machine state + checks
fly -a papernest-outreach logs         # live logs
fly -a papernest-outreach ssh console  # shell nella VM
fly -a papernest-outreach secrets list # nomi secrets (no valori)
fly -a papernest-outreach ssh console -C "printenv ACCESS_TOKEN"  # recupera token corrente
```

**Local dev** (senza deploy):
```bash
cd backend && python3 app.py        # Flask su :8080, legge db.sqlite locale
# apri http://localhost:8080
# login con credenziali .env locale: alessandro / dev_token_local_only
```

**6 tab**:
1. **Home** — 5 KPI (publisher, giornalisti, contattati, con report, campagne), breakdown mercato
2. **Database** — tabella giornalisti con filtri (DR, topic, email status, report, campagna, search)
3. **Publishers** — card per publisher con giornalisti, report, topic, campagne
4. **Entità** — entity files enriched
5. **Knowledge Graph** — grafo interattivo vis-network con search, highlight, sidebar dettagli, legenda filtro
6. **Storico** — cronologia outreach

**Filtro campagna**: disponibile nella barra filtri del Database e nelle card Publisher. Badge campagna arancioni nel dettaglio giornalista.

**Knowledge Graph tab** — layout a 3 zone:
- **Centro**: grafo (tutto lo spazio)
- **Destra**: pannello filtri (260px, tutta l'altezza)
- **Sinistra basso**: pannello dettaglio nodo (floating 300px, appare al click, max 50vh)

**Grafo**:
- 3 cluster per mercato: ITALIA (blu #4E79A7), ESPAÑA (rosso #E15759), FRANCE (verde #59A14F) — nodi hub con X fisso
- Gerarchia: Mercato 45px > Topic gialli 18-32px > Publisher colorati mercato 12-22px > Giornalisti 6-11px
- Campagne/regioni nascosti — zero rumore
- Edge publisher→topic: tratteggiati gialli, aggregati dai giornalisti (PUB_COVERS)
- Physics: barnesHut -18000, springLength 280, 400 iter poi statico
- Legenda compatta inline in basso

**Filtri** (sidebar destra, cumulativi — piu' ne aggiungi, piu' screma):
- Mercato (chip 🇮🇹 🇪🇸 🇫🇷)
- Topic (search + chip)
- Testata (search + chip)
- Mostra solo (Publisher / Giornalisti / Topic)
- Tag attivi con X per rimuovere singolarmente
- Contatore nodi visibili

**Toolbar** (sopra il grafo):
- Search → cerca qualsiasi entità, focus + highlight
- ↩ Undo → torna all'ultima azione (stack 20)
- ↻ Reset → ripristina vista iniziale, pulisce filtri, zoom fit animato

**Dettaglio nodo** (pannello floating basso-sinistra):
- Appare al click su un nodo, X per chiudere
- Mostra: tipo, label, info, connessioni raggruppate per tipo
- Connessioni: prime 8 visibili, "▾ Mostra altri N" cliccabile per espandere
- Ogni connessione cliccabile → naviga nel grafo

## Skill attiva: outreach-planner

`skills/outreach-planner/SKILL.md` — applica il workflow decisionale off-page:
1. Classifica il topic (hot/trendy/correlabile) → sceglie strategia (exclusivity/newsjacking) + topic_scope
2. Applica filtri hard: email reale, cooldown, publisher scope, loyal protection, uniqueness
3. Seleziona batch giornalisti dimensionato per strategia e tier DR
4. Genera email pitch 2-step personalizzate (chiede interesse, NON allega report)
5. **QA gate obbligatorio** — `tools/validate_planner_output.py` valida ogni email contro `data.json` + cooldown + scope + loyal

**5 modalità**: `primo` (default), `followup`, `escalation` (mid-tier), `discovery` (mappa redazioni — privilegia mai/poco contattati), `loyal-boost` (chirurgico ≤3 per mantenere caldo il rapporto)

**Input**: `dashboard/data.json` + `dashboard/graph.json` + `references/workflow_offpage.md` + `references/cooldown_policy.json` + `references/publisher_scope_overrides.json`
**Output**: `dashboard/planner_results.js` + append a `outreach_history.js`
**Gate**: `python3 tools/validate_planner_output.py --strategy <X> --topic-scope <Y>` — exit 0 obbligatorio prima del rilascio

### Step 4: Enrichment via Exa API (tools/enrich_exa.py)

```bash
# Primo setup
pip3 install -r tools/requirements.txt
# EXA_API_KEY in backend/.env OPPURE work/seo/outreach-publishers/.env (tool legge entrambi)

# Primo run completo — 100 giornalisti/mercato + publisher deduplicati + articoli, cap $12
python3 tools/enrich_exa.py

# Solo articoli (1 call/giornalista, retrofit per già enriched senza articoli salvati)
python3 tools/enrich_exa.py --articles-only --max-cost 5

# Subset test
python3 tools/enrich_exa.py --market IT --limit 5 --max-cost 1
python3 tools/enrich_exa.py --market IT --limit 3 --dry-run

# Refresh manuale ogni 15gg (tool skippa giornalisti già freschi)
python3 tools/enrich_exa.py

# Re-enrichment forzato anche su dati recenti
python3 tools/enrich_exa.py --force

# Target backend locale invece di prod
python3 tools/enrich_exa.py --api-base http://localhost:8080 --market IT --limit 5

# Run contro prod con token estratto da Fly.io (richiede shell access)
fly -a papernest-outreach ssh console -C "printenv ACCESS_TOKEN"  # copia valore
ACCESS_TOKEN=<incolla> python3 tools/enrich_exa.py --api-base https://papernest-outreach.fly.dev
```

**Pipeline data flow per giornalista**:
1. `search_profile` (neural) → estrae `linkedin`, `twitter`, `enrichment_bio` (max 1500 char), `years_exp` (regex)
2. `search_articles` (neural, include_domains=publisher, start_date=now-6m) → `last_article_date`, `articles_count_6m`, `expertise_tags` (keyword matching IT/ES/FR), lista articoli completa
3. `PATCH /api/journalists/:id` con fields enrichment
4. `POST /api/journalists/:id/articles` con lista articoli (dedup backend per URL)

**Per publisher** (1 call/publisher unico):
- `search_publisher` → `editorial_team_url` (matching `/redazione|/team|/staff|/about`), `twitter_handle`

**Campi scritti** (migration 003):
- Journalists: `linkedin`, `twitter`, `enrichment_bio`, `years_exp`, `last_article_date`, `articles_count_6m`, `expertise_tags` (JSON), `enrichment_status="enriched"`, `enrichment_last_scraped`, `enrichment_source="exa"`
- Publishers: `editorial_team_url`, `twitter_handle`, `enrichment_last_scraped`, `enrichment_source`
- Articles (tabella `articles`): `title`, `url`, `date`, linked a journalist_id, dedup URL unique

**Costo tipico** (Exa ~$0.01/call):
- Full run 300 journalists + ~70 publishers: ~$7-8
- Articles-only 300 journalists: ~$4
- Refresh 15gg su set completo: ~$7/run × 2/mo = $14/mo (dentro €20 budget)

**Audit**: tutti PATCH/POST fatti con `X-User-Name: exa-enrichment` → `GET /api/audit?user=exa-enrichment&entity_type=journalist` (admin only).

**Flag CLI**:
- `--market IT|ES|FR` → solo mercato specifico
- `--limit N` → top-N per mercato (default 100)
- `--max-cost X` → hard cap USD, abort pulito al superamento (default 12)
- `--dry-run` → nessuna call Exa, stampa plan + stima costo
- `--force` → ignora staleness 15gg
- `--articles-only` → salta profile+publisher search, solo articles (retrofit su già enriched)
- `--api-base URL` → target backend (default prod)
- `--user-name NAME` → audit user (default `exa-enrichment`)

**Log**: `tools/enrich_exa_log.json` (append-only per run con `cost_total`, `journalists_enriched`, `publishers_enriched`, `articles_created`, `errors`).

## Tool legacy

```bash
python3 tools/scrape_entities.py                        # enrichment da author pages già note (superato da enrich_journalists.py)
python3 tools/scrape_entities.py --market IT
```

## Workflow off-page (quick reference)

**Reference completo**: `references/workflow_offpage.md` — decision tree, strategie, regole operative.

### Tier Publisher (per DR)
| Tier | DR | Uso |
|------|----|-----|
| Top-Tier | 70–100 | Primo batch (sempre) |
| Mid-Tier | 40–70 | Escalation se Top-Tier non risponde |
| Low-Tier | 0–40 | Non usato nel primo giro |

### Strategie
- **Exclusivity**: dati unici, no fretta → studio 3-4 pag → batch 10-15 Top-Tier (1 per testata) → anteprima esclusiva
- **Newsjacking**: timely, velocità → WP draft → batch 15-30 → contatto simultaneo con 2-3 insight + link blog

### Email statuses (usati dal team)
`not answered` → `answered` → `report sent` → `converted` | `non existent` (bounce)

### Metriche CMO
- Answer rate: answered / total sent
- Report sent rate: report sent / answered
- Conversion rate: converted / report sent

### Regole chiave

- **REDAZIONE != giornalista**: email generiche → tono formale, nessun riferimento personale
- **DR=0 != DR basso**: dato mancante, non escludere automaticamente
- **Lingua email**: IT→italiano, ES→español, FR→français (sempre match mercato)
- **Email pitch = 2-step**: prima chiede interesse, report (PDF) solo se rispondono sì
- **Report già inviati**: se giornalista ha già ricevuto report su stesso topic → referenziarlo nell'email
- **Precisione > recall**: 20 buoni contatti > 100 mediocri
- **Follow-up**: 2-3 giorni dopo la prima email (exclusivity) / 1 giorno (newsjacking)

## Dipendenze Python

```bash
pip3 install requests beautifulsoup4 lxml networkx pyvis
# recordlinkage → per dedup fuzzy (installato, non ancora usato nel workflow)
```

## Next step

**Fase 5 — pipeline refactor (priorità)**: `tools/enrich_journalists.py` + `tools/build_knowledge_graph.py` + `outreach-planner` devono leggere/scrivere via API REST invece di `dashboard/data.json`. Serve prima di deprecare il vecchio flow normalize_csv.py.

Dopo Fase 5:
- Fase 6 cutover team (monitor 1 settimana, feedback utenti)
- Test run completa del planner aggiornato (primo batch su report di prova)
- Dashboard: vista "batch corrente" con status tracking
- Eventuale batch-tracker skill per FU automatizzati

## Suite outreach — enrich endpoint + tab Auto-aggiunti (2026-06-01)

Parte della suite outreach a 3 skill (vedi `work/seo/new-off-page/outreach-engine/CLAUDE.md` + ADR `vault/decisions/2026-06-01_outreach-suite-unified-dashboard-db.md`). Questo backend è il **single source of truth** dei contatti.

- **`POST /api/journalists/enrich`** (`routes/journalists.py`): auto-add da discovery (journalist-finder / daily-enrich). Body `{"candidates": [...]}`. Dedup per email O nome+cognome → **skip** se presente (mai UPDATE, non tocca il curato a mano). Marca `enrichment_source='journalist-finder'`; `created_at` = data aggiunta. Idempotente. Test: `tests/test_enrich.py` (6 pass). **Zero migrazione** (riusa colonne esistenti).
- **Tab dashboard "Auto-aggiunti"** (`dashboard/index.html`): lista i giornalisti con `enrichment_source='journalist-finder'` + data aggiunta. Filtro client-side su `/api/export/json`.
- Distinto da `POST /api/import/csv` (import manuale, che fa UPDATE).
- **NOTA infra**: migration `004_article_canonical_url.sql` rinumerata → `005_*` (collideva con `004_add_uk_pt_markets` su `schema_version.version`, causando skip silenzioso in prod + crash conftest test).

## Riferimenti backend

- Spec completa: [`backend/SPEC.md`](backend/SPEC.md)
- Stato live: [`backend/CURRENT_STATE.md`](backend/CURRENT_STATE.md)
- Deploy guide: [`backend/DEPLOY_CHECKLIST.md`](backend/DEPLOY_CHECKLIST.md)
- Test: `cd backend && python3 -m pytest tests/`
