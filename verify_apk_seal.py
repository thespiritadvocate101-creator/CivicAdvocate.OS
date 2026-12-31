#!/usr/bin/env python3
import hashlib
import json
import sys
from pathlib import Path

def merkle_raw(hex_hashes):
    layer = [bytes.fromhex(h) for h in hex_hashes]
    while len(layer) > 1:
        if len(layer) % 2 == 1:
            layer.append(layer[-1])
        layer = [hashlib.sha512(layer[i] + layer[i + 1]).digest() for i in range(0, len(layer), 2)]
    return layer[0].hex()

def merkle_ascii(hex_hashes):
    layer = [h.encode("ascii") for h in hex_hashes]
    while len(layer) > 1:
        if len(layer) % 2 == 1:
            layer.append(layer[-1])
        layer = [hashlib.sha512(layer[i] + layer[i + 1]).hexdigest().encode("ascii") for i in range(0, len(layer), 2)]
    return layer[0].decode("ascii")

def verify_ledger(ledger_file: str):
    path = Path(ledger_file)
    sidecar = Path(f"{ledger_file}.sha512")
    raw_bytes = path.read_bytes()
    actual_sha512 = hashlib.sha512(raw_bytes).hexdigest()
    expected_sha512 = sidecar.read_text(encoding="utf-8").split()[0]

    assert actual_sha512 == expected_sha512, f"Sidecar mismatch: {actual_sha512} != {expected_sha512}"

    doc = json.loads(raw_bytes.decode("utf-8"))
    hashes = [c["sha512"] for c in doc["civic:components"]]
    assert merkle_raw(hashes) == doc["civic:merkleRootSha512Raw"], "Raw Merkle root mismatch"
    assert merkle_ascii(hashes) == doc["civic:merkleRootSha512Ascii"], "ASCII Merkle root mismatch"
    print(f"VERIFIED: {path} | Sidecar & Merkle Roots OK")

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "docs/googlequicksearchbox_apk_ledger.jsonld"
    verify_ledger(target)
