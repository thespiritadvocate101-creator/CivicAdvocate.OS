#!/usr/bin/env python3
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

BATCH = [
    {
        "out": "youtube_apk_ledger.jsonld",
        "identifier": "com.google.android.youtube",
        "softwareVersion": "21.51.370",
        "versionCode": 1561325216,
        "minSdk": 32,
        "targetSdk": 37,
        "systemStubPath": "/product/app/YouTube",
        "components": [
            {
                "name": "base.apk",
                "bytes": 68300617,
                "sha512": "977dd2baed7b65e9e1413068f92380cb750a36601aafd7422b6e30f6b6866ded88cf29c17456ef389d4ff13a7ef9d33f99a86acddef8f3a6cbf86281b04b9a4b",
            },
            {
                "name": "split_config.arm64_v8a.apk",
                "bytes": 78007388,
                "sha512": "279ef37cd8b97da02490e33acc2edce72ff4954df96ac740fd359a4ded158f44ed27ad04989f78935523b4c2541dec20f70693c6cff97ff5abb86dd049e3090a",
            },
            {
                "name": "split_config.az.apk",
                "bytes": 303314,
                "sha512": "1feabdd8c3dfe3739ad63083c44da2ce79d7d679b2d6c853206a597cb766fd68852229c0977cc77e08b3697c7f8c8334dc13030b1cd876c6db54484c18ab7116",
            },
            {
                "name": "split_config.en.apk",
                "bytes": 356562,
                "sha512": "54723287d196879a5b9059d484dc8c7f3277e6998e2c7a64a81e42686f2b5b85f32463d4aa20c6561bfc9c4c033e2e68f9362b8bbc2f94117c8f502dacbddbb7",
            },
            {
                "name": "split_config.xhdpi.apk",
                "bytes": 2240259,
                "sha512": "e2deb622780f5768792b626d2f3317f90e2e492d5544d1235006a9f1b168d0056f316ee07078c175e117ce2309382d150304e98a72249adc3e709d895ed71068",
            },
        ],
    },
    {
        "out": "gmail_apk_ledger.jsonld",
        "identifier": "com.google.android.gm",
        "softwareVersion": "2026.12.07.1044564123.Release",
        "versionCode": 66261326,
        "minSdk": 32,
        "targetSdk": 37,
        "systemStubPath": "/product/app/Gmail2",
        "components": [
            {
                "name": "base.apk",
                "bytes": 89537276,
                "sha512": "f2902d823fedd22316e6e07e0a7632cc10a2cfe8fffc7626333ab5c2ca1d0052e736e61ae9886f220e9d65f1bae1f2d9c421cb2094138bbbf883576b4163276f",
            },
            {
                "name": "split_config.arm64_v8a.apk",
                "bytes": 41288602,
                "sha512": "2e92691ecfdf8a9deffd9902bdf7c66201e5e6b0779974d1147e8f45e573adaa93c4e0790a79cc60b1f5c2625b12a301c541fc48ca2900d1e874c858ef1f5be1",
            },
            {
                "name": "split_config.az.apk",
                "bytes": 1351890,
                "sha512": "65fe3d4912cf0031a738b29d9e92d38c6be5bdbaf5a8deeba9b8a192f6c851c568d25c05dffc18df8b234bdc2ea793523a7b5146c7419d07724a13a6a32ec2cf",
            },
            {
                "name": "split_config.en.apk",
                "bytes": 1437906,
                "sha512": "5616d072612ac21fb1ee986484819eb9e9b26d52f67ee124b5e1e3ceb6117e4730844d38be5dda4900be99fb627637a5f4dbeca1fef32d08df95c1053899f959",
            },
            {
                "name": "split_config.xhdpi.apk",
                "bytes": 1263611,
                "sha512": "27575138c5a052e8eab65d07d1a6eaceac152fd0182df76787f36481818e886cb87daa27fb5ec1d9a1fa9c8f34a197a149b2eeb906f65608e02a4e022b33e261",
            },
        ],
    },
    {
        "out": "maps_apk_ledger.jsonld",
        "identifier": "com.google.android.apps.maps",
        "softwareVersion": "26.50.01.1037654286",
        "versionCode": 1068929364,
        "minSdk": 32,
        "targetSdk": 37,
        "systemStubPath": "/product/app/Maps",
        "components": [
            {
                "name": "base.apk",
                "bytes": 76011472,
                "sha512": "aa8b2bb0e165131ce20547f22d8511ea90277df07a2d489845124015aa07d0074511a19d13472b782d43a27cd6c512652d6e4521fea410f83941e8cd5a328c80",
            },
            {
                "name": "split_config.arm64_v8a.apk",
                "bytes": 44369504,
                "sha512": "ffc51d4d01c0086ec9a9085c8cd9d58acf59c98af0d3ad452ffdab354797e2888e2df81ff6f8d758cfbe9b6a1d9f91b7d7837494bf4ad6c083f4e323dbd33047",
            },
            {
                "name": "split_config.az.apk",
                "bytes": 958674,
                "sha512": "9c07c89dde4f8a74fd52d9b6f0145293fccd65caa0611ead12f6e14a22ad188e3a1e92d44f26834b0e315c30035d465eb529366c5b420940d7dd8f592d0271cf",
            },
            {
                "name": "split_config.en.apk",
                "bytes": 1319122,
                "sha512": "cc2d543349b60d6267e570e30fe203892f0d4c684cc4acc68e92dab55344b4375d469284780bd6f6f94359bc2fa367b1f99a516765af71a0cd9e251524922c22",
            },
            {
                "name": "split_config.xhdpi.apk",
                "bytes": 1040886,
                "sha512": "090c42992843d4fe1280827559805a08754192efd778348b7fba222e81ca943c06ab65933b4b5393a2bfd440124d63289869bcf01d7d0ab78534c5829c21d31f",
            },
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
            "civic:systemStubPath": pkg["systemStubPath"],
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
