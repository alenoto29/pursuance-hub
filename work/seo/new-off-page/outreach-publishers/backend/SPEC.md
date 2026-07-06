# SPEC — outreach-publishers backend

**Status**: LIVE in produzione — Fase 0-4 completate (2026-04-17)
**URL prod**: https://papernest-outreach.fly.dev
**Created**: 2026-04-16
**Owner**: Alessandro (admin) + 2 editor team Papernest
**Stato corrente**: [CURRENT_STATE.md](CURRENT_STATE.md) • **Deploy**: [DEPLOY_CHECKLIST.md](DEPLOY_CHECKLIST.md)

## Intent

Trasformare `dashboard/` statica (legge `data.js`) in webapp collaborativa 3-utenti con backend API. Obiettivi durata + qualità dati + interattività:

- Team Papernest aggiunge/modifica publisher/giornalisti/campagne dal UI invece che da Excel
- Link pubblico condivisibile (no password, token URL)
- 3 utenti concorrenti senza conflitti
- Source of truth solido che perdura 10+ anni senza manutenzione
- Integrazione trasparente con pipeline Python esistenti (enrich, graph, planner)

## Decisioni chiuse (conferma 2026-04-16)

| Area | Scelta |
|---|---|
| Data store | SQLite canonical, CSV export on-demand |
| Hosting | Fly.io + Litestream → Cloudflare R2 |
| Framework | Flask (Python), minimale ~300 righe |
| Auth | Token URL condiviso (`?k=<32char>`) + name self-declared |
| Permessi | Admin (Alessandro) + 2 editor. Editor: CRUD. Admin: + bulk import + delete hard + rebuild graph |
| Delete | Soft delete (`deleted_at`) |
| Sync 3 utenti | Polling 30s |
| Frontend | Patch `dashboard/index.html` esistente (pattern transfer) |
| Mobile | No |
| Mercati | IT/ES/FR fissi (CHECK) |
| Status email | `not answered / answered / report sent / converted / non existent` |
| Campagne | Aggiungibili da UI |
| Tier publisher | Calcolato runtime da DR |
| Backup | Litestream R2 real-time + daily git + weekly CSV |
| Offline UX | Banner + read-only da cache |
| outreach_history | Tabella dedicata `outreach_sends` |

## Gotchas (aggiornare durante implementazione)

- SQLite default journal mode `DELETE` → race condition con 3 writer. **Fix**: `PRAGMA journal_mode=WAL` all'init
- Litestream replica lag può essere 1-5s → dopo write, SELECT immediato può mancare su replica. **Fix**: backend legge sempre dal primario locale, mai da replica
- Fly.io free tier: machine stops dopo inattività → 5-10s cold start primo utente. Documentare nel banner offline
- `email` UNIQUE ma editabile (scelta utente) → UPDATE email a valore esistente causa error 409, frontend gestire
- Campi `topics`/`reports_sent`/`campaigns` erano array in `data.json` → normalizzare in tabelle join. Non conservare come JSON colonna
- Articles 1845 rows in tabella: OK per SQLite. Indice su `journalist_id` obbligatorio
- Schema migrations: mai ALTER manuale su DB prod. Sempre file `migrations/NNN_descr.sql` + `schema_version` table
- Frontend offline read-only: cache in `localStorage` scade 24h, warning utente se cache stale

## Architettura

```
work/seo/outreach-publishers/backend/
├── SPEC.md                    # questo file
├── app.py                     # Flask app, ~300 righe
├── db.py                      # connection + WAL pragma + helpers
├── auth.py                    # token middleware + user self-declare
├── routes/
│   ├── journalists.py         # CRUD journalists
│   ├── publishers.py          # CRUD publishers
│   ├── campaigns.py           # CRUD campaigns
│   ├── articles.py            # GET articles per journalist
│   ├── outreach.py            # POST outreach_sends + history
│   ├── audit.py               # GET audit log
│   ├── import_export.py       # POST bulk import CSV, GET export CSV
│   └── graph.py               # POST rebuild + GET graph.json
├── migrations/
│   ├── 001_initial.sql        # schema base
│   └── 002_seed_from_json.py  # one-shot migrazione data.json → DB
├── schema.sql                 # ultima versione schema (readable)
├── tests/
│   ├── test_api.py            # black-box endpoint (requests library)
│   ├── test_fuzz.py           # input degeneri
│   └── test_seed.py           # verifica migrazione data.json
├── litestream.yml             # config replica R2
├── fly.toml                   # config deploy Fly
├── Dockerfile                 # minimale python + flask
├── requirements.txt           # flask + litestream python helper
├── .env.example               # var template (no secret committati)
└── README.md                  # run local + deploy
```

Dashboard frontend modificata in place a `work/seo/outreach-publishers/dashboard/`:
- `index.html` → minime modifiche (fetch vs data.js)
- `api.js` (nuovo) → helper fetch + token + retry
- `forms.js` (nuovo) → form add/edit modals

## Schema SQL completo

File: `backend/schema.sql`

```sql
-- SQLite pragma
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;
PRAGMA synchronous=NORMAL;

-- Schema version tracking
CREATE TABLE IF NOT EXISTS schema_version (
    version INTEGER PRIMARY KEY,
    applied_at TEXT DEFAULT CURRENT_TIMESTAMP,
    description TEXT
);

-- Publishers
CREATE TABLE publishers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    domain TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    dr INTEGER CHECK(dr >= 0 AND dr <= 100),
    publisher_scope TEXT CHECK(publisher_scope IN ('national','regional','local','trade','')),
    media_group TEXT,
    media_type TEXT,
    market TEXT NOT NULL CHECK(market IN ('IT','ES','FR','UK','PT')),
    region TEXT,
    -- Enrichment v3 (migration 003, Exa pipeline)
    editorial_team_url TEXT,
    twitter_handle TEXT,
    enrichment_last_scraped TEXT,
    enrichment_source TEXT,             -- 'exa' | 'manual' | 'scrape'
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT,
    updated_by TEXT,
    deleted_at TEXT
);
CREATE INDEX idx_publishers_market ON publishers(market) WHERE deleted_at IS NULL;
CREATE INDEX idx_publishers_dr ON publishers(dr) WHERE deleted_at IS NULL;

-- Journalists
CREATE TABLE journalists (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL CHECK(email LIKE '%@%.%'),
    first_name TEXT,
    last_name TEXT,
    job_title TEXT,
    publisher_id INTEGER REFERENCES publishers(id),
    market TEXT NOT NULL CHECK(market IN ('IT','ES','FR','UK','PT')),
    email_type TEXT CHECK(email_type IN ('Personal','General','')),
    response_status TEXT CHECK(response_status IN (
        'not answered','answered','report sent','converted','non existent',''
    )),
    linkedin TEXT,
    author_page TEXT,
    twitter TEXT,
    phone TEXT,
    main_topic TEXT,
    priority TEXT,
    notes TEXT,
    linkedin_status TEXT,
    contacted_by TEXT,
    linkedin_conversation TEXT,
    contact_count INTEGER DEFAULT 0,
    authority TEXT,
    last_contacted TEXT,
    weeks_since_contact INTEGER,
    -- Enrichment flat (non JSON)
    enrichment_status TEXT CHECK(enrichment_status IN ('pending','complete','failed','')),
    enrichment_last_scraped TEXT,
    enrichment_bio TEXT,
    -- Enrichment v3 (migration 003, Exa pipeline)
    years_exp INTEGER,
    last_article_date TEXT,
    articles_count_6m INTEGER,
    expertise_tags TEXT,                -- JSON array di stringhe
    enrichment_source TEXT,             -- 'exa' | 'manual' | 'scrape'
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT,
    updated_by TEXT,
    deleted_at TEXT
);
CREATE INDEX idx_journalists_email ON journalists(email);
CREATE INDEX idx_journalists_publisher ON journalists(publisher_id);
CREATE INDEX idx_journalists_market ON journalists(market) WHERE deleted_at IS NULL;
CREATE INDEX idx_journalists_status ON journalists(response_status) WHERE deleted_at IS NULL;

-- Topics (normalized)
CREATE TABLE topics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);

-- Journalist → Topics (many-to-many, con source)
CREATE TABLE journalist_topics (
    journalist_id INTEGER NOT NULL REFERENCES journalists(id) ON DELETE CASCADE,
    topic_id INTEGER NOT NULL REFERENCES topics(id) ON DELETE CASCADE,
    source TEXT NOT NULL CHECK(source IN ('csv','inferred','manual')),
    PRIMARY KEY (journalist_id, topic_id, source)
);
CREATE INDEX idx_jt_journalist ON journalist_topics(journalist_id);
CREATE INDEX idx_jt_topic ON journalist_topics(topic_id);

-- Campaigns
CREATE TABLE campaigns (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    market TEXT NOT NULL CHECK(market IN ('IT','ES','FR','UK','PT')),
    date_start TEXT,
    date_end TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT,
    updated_by TEXT,
    deleted_at TEXT,
    UNIQUE(name, market)
);
CREATE INDEX idx_campaigns_market ON campaigns(market) WHERE deleted_at IS NULL;

-- Journalist → Campaigns
CREATE TABLE journalist_campaigns (
    journalist_id INTEGER NOT NULL REFERENCES journalists(id) ON DELETE CASCADE,
    campaign_id INTEGER NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,
    added_at TEXT DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (journalist_id, campaign_id)
);

-- Articles (da enrich_journalists.py)
CREATE TABLE articles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    journalist_id INTEGER NOT NULL REFERENCES journalists(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    url TEXT NOT NULL,
    date TEXT,
    topics_inferred TEXT,  -- JSON array, denormalizzato perché read-only
    scraped_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_articles_journalist ON articles(journalist_id);
CREATE UNIQUE INDEX idx_articles_url ON articles(url);

-- Reports inviati
CREATE TABLE reports_sent (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    journalist_id INTEGER NOT NULL REFERENCES journalists(id) ON DELETE CASCADE,
    report_name TEXT NOT NULL,
    sent_at TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_reports_journalist ON reports_sent(journalist_id);

-- Outreach sends (storico campagne, dal vecchio outreach_history.js)
CREATE TABLE outreach_sends (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    journalist_id INTEGER REFERENCES journalists(id) ON DELETE SET NULL,
    campaign_id INTEGER REFERENCES campaigns(id) ON DELETE SET NULL,
    strategy TEXT CHECK(strategy IN ('exclusivity','newsjacking','followup','escalation','discovery','loyal-boost','')),
    email_subject TEXT,
    email_body TEXT,
    sent_at TEXT NOT NULL,
    sent_by TEXT,
    status TEXT CHECK(status IN ('sent','bounced','opened','replied','')),
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_outreach_journalist ON outreach_sends(journalist_id);
CREATE INDEX idx_outreach_campaign ON outreach_sends(campaign_id);
CREATE INDEX idx_outreach_sent_at ON outreach_sends(sent_at);

-- Audit log (append-only, ogni mutation)
CREATE TABLE audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_type TEXT NOT NULL CHECK(entity_type IN ('journalist','publisher','campaign','outreach_send','article')),
    entity_id INTEGER NOT NULL,
    action TEXT NOT NULL CHECK(action IN ('create','update','delete','restore')),
    field TEXT,
    old_value TEXT,
    new_value TEXT,
    user TEXT NOT NULL,
    role TEXT CHECK(role IN ('admin','editor')),
    ts TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_audit_entity ON audit_log(entity_type, entity_id);
CREATE INDEX idx_audit_ts ON audit_log(ts);
CREATE INDEX idx_audit_user ON audit_log(user);

INSERT INTO schema_version (version, description) VALUES (1, 'initial schema');
INSERT INTO schema_version (version, description) VALUES (3, 'add enrichment fields for exa pipeline');
```

## Endpoints REST

Base URL: `https://outreach-papernest.fly.dev/api`

Auth: tutti endpoint richiedono `?k=<token>` query string + header `X-User-Name`.

### Errori standard

```
400 Bad Request — payload invalido (dettagli in body)
401 Unauthorized — token mancante/invalido
403 Forbidden — role editor tenta azione admin-only
404 Not Found — risorsa non esiste
409 Conflict — UNIQUE violata (es. email duplicata)
422 Unprocessable Entity — CHECK constraint violata
500 Internal — log + generic message
503 Service Unavailable — DB lock o Litestream fail
```

Body errore:
```json
{"error": "validation", "message": "email must contain @", "field": "email"}
```

### Health & metadata

| Method | Path | Role | Desc |
|---|---|---|---|
| GET | `/api/health` | any | `{"status":"ok","db":"ok","litestream_lag_s":0.5,"version":"1.0.0"}` |
| GET | `/api/meta` | any | counts (totale giornalisti, publisher, etc.) come `_meta` attuale |

### Journalists

| Method | Path | Role | Desc |
|---|---|---|---|
| GET | `/api/journalists` | any | List con filtri `?market=IT&status=answered&campaign=X&search=colombo` |
| GET | `/api/journalists/:id` | any | Single con publisher + topics + campaigns + enrichment inline |
| POST | `/api/journalists` | editor+ | Create. Required: `email`. Opzionali tutti gli altri |
| PATCH | `/api/journalists/:id` | editor+ | Update parziale. Body solo campi cambiati |
| DELETE | `/api/journalists/:id` | editor+ | Soft delete (set `deleted_at`) |
| POST | `/api/journalists/:id/restore` | admin | Rimuove `deleted_at` |
| DELETE | `/api/journalists/:id?hard=1` | admin | Hard delete (irreversibile) |

Payload POST journalist:
```json
{
  "email": "g.colombo@repubblica.it",
  "first_name": "Giuseppe",
  "last_name": "Colombo",
  "publisher_domain": "repubblica.it",  // FK via domain, non id
  "market": "IT",
  "topics": ["Economy","Politics"],
  "campaigns": ["Inflazione Q2"]
}
```

Response GET `/api/journalists/:id`:
```json
{
  "id": 142,
  "email": "g.colombo@repubblica.it",
  "first_name": "Giuseppe",
  "publisher": {"id": 5, "name": "La Repubblica", "domain": "repubblica.it", "dr": 90, "tier": "top"},
  "market": "IT",
  "response_status": "not answered",
  "topics": [{"name":"Economy","source":"csv"}, {"name":"Energia","source":"inferred"}],
  "campaigns": [{"id":3,"name":"Inflazione Q2"}],
  "enrichment": {"status":"complete","last_scraped":"2026-04-08","bio":"..."},
  "articles_count": 12,
  "reports_sent": ["Superbonus","Blackout"],
  "outreach_sends_count": 3,
  "created_at":"2026-03-10","updated_at":"2026-04-15","updated_by":"alessandro"
}
```

### Publishers

| Method | Path | Role | Desc |
|---|---|---|---|
| GET | `/api/publishers` | any | List con filtri `?market=IT&tier=top&search=repub` |
| GET | `/api/publishers/:id` | any | Single con journalists + campaigns aggregati |
| POST | `/api/publishers` | editor+ | Required: `domain`, `name`, `market` |
| PATCH | `/api/publishers/:id` | editor+ | Update |
| DELETE | `/api/publishers/:id` | editor+ | Soft delete (journalists restano, FK nullable logica) |

Tier calcolato runtime: `dr >= 70 → "top"`, `40-69 → "mid"`, `<40 or null → "low"`.

### Campaigns

| Method | Path | Role | Desc |
|---|---|---|---|
| GET | `/api/campaigns` | any | List `?market=IT&active=1` |
| POST | `/api/campaigns` | editor+ | Required: `name`, `market` |
| PATCH | `/api/campaigns/:id` | editor+ | Update dates |
| DELETE | `/api/campaigns/:id` | editor+ | Soft delete |
| POST | `/api/campaigns/:id/journalists` | editor+ | Bulk add journalists: `{"journalist_ids":[1,2,3]}` |

### Articles

| Method | Path | Role | Desc |
|---|---|---|---|
| GET | `/api/journalists/:id/articles` | any | Articoli enriched di un giornalista |
| POST | `/api/journalists/:id/articles` | admin | Internal — usato da `enrich_journalists.py` |

### Outreach sends

| Method | Path | Role | Desc |
|---|---|---|---|
| GET | `/api/outreach` | any | Storico `?journalist_id=X&campaign_id=Y&since=2026-01-01` |
| POST | `/api/outreach` | editor+ | Log send. Required: `journalist_id`, `sent_at`, `strategy` |

### Audit log

| Method | Path | Role | Desc |
|---|---|---|---|
| GET | `/api/audit` | admin | `?entity_type=journalist&entity_id=42&since=ts` |

### Import/Export

| Method | Path | Role | Desc |
|---|---|---|---|
| POST | `/api/import/csv` | admin | Multipart file upload. Body: `{"type":"journalists","dry_run":true}`. Response: `{"created":10,"updated":5,"errors":[{"row":3,"msg":"invalid email"}]}` |
| GET | `/api/export/csv?type=journalists` | any | Download CSV (journalists/publishers/campaigns) |
| GET | `/api/export/json` | any | Dump JSON compatibile con `data.json` attuale (skill planner) |

### Graph

| Method | Path | Role | Desc |
|---|---|---|---|
| GET | `/api/graph` | any | Serve `graph.json` corrente |
| POST | `/api/graph/rebuild` | admin | Trigger async rebuild (esegue `build_knowledge_graph.py`). Response immediate: `{"job_id":"abc","status":"queued"}` |
| GET | `/api/graph/jobs/:id` | admin | Stato job rebuild |

## Auth strategy

**Token URL condiviso** (1 per team):

1. File `.env` backend: `ACCESS_TOKEN=<32char random>`
2. Frontend URL: `https://outreach-papernest.fly.dev/?k=<token>`
3. Frontend salva token in `localStorage`, aggiunge a ogni fetch come query string
4. Primo accesso: modal chiede nome utente → salvato in `localStorage` + ogni request ha header `X-User-Name: alessandro`
5. Backend valida token, accetta `X-User-Name` come self-declared, lo usa per `updated_by` + audit

**Role distinction** (admin vs editor):

- Seconda env var: `ADMIN_NAMES=alessandro,mario` (csv lista nomi)
- Se `X-User-Name` è in lista → role admin, altrimenti editor
- Fallback: se `X-User-Name` vuoto → role `anonymous`, permessi minimi (solo GET pubblici)

**Sicurezza**:
- Token ~128 bit entropy → resiste enumeration random
- HTTPS always (Fly.io default)
- Rate limit 100 req/min per IP per token (flask-limiter)
- `ACCESS_TOKEN` rotabile senza deploy: `fly secrets set ACCESS_TOKEN=newval`

## Migrazione one-shot da `data.json`

File: `backend/migrations/002_seed_from_json.py`

Pipeline:
1. Leggi `dashboard/data.json`
2. Per ogni contact:
   - Extract publisher (domain+name+dr+market+region+publisher_scope+media_group+media_type) → INSERT OR IGNORE su `publishers`
   - INSERT `journalists` (email, nome, publisher_id, market, ...)
   - Per ogni topic: INSERT OR IGNORE `topics`, INSERT `journalist_topics` con `source='csv'`
   - Per ogni campaign: INSERT OR IGNORE `campaigns`, INSERT `journalist_campaigns`
   - Per ogni report in `reports_sent`: INSERT `reports_sent`
   - Se ha `enrichment`: UPDATE journalists enrichment_* fields
   - Per ogni article in `enrichment.recent_articles`: INSERT `articles`
3. Leggi `dashboard/outreach_history.js` (se esiste) → INSERT `outreach_sends`
4. Log riepilogo: `{publishers:N, journalists:N, topics:N, campaigns:N, articles:N, errors:[...]}`

Idempotent: re-run ricrea DB da zero (backup prima). Script ha flag `--wipe-first` e `--dry-run`.

## Backup strategy

### Livello 1 — Litestream → Cloudflare R2 (real-time)

File `backend/litestream.yml`:
```yaml
dbs:
  - path: /data/db.sqlite
    replicas:
      - type: s3
        endpoint: https://<r2-account>.r2.cloudflarestorage.com
        bucket: outreach-backup
        path: db-replica
        access-key-id: ${R2_ACCESS_KEY_ID}
        secret-access-key: ${R2_SECRET_ACCESS_KEY}
        retention: 720h  # 30 giorni
        snapshot-interval: 1h
```

Recupero:
```bash
litestream restore -o /data/db.sqlite s3://outreach-backup/db-replica
```

### Livello 2 — Daily git snapshot

Cron Fly scheduled machine:
```bash
# 03:00 UTC daily
sqlite3 /data/db.sqlite .dump > /tmp/db-$(date +%F).sql
gzip /tmp/db-$(date +%F).sql
# Push a branch `backup/daily` in pursuance-hub via git CLI
```

### Livello 3 — Weekly CSV export

Cron settimanale (domenica 04:00 UTC):
- Chiama `/api/export/csv?type=all&zip=1`
- Salva in R2 bucket `outreach-backup/weekly-csv/YYYY-Www.zip`
- Retention 1 anno

### Recupero disaster

Ordine di priorità:
1. Litestream restore (dati al secondo)
2. Daily SQL dump (dati al giorno)
3. Weekly CSV (dati alla settimana)

## Deploy Fly.io

### `fly.toml`
```toml
app = "outreach-papernest"
primary_region = "cdg"  # Paris, vicino Barcellona

[build]
  dockerfile = "Dockerfile"

[env]
  PORT = "8080"
  DB_PATH = "/data/db.sqlite"

[mounts]
  source = "outreach_data"
  destination = "/data"

[[services]]
  internal_port = 8080
  protocol = "tcp"
  [[services.ports]]
    port = 80
    handlers = ["http"]
  [[services.ports]]
    port = 443
    handlers = ["tls","http"]

[services.concurrency]
  hard_limit = 50
  soft_limit = 25

[services.http_checks]
  interval = "30s"
  grace_period = "10s"
  method = "get"
  path = "/api/health"
```

### `Dockerfile`
```dockerfile
FROM python:3.14-slim

# Install litestream
RUN apt-get update && apt-get install -y wget ca-certificates && \
    wget https://github.com/benbjohnson/litestream/releases/download/v0.3.13/litestream-v0.3.13-linux-amd64.deb && \
    dpkg -i litestream-v0.3.13-linux-amd64.deb

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

# Start: litestream replicate + gunicorn app
CMD ["litestream", "replicate", "-exec", "gunicorn app:app --bind 0.0.0.0:8080 --workers 2"]
```

### Setup comandi

```bash
# Account (una tantum)
fly auth login
fly apps create outreach-papernest

# Volume SQLite persistente (1GB sufficiente)
fly volumes create outreach_data --size 1 --region cdg

# Secrets (token + R2)
fly secrets set ACCESS_TOKEN=$(openssl rand -hex 16)
fly secrets set ADMIN_NAMES=alessandro
fly secrets set R2_ACCESS_KEY_ID=xxx
fly secrets set R2_SECRET_ACCESS_KEY=yyy

# Deploy
fly deploy
fly status
fly logs
```

## Integrazione pipeline Python esistenti

### `tools/enrich_journalists.py`

Refactor per leggere/scrivere DB invece di JSON:

```python
# prima: legge entities/*.json, scrive entities/*.json
# dopo: legge giornalisti da API, POST articles a API

import requests
API = "https://outreach-papernest.fly.dev/api"
TOKEN = os.getenv("API_TOKEN")
ADMIN = "alessandro"

journalists = requests.get(f"{API}/journalists?market={market}&limit=50",
    headers={"X-User-Name": ADMIN}, params={"k": TOKEN}).json()

for j in journalists:
    articles = scrape(j)
    requests.post(f"{API}/journalists/{j['id']}/articles",
        json={"articles": articles}, headers={"X-User-Name": ADMIN}, params={"k": TOKEN})
```

### `tools/build_knowledge_graph.py`

Legge DB (via API o diretto), genera `graph.json`, lo uploadа su volume Fly (o resta locale).

Endpoint `POST /api/graph/rebuild` esegue script in background (threading o subprocess), salva output in `/data/graph.json`, segnalato da `GET /api/graph`.

### `skills/outreach-planner/`

Aggiorna `SKILL.md` step Input:
- Prima: `dashboard/data.json` + `dashboard/graph.json`
- Dopo: `GET /api/export/json` + `GET /api/graph`

Zero breaking change logica. Planner continua a leggere JSON, ma ora fetchato live invece di statico.

## Testing strategy (antirez-style)

### `tests/test_api.py` — black-box end-to-end

```python
# Non unit test isolati. Test via HTTP come vero client.
import requests
BASE = "http://localhost:8080/api"
HEADERS = {"X-User-Name": "test_admin"}
PARAMS = {"k": "test_token"}

def test_create_journalist_and_retrieve():
    resp = requests.post(f"{BASE}/journalists",
        json={"email":"test@example.com","first_name":"Test","market":"IT"},
        headers=HEADERS, params=PARAMS)
    assert resp.status_code == 201
    jid = resp.json()["id"]

    got = requests.get(f"{BASE}/journalists/{jid}", headers=HEADERS, params=PARAMS).json()
    assert got["email"] == "test@example.com"

def test_duplicate_email_409():
    # crea due volte stesso email
    ...
```

### `tests/test_fuzz.py` — input degeneri

```python
FUZZY_INPUTS = [
    {"email": ""},
    {"email": "a" * 10000},
    {"email": "a@b"},  # senza TLD
    {"email": "<script>alert(1)</script>@x.com"},  # XSS
    {"email": "x'; DROP TABLE journalists; --@x.com"},  # SQLi attempt
    {"email": "valid@x.com", "dr": 999},  # CHECK constraint violata
    {"email": "valid@x.com", "market": "XX"},  # market invalido
    {"email": "ü@xñ.ît"},  # unicode
]

def test_fuzz_create():
    for payload in FUZZY_INPUTS:
        resp = requests.post(...)
        assert resp.status_code in (400, 422), f"fuzz leaked: {payload}"
```

### `tests/test_seed.py` — verifica migrazione

```python
def test_seed_counts_match_data_json():
    # esegui migrations/002_seed_from_json.py su DB test
    # query counts, confronta con _meta di data.json
    assert journalists_count == 2795
    assert publishers_count == 1320
    assert articles_count >= 1800
```

## Rollout plan

### ✅ Fase 0 — setup accounts — DONE
Fly.io + flyctl CLI + Cloudflare R2 bucket `papernest-outreach-backup` + API token.

### ✅ Fase 1 — scaffold + DB — DONE (2026-04-16)
Schema v1 11 tabelle, 2036 giorn unique + 1263 pub + 1522 articles seeded.

### ✅ Fase 2 — backend API Flask — DONE (2026-04-16)
8 blueprint REST, 58/58 test verdi (43 black-box + 15 fuzz).

### ✅ Fase 3a — dashboard bootstrap API — DONE (2026-04-16)
`api.js` + patch index.html: fetch `/api/export/json`, login modal, polling 30s, banner offline.

### ✅ Fase 3b — modal CRUD giornalisti — DONE (2026-04-16)
`forms.js` FAB "+Aggiungi" + modal 20 campi + chips topics/campaigns autocomplete + edit/delete via MutationObserver detail-row.

### ✅ Fase 3c — modal CRUD publisher + campagne — DONE (2026-04-16)
`forms.js` esteso: publisher FAB su Publishers tab, campaign manager modal su Database tab.

### ✅ Fase 4 — deploy Fly + Litestream → R2 — LIVE (2026-04-17)
URL: https://papernest-outreach.fly.dev. Health green, litestream replicating snapshot+WAL ogni 10s.

### ⏳ Fase 5 — pipeline refactor — TODO
1. Refactor `tools/enrich_journalists.py` → API client (fetch `GET /api/journalists`, scrive `PATCH /api/journalists/:id`)
2. Refactor `tools/build_knowledge_graph.py` → legge da `GET /api/export/json` o endpoint graph dedicato
3. Aggiorna `skills/outreach-planner/SKILL.md` → input da API live
4. Deprecare `normalize_csv.py` + `dashboard/data.json`

### ⏳ Fase 6 — cutover team — TODO
1. Invia URL + token ai 2 colleghi + spiegazione 5 minuti
2. Monitoring 1 settimana: `fly logs`, `/api/health`, audit log daily
3. Archivia `data.js` + `data.json` statici (rinominati `.deprecated`)

**Tempo totale fasi 1-4**: ~1 giorno + debug deploy. Fase 5-6: 3-4h stimate.

## Checkpoint anti-fatigue

Alla fine di Fase 2 (backend API) → riepilogo decisioni implementative prese + diff schema rispetto a spec + eventuali gotcha scoperti. Alessandro review 15 min prima di Fase 3.

## Open questions (da confermare prima di implementare)

1. **Bulk import CSV** formato: accetta CSV identici a quelli attuali in `input/` o richiedi formato canonicale semplice? Proposta: accetta entrambi, auto-detect columns.
2. **Editor pseudo-anonimi**: se `X-User-Name` vuoto, blocchiamo write o accettiamo con user="anonymous"? Proposta: bloccare, modal obbliga a inserire nome al primo accesso.
3. **Topics case-insensitive**: "Economy" e "economy" vanno fusi? Proposta: sì, normalize lowercase on insert, display original.
4. **`publisher_scope` valori attuali**: `national`/`regional`/`local`/`trade` coprono tutto? Controllare `data.json` per valori unici.
5. **Retention audit_log**: 1 anno poi archivio o infinito? Proposta: infinito (rows piccole, ~100 byte).

## Files output SPEC

Alessandro review questo documento. Feedback:
- Approva → procedo con Fase 1 (scaffold + DB)
- Modifica → tu commenti inline o rispondi in chat
- Domande open → rispondi ai 5 punti sopra
