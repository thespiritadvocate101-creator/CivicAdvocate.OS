#!/usr/bin/env bash
set -euo pipefail

PATH="/data/data/com.termux/files/usr/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:$PATH"

ENDPOINT_URL="https://thespiritadvocate101-creator.github.io/CivicAdvocate.OS/ledger_export.jsonld"
LOG_FILE="remote_ledger_monitor.log"
POLL_INTERVAL=60

log_message() {
    local current_time
    current_time=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
    echo "[$current_time] $1" | tee -a "$LOG_FILE"
}

TEMP_JSON=$(mktemp)
trap 'rm -f "$TEMP_JSON"' EXIT

log_message "[STARTUP] Initializing persistent remote ledger monitor. Polling every $POLL_INTERVAL seconds."

while true; do
    if ! curl -sS --fail --max-time 15 "$ENDPOINT_URL" -o "$TEMP_JSON"; then
        log_message "[WARNING] HTTP GET failed for endpoint: $ENDPOINT_URL. Retrying next cycle."
        sleep "$POLL_INTERVAL"
        continue
    fi

    set +e
    AUDIT_OUTPUT=$(python3 - "$TEMP_JSON" <<'PYEOF' 2>&1
import sys, json, re

HEX128 = re.compile(r"^[0-9a-fA-F]{128}$")

try:
    with open(sys.argv[1], "r", encoding="utf-8") as f:
        payload = json.load(f)
except Exception as e:
    print(f"JSON PARSE ERROR: {e}")
    sys.exit(2)

if not isinstance(payload, dict) or not isinstance(payload.get("dataFeedElement"), list):
    keys = list(payload.keys())[:10] if isinstance(payload, dict) else type(payload).__name__
    print(f"SCHEMA ERROR: expected DataFeed dict with list dataFeedElement; got {keys}")
    sys.exit(2)

records = payload["dataFeedElement"]
expected_prev = "0" * 128

for idx, rec in enumerate(records):
    if not isinstance(rec, dict):
        print(f"SCHEMA ERROR: element {idx} is not an object")
        sys.exit(2)

    rec_id = rec.get("recordId", idx)
    prev_hash = rec.get("previousStateHash")
    digest = rec.get("sha512Digest")

    if not isinstance(prev_hash, str) or not HEX128.match(prev_hash):
        print(f"SCHEMA ERROR: recordId={rec_id} invalid previousStateHash")
        sys.exit(2)

    if prev_hash.lower() != expected_prev:
        print(f"CORRUPT: recordId={rec_id} broken previousStateHash link. Expected {expected_prev[:16]}... got {prev_hash[:16]}...")
        sys.exit(1)

    if not isinstance(digest, str) or not HEX128.match(digest):
        print(f"CORRUPT: recordId={rec_id} missing or invalid sha512Digest")
        sys.exit(1)

    expected_prev = digest.lower()

print(f"OK: {len(records)} AccountingRecord entries verified (chain head {expected_prev[:16]}...).")
sys.exit(0)
PYEOF
    )
    STATUS=$?
    set -e

    if [ "$STATUS" -eq 0 ]; then
        log_message "[AUDIT PASSED] $AUDIT_OUTPUT"
    elif [ "$STATUS" -eq 2 ]; then
        log_message "[WARNING] $AUDIT_OUTPUT"
    else
        log_message "[CRITICAL FAILURE] $AUDIT_OUTPUT"
        log_message "[FATAL] Ledger integrity compromised. Halting monitor to preserve forensic state."
        exit 1
    fi

    sleep "$POLL_INTERVAL"
done
