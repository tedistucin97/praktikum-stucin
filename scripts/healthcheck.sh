#!/usr/bin/env bash

# Provjera dostupnosti API-ja, PostgreSQL-a i Redisa
# Pokretanje: ./scripts/healthcheck.sh

set -euo pipefail

API_URL="${API_URL:-http://localhost:8000/health}"
LOG_FILE="$HOME/healthcheck.log"

echo "Pokrecem health check..."

if RESPONSE=$(curl -fsS --max-time 5 "$API_URL") &&
    echo "$RESPONSE" | python3 -c '
import json
import sys

data = json.load(sys.stdin)
sys.exit(0 if all(
    data.get(key) == "ok"
    for key in ("status", "postgres", "redis")
) else 1)
'; then
    echo "API OK"
    echo "PostgreSQL OK"
    echo "Redis OK"
    echo "$(date '+%Y-%m-%d %H:%M:%S') stack OK" >> "$LOG_FILE"
    exit 0
else
    echo "Health check FAIL"
    echo "$(date '+%Y-%m-%d %H:%M:%S') stack FAIL" >> "$LOG_FILE"
    exit 1
fi
