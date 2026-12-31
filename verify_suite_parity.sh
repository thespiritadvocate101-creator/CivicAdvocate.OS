#!/usr/bin/env bash
set -euo pipefail

BASE_URL="https://github.io"
LOCAL_JSON="docs/android_suite_ledger.jsonld"
LOCAL_SHA="docs/android_suite_ledger.jsonld.sha512"

LOCAL_HASH=$(sha512sum "$LOCAL_JSON" | awk '{print $1}')
SIDECAR_HASH=$(awk '{print $1}' "$LOCAL_SHA")

if [[ "$LOCAL_HASH" != "$SIDECAR_HASH" ]]; then
  echo "FAIL: Local JSON ($LOCAL_HASH) != Local Sidecar ($SIDECAR_HASH)"
  exit 1
fi

echo "LOCAL PARITY OK: $LOCAL_HASH"
echo "Polling ${BASE_URL}/android_suite_ledger.jsonld ..."

for i in $(seq 1 24); do
  HTTP_CODE=$(curl -sL -o /tmp/live_suite.jsonld -w "%{http_code}" "${BASE_URL}/android_suite_ledger.jsonld?t=$(date +%s)")
  if [[ "$HTTP_CODE" == "200" ]]; then
    REMOTE_HASH=$(sha512sum /tmp/live_suite.jsonld | awk '{print $1}')
    if [[ "$REMOTE_HASH" == "$LOCAL_HASH" ]]; then
      REMOTE_SIDECAR=$(curl -sL "${BASE_URL}/android_suite_ledger.jsonld.sha512?t=$(date +%s)" | awk '{print $1}')
      echo "HTTP 200 | LIVE PARITY MATCH (Attempt $i)"
      echo "  Local JSON:     $LOCAL_HASH"
      echo "  Live JSON:      $REMOTE_HASH"
      echo "  Live Sidecar:   $REMOTE_SIDECAR"
      rm -f /tmp/live_suite.jsonld
      exit 0
    else
      echo "Attempt $i: HTTP 200 (CDN updating: remote=${REMOTE_HASH:0:16}...)"
    fi
  else
    echo "Attempt $i: HTTP $HTTP_CODE"
  fi
  sleep 5
done

echo "TIMEOUT: Live GitHub Pages hash did not match within 120s (Last HTTP: ${HTTP_CODE:-ERR})"
rm -f /tmp/live_suite.jsonld
exit 1
