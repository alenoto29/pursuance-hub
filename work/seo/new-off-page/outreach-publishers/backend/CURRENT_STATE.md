# CURRENT_STATE — outreach-publishers backend

**Purpose**: dump completo per restart rapido sessione. Letto al posto di ricostruire contesto da chat history.

**Last update**: 2026-04-17 — Fase 4 DONE, LIVE in produzione.

---

## 🌐 Live Status

**URL**: https://papernest-outreach.fly.dev
**App Fly**: `papernest-outreach` (region `cdg`, 1 machine `2860094b399008`, shared-cpu-1x 256MB, volume `backend_data` 1GB)
**DB**: SQLite su `/data/db.sqlite` — 2036 giornalisti + 1264 publisher + 168 topics + 14 campagne + 1522 articles
**Backup**: Litestream → Cloudflare R2 bucket `papernest-outreach-backup`, snapshot+WAL ogni 10s, retention 14gg

---

## Contesto business

Team Papernest outreach (3 persone): prima aggiornavano giornalisti/publisher in Excel → `normalize_csv.py` rigenerava `dashboard/data.json` → dashboard statica visualizzava. Brutta UX, niente concorrenza.

Ora: webapp collaborativa live. Dashboard legge da API REST. Team aggiunge/modifica da UI con form. Link pubblico condivisibile con token. 3 utenti concorrenti.

---

## Stato implementazione per fase

| Fase | Stato | Note |
|---|---|---|
| 0 — account Fly + R2 | **DONE** | Fly + R2 bucket + API token |
| 1 — scaffold + DB seed | **DONE** | 2036 unique journalists + 1263 publishers + 1522 articles |
| 2 — backend API Flask | **DONE** | 58/58 tests pass. app.py + 8 routes + auth + db |
| 3a — dashboard bootstrap API | **DONE** | api.js + index.html patch + Flask static serve |
| 3b — modal add/edit giornalisti | **DONE** | forms.js + FAB + modal + delete soft, MutationObserver su tbody |
| 3c — modal add/edit publisher + campagne | **DONE** | FAB publisher su Publishers tab, campaign manager modal su Database tab |
| 4 — deploy Fly + Litestream | **LIVE** | https://papernest-outreach.fly.dev. Health green, backup R2 real-time. |
| 5 — pipeline refactor | TODO | enrich_journalists + build_knowledge_graph + planner skill via API |
| 6 — cutover team | TODO | share link + monitor 1 settimana |

---

## Filosofia

antirez-style: spec prima, minimale, feedback loop osservabile, file-based, zero framework magic.

---

## Decisioni architetturali chiuse

Vedi [SPEC.md](SPEC.md) sezione "Decisioni chiuse". Sintesi:

- **SQLite canonical** (WAL mode) + Flask + gunicorn (2 workers)
- **Fly.io** + **Litestream → Cloudflare R2** (sync 10s, snapshot 24h, retention 14gg)
- **Auth**: token URL condiviso (`?k=<token>`) + header `X-User-Name` self-declared
- **Permessi**: admin da env `ADMIN_NAMES` (csv) vs editor
- **Delete**: soft delete (`deleted_at`). Hard delete solo admin via `?hard=1`
- **Sync**: polling 30s (no SSE)
- **Frontend**: patch non-invasiva dashboard esistente (api.js + forms.js)
- **Mercati**: IT/ES/FR fissi (CHECK constraint)
- **Tier publisher**: calcolato runtime da DR (>=70 top, 40-69 mid, <40 low)

---

## File chiave

```
work/seo/outreach-publishers/
├── Dockerfile                    # parent-level (NON in backend/)
├── fly.toml                      # app config Fly.io
├── .dockerignore                 # esclude tests, entities, input, .env
├── backend/
│   ├── app.py                    # Flask init + /api/health + /api/meta + dashboard static
│   ├── db.py, auth.py            # connection pool WAL + token+role middleware
│   ├── routes/
│   │   ├── journalists.py        # CRUD + filtri + merge topics/campaigns
│   │   ├── publishers.py         # CRUD + tier calc
│   │   ├── campaigns.py          # CRUD + bulk add journalists
│   │   ├── articles.py           # GET/POST articoli
│   │   ├── outreach.py           # POST log + GET history
│   │   ├── audit.py              # GET admin-only
│   │   ├── import_export.py      # /api/export/json + CSV import/export
│   │   └── graph.py              # GET graph + POST rebuild async
│   ├── migrations/001_initial.sql
│   ├── tests/                    # 58 test (43 black-box + 15 fuzz)
│   ├── entrypoint.sh             # restore R2 → integrity check → schema → exec litestream+gunicorn
│   ├── litestream.yml            # S3 replica R2
│   ├── requirements.txt          # flask 3.1 + gunicorn 23 + python-dotenv 1.0
│   ├── .env.example              # template secrets
│   ├── SPEC.md                   # spec completa
│   ├── README.md                 # run locale + prod reference
│   ├── CURRENT_STATE.md          # questo file
│   └── DEPLOY_CHECKLIST.md       # guida deploy step-by-step
└── dashboard/
    ├── index.html                # legacy IIFE + wrap __ppnStartDashboard()
    ├── api.js                    # bootstrap fetch /api/export/json + login modal + polling 30s
    ├── forms.js                  # modal CRUD (FAB giornalisti/publisher + campaign manager)
    ├── data.js                   # LEGACY (non più caricato)
    ├── data.json                 # LEGACY (output normalize_csv.py)
    ├── graph.js, planner_results.js, outreach_history.js
```

---

## Schema DB (v1)

11 tabelle:
- `schema_version` — tracking migrations
- `publishers` — UNIQUE(**name**, market). `dr CHECK(0-100)`. domain nullable (FR 518 publisher senza domain).
- `journalists` — UNIQUE email. CHECK `email LIKE '%@%'`
- `topics` — UNIQUE name (case-insensitive dedup via lower)
- `journalist_topics` — M2M con `source IN ('csv','inferred','manual')`
- `campaigns` — UNIQUE(name,market)
- `journalist_campaigns` — M2M
- `articles` — FK journalist, UNIQUE url
- `reports_sent` — FK journalist
- `outreach_sends` — storico email (prima era `outreach_history.js`)
- `audit_log` — append-only, CHECK `entity_type` + `action`

**CHECK solo su vocabolari chiusi**: `market` (IT/ES/FR), `entity_type`, `action`, `source` topics. Tutto il resto TEXT libero (scoperto in Fase 1: `email_status` ha 22 valori inclusi emoji `💬 🔗`).

---

## Risultato seed finale

```
total_rows: 2795 (data.json row count, non unique)
unique journalists: 2036
publishers: 1263 (IT 105, ES 551, FR 607)
articles: 1522 (153 dupe URL skipped)
topics: 168
campaigns: 14
journalist_topics: 1781
journalist_campaigns: 1948
reports_sent: 934

skipped:
  placeholder_publisher: 12 (publisher=="Nom du Média")
  no_email: 68
  invalid_email: 49 (ROCKET REACH, multi-email, etc.)
```

**Post Fase 3b**: giornalista di smoke test `smoke_3b_test@example.com` creato + eliminato → ora DB prod = 2036 unique (uno ID 2037 eliminato via soft delete, poi DB ripulito al seed upload).

---

## Gotchas cumulative (importanti per sessioni future)

### Schema / DB / seed
- CHECK solo su enum chiusi. Free-text (email_status, response_status, email_type) senza CHECK.
- Publisher identity `UNIQUE(name, market)` + domain nullable (FR).
- Dupe email merge: first row base + union topics/campaigns/reports.
- `_meta.total_journalists=2795` era row count, unique reali = 2036.

### Backend Flask
- `email LIKE '%@%'` CHECK SQLite non cattura byte NUL → wrap IntegrityError → 400.
- `str.strip()` su int (email=12345) fallisce → coerce `str()` prima.
- Dedupe publisher case-insensitive via `lower(name)`.
- "ES " normalizzato da strip() a "ES" = valido, non bug.

### Frontend dashboard
- **Non riscrivere IIFE** (3000+ righe). Patch via `api.js` + `forms.js` esterni.
- MutationObserver su `#table-body` + `#pub-grid` per iniettare bottoni dopo innerHTML replace.
- Publisher identity da DOM: name da `.pub-card-name` (clone + strip loyal badge span), market da `.market-pill.it|es|fr` class.
- Campaign market immutable in edit (backend PATCH non accetta market).
- Refresh dopo mutation: `location.reload()` (re-render parziale IIFE fuori scope).
- `event listener order`: forms.js caricato prima IIFE inline → ok, MutationObserver + FAB idempotenti.

### Deploy Fly.io (lezioni Fase 4 più costose)
- **Dockerfile + fly.toml in parent** `work/seo/outreach-publishers/`, NON in backend/.
- **Python 3.12 slim**, non 3.14 (non ancora stable Docker Hub 2026-04).
- **Secrets senza `<>` letterali**: Alessandro ha copiato brackets → litestream InvalidEndpointURL + auth fail. Template chiaro con placeholder.
- **Schema apply al boot**: check `name='schema_version'` specifico. Litestream crea `_litestream_lock`, `_litestream_seq` prima di migration → COUNT(*) > 0 → migration skippata.
- **DB upload binary**: `cat | fly ssh console -C "tee ..."` usa pty → binary mangiato → `database disk image is malformed (11)`. Usare `fly ssh sftp put`.
- **sftp put overwrite**: rifiuta se file esiste. Upload a nome temp, mv via ssh console, machine restart.
- **entrypoint.sh senza `set -e`**: fail per-step non deve killare boot. Usare `|| true`.
- **Cloudflare R2 tokens**: `cfut_...` è User API Token NON S3. Serve "R2 API Token" (32 hex access key + 64 hex secret).
- **entrypoint.sh robust**: `PRAGMA integrity_check` per wipe + recreate DB corrotto.

---

## Ops comandi veloci

```bash
# Stato + logs
fly -a papernest-outreach status
fly -a papernest-outreach logs

# SSH nella VM
fly -a papernest-outreach ssh console

# Recupera ACCESS_TOKEN corrente
fly -a papernest-outreach ssh console -C "printenv ACCESS_TOKEN"

# Regenera token
NEW=$(openssl rand -hex 32)
fly -a papernest-outreach secrets set ACCESS_TOKEN="$NEW"

# Aggiungi admin
fly -a papernest-outreach secrets set ADMIN_NAMES="alessandro,mario,giulia"

# Deploy nuova versione (da work/seo/outreach-publishers/)
cd work/seo/outreach-publishers && fly deploy

# Restore DB da R2 (emergency)
fly ssh console
rm /data/db.sqlite
litestream restore -config /etc/litestream.yml /data/db.sqlite
exit
fly machine restart <ID>

# Upload DB seed/replacement
fly ssh sftp put db.sqlite /data/db.sqlite.new
fly ssh console -C "sh -c 'mv /data/db.sqlite.new /data/db.sqlite && rm -rf /data/.db.sqlite-litestream /data/db.sqlite-wal /data/db.sqlite-shm'"
fly machine restart <ID>
```

---

## Open questions chiuse durante implementazione

1. Bulk import CSV: **auto-detect** formato input/ o canonicale. Implementato in `import_export.py` accetta entrambi con EMAIL_RE fallback.
2. `X-User-Name` vuoto: **bloccare write** via `require_auth` middleware. Login modal obbliga nome al primo accesso.
3. Topics case-insensitive fusione: **sì**. `lower(name)` lookup + insert, display con case originale.
4. `publisher_scope` valori: **TEXT libero**. Solo `european`, `national` in data reale. CHECK non serve.
5. `audit_log` retention: **infinito**. Rows ~100 byte, costo trascurabile.

---

## Prossima azione concreta

**Test manuale Alessandro**: apri https://papernest-outreach.fly.dev → login con proprio nome + ACCESS_TOKEN (recupera con `fly -a papernest-outreach ssh console -C "printenv ACCESS_TOKEN"`) → verifica dati + add/edit/delete funzionano per tutti i 3 entity types.

**Condividi col team**: URL + token a 2 colleghi. Loro inseriscono proprio nome (non "alessandro"). Sono editor di default. Per aggiungerli come admin: `fly secrets set ADMIN_NAMES="alessandro,mario,giulia"`.

**Poi Fase 5** — pipeline refactor:
- `tools/enrich_journalists.py` → fetch via `GET /api/journalists`, scrive enrichment via `PATCH /api/journalists/:id`
- `tools/build_knowledge_graph.py` → legge da `GET /api/export/json` o API graph dedicata
- `skills/outreach-planner/` → input da API live
- Deprecare `normalize_csv.py` + `dashboard/data.json` dopo refactor

**Poi Fase 6** — cutover team (monitor 1 settimana via `fly logs` + audit_log, feedback utenti).

---

## Link rapidi

- Spec completa: [`SPEC.md`](SPEC.md)
- Deploy guide: [`DEPLOY_CHECKLIST.md`](DEPLOY_CHECKLIST.md)
- Frontend: `../dashboard/api.js`, `../dashboard/forms.js`, `../dashboard/index.html`
- Container config: `../Dockerfile`, `../fly.toml`, `./entrypoint.sh`, `./litestream.yml`
- Pipeline legacy (Fase 5 refactor target): `../tools/normalize_csv.py`, `../tools/enrich_journalists.py`, `../tools/build_knowledge_graph.py`
