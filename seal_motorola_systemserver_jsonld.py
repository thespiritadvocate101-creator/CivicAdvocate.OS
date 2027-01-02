#!/usr/bin/env python3
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path.home() / "CivicAdvocate.OS"
DOCS_DIR = REPO_ROOT / "docs"
LEDGER_PATH = DOCS_DIR / "motorola_systemserver_apk_ledger.jsonld"
SIDECAR_PATH = DOCS_DIR / "motorola_systemserver_apk_ledger.jsonld.sha512"

APK_PATH = "/system/priv-app/MotoSystemServer/MotoSystemServer.apk"
EXPECTED_SHA512 = "e7ea70ba28ae54bb5c9b9d25d572b037baca76fbaacc4abee22efb56b4b2b0ebf74270f1c2396738dfadde79a19ff4a16c721475d19cd285151c50335735695b"

def get_apk_size() -> int:
    cmd = ["adb", "-s", "localhost:41421", "shell", "stat", "-c", "%s", APK_PATH]
    res = subprocess.check_output(cmd, text=True).strip()
    return int(res)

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
    byte_size = get_apk_size()
    sealed_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    components = [
        {
            "name": "MotoSystemServer.apk",
            "split": "base",
            "codePath": APK_PATH,
            "bytes": byte_size,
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
        "@id": "urn:android:package:com.motorola.systemserver:15:35",
        "name": "Motorola System Server",
        "applicationCategory": "SystemApplication",
        "operatingSystem": "Android 15 (SDK 35)",
        "softwareVersion": "15",
        "civic:packageName": "com.motorola.systemserver",
        "civic:versionCode": 35,
        "civic:minSdk": 35,
        "civic:targetSdk": 35,
        "civic:sharedUserId": "moto.uid.system",
        "civic:appId": 10153,
        "civic:signingCertificate": "fc5bde53",
        "civic:apkSigningVersion": 3,
        "civic:grantedPermissions": [
            "com.motorola.permission.BIND_EXPERIENCE",
            "android.permission.QUERY_ALL_PACKAGES"
        ],
        "civic:sealedAtUtc": sealed_at,
        "civic:totalBytes": byte_size,
        "civic:merkleRootSha512Raw": merkle_raw(hashes),
        "civic:merkleRootSha512Ascii": merkle_ascii(hashes),
        "civic:components": components
    }

    serialized = json.dumps(ledger, indent=2) + "\n"
    LEDGER_PATH.write_text(serialized, encoding="utf-8")

    ledger_hash = hashlib.sha512(serialized.encode("utf-8")).hexdigest()
    SIDECAR_PATH.write_text(f"{ledger_hash}  {LEDGER_PATH.name}\n", encoding="utf-8")

    print(f"Sealed:       {LEDGER_PATH}")
    print(f"Bytes:        {byte_size}")
    print(f"Merkle Raw:   {ledger['civic:merkleRootSha512Raw']}")
    print(f"Merkle ASCII: {ledger['civic:merkleRootSha512Ascii']}")
    print(f"Ledger SHA:   {ledger_hash}")

if __name__ == "__main__":
    main()
