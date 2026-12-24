#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="${REPO_DIR:-$HOME/CivicAdvocate.OS}"
LEDGER_FILE="${LEDGER_FILE:-$HOME/.marystown_core_vault/hash_payload.jsonl}"
TARGET_PATH="${TARGET_PATH:-audit_summary.json}"

if [ ! -f "$LEDGER_FILE" ]; then
  printf 'ERROR: Ledger file not found: %s\n' "$LEDGER_FILE" >&2
  exit 2
fi

mapfile -t all_blobs < <(
  git -C "$REPO_DIR" rev-list --all --objects -- "$TARGET_PATH" |
  awk -v p="$TARGET_PATH" '$2 == p {print $1}'
)

rc=0
while IFS= read -r line || [ -n "$line" ]; do
  [ -z "$line" ] && continue
  ts="${line%% *}"
  json="${line#* }"
  want="$(printf '%s\n' "$json" | jq -r .sha512)"
  bytes="$(printf '%s\n' "$json" | jq -r .input_bytes)"

  matched_blob=""
  for blob in "${all_blobs[@]}"; do
    got="$(git -C "$REPO_DIR" cat-file blob "$blob" | sha512sum | awk '{print $1}')"
    if [ "$got" = "$want" ]; then
      matched_blob="$blob"
      break
    fi
  done

  if [ -n "$matched_blob" ]; then
    printf 'OK          %s (%sB) %s [blob:%s]\n' "$ts" "$bytes" "${want:0:12}" "${matched_blob:0:8}"
  else
    printf 'UNCOMMITTED %s (%sB) %s\n' "$ts" "$bytes" "${want:0:12}"
    rc=1
  fi
done < "$LEDGER_FILE"

exit "$rc"
