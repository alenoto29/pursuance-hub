FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    LITESTREAM_VERSION=0.3.13 \
    DB_PATH=/data/db.sqlite \
    PORT=8080

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl sqlite3 \
    && rm -rf /var/lib/apt/lists/*

RUN curl -L -o /tmp/litestream.tar.gz \
    https://github.com/benbjohnson/litestream/releases/download/v${LITESTREAM_VERSION}/litestream-v${LITESTREAM_VERSION}-linux-amd64.tar.gz \
    && tar -xzf /tmp/litestream.tar.gz -C /usr/local/bin \
    && rm /tmp/litestream.tar.gz \
    && chmod +x /usr/local/bin/litestream

WORKDIR /app

COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install -r /app/backend/requirements.txt

COPY backend/ /app/backend/
COPY dashboard/ /app/dashboard/

RUN mkdir -p /data

COPY backend/litestream.yml /etc/litestream.yml
COPY backend/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

WORKDIR /app/backend

EXPOSE 8080

ENTRYPOINT ["/entrypoint.sh"]
