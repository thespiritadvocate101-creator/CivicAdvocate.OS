#!/usr/bin/env python3
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import psycopg2
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519

import reseal_ledger

ROOT = Path(__file__).resolve().parent
DOCS_OUTPUT = ROOT / "docs" / "opbnb_ledger.jsonld"
ROOT_OUTPUT = ROOT / "opbnb_ledger.jsonld"
KEY_PATH = ROOT / "ed25519_private.pem"


def load_or_create_signing_key(path: Path) -> ed25519.Ed25519PrivateKey:
    if path.is_file():
        return serialization.load_pem_private_key(path.read_bytes(), password=None)
    key = ed25519.Ed25519PrivateKey.generate()
    pem = key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    path.write_bytes(pem)
    path.chmod(0o600)
    return key


def main() -> None:
    conn = psycopg2.connect(
        dbname="civic_audit", host="/data/data/com.termux/files/usr/tmp"
    )
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT tx_hash, block_num, from_address, to_address, asset, value_wei, sha512_seal, inserted_at
                FROM opbnb_transfers
                WHERE sha512_seal IS NOT NULL
                ORDER BY block_num ASC;
                """
            )
            records = cur.fetchall()
    finally:
        conn.close()

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")

    transfers = [
        {
            "type": "BlockchainTransfer",
            "txHash": r[0],
            "blockNumber": r[1],
            "from": r[2],
            "to": r[3],
            "asset": r[4],
            "valueWei": str(r[5]),
            "evidenceSeal": r[6],
            "recordedAt": r[7].isoformat() if r[7] else None,
        }
        for r in records
    ]

    json_ld_document = {
        "@context": [
            "https://www.w3.org/2018/credentials/v1",
            "https://w3id.org/security/suites/ed25519-2020/v1",
        ],
        "id": f"urn:uuid:civicadvocate-audit-opbnb-{stamp}",
        "type": ["VerifiableCredential", "AuditLedger"],
        "issuer": "urn:did:civicadvocate:os:core",
        "issuanceDate": now_iso,
        "credentialSubject": {
            "id": "urn:civicadvocate:opbnb:transfers",
            "transfers": transfers,
        },
    }

    canonical_payload = json.dumps(
        json_ld_document, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    payload_digest = hashlib.sha512(canonical_payload).digest()

    private_key = load_or_create_signing_key(KEY_PATH)
    signature_hex = private_key.sign(payload_digest).hex()

    json_ld_document["proof"] = {
        "type": "Ed25519Signature2020",
        "created": now_iso,
        "verificationMethod": "urn:did:civicadvocate:os:core#keys-1",
        "proofPurpose": "assertionMethod",
        "proofValue": f"z{signature_hex}",
    }

    rendered = json.dumps(json_ld_document, indent=2) + "\n"
    DOCS_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    DOCS_OUTPUT.write_text(rendered, encoding="utf-8")
    ROOT_OUTPUT.write_text(rendered, encoding="utf-8")

    print(f"[EXPORTED] {len(records)} sealed records -> {DOCS_OUTPUT}")
    reseal_ledger.main()

    if "--push" in sys.argv:
        subprocess.run(
            ["git", "add", "docs/opbnb_ledger.jsonld", "earmark_routing_manifest.json"],
            cwd=ROOT,
            check=True,
        )
        subprocess.run(
            ["git", "add", "-f", "docs/opbnb_ledger.jsonld.sha512"],
            cwd=ROOT,
            check=True,
        )
        subprocess.run(
            [
                "git",
                "commit",
                "-m",
                f"Publish sealed opBNB audit ledger ({len(records)} transfers)",
            ],
            cwd=ROOT,
            check=True,
        )
        subprocess.run(["git", "push", "origin", "main"], cwd=ROOT, check=True)
        print("[PUBLISHED] Pushed updated ledger and seal to origin/main.")


if __name__ == "__main__":
    main()
