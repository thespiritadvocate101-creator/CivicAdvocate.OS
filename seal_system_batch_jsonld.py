#!/usr/bin/env python3
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

BATCH = [
    {
        "out": "systemui_apk_ledger.jsonld",
        "identifier": "com.android.systemui",
        "softwareVersion": "15",
        "versionCode": 35,
        "minSdk": 35,
        "targetSdk": 35,
        "codePath": "/system_ext/priv-app/SystemUI",
        "components": [
            {
                "name": "SystemUI.apk",
                "bytes": 53884746,
                "sha512": "09db036f987573d8827dc901ebbf7fd54dd2e6fe64591d1e3762533cf1f85a1e5d0bc9e291a72b983b589152fb18bd676af0e2fb45bbfb01e5b89ec4a8b77ff6",
            }
        ],
    },
    {
        "out": "settings_apk_ledger.jsonld",
        "identifier": "com.android.settings",
        "softwareVersion": "15",
        "versionCode": 35,
        "minSdk": 35,
        "targetSdk": 35,
        "codePath": "/system_ext/priv-app/SettingsMoto",
        "components": [
            {
                "name": "SettingsMoto.apk",
                "bytes": 110615670,
                "sha512": "b2e9fa8c9865045c8ac81e10f86a95d1c829d9db8982023d01c4d947ed33cd66288ac6a5ed2450514ddd780a1897124c8ec5e242ad7de275212ee142c8b6f2be",
            }
        ],
    },
    {
        "out": "securityhub_apk_ledger.jsonld",
        "identifier": "com.motorola.securityhub",
        "softwareVersion": "05.0.0.035",
        "versionCode": 500035,
        "minSdk": 33,
        "targetSdk": 35,
        "codePath": "/system_ext/priv-app/MotoSecurityHub",
        "components": [
            {
                "name": "MotoSecurityHub.apk",
                "bytes": 17095399,
                "sha512": "a6790b5c4734d55b02f2767ddc99b05746d101a0034f1111530491f88a66e085749f5d756e5a46125e84f48c0adacd1d96eaabcdcd1b5e525019186d6a2a9bfd",
            }
        ],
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
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for pkg in BATCH:
        comps = pkg["components"]
        hashes = [c["sha512"] for c in comps]
        ledger = {
            "@context": ["https://schema.org", {"civic": "https://civicadvocate.os"}],
            "@type": "SoftwareApplication",
            "@id": f"urn:android:package:{pkg['identifier']}:{pkg['softwareVersion']}",
            "identifier": pkg["identifier"],
            "softwareVersion": pkg["softwareVersion"],
            "civic:versionCode": pkg["versionCode"],
            "civic:minSdk": pkg["minSdk"],
            "civic:targetSdk": pkg["targetSdk"],
            "civic:codePath": pkg["codePath"],
            "civic:sealedAtUtc": now_utc,
            "civic:totalBytes": sum(c["bytes"] for c in comps),
            "civic:merkleRootSha512Raw": merkle_raw(hashes),
            "civic:merkleRootSha512Ascii": merkle_ascii(hashes),
            "civic:components": comps,
        }
        ledger_path = Path("docs") / pkg["out"]
        payload = json.dumps(ledger, indent=2) + "\n"
        ledger_path.write_text(payload, encoding="utf-8")

        file_digest = hashlib.sha512(payload.encode("utf-8")).hexdigest()
        sidecar_path = Path("docs") / f"{pkg['out']}.sha512"
        sidecar_path.write_text(f"{file_digest}  {ledger_path.name}\n", encoding="utf-8")
        print(f"SEALED: {ledger_path} ({file_digest[:16]}...)")

if __name__ == "__main__":
    main()
