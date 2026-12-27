#!/usr/bin/env bash
set -euo pipefail

# --- SHACL Fail-Closed Pre-Check ---
REPO_ROOT="${REPO_ROOT:-$HOME/CivicAdvocate.OS}"
SHAPES_FILE="$REPO_ROOT/shapes/provenance.ttl"
DATA_FILE="$REPO_ROOT/data/audit.ttl"
SHACL_OUT_DIR="$REPO_ROOT/out/shacl"
LEDGER_JSONLD="$REPO_ROOT/docs/opbnb_ledger.jsonld"

if [ ! -f "$LEDGER_JSONLD" ]; then
  echo "FAIL-CLOSED: missing ledger export $LEDGER_JSONLD" >&2
  exit 1
fi

if [ ! -x "$REPO_ROOT/export_provenance_ttl.py" ] || [ ! -x "$REPO_ROOT/verify_shacl_gate.sh" ]; then
  echo "FAIL-CLOSED: missing executable export_provenance_ttl.py or verify_shacl_gate.sh" >&2
  exit 1
fi

python3 "$REPO_ROOT/export_provenance_ttl.py" "$LEDGER_JSONLD" "$DATA_FILE"
"$REPO_ROOT/verify_shacl_gate.sh" "$SHAPES_FILE" "$DATA_FILE" "$SHACL_OUT_DIR"
# --- End SHACL Pre-Check ---

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OWNER="thespiritadvocate101-creator"
REPO="CivicAdvocate.OS"
BASE_URL="https://${OWNER}.github.io/${REPO}"
MAX_RETRIES=6
RETRY_DELAY=5

echo "[+] Verifying live GitHub Pages SHA-512 parity for ${OWNER}/${REPO}..."

verify_asset() {
  local label="$1"
  local rel_path="$2"
  local js_var="$3"
  local local_file="${ROOT_DIR}/docs/${rel_path}"
  local local_sidecar="${local_file}.sha512"

  if [ ! -f "$local_file" ]; then
    echo "[FAIL] Missing local file: ${local_file}" >&2
    exit 1
  fi

  local local_sha512
  if [ -f "$local_sidecar" ]; then
    local_sha512="$(awk '{print $1}' "$local_sidecar")"
  else
    local_sha512="$(sha512sum "$local_file" | awk '{print $1}')"
  fi

  local live_sha512="" html_sha512="" attempt=1
  while [ "$attempt" -le "$MAX_RETRIES" ]; do
    live_sha512="$(curl -fsSL -H "Cache-Control: no-cache" "${BASE_URL}/${rel_path}" | sha512sum | awk '{print $1}')"
    html_sha512="$(curl -fsSL -H "Cache-Control: no-cache" "${BASE_URL}/" | sed -n "s/.*const ${js_var} = '\([^']*\)';.*/\1/p" | head -n 1)"

    if [ "$local_sha512" = "$live_sha512" ] && [ -n "$html_sha512" ] && [ "$live_sha512" = "$html_sha512" ]; then
      break
    fi

    if [ "$attempt" -lt "$MAX_RETRIES" ]; then
      echo "[WAIT] ${label}: CDN rollout in progress (attempt ${attempt}/${MAX_RETRIES}); retrying in ${RETRY_DELAY}s..."
      sleep "$RETRY_DELAY"
    fi
    attempt=$((attempt + 1))
  done

  echo "----------------------------------------"
  echo "[*] ${label} (${rel_path})"
  echo "    LOCAL SHA-512 : ${local_sha512}"
  echo "    LIVE  SHA-512 : ${live_sha512}"
  echo "    INDEX EXPECTED: ${html_sha512:-MISSING}"

  if [ "$local_sha512" != "$live_sha512" ] || [ -z "$html_sha512" ] || [ "$live_sha512" != "$html_sha512" ]; then
    echo "[FAIL] ${label}: 3-way SHA-512 parity mismatch after ${MAX_RETRIES} attempts." >&2
    exit 1
  fi

  echo "[PASS] ${label}: 3-way SHA-512 parity confirmed (Local == Live == index.html)."
}

verify_asset "Truth Mandate opBNB Ledger" "opbnb_ledger.jsonld" "EXPECTED_SHA512"
verify_asset "Vital Record Filing Ledger" "vital_filing_ledger.jsonld" "EXPECTED_VITAL_SHA512"

echo "----------------------------------------"
python3 - "${ROOT_DIR}/docs/opbnb_ledger.jsonld" "${ROOT_DIR}/docs/vital_filing_ledger.jsonld" <<'PY'
import json, sys

with open(sys.argv[1], "r", encoding="utf-8") as f:
    opbnb = json.load(f)
transfers = opbnb.get("credentialSubject", {}).get("transfers", [])
blocks = [t["blockNumber"] for t in transfers if isinstance(t, dict) and isinstance(t.get("blockNumber"), int)]
print(f"[META] opBNB Credential : {opbnb.get('id')} | Issuer: {opbnb.get('issuer')}")
print(f"[META] opBNB Transfers  : {len(transfers)} | Blocks: {min(blocks)} -> {max(blocks)}")

with open(sys.argv[2], "r", encoding="utf-8") as f:
    vital = json.load(f)
cs = vital.get("credentialSubject", {})
dockets = ", ".join(cs.get("jurisdiction", {}).get("dockets", []))
print(f"[META] Vital Credential : {vital.get('id')} | Subject: {cs.get('officialRecordDesignation')}")
print(f"[META] Vital Dockets    : {dockets}")
PY

echo "[PASS] All live GitHub Pages ledgers verified."
