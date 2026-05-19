# Outreach-publishers stack: Fly.io + Flask + SQLite + orjson

**Data**: 2026-03-15
**Status**: accepted
**Contesto**: `work/outreach-publishers/backend/`

Backend live su Fly.io (`papernest-outreach.fly.dev`). Stack: Flask + gunicorn + SQLite + orjson + Flask-Compress + brotli. Performance: orjson + compress + etag + batched audit (commit `e1470c5`).

## Perché

- Fly.io: deploy semplice, free tier ok per 838 giornalisti + 328 publisher, edge global non serve
- SQLite: dataset piccolo (<10k righe), zero ops, backup = copy file. Postgres = overkill
- Flask + orjson: latency target <100ms su list endpoint, orjson 3-5x più veloce di stdlib json su payload >50KB
- Brotli + Flask-Compress: payload list endpoint scende da ~800KB a ~120KB sul wire

## Alternative considerate

- Postgres + Render → rifiutato (ops overhead, costo, no vantaggio reale a questa scala)
- FastAPI → rifiutato (orjson + middleware compress già coprono, no async I/O necessario)
- Cloudflare D1 → rifiutato (lock-in, SQLite locale già adeguato)

## Conseguenze

- `work/outreach-engine/` (Fase 5) consumerà API Fly invece di `data.json` locale → eliminerà duplicazione dataset
- Backup manuale `fly ssh sftp get` (no automated backup attivo — risk noto, accettato)
