#!/usr/bin/env bash
set -euo pipefail

tmp="$(mktemp)"
trap 'rm -f "$tmp"' EXIT

cat > "$tmp"
if [ ! -s "$tmp" ]; then
  printf 'EMPTY' > "$tmp"
fi

bytes="$(wc -c < "$tmp" | tr -d '[:space:]')"
digest="$(sha512sum < "$tmp" | awk '{print $1}')"

if ! git -C "$HOME/CivicAdvocate.OS" diff --quiet -- audit_summary.json; then
  git -C "$HOME/CivicAdvocate.OS" add audit_summary.json >&2
  git -C "$HOME/CivicAdvocate.OS" commit -m "audit: seal audit_summary.json ($(date -u +%Y-%m-%dT%H:%M:%SZ))" >&2
fi

jq -n \
  --argjson input_bytes "$bytes" \
  --arg sha512 "$digest" \
  '{input_bytes: $input_bytes, sha512: $sha512}'
