#!/usr/bin/env bash
set -euo pipefail

APPLY=false
STATE_FILE="${STATE_FILE:-audit_summary.json}"

for arg in "$@"; do
  case "$arg" in
    --apply) APPLY=true ;;
    *) echo "Unknown option: $arg" >&2; exit 1 ;;
  esac
done

[ -f "$STATE_FILE" ] || { echo "Error: '$STATE_FILE' not found." >&2; exit 1; }

COMPUTED_ROOT="$(
  python3 -c '
import hashlib, json, sys

with open(sys.argv[1], "r", encoding="utf-8") as f:
    data = json.load(f)

records = data.get("records")
if not isinstance(records, list):
    raise SystemExit("Error: records list missing or invalid in state file.")

hasher = hashlib.sha512()
for rec in records:
    if not isinstance(rec, dict) or "payloadHash" not in rec:
        raise SystemExit("Error: record missing payloadHash.")
    hasher.update(str(rec["payloadHash"]).encode("utf-8"))

print(hasher.hexdigest())
' "$STATE_FILE"
)"

RECORDED_ROOT="$(
  python3 -c '
import json, sys

with open(sys.argv[1], "r", encoding="utf-8") as f:
    data = json.load(f)

val = data.get("masterStateRoot", "")
print(val.strip() if isinstance(val, str) else "")
' "$STATE_FILE"
)"

echo "Target file              : ${STATE_FILE}"
echo "Recorded masterStateRoot : ${RECORDED_ROOT:-<missing>}"
echo "Computed masterStateRoot : ${COMPUTED_ROOT}"

if [ -n "$RECORDED_ROOT" ] && [ "$RECORDED_ROOT" = "$COMPUTED_ROOT" ]; then
  echo "Status: VALID (no audit delta)."
  exit 0
fi

echo "Status: AUDIT DELTA DETECTED."

if [ "$APPLY" = false ]; then
  echo "Dry run only. Re-run with --apply to update '$STATE_FILE'."
  exit 1
fi

python3 -c '
import json, sys

path, root = sys.argv[1], sys.argv[2]
with open(path, "r", encoding="utf-8") as f:
    data = json.load(f)

data["masterStateRoot"] = root

with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)
    f.write("\n")
' "$STATE_FILE" "$COMPUTED_ROOT"

echo "Updated ${STATE_FILE} with masterStateRoot=${COMPUTED_ROOT}"
