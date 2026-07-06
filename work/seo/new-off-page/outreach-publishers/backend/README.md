# outreach-publishers backend

Flask + SQLite REST API powering the outreach-publishers dashboard.

**🌐 LIVE**: https://papernest-outreach.fly.dev
**Spec**: [SPEC.md](SPEC.md) • **Stato**: [CURRENT_STATE.md](CURRENT_STATE.md) • **Deploy**: [DEPLOY_CHECKLIST.md](DEPLOY_CHECKLIST.md)

## Dev locale

```bash
cd work/seo/outreach-publishers/backend

# 1. Installa dipendenze
pip install -r requirements.txt

# 2. Seed DB da dashboard/data.json (2036 giornalisti + 1263 publisher)
python3 migrations/002_seed_from_json.py --wipe-first

# 3. Config dev secrets
cp .env.example .env
# edita .env: ACCESS_TOKEN=dev_token_local_only, ADMIN_NAMES=alessandro

# 4. Avvia Flask
python3 app.py
# apre http://localhost:8080

# 5. Login dashboard
# Utente: alessandro
# Token:  dev_token_local_only
```

## Test

```bash
python3 -m pytest tests/            # 58 test (43 black-box + 15 fuzz)
python3 -m pytest tests/test_api.py::test_create_journalist_ok -v  # singolo
```

## Endpoint principali

| Metodo | Path | Note |
|--------|------|------|
| GET | `/api/health` | No auth. Status DB + counts. |
| GET | `/api/export/json` | Full dashboard payload con `_meta` |
| GET/POST/PATCH/DELETE | `/api/journalists[/:id]` | CRUD + filtri market/status/campaign/search |
| GET/POST/PATCH/DELETE | `/api/publishers[/:id]` | CRUD + tier calc |
| GET/POST/PATCH/DELETE | `/api/campaigns[/:id]` | CRUD + bulk add journalists |
| GET/POST | `/api/journalists/:id/articles` | |
| GET/POST | `/api/outreach` | Log + history |
| GET | `/api/audit` | Admin-only |
| GET | `/api/export/csv?type=...` | CSV export journalists/publishers/campaigns |
| POST | `/api/import/csv` | Admin-only, bulk import |
| GET/POST | `/api/graph[/rebuild]` | |

**Auth**: `?k=<token>` query param + `X-User-Name: <name>` header. 401 senza.
**Ruoli**: admin da env `ADMIN_NAMES` (csv). Altri = editor. Hard delete + audit log + CSV import solo admin.

## Onboarding team

Alessandro (admin) condivide:
1. URL prod: https://papernest-outreach.fly.dev
2. Token: recupera con `fly -a papernest-outreach ssh console -C "printenv ACCESS_TOKEN"`

Ogni membro team:
- Apre URL → login modal
- Nome utente: proprio nome (es. `mario`, `giulia`) — NON copiare "alessandro"
- Token: quello condiviso
- Al login viene memorizzato in `localStorage` (persistente)

Per aggiungere admin:
```bash
fly -a papernest-outreach secrets set ADMIN_NAMES="alessandro,mario,giulia"
```

## Ops produzione

```bash
fly -a papernest-outreach status                 # machine state
fly -a papernest-outreach logs                   # live logs
fly -a papernest-outreach ssh console            # shell VM
fly -a papernest-outreach secrets list           # nomi secrets (no valori)
fly -a papernest-outreach releases               # history deploy
fly -a papernest-outreach releases rollback <n>  # rollback

# Deploy update
cd work/seo/outreach-publishers && fly deploy
```

Vedi [DEPLOY_CHECKLIST.md](DEPLOY_CHECKLIST.md) per guida completa + troubleshooting.

## Architettura

```
[Dashboard browser]
      ↓ fetch /api/export/json (polling 30s), POST/PATCH/DELETE da forms.js
      ↓
[Flask REST API @ Fly.io (gunicorn 2 workers)]
      ↓
[SQLite /data/db.sqlite] (WAL mode, soft delete, audit_log)
      ↓ replica continua
[Litestream]
      ↓ S3 API
[Cloudflare R2 bucket `papernest-outreach-backup`]
```

## Stack

- Python 3.12, Flask 3.1, gunicorn 23, SQLite (WAL + foreign_keys ON)
- Litestream 0.3.13
- Docker python:3.12-slim
- Fly.io shared-cpu-1x 256MB + volume 1GB
