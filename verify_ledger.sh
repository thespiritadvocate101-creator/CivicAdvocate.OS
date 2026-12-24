#!/usr/bin/env bash
set -euo pipefail

echo "[+] Starting integrity verification for CivicAdvocate.OS ledger files..."

if [ -f "audit_summary.json" ]; then
  echo "[*] Checking audit_summary.json for masterStateRoot..."
  python3 - <<'PY'
import json, sys
path = "audit_summary.json"
try:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
except Exception as exc:
    print(f"[FAIL] Unable to parse {path}: {exc}", file=sys.stderr)
    raise SystemExit(1)

if "masterStateRoot" not in data:
    print(f"[FAIL] {path} is missing the required masterStateRoot field.", file=sys.stderr)
    raise SystemExit(1)

value = str(data["masterStateRoot"]).strip()
if not value:
    print(f"[FAIL] {path} contains an empty masterStateRoot value.", file=sys.stderr)
    raise SystemExit(1)

print(f"[PASS] masterStateRoot present and non-empty: {value}")
PY
else
  echo "[WARN] audit_summary.json not found; skipping masterStateRoot validation."
fi

if [ -f "earmark_routing_manifest.json" ]; then
  echo "[*] Checking earmark_routing_manifest.json cryptographic seal..."
  python3 - <<'PY'
import json, hashlib, sys
path = "earmark_routing_manifest.json"

try:
    with open(path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
except Exception as exc:
    print(f"[FAIL] Unable to parse {path}: {exc}", file=sys.stderr)
    raise SystemExit(1)

stored = manifest.get("cryptographic_seal")
if stored is None:
    print(f"[FAIL] {path} is missing the cryptographic_seal field.", file=sys.stderr)
    raise SystemExit(1)

payload = {k: v for k, v in manifest.items() if k != "cryptographic_seal"}
canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
computed = hashlib.sha512(canonical.encode("utf-8")).hexdigest()

if stored != computed:
    print(f"[FAIL] Manifest seal mismatch. Stored={stored} Computed={computed}", file=sys.stderr)
    raise SystemExit(1)

print(f"[PASS] Manifest seal verified: {computed[:16]}...")
PY
else
  echo "[FAIL] earmark_routing_manifest.json not found." >&2
  exit 1
fi

if [ -f "docs/opbnb_ledger.jsonld" ]; then
  echo "[*] Verifying docs/opbnb_ledger.jsonld schema and SHA-512 seal..."
  if [ -f "docs/opbnb_ledger.jsonld.sha512" ]; then
    sha512sum -c docs/opbnb_ledger.jsonld.sha512
  fi
  python3 - <<'PY'
import hashlib, json, sys

with open("docs/opbnb_ledger.jsonld", "rb") as f:
    raw = f.read()

computed_sha512 = hashlib.sha512(raw).hexdigest()
doc = json.loads(raw.decode("utf-8"))

transfers = doc.get("credentialSubject", {}).get("transfers")
if not isinstance(transfers, list) or len(transfers) == 0:
    print("[FAIL] docs/opbnb_ledger.jsonld has no valid credentialSubject.transfers records.", file=sys.stderr)
    raise SystemExit(1)

with open("earmark_routing_manifest.json", "r", encoding="utf-8") as f:
    manifest = json.load(f)

bound_sha512 = manifest.get("opbnb_ledger_binding", {}).get("sha512")
if not bound_sha512:
    print("[FAIL] earmark_routing_manifest.json missing opbnb_ledger_binding.sha512.", file=sys.stderr)
    raise SystemExit(1)

if computed_sha512 != bound_sha512:
    print(f"[FAIL] opbnb_ledger.jsonld SHA-512 mismatch. Bound={bound_sha512} Computed={computed_sha512}", file=sys.stderr)
    raise SystemExit(1)

print(f"[PASS] opbnb_ledger.jsonld verified ({len(transfers)} transfers, SHA-512={computed_sha512[:16]}...).")
PY
else
  echo "[FAIL] docs/opbnb_ledger.jsonld not found." >&2
  exit 1
fi

if [ -f "docs/vital_filing_ledger.jsonld" ]; then
  echo "[*] Verifying docs/vital_filing_ledger.jsonld schema and SHA-512 seal..."
  if [ -f "docs/vital_filing_ledger.jsonld.sha512" ]; then
    sha512sum -c docs/vital_filing_ledger.jsonld.sha512
  fi
  python3 - <<'PY'
import hashlib, json, sys

with open("docs/vital_filing_ledger.jsonld", "rb") as f:
    raw = f.read()

computed_sha512 = hashlib.sha512(raw).hexdigest()
doc = json.loads(raw.decode("utf-8"))

subject = doc.get("credentialSubject")
if not isinstance(subject, dict) or len(subject) == 0:
    print("[FAIL] docs/vital_filing_ledger.jsonld has no valid credentialSubject object.", file=sys.stderr)
    raise SystemExit(1)

with open("earmark_routing_manifest.json", "r", encoding="utf-8") as f:
    manifest = json.load(f)

bound_sha512 = manifest.get("vital_filing_ledger_binding", {}).get("sha512")
if not bound_sha512:
    print("[FAIL] earmark_routing_manifest.json missing vital_filing_ledger_binding.sha512.", file=sys.stderr)
    raise SystemExit(1)

if computed_sha512 != bound_sha512:
    print(f"[FAIL] vital_filing_ledger.jsonld SHA-512 mismatch. Bound={bound_sha512} Computed={computed_sha512}", file=sys.stderr)
    raise SystemExit(1)

print(f"[PASS] vital_filing_ledger.jsonld verified (SHA-512={computed_sha512[:16]}...).")
PY
else
  echo "[FAIL] docs/vital_filing_ledger.jsonld not found." >&2
  exit 1
fi

if [ -f "ledger_export.jsonld" ] && [ -f "ledger_export.jsonld.sha512" ]; then
  echo "[*] Verifying legacy ledger_export.jsonld SHA-512 checksum..."
  sha512sum -c ledger_export.jsonld.sha512
fi

if [ -f "ledger_export.jsonld" ] && [ -f "ledger_export.jsonld.sig" ] && [ -f "ed25519_public.pem" ]; then
  echo "[*] Verifying Ed25519 signature..."
  openssl pkeyutl -verify -pubin -inkey ed25519_public.pem -sigfile ledger_export.jsonld.sig -in ledger_export.jsonld
  echo "[PASS] Ed25519 signature verification succeeded."
fi

echo "[PASS] Ledger integrity verification completed successfully."
