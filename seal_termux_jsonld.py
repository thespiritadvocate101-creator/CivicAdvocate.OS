#!/usr/bin/env python3
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

COMPONENTS = [
    {
        "name": "base.apk",
        "bytes": 1565879,
        "sha512": "c0e953b33ea938e0e574a4de9ac1f8fca51c83fd517ee1b962606f4c45c54329019b5d61c3ed7807dcf3d27dee21c79a4ca2300b4a04e4699f5297031c70fd53",
    },
]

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

def main():
    hashes = [c["sha512"] for c in COMPONENTS]
    ledger = {
        "@context": ["https://schema.org", {"civic": "https://civicadvocate.os"}],
        "@type": "SoftwareApplication",
        "@id": "urn:android:package:com.termux:googleplay.2026.10.09",
        "identifier": "com.termux",
        "softwareVersion": "googleplay.2026.10.09",
        "civic:versionCode": 142,
        "civic:minSdk": 32,
        "civic:targetSdk": 37,
        "civic:sealedAtUtc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "civic:totalBytes": sum(c["bytes"] for c in COMPONENTS),
        "civic:merkleRootSha512Raw": merkle_raw(hashes),
        "civic:merkleRootSha512Ascii": merkle_ascii(hashes),
        "civic:components": COMPONENTS,
    }

    ledger_path = Path("docs/termux_apk_ledger.jsonld")
    payload = json.dumps(ledger, indent=2) + "\n"
    ledger_path.write_text(payload, encoding="utf-8")

    file_digest = hashlib.sha512(payload.encode("utf-8")).hexdigest()
    sidecar_path = Path("docs/termux_apk_ledger.jsonld.sha512")
    sidecar_path.write_text(f"{file_digest}  {ledger_path.name}\n", encoding="utf-8")
    print(f"SEALED: {ledger_path} ({file_digest[:16]}...)")

if __name__ == "__main__":
    main()
