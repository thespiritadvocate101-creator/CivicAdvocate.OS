#!/usr/bin/env python3
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

COMPONENTS = [
    {
        "name": "base.apk",
        "bytes": 130321789,
        "sha512": "9471050e618abc95419a2286a5e847f3a3092a29d65b0676b3764595c656c9b199ed887c2831017fd99a1a2f09ff2a6b047891792a294ff15d24c05badbdeae4",
    },
    {
        "name": "split_config.arm64_v8a.apk",
        "bytes": 39483486,
        "sha512": "ec78be428b016277236ad3ff4b67edfd63b8976b9f1978119bc36488662fac3612100bf3a610892019036d1fa266a02c3bb991159725c0a15017a4f2a99c83a2",
    },
    {
        "name": "split_config.xhdpi.apk",
        "bytes": 514074,
        "sha512": "c0230ca50039859db84391122567e14c17c68b789ff9a29d820ad09680814647e97b9da4a77c71295ed55a09e8ea70d7759e167c5ac1cc2b6b78a0e66fa1507a",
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
        "@id": "urn:android:package:com.enflick.android.TextNow:26.51.0.0",
        "identifier": "com.enflick.android.TextNow",
        "softwareVersion": "26.51.0.0",
        "civic:versionCode": 15840,
        "civic:minSdk": 32,
        "civic:targetSdk": 36,
        "civic:sealedAtUtc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "civic:totalBytes": sum(c["bytes"] for c in COMPONENTS),
        "civic:merkleRootSha512Raw": merkle_raw(hashes),
        "civic:merkleRootSha512Ascii": merkle_ascii(hashes),
        "civic:components": COMPONENTS,
    }

    ledger_path = Path("docs/textnow_apk_ledger.jsonld")
    payload = json.dumps(ledger, indent=2) + "\n"
    ledger_path.write_text(payload, encoding="utf-8")

    file_digest = hashlib.sha512(payload.encode("utf-8")).hexdigest()
    sidecar_path = Path("docs/textnow_apk_ledger.jsonld.sha512")
    sidecar_path.write_text(f"{file_digest}  {ledger_path.name}\n", encoding="utf-8")
    print(f"SEALED: {ledger_path} ({file_digest[:16]}...)")

if __name__ == "__main__":
    main()
