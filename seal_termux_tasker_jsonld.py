#!/usr/bin/env python3
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path.home() / "CivicAdvocate.OS"
DOCS_DIR = REPO_ROOT / "docs"
LEDGER_PATH = DOCS_DIR / "termux_tasker_apk_ledger.jsonld"
SIDECAR_PATH = DOCS_DIR / "termux_tasker_apk_ledger.jsonld.sha512"

APK_PATH = "/data/app/~~KtVcvfmIwjSNsp1ZCnYiYw==/com.termux.tasker-OPL-TBMQB8kjLypjUdEkhg==/base.apk"
BYTE_SIZE = 7881150
EXPECTED_SHA512 = "89dbf6d8f4639fb96976161acb1f944cb72dbfaa4d865ede57ba20bddcc031497ad262daab7973ed5781c06b5925ef3c0fc351b8b5195d0a3b460a0de13d804b"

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
            "name": "base.apk",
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
        "@id": "urn:android:package:com.termux.tasker:0.9.0:1002",
        "name": "Termux:Tasker",
        "applicationCategory": "DeveloperApplication",
        "operatingSystem": "Android (minSdk 21, targetSdk 28)",
        "softwareVersion": "0.9.0",
        "civic:packageName": "com.termux.tasker",
        "civic:versionCode": 1002,
        "civic:minSdk": 21,
        "civic:targetSdk": 28,
        "civic:sharedUserId": "com.termux",
        "civic:appId": 10493,
        "civic:installerPackageName": "com.google.android.packageinstaller",
        "civic:signingCertificate": "db86cf3c",
        "civic:apkSigningVersion": 2,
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
