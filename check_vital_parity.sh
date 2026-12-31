#!/usr/bin/env bash
set -euo pipefail

BASE_URL="https://thespiritadvocate101-creator.github.io/CivicAdvocate.OS"
LOCAL_FILE="docs/vital_filing_ledger.jsonld"
REMOTE_JSON="${BASE_URL}/vital_filing_ledger.jsonld"
REMOTE_SIDECAR="${BASE_URL}/vital_filing_ledger.jsonld.sha512"

if [[ ! -f "$LOCAL_FILE" ]]; then
  echo "[ERROR] Missing local file: $LOCAL_FILE"
  exit 1
fi

JSON_STATUS=$(curl -sL -o /dev/null -w "%{http_code}" "$REMOTE_JSON")
SIDECAR_STATUS=$(curl -sL -o /dev/null -w "%{http_code}" "$REMOTE_SIDECAR")

echo "HTTP Status (JSON):    $JSON_STATUS"
echo "HTTP Status (Sidecar): $SIDECAR_STATUS"

if [[ "$JSON_STATUS" != "200" || "$SIDECAR_STATUS" != "200" ]]; then
  echo "[FAIL] One or more live endpoints did not return HTTP 200."
  exit 1
fi

LOCAL_HASH=$(sha512sum "$LOCAL_FILE" | awk '{print $1}')
LIVE_HASH=$(curl -fsSL "$REMOTE_JSON" | sha512sum | awk '{print $1}')
SIDECAR_HASH=$(curl -fsSL "$REMOTE_SIDECAR" | awk 'NR==1 {print $1}')

echo "Local SHA-512:   $LOCAL_HASH"
echo "Live SHA-512:    $LIVE_HASH"
echo "Sidecar SHA-512: $SIDECAR_HASH"

if [[ "$LOCAL_HASH" == "$LIVE_HASH" && "$LOCAL_HASH" == "$SIDECAR_HASH" ]]; then
  echo "[PASS] 3-way SHA-512 parity confirmed."
else
  echo "[FAIL] SHA-512 mismatch detected."
  exit 1
fi
