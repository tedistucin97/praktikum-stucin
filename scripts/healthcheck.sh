#!/usr/bin/env bash

# Provjera dostupnosti API-ja
# Pokretanje: ./scripts/healthcheck.sh

set -euo pipefail

API_URL="http://localhost:8000/health"
LOG_FILE="$HOME/healthcheck.log"

echo "Pokrecem health check..."

if curl -fsS --max-time 3 "$API_URL" > /dev/null; then
    echo "API OK"
    echo "$(date '+%Y-%m-%d %H:%M:%S') api OK" >> "$LOG_FILE"
    exit 0
else
    echo "API FAIL"
    echo "$(date '+%Y-%m-%d %H:%M:%S') api FAIL" >> "$LOG_FILE"
    exit 1
fi
