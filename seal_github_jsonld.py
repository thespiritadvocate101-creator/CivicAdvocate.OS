#!/usr/bin/env python3
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

COMPONENTS = [
    {
        "name": "base.apk",
        "bytes": 41356012,
        "sha512": "8f80e30eeffbe3a6b75e6ab674f8ff6c56772ae5c0fb3665a3a56fe423529c642df945707ea30647205fa3fd74129f0356b84ca7e2cd9962f1c91bfbe3ade4c0",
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
        "@id": "urn:android:package:com.github.android:1.231.0",
        "identifier": "com.github.android",
        "softwareVersion": "1.231.0",
        "civic:versionCode": 10282,
        "civic:minSdk": 26,
        "civic:targetSdk": 36,
        "civic:sealedAtUtc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "civic:totalBytes": sum(c["bytes"] for c in COMPONENTS),
        "civic:merkleRootSha512Raw": merkle_raw(hashes),
        "civic:merkleRootSha512Ascii": merkle_ascii(hashes),
        "civic:components": COMPONENTS,
    }

    ledger_path = Path("docs/github_apk_ledger.jsonld")
    payload = json.dumps(ledger, indent=2) + "\n"
    ledger_path.write_text(payload, encoding="utf-8")

    file_digest = hashlib.sha512(payload.encode("utf-8")).hexdigest()
    sidecar_path = Path("docs/github_apk_ledger.jsonld.sha512")
    sidecar_path.write_text(f"{file_digest}  {ledger_path.name}\n", encoding="utf-8")
    print(f"SEALED: {ledger_path} ({file_digest[:16]}...)")

if __name__ == "__main__":
    main()
