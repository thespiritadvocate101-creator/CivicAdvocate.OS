#!/usr/bin/env bash
set -euo pipefail

REMOTE_URL=$(git remote get-url origin)
SLUG=$(echo "$REMOTE_URL" | sed -E 's#(git@github\.com:|https://github\.com/)##; s#\.git$##')
OWNER=$(echo "$SLUG" | cut -d'/' -f1)
REPO=$(echo "$SLUG" | cut -d'/' -f2)
BASE_URL="https://${OWNER}.github.io/${REPO}"

LOCAL_JSON="docs/android_suite_ledger.jsonld"
LOCAL_SHA="docs/android_suite_ledger.jsonld.sha512"
TMP_FILE="$(mktemp)"
trap 'rm -f "$TMP_FILE"' EXIT

LOCAL_HASH=$(sha512sum "$LOCAL_JSON" | awk '{print $1}')
SIDECAR_HASH=$(awk '{print $1}' "$LOCAL_SHA")

if [[ "$LOCAL_HASH" != "$SIDECAR_HASH" ]]; then
  echo "FAIL: Local JSON ($LOCAL_HASH) != Local Sidecar ($SIDECAR_HASH)"
  exit 1
fi

echo "LOCAL PARITY OK: $LOCAL_HASH"
echo "Polling ${BASE_URL}/android_suite_ledger.jsonld ..."

for i in $(seq 1 24); do
  set +e
  RAW_CODE=$(curl -sL -o "$TMP_FILE" -w "%{http_code}" "${BASE_URL}/android_suite_ledger.jsonld?t=$(date +%s)")
  CURL_RC=$?
  set -e
  HTTP_CODE="${RAW_CODE:0:3}"

  if [[ "$HTTP_CODE" == "200" && -s "$TMP_FILE" ]]; then
    REMOTE_HASH=$(sha512sum "$TMP_FILE" | awk '{print $1}')
    if [[ "$REMOTE_HASH" == "$LOCAL_HASH" ]]; then
      REMOTE_SIDECAR=$(curl -sL "${BASE_URL}/android_suite_ledger.jsonld.sha512?t=$(date +%s)" | awk '{print $1}')
      echo "HTTP 200 | LIVE PARITY MATCH (Attempt $i)"
      echo "  Local JSON:     $LOCAL_HASH"
      echo "  Live JSON:      $REMOTE_HASH"
      echo "  Live Sidecar:   $REMOTE_SIDECAR"
      exit 0
    else
      echo "Attempt $i: HTTP 200 (CDN updating: remote=${REMOTE_HASH:0:16}...)"
    fi
  else
    echo "Attempt $i: HTTP ${HTTP_CODE:-000} (curl_rc=$CURL_RC)"
  fi
  sleep 5
done

echo "TIMEOUT: Live GitHub Pages hash did not match within 120s (Last HTTP: ${HTTP_CODE:-ERR})"
exit 1
