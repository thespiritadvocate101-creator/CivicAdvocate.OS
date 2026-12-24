#!/usr/bin/env python3
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LEDGER_PATH = ROOT / "docs" / "opbnb_ledger.jsonld"
LEDGER_SHA_PATH = ROOT / "docs" / "opbnb_ledger.jsonld.sha512"
VITAL_PATH = ROOT / "docs" / "vital_filing_ledger.jsonld"
VITAL_SHA_PATH = ROOT / "docs" / "vital_filing_ledger.jsonld.sha512"
MANIFEST_PATH = ROOT / "earmark_routing_manifest.json"


def compute_file_sha512(path: Path) -> str:
    h = hashlib.sha512()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    if not LEDGER_PATH.is_file():
        raise FileNotFoundError(f"Missing ledger file: {LEDGER_PATH}")
    if not VITAL_PATH.is_file():
        raise FileNotFoundError(f"Missing vital filing ledger: {VITAL_PATH}")

    ledger_sha512 = compute_file_sha512(LEDGER_PATH)
    LEDGER_SHA_PATH.write_text(
        f"{ledger_sha512}  docs/opbnb_ledger.jsonld\n", encoding="utf-8"
    )

    vital_sha512 = compute_file_sha512(VITAL_PATH)
    VITAL_SHA_PATH.write_text(
        f"{vital_sha512}  docs/vital_filing_ledger.jsonld\n", encoding="utf-8"
    )

    doc = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
    transfers = doc.get("credentialSubject", {}).get("transfers", [])
    blocks = [
        t["blockNumber"]
        for t in transfers
        if isinstance(t, dict) and isinstance(t.get("blockNumber"), int)
    ]

    vital_doc = json.loads(VITAL_PATH.read_text(encoding="utf-8"))
    vital_subject = vital_doc.get("credentialSubject", {})

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    manifest["opbnb_ledger_binding"] = {
        "block_range": f"{min(blocks)} -> {max(blocks)}" if blocks else "N/A",
        "credential_id": doc.get("id", "UNKNOWN"),
        "issuance_date": doc.get("issuanceDate", "UNKNOWN"),
        "issuer": doc.get("issuer", "UNKNOWN"),
        "path": "docs/opbnb_ledger.jsonld",
        "sha512": ledger_sha512,
        "transfer_count": len(transfers),
    }
    manifest["vital_filing_ledger_binding"] = {
        "credential_id": vital_doc.get("id", "UNKNOWN"),
        "issuance_date": vital_doc.get("issuanceDate", "UNKNOWN"),
        "issuer": vital_doc.get("issuer", "UNKNOWN"),
        "path": "docs/vital_filing_ledger.jsonld",
        "sha512": vital_sha512,
        "subject_keys": sorted(vital_subject.keys()) if isinstance(vital_subject, dict) else [],
    }

    payload = {k: v for k, v in manifest.items() if k != "cryptographic_seal"}
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    manifest["cryptographic_seal"] = hashlib.sha512(
        canonical.encode("utf-8")
    ).hexdigest()

    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )

    print(f"[SEALED] docs/opbnb_ledger.jsonld -> {ledger_sha512}")
    print(f"[SEALED] docs/vital_filing_ledger.jsonld -> {vital_sha512}")
    print(f"[SEALED] earmark_routing_manifest.json -> {manifest['cryptographic_seal']}")


if __name__ == "__main__":
    main()
