# Deploy Checklist — Fase 4 (Fly.io + Litestream R2)

**Status**: ✅ Deploy completato 2026-04-17. https://papernest-outreach.fly.dev live.

## Apply migration 003 (enrichment fields per pipeline Exa)

Dopo deploy contenente `backend/migrations/003_add_enrichment_fields.sql`:

```bash
fly -a papernest-outreach ssh console -C "sqlite3 /data/db.sqlite < /app/backend/migrations/003_add_enrichment_fields.sql"
fly -a papernest-outreach ssh console -C "sqlite3 /data/db.sqlite 'SELECT version, description FROM schema_version ORDER BY version;'"
# atteso nell'output: 3 | add enrichment fields for exa pipeline
```

Rollback (se qualcosa va male): Litestream replica a R2 include backup automatico. Restore via `litestream restore` dal bucket R2 come da sezione "Disaster Recovery".

## Deploy 2026-04-22 — security + race + audit fixes

Cambiamenti:

- **Migration 004** (`004_article_canonical_url.sql`) applicata automaticamente da `entrypoint.sh`. Aggiunge `articles.url_canonical` + partial unique index.
- **Nuovo env var opzionale `USER_TOKENS`**: formato `alice:tok_alice,bob:tok_bob`. Se impostato, il ruolo è derivato dal token (admin se `user in ADMIN_NAMES`), `X-User-Name` header ignorato per autorizzazione. Se vuoto, comportamento legacy (shared `ACCESS_TOKEN` + `X-User-Name` self-declared).
- **CSP header** aggiunto in `app.py:_security_headers`. Se la dashboard usa script/style inline, già coperto da `unsafe-inline`. Per tightening futuro: spostare inline → file esterni, rimuovere `unsafe-inline`.
- **Gunicorn config** (`backend/gunicorn.conf.py`) strippa query string dall'access log. `?k=<token>` non finisce più nei Fly logs.
- **Health endpoint** espone `replica` e `replica_age_s`: `ok` / `stale` (>5min) / `disabled` (dev).

### Step 1: deploy immagine + migration 004 (auto)

```bash
cd work/seo/outreach-publishers
fly deploy
# entrypoint.sh applica 004 idempotentemente al boot.
```

Verifica:
```bash
fly -a papernest-outreach ssh console -C "sqlite3 /data/db.sqlite 'SELECT version, description FROM schema_version ORDER BY version;'"
# atteso: 1, 3, 4 con description "add url_canonical column + partial unique index"
```

### Step 2: backfill url_canonical articoli esistenti

```bash
# Dry-run per contare righe e duplicati:
fly -a papernest-outreach ssh console -C "python3 /app/tools/backfill_article_canonical.py --dry-run"

# Esecuzione:
fly -a papernest-outreach ssh console -C "python3 /app/tools/backfill_article_canonical.py"
```

Righe duplicate canonicamente restano con `url_canonical=NULL`. Per merge manuale usa `POST /api/articles/dedup?dry_run=0` (admin).

### Step 3: pre-check corruzione `expertise_tags`

```bash
fly -a papernest-outreach ssh console -C "sqlite3 /data/db.sqlite \"SELECT id, expertise_tags FROM journalists WHERE expertise_tags LIKE '[%' AND expertise_tags LIKE '%''%' LIMIT 10;\""
```

Se righe tornate hanno apici singoli (es. `['solar', 'wind']`), erano scritte da `enrich_exa.py` pre-fix. Backfill:

```bash
fly -a papernest-outreach ssh console
# dentro VM:
sqlite3 /data/db.sqlite
UPDATE journalists
SET expertise_tags = '["' || REPLACE(SUBSTR(expertise_tags, 3, LENGTH(expertise_tags)-4), "', '", '","') || '"]'
WHERE expertise_tags LIKE '[%' AND expertise_tags LIKE '%''%';
.quit
exit
```
(Ripeti il SELECT di controllo — dovrebbe tornare 0 righe.)

### Step 4 (opzionale, alto impatto sicurezza): migra a USER_TOKENS

Elimina l'admin-bypass via header `X-User-Name`.

```bash
# Genera un token per ciascun membro del team:
TOK_ALE=$(openssl rand -hex 32)
TOK_MARIO=$(openssl rand -hex 32)
TOK_GIULIA=$(openssl rand -hex 32)

fly -a papernest-outreach secrets set USER_TOKENS="alessandro:$TOK_ALE,mario:$TOK_MARIO,giulia:$TOK_GIULIA"
```

Comunica il token personale a ciascun membro (NON via canali pubblici). Ciascuno ri-fa login dalla dashboard col proprio token. `X-User-Name` diventa ornamentale (ruolo derivato dal token).

Rollback: `fly secrets unset USER_TOKENS` — torna al comportamento legacy.

### Smoke test post-deploy

```bash
APP_URL="https://papernest-outreach.fly.dev"
curl -s "$APP_URL/api/health" | jq '{status,replica,replica_age_s,schema_version}'
# atteso: status=ok, replica=ok (o stale se R2 appena riconnesso), schema_version=4

# Verifica CSP:
curl -sI "$APP_URL/api/health" | grep -i content-security-policy

# Verifica log NON contengono k=:
fly -a papernest-outreach logs | grep -E 'GET|POST' | head -5
# atteso: nessun "k=" nelle righe
```


Mantenuto come reference per:
- Redeploy emergency (es. migrazione account, region change)
- Setup secondo environment (staging, altro team)
- Lezioni apprese (gotchas sezione finale)

Tempo stimato primo run: 30-45 min. Passaggi manuali in ordine.

## Pre-check locale

```bash
cd work/seo/outreach-publishers/backend
python3 -m pytest tests/   # 58/58 pass atteso
python3 app.py &            # smoke test locale ok su :8080
curl -s http://localhost:8080/api/health | jq
kill %1
```

## 1. Cloudflare R2 (15 min)

1. Entra su https://dash.cloudflare.com → R2 (sidebar).
2. Crea bucket: `papernest-outreach-backup` (nome arbitrario — ricordalo).
3. Sidebar R2 → **Manage R2 API Tokens** → **Create API Token**.
4. Permessi: "Object Read & Write". Specifica bucket singolo. 90 gg scadenza (o più).
5. **SALVA**:
   - `R2_ACCESS_KEY_ID` (Access Key ID)
   - `R2_SECRET_ACCESS_KEY` (Secret)
   - `R2_ENDPOINT` → `https://<account_id>.r2.cloudflarestorage.com` (mostrato in alto)
   - `R2_BUCKET` → nome bucket sopra

## 2. Fly CLI (5 min)

```bash
# Se non installato:
brew install flyctl

# Login (apre browser):
fly auth login

# Verifica account:
fly auth whoami
```

## 3. Launch app (10 min)

```bash
cd work/seo/outreach-publishers   # NON backend/, fly.toml e Dockerfile stanno qui
fly launch --no-deploy        # legge fly.toml esistente, NON sovrascrivere
# se chiede di cambiare nome app: rispondi No (usa "papernest-outreach")
# se chiede region: conferma cdg
# se chiede postgres/redis: No
# se chiede deploy now: No
```

Se il nome `papernest-outreach` è preso, Fly ne proporrà altri — aggiorna `fly.toml` → `app = "..."`.

## 4. Volume persistente

Se non già creato da `fly launch`:
```bash
fly volumes create backend_data --region cdg --size 1
```

## 5. Secrets

```bash
# Genera token (32 byte random):
TOKEN=$(openssl rand -hex 32)
echo "ACCESS_TOKEN per team: $TOKEN"   # salva questo — il team userà questo per login

fly secrets set \
  ACCESS_TOKEN="$TOKEN" \
  ADMIN_NAMES="alessandro" \
  R2_ACCESS_KEY_ID="<paste>" \
  R2_SECRET_ACCESS_KEY="<paste>" \
  R2_ENDPOINT="https://<account_id>.r2.cloudflarestorage.com" \
  R2_BUCKET="papernest-outreach-backup"
```

## 6. Deploy

```bash
fly deploy
```

Output atteso: build Docker → push → health check green → 1 machine running.

## 7. Seed iniziale

Primo deploy: DB vuoto (schema applicato da entrypoint.sh ma nessun dato). Upload seed da locale:

```bash
# Locale: assicurati di avere db.sqlite seeded
cd work/seo/outreach-publishers/backend
ls -la db.sqlite       # deve esistere (2036 giornalisti da Fase 1)

# Stream il file dentro la VM Fly:
fly ssh console -C "rm -f /data/db.sqlite"
cat db.sqlite | fly ssh console -C "tee /data/db.sqlite > /dev/null"

# Verifica:
fly ssh console -C "sqlite3 /data/db.sqlite 'SELECT COUNT(*) FROM journalists;'"

# Restart per far partire litestream sul nuovo DB:
fly machines restart
```

## 8. Test end-to-end

```bash
APP_URL=$(fly status --json | jq -r .Hostname)   # es: papernest-outreach.fly.dev
echo "App URL: https://$APP_URL"

curl -s https://$APP_URL/api/health | jq
curl -s -H "X-User-Name: alessandro" "https://$APP_URL/api/export/json?k=$TOKEN" | jq ._meta
```

Se tutto ok: apri `https://$APP_URL` nel browser → login con `alessandro` + token.

## 9. Verifica backup R2

```bash
fly logs | grep -i litestream
# Dovresti vedere: "write ... db-replica/..."
```

Su R2 dashboard → bucket `papernest-outreach-backup` → controlla presenza `db-replica/*`.

## 10. Condividi con team

URL + token vanno a 2 colleghi. Loro apre link, inserisce:
- Utente: proprio nome (es. "mario", "giulia")
- Token: quello condiviso

Alessandro = admin (in ADMIN_NAMES). Gli altri = editor.

## Rollback emergency

```bash
fly releases list
fly releases rollback <version-number>
```

Restore DB da R2:
```bash
fly ssh console
# dentro VM:
rm /data/db.sqlite
litestream restore -config /etc/litestream.yml /data/db.sqlite
exit
fly machines restart
```

## Monitoraggio

```bash
fly logs -a papernest-outreach       # live logs
fly status                            # machine state
fly ssh console -C "df -h /data"      # disk usage
fly ssh console -C "sqlite3 /data/db.sqlite 'SELECT COUNT(*) FROM journalists WHERE deleted_at IS NULL;'"
```

## Costi attesi

- Fly.io: shared-cpu-1x 256MB + 1GB volume = ~$2-5/mese
- Cloudflare R2: <1GB storage + write traffic basso = ~$0.15/mese (free tier probabile copre tutto)

## Troubleshooting

| Sintomo | Fix |
|---------|-----|
| `fly deploy` build timeout | `fly deploy --build-only` poi `--deploy-only` |
| Health check fail | `fly logs` → cerca traceback Python |
| Restore R2 vuoto | Normale al primo deploy. Seed manuale con step 7. |
| 401 dal browser | Cache token vecchio in localStorage. DevTools → Application → Clear storage |
| DB locked | WAL mode attivo — verifica che non ci siano processi orfani: `fly machines list` |
| `database disk image is malformed (11)` | DB corrotto da upload pty (cat+tee). Usa `fly ssh sftp put`. Entrypoint ora ha `PRAGMA integrity_check` fallback. |
| `no such table: schema_version` | Entrypoint non ha applicato migration (litestream tabelle interne fanno HAS_TABLES>0). Fix già in entrypoint v2: check `name='schema_version'` specifico. |
| `Credential access key has length X, should be 32` | R2 Access Key ID sbagliato. `cfut_...` è User API Token, non S3. Serve "R2 API Token" da "Manage R2 API Tokens" page. |
| `InvalidEndpointURL ... cannot contain colon` | R2_ENDPOINT secret contiene `<` `>` letterali da copy-paste. `fly secrets set R2_ENDPOINT="https://..."` senza parentesi. |
| `SignatureDoesNotMatch` | R2 Secret Access Key sbagliato. Rigenera token Cloudflare + setta di nuovo. |

## Lezioni apprese Fase 4 (gotchas)

**Problemi costati tempo durante deploy iniziale 2026-04-17**:

1. **Template secrets con `<>`**: istruzioni tipo `fly secrets set R2_ENDPOINT="<paste>"` → utente incolla `<valore>` letterale inclusi brackets. Scrivere `fly secrets set R2_ENDPOINT="https://abc123.r2.cloudflarestorage.com"` con esempio concreto, non placeholder.

2. **DB upload via pty**: `cat db.sqlite | fly ssh console -C "tee /data/db.sqlite"` MANGIA bytes binari (pty echo + CR/LF conversion). File result = corrupt. Symptom: `database disk image is malformed (11)`, machine restart loop fino a max 10 poi stopped.
   **Fix**: `fly ssh sftp put db.sqlite /data/db.sqlite.new` (binary-safe). Poi mv via ssh + `fly machine restart`.

3. **sftp put no overwrite**: refuses se file esiste già. Upload con nome temporaneo poi mv.

4. **Entrypoint senza `set -e`**: un step fallisce (es. litestream restore con R2 down) → intera entrypoint muore → gunicorn mai parte → health fail. Entrypoint v2 usa `|| true` per step non critici.

5. **Schema apply check**: v1 aveva `SELECT COUNT(*) FROM sqlite_master WHERE type='table'` → conta anche `_litestream_lock`, `_litestream_seq` (tabelle interne di litestream create PRIMA della migration) → HAS_TABLES>0 → migration skippata → Flask 503 "no such table: schema_version".
   **Fix v2**: `SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name='schema_version'`.

6. **DB integrity check**: v2 entrypoint fa `PRAGMA integrity_check` — se corrotto, wipe + recreate da migration. Evita restart loop eterno.

7. **R2 API Tokens**: Cloudflare ha 2 tipi token diversi.
   - `cfut_...` prefix = "User API Token" (per CF Dashboard API). **NON** funziona con litestream.
   - Senza prefix = "R2 API Token" S3-compatible (32 hex Access Key ID + 64 hex Secret). Usare QUESTO.

8. **Dockerfile+fly.toml in parent dir**: `work/seo/outreach-publishers/`, NON in `backend/`. Altrimenti `COPY backend/` + `COPY dashboard/` falliscono (relative paths).

9. **Python 3.14 non disponibile su Docker Hub** (2026-04): usare `python:3.12-slim` come base image.

10. **fly launch vs deploy separati**: `fly launch --no-deploy` per generare app + IP senza deploy. Permette di settare secrets + creare volume PRIMA del primo `fly deploy` (altrimenti machine boota senza config e fallisce).
