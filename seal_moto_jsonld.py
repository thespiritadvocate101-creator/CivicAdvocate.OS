#!/usr/bin/env python3
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path.home() / "CivicAdvocate.OS"
DOCS_DIR = REPO_ROOT / "docs"
LEDGER_PATH = DOCS_DIR / "moto_apk_ledger.jsonld"
SIDECAR_PATH = DOCS_DIR / "moto_apk_ledger.jsonld.sha512"

APK_PATH = "/product/priv-app/MotoAppUIRefresh/MotoAppUIRefresh.apk"
BYTE_SIZE = 83174698
EXPECTED_SHA512 = "2930b75f844c3affd16ff92a8324bd0505a2a11a03491881d9ec921a80f96847aca501f0de15caf19baf6d23f1f47d0c8392c4b85fcdf28f7b850e611e963383"

def merkle_raw(hex_hashes: list[str]) -> str:
    layer = [bytes.fromhex(h) for h in hex_hashes]
    while len(layer) > 1:
        if len(layer) % 2 == 1:
            layer.append(layer[-1])
        layer = [hashlib.sha512(layer[i] + layer[i + 1]).digest() for i in range(0, len(layer), 2)]
    return layer[0].hex()

def merkle_ascii(hex_hashes: list[str]) -> str:
    layer = [h.encode("ascii") for h in hex_hashes]
    while len(layer) > 1:
        if len(layer) % 2 == 1:
            layer.append(layer[-1])
        layer = [hashlib.sha512(layer[i] + layer[i + 1]).hexdigest().encode("ascii") for i in range(0, len(layer), 2)]
    return layer[0].decode("ascii")

def main() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    sealed_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    components = [
        {
            "name": "MotoAppUIRefresh.apk",
            "split": "base",
            "codePath": APK_PATH,
            "bytes": BYTE_SIZE,
            "sha512": EXPECTED_SHA512
        }
    ]
    hashes = [c["sha512"] for c in components]

    ledger = {
        "@context": [
            "https://schema.org",
            {
                "civic": "https://civicadvocate.os"
            }
        ],
        "@type": "SoftwareApplication",
        "@id": "urn:android:package:com.motorola.moto:9.0.710.10:340971010",
        "name": "Moto",
        "applicationCategory": "SystemApplication",
        "operatingSystem": "Android 15 (SDK 35)",
        "softwareVersion": "9.0.710.10",
        "civic:packageName": "com.motorola.moto",
        "civic:versionCode": 340971010,
        "civic:minSdk": 34,
        "civic:targetSdk": 35,
        "civic:appId": 10253,
        "civic:signingCertificate": "909cb538",
        "civic:pastSigningCertificates": ["fc5bde53"],
        "civic:apkSigningVersion": 3,
        "civic:sealedAtUtc": sealed_at,
        "civic:totalBytes": BYTE_SIZE,
        "civic:merkleRootSha512Raw": merkle_raw(hashes),
        "civic:merkleRootSha512Ascii": merkle_ascii(hashes),
        "civic:components": components
    }

    serialized = json.dumps(ledger, indent=2) + "\n"
    LEDGER_PATH.write_text(serialized, encoding="utf-8")

    ledger_hash = hashlib.sha512(serialized.encode("utf-8")).hexdigest()
    SIDECAR_PATH.write_text(f"{ledger_hash}  {LEDGER_PATH.name}\n", encoding="utf-8")

    print(f"Sealed:       {LEDGER_PATH}")
    print(f"Bytes:        {BYTE_SIZE}")
    print(f"Merkle Raw:   {ledger['civic:merkleRootSha512Raw']}")
    print(f"Ledger SHA:   {ledger_hash}")

if __name__ == "__main__":
    main()
