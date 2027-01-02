#!/usr/bin/env python3
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

COMPONENTS = [
    {
        "name": "base.apk",
        "bytes": 96204420,
        "sha512": "a2f234878e2b212d8a8f660b40a768c4cd01890fbb012d6a076a2fe4b1a3aa32a4206e0d64ae7badf6af4703de508381675e65af24e14104217a05c13040dce4",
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
        "@id": "urn:android:package:com.google.android.apps.messaging:messages.android_20261203_04_RC03.phone_dynamic",
        "identifier": "com.google.android.apps.messaging",
        "softwareVersion": "messages.android_20261203_04_RC03.phone_dynamic",
        "civic:versionCode": 330909063,
        "civic:minSdk": 32,
        "civic:targetSdk": 37,
        "civic:systemStub": {
            "codePath": "/product/priv-app/Messages",
            "softwareVersion": "messages.android_20250225_00_RC03.phone_dynamic",
            "versionCode": 272158063,
            "minSdk": 26,
            "targetSdk": 35,
        },
        "civic:sealedAtUtc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "civic:totalBytes": sum(c["bytes"] for c in COMPONENTS),
        "civic:merkleRootSha512Raw": merkle_raw(hashes),
        "civic:merkleRootSha512Ascii": merkle_ascii(hashes),
        "civic:components": COMPONENTS,
    }

    ledger_path = Path("docs/messaging_apk_ledger.jsonld")
    payload = json.dumps(ledger, indent=2) + "\n"
    ledger_path.write_text(payload, encoding="utf-8")

    file_digest = hashlib.sha512(payload.encode("utf-8")).hexdigest()
    sidecar_path = Path("docs/messaging_apk_ledger.jsonld.sha512")
    sidecar_path.write_text(f"{file_digest}  {ledger_path.name}\n", encoding="utf-8")
    print(f"SEALED: {ledger_path} ({file_digest[:16]}...)")

if __name__ == "__main__":
    main()
