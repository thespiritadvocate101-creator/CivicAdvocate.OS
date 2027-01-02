#!/usr/bin/env python3
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "CivicAdvocate.OS"
SUITE_PATH = ROOT / "docs" / "android_suite_ledger.jsonld"
AUDIT_PATH = ROOT / "audit_summary.json"
VITAL_PATH = ROOT / "docs" / "vital_filing_ledger.jsonld"

def main() -> None:
    suite_bytes = SUITE_PATH.read_bytes()
    suite_sha512 = hashlib.sha512(suite_bytes).hexdigest()
    suite_doc = json.loads(suite_bytes.decode("utf-8"))

    super_root = suite_doc["civic:superMerkleRootSha512Raw"]
    pkg_count = suite_doc["civic:packageCount"]
    total_bytes = suite_doc["civic:totalSuiteBytes"]
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    audit_doc = json.loads(AUDIT_PATH.read_text(encoding="utf-8"))
    audit_doc["masterStateRoot"] = super_root
    AUDIT_PATH.write_text(json.dumps(audit_doc, indent=2) + "\n", encoding="utf-8")

    vital_doc = json.loads(VITAL_PATH.read_text(encoding="utf-8"))
    vital_doc["civic:androidSuiteAnchor"] = {
        "ledger": "docs/android_suite_ledger.jsonld",
        "ledgerSha512": suite_sha512,
        "superMerkleRootSha512Raw": super_root,
        "packageCount": pkg_count,
        "totalSuiteBytes": total_bytes,
        "chainedAtUtc": now_utc,
    }
    VITAL_PATH.write_text(json.dumps(vital_doc, indent=2) + "\n", encoding="utf-8")

    print(f"UPDATED audit_summary.json -> masterStateRoot={super_root[:16]}...")
    print(f"UPDATED docs/vital_filing_ledger.jsonld -> packageCount={pkg_count}, ledgerSha512={suite_sha512[:16]}...")

if __name__ == "__main__":
    main()
