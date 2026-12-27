#!/usr/bin/env sh
set -eu

SHAPES_FILE="${1:?Usage: $0 <shapes.ttl> <data.ttl> <out_dir>}"
DATA_FILE="${2:?Usage: $0 <shapes.ttl> <data.ttl> <out_dir>}"
OUT_DIR="${3:?Usage: $0 <shapes.ttl> <data.ttl> <out_dir>}"

mkdir -p "$OUT_DIR"

REPORT_FILE="$OUT_DIR/shacl_report.ttl"
MANIFEST_FILE="$OUT_DIR/gate.sha512"

SHAPES_HASH=$(sha512sum "$SHAPES_FILE" | awk '{print $1}')
DATA_HASH=$(sha512sum "$DATA_FILE" | awk '{print $1}')

set +e
pyshacl -s "$SHAPES_FILE" -m -f turtle -o "$REPORT_FILE" "$DATA_FILE"
RC=$?
set -e

if [ "$RC" -ne 0 ]; then
  echo "FAIL-CLOSED: pyshacl exited with status $RC" >&2
  rm -f "$MANIFEST_FILE"
  exit 2
fi

if grep -q 'sh:conforms false' "$REPORT_FILE"; then
  echo "FAIL-CLOSED: SHACL conformance failed (see $REPORT_FILE)" >&2
  rm -f "$MANIFEST_FILE"
  exit 3
fi

{
  printf '%s  %s\n' "$SHAPES_HASH" "$SHAPES_FILE"
  printf '%s  %s\n' "$DATA_HASH" "$DATA_FILE"
  sha512sum "$REPORT_FILE"
} > "$MANIFEST_FILE"

echo "PASS: SHACL gate verified; manifest written to $MANIFEST_FILE"
