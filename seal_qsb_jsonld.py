#!/usr/bin/env python3
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

COMPONENTS = [
    {
        "name": "base.apk",
        "bytes": 289114828,
        "sha512": "0e4d659edf833de9655ecbd65723552ef9527ca9d51c6ea2b8e23bdbeb979d24ca40670bf866ab905f45208abb713abcfd0631283d9f15f818e65205fdc1d1ff",
    },
    {
        "name": "split_config.xhdpi.apk",
        "bytes": 796041,
        "sha512": "a94362d3677f9c909f20d6dad68c4986a17e87eadb82a4530a58a07f0f5efdd9b80bf728d3d236ff5f844d6cadc18e66d9a0a67f313dc4b9e6ee973105dd191f",
    },
    {
        "name": "split_lens_ondevice_engine_feature_module.apk",
        "bytes": 20959551,
        "sha512": "01fd3c1f34ba0b66ef5e3d0145e0de0e2a6323eb314fd03eaf3fb8df396450acbb5df403bc25b50aa4f779e5f17484d27fe7f77cdc75c9a59123bea5800ce0d8",
    },
    {
        "name": "split_lens_ondevice_engine_play_ml_module.apk",
        "bytes": 72651857,
        "sha512": "10725c49f295396c3a86cfe8239a53926b244945dfbb4e412ffac70bb7115aea6bd9bcbd5c4261c39be8d44acfb65789675e7c50b112555bdfe7477544085d6c",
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
        "@id": "urn:android:package:com.google.android.googlequicksearchbox:17.88.13.ve.arm64",
        "identifier": "com.google.android.googlequicksearchbox",
        "softwareVersion": "17.88.13.ve.arm64",
        "civic:versionCode": 301859392,
        "civic:minSdk": 32,
        "civic:targetSdk": 37,
        "civic:firstInstallTime": "2025-08-23T12:19:53",
        "civic:lastUpdateTime": "2026-12-30T01:30:45",
        "civic:systemStub": {
            "softwareVersion": "16.2.40.ve.arm64",
            "versionCode": 301459242,
            "minSdk": 28,
            "targetSdk": 35,
        },
        "civic:signingLineage": {
            "schemeVersion": 3,
            "activeSignature": "98deb0ca",
            "pastSignatures": ["e3ca78d8", "98deb0ca"],
        },
        "civic:sealedAtUtc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "civic:totalBytes": sum(c["bytes"] for c in COMPONENTS),
        "civic:merkleRootSha512Raw": merkle_raw(hashes),
        "civic:merkleRootSha512Ascii": merkle_ascii(hashes),
        "civic:components": COMPONENTS,
    }

    ledger_path = Path("docs/googlequicksearchbox_apk_ledger.jsonld")
    payload = json.dumps(ledger, indent=2) + "\n"
    ledger_path.write_text(payload, encoding="utf-8")

    file_digest = hashlib.sha512(payload.encode("utf-8")).hexdigest()
    sidecar_path = Path("docs/googlequicksearchbox_apk_ledger.jsonld.sha512")
    sidecar_path.write_text(f"{file_digest}  {ledger_path.name}\n", encoding="utf-8")
    print(f"SEALED: {ledger_path} ({file_digest[:16]}...)")

if __name__ == "__main__":
    main()
