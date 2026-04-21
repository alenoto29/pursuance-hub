#!/bin/sh
# No `set -e`: tolerate individual step failures so entrypoint always reaches exec.

# 1. Try restore from R2 if DB missing.
if [ ! -f "${DB_PATH}" ]; then
    echo "[entrypoint] No DB at ${DB_PATH}. Attempting restore from R2..."
    litestream restore -if-replica-exists -config /etc/litestream.yml "${DB_PATH}" 2>&1 || true
fi

# 2. Detect corrupt DB (malformed upload, partial restore). If broken, wipe and recreate.
if [ -f "${DB_PATH}" ]; then
    INTEGRITY=$(sqlite3 "${DB_PATH}" "PRAGMA integrity_check;" 2>&1 | head -1)
    if [ "${INTEGRITY}" != "ok" ]; then
        echo "[entrypoint] DB at ${DB_PATH} corrupt ('${INTEGRITY}'). Wiping for fresh start."
        rm -f "${DB_PATH}" "${DB_PATH}-wal" "${DB_PATH}-shm"
        LS_DIR="$(dirname ${DB_PATH})/.$(basename ${DB_PATH})-litestream"
        rm -rf "${LS_DIR}"
    fi
fi

# 3. Ensure DB file exists
if [ ! -f "${DB_PATH}" ]; then
    echo "[entrypoint] Creating empty DB."
    sqlite3 "${DB_PATH}" "SELECT 1;" > /dev/null
fi

# 4. Apply migrations: if schema_version missing, apply all SQL migrations from scratch.
#    If schema_version exists, apply any migrations not yet recorded (idempotent via IF NOT EXISTS guards).
HAS_SCHEMA=$(sqlite3 "${DB_PATH}" "SELECT count(*) FROM sqlite_master WHERE type='table' AND name='schema_version';" 2>/dev/null || echo "0")
MIGRATIONS_DIR="/app/backend/migrations"
for sql_file in $(ls "${MIGRATIONS_DIR}"/*.sql 2>/dev/null | sort); do
    fname=$(basename "$sql_file")
    ver=$(echo "$fname" | sed 's/^\([0-9]*\)_.*/\1/')
    if [ "${HAS_SCHEMA}" = "0" ]; then
        echo "[entrypoint] Fresh DB — applying ${fname}..."
        sqlite3 "${DB_PATH}" < "$sql_file"
    else
        APPLIED=$(sqlite3 "${DB_PATH}" "SELECT COUNT(*) FROM schema_version WHERE version=${ver};" 2>/dev/null || echo "0")
        if [ "${APPLIED}" = "0" ]; then
            echo "[entrypoint] Applying pending migration ${fname}..."
            sqlite3 "${DB_PATH}" < "$sql_file"
        fi
    fi
done

# 5. Start litestream wrapping gunicorn.
#    Access log format stripped of query string (see gunicorn.conf.py) to prevent ?k=<token> leak in Fly logs.
exec litestream replicate -config /etc/litestream.yml -exec "gunicorn -c /app/backend/gunicorn.conf.py app:app"
