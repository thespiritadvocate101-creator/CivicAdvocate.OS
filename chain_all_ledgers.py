#!/usr/bin/env python3
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

def sha512_bytes(data: bytes) -> str:
    return hashlib.sha512(data).hexdigest()

def sha512_file(path: Path) -> str:
    return sha512_bytes(path.read_bytes())

def write_json_with_sidecar(path: Path, doc: dict) -> str:
    payload = json.dumps(doc, indent=2) + "\n"
    path.write_text(payload, encoding="utf-8")
    digest = sha512_bytes(payload.encode("utf-8"))
    sidecar = Path(f"{path}.sha512")
    sidecar.write_text(f"{digest}  {path.name}\n", encoding="utf-8")
    return digest

def main():
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    suite_path = Path("docs/android_suite_ledger.jsonld")
    suite_doc = json.loads(suite_path.read_text(encoding="utf-8"))
    suite_sha = sha512_file(suite_path)
    super_merkle = suite_doc["civic:superMerkleRootSha512Raw"]

    suite_anchor = {
        "ledger": "docs/android_suite_ledger.jsonld",
        "ledgerSha512": suite_sha,
        "superMerkleRootSha512Raw": super_merkle,
        "packageCount": suite_doc["civic:packageCount"],
        "totalSuiteBytes": suite_doc["civic:totalSuiteBytes"],
        "chainedAtUtc": now_utc,
    }

    # 1. Chain into docs/opbnb_ledger.jsonld
    opbnb_path = Path("docs/opbnb_ledger.jsonld")
    opbnb_doc = json.loads(opbnb_path.read_text(encoding="utf-8"))
    opbnb_doc["civic:androidSuiteAnchor"] = suite_anchor
    opbnb_sha = write_json_with_sidecar(opbnb_path, opbnb_doc)

    # 2. Chain into docs/vital_filing_ledger.jsonld
    vital_path = Path("docs/vital_filing_ledger.jsonld")
    vital_doc = json.loads(vital_path.read_text(encoding="utf-8"))
    vital_doc["civic:androidSuiteAnchor"] = suite_anchor
    vital_sha = write_json_with_sidecar(vital_path, vital_doc)

    # 3. Compute unified masterStateRoot across all core ledgers and update audit_summary.json
    legacy_path = Path("ledger_export.jsonld")
    legacy_sha = sha512_file(legacy_path) if legacy_path.exists() else "0" * 128

    master_material = bytes.fromhex(super_merkle) + bytes.fromhex(opbnb_sha) + bytes.fromhex(vital_sha) + bytes.fromhex(legacy_sha)
    master_state_root = sha512_bytes(master_material)

    audit_path = Path("audit_summary.json")
    audit_doc = json.loads(audit_path.read_text(encoding="utf-8")) if audit_path.exists() else {}
    audit_doc["masterStateRoot"] = master_state_root
    audit_doc["chainedAtUtc"] = now_utc
    audit_doc["ledgerChain"] = {
        "android_suite_ledger": {"sha512": suite_sha, "superMerkleRootSha512Raw": super_merkle},
        "opbnb_ledger": {"sha512": opbnb_sha},
        "vital_filing_ledger": {"sha512": vital_sha},
        "legacy_ledger_export": {"sha512": legacy_sha},
    }
    audit_sha = write_json_with_sidecar(audit_path, audit_doc)

    # 4. Bind complete chain into earmark_routing_manifest.json and recompute canonical cryptographic_seal
    manifest_path = Path("earmark_routing_manifest.json")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    manifest.pop("cryptographic_seal", None)

    manifest["android_suite_ledger_binding"] = {
        "ledger_path": "docs/android_suite_ledger.jsonld",
        "ledger_sha512": suite_sha,
        "super_merkle_root_sha512_raw": super_merkle,
        "package_count": suite_doc["civic:packageCount"],
        "total_suite_bytes": suite_doc["civic:totalSuiteBytes"],
        "packages": [
            {
                "identifier": p["identifier"],
                "softwareVersion": p["softwareVersion"],
                "merkleRootSha512Raw": p["merkleRootSha512Raw"],
            }
            for p in suite_doc["civic:packages"]
        ],
        "bound_at_utc": now_utc,
    }

    if "opbnb_ledger_binding" in manifest and isinstance(manifest["opbnb_ledger_binding"], dict):
        for k in ("ledger_sha512", "sha512", "expected_sha512"):
            if k in manifest["opbnb_ledger_binding"]:
                manifest["opbnb_ledger_binding"][k] = opbnb_sha

    if "vital_filing_ledger_binding" in manifest and isinstance(manifest["vital_filing_ledger_binding"], dict):
        for k in ("ledger_sha512", "sha512", "expected_sha512"):
            if k in manifest["vital_filing_ledger_binding"]:
                manifest["vital_filing_ledger_binding"][k] = vital_sha

    manifest["master_chain_binding"] = {
        "masterStateRoot": master_state_root,
        "audit_summary_sha512": audit_sha,
        "android_suite_sha512": suite_sha,
        "super_merkle_root_sha512_raw": super_merkle,
        "opbnb_ledger_sha512": opbnb_sha,
        "vital_filing_ledger_sha512": vital_sha,
        "chained_at_utc": now_utc,
    }

    canonical = json.dumps(manifest, sort_keys=True, separators=(",", ":"))
    seal = sha512_bytes(canonical.encode("utf-8"))
    manifest["cryptographic_seal"] = seal
    manifest_file_sha = write_json_with_sidecar(manifest_path, manifest)

    print(f"MASTER STATE ROOT: {master_state_root}")
    print(f"OPBNB LEDGER:      {opbnb_sha[:24]}...")
    print(f"VITAL LEDGER:      {vital_sha[:24]}...")
    print(f"AUDIT SUMMARY:     {audit_sha[:24]}...")
    print(f"MANIFEST SEAL:     {seal[:24]}... (file={manifest_file_sha[:16]}...)")

if __name__ == "__main__":
    main()
