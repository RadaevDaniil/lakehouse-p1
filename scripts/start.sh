#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
if [ ! -f .env ]; then
 (umask 077; for k in PG KEY S3 MB; do echo "$k=$(openssl rand -hex 20)Aa1"; done > .env)
fi
docker compose up -d --no-recreate db minio lakekeeper trino
python3 scripts/bootstrap.py
