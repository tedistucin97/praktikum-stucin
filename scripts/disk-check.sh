#!/usr/bin/env bash

# Provjerava zauzece Linux diska.
# Pokretanje: ./scripts/disk-check.sh

set -euo pipefail

THRESHOLD=80
USAGE=$(df -P / | awk 'NR==2 {gsub(/%/, "", $5); print $5}')

echo "Trenutno zauzece diska: ${USAGE}%"
echo "Granica upozorenja: ${THRESHOLD}%"

if (( USAGE >= THRESHOLD )); then
    echo "UPOZORENJE: Disk je previse popunjen!"
    exit 1
else
    echo "Disk OK: Ima dovoljno slobodnog prostora."
    exit 0
fi
