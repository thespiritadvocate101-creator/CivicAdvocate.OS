#!/usr/bin/env python3
import hashlib
import json
import os
import sys
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric import ed25519


def build_merkle_root(hex_hashes: list[str]) -> str:
    if not hex_hashes:
        return hashlib.sha512(b"EMPTY_BLOCK").hexdigest()
    level = [bytes.fromhex(h) for h in hex_hashes]
    while len(level) > 1:
        if len(level) % 2 != 0:
            level.append(level[-1])
        level = [
            hashlib.sha512(level[i] + level[i + 1]).digest()
            for i in range(0, len(level), 2)
        ]
    return level[0].hex()


def main() -> None:
    base_dir = os.path.expanduser("~/CivicAdvocate.OS")
    jsonld_path = os.path.join(base_dir, "docs", "bard_apk_ledger.jsonld")
    sidecar_path = f"{jsonld_path}.sha512"

    with open(jsonld_path, "rb") as f:
        raw_bytes = f.read()

    actual_file_sha512 = hashlib.sha512(raw_bytes).hexdigest()
    with open(sidecar_path, "r", encoding="utf-8") as f:
        expected_file_sha512 = f.read().strip().split()[0]

    if actual_file_sha512 != expected_file_sha512:
        print(f"FAIL: File SHA-512 mismatch ({actual_file_sha512} != {expected_file_sha512})")
        sys.exit(1)

    doc = json.loads(raw_bytes.decode("utf-8"))
    subject = doc["credentialSubject"]
    proof = doc["proof"]

    splits = sorted(subject["splits"], key=lambda item: item["fileName"])
    computed_merkle = build_merkle_root([item["sha512"] for item in splits])
    if computed_merkle != subject["merkleRootSha512"]:
        print("FAIL: Merkle root mismatch")
        sys.exit(1)

    manifest_payload = "".join(
        f"{item['sha512']}  {item['fileName']}\n" for item in splits
    ).encode("utf-8")
    computed_manifest = hashlib.sha512(manifest_payload).hexdigest()
    if computed_manifest != subject["manifestSha512"]:
        print("FAIL: Manifest SHA-512 mismatch")
        sys.exit(1)

    unsigned_doc = {k: v for k, v in doc.items() if k != "proof"}
    canonical_unsigned = json.dumps(
        unsigned_doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    computed_payload_sha512 = hashlib.sha512(canonical_unsigned).digest()

    if computed_payload_sha512.hex() != proof["payloadSha512"]:
        print("FAIL: Canonical payload SHA-512 mismatch")
        sys.exit(1)

    public_key = ed25519.Ed25519PublicKey.from_public_bytes(
        bytes.fromhex(proof["publicKeyHex"])
    )
    signature = bytes.fromhex(proof["signatureHex"])

    try:
        public_key.verify(signature, computed_payload_sha512)
    except InvalidSignature:
        print("FAIL: Invalid Ed25519 signature")
        sys.exit(1)

    print("STATUS:        VERIFIED")
    print(f"CREDENTIAL_ID: {doc['id']}")
    print(f"PACKAGE:       {subject['packageName']} ({subject['versionName']})")
    print(f"FILE_SHA512:   {actual_file_sha512}")
    print(f"MERKLE_ROOT:   {computed_merkle}")
    print(f"PUBLIC_KEY:    {proof['publicKeyHex']}")


if __name__ == "__main__":
    main()

