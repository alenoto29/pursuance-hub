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

# 4. Apply schema if schema_version table missing (ignore litestream-internal tables).
HAS_SCHEMA=$(sqlite3 "${DB_PATH}" "SELECT count(*) FROM sqlite_master WHERE type='table' AND name='schema_version';" 2>/dev/null || echo "0")
if [ "${HAS_SCHEMA}" = "0" ]; then
    echo "[entrypoint] No schema_version table. Applying 001_initial.sql..."
    sqlite3 "${DB_PATH}" < /app/backend/migrations/001_initial.sql
    echo "[entrypoint] Schema applied."
fi

# 5. Start litestream wrapping gunicorn.
exec litestream replicate -config /etc/litestream.yml -exec "gunicorn -w 2 -b 0.0.0.0:${PORT} --access-logfile - --error-logfile - app:app"
