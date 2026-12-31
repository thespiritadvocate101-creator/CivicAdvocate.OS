#!/usr/bin/env python3
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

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
    docs = Path("docs")
    ledger_files = sorted(docs.glob("*_apk_ledger.jsonld"))
    if not ledger_files:
        raise FileNotFoundError("No docs/*_apk_ledger.jsonld files found.")

    packages = []
    for lf in ledger_files:
        raw_bytes = lf.read_bytes()
        doc = json.loads(raw_bytes.decode("utf-8"))
        packages.append({
            "identifier": doc["identifier"],
            "softwareVersion": doc["softwareVersion"],
            "versionCode": doc.get("civic:versionCode"),
            "ledgerFile": lf.name,
            "ledgerSha512": hashlib.sha512(raw_bytes).hexdigest(),
            "totalBytes": doc["civic:totalBytes"],
            "componentCount": len(doc["civic:components"]),
            "merkleRootSha512Raw": doc["civic:merkleRootSha512Raw"],
            "merkleRootSha512Ascii": doc["civic:merkleRootSha512Ascii"],
        })

    raw_leaves = [p["merkleRootSha512Raw"] for p in packages]
    ascii_leaves = [p["merkleRootSha512Ascii"] for p in packages]

    suite = {
        "@context": ["https://schema.org", {"civic": "https://civicadvocate.os"}],
        "@type": "SoftwareSourceCode",
        "@id": "urn:civicadvocate:os:android-suite-ledger",
        "name": "CivicAdvocate.OS Android Suite Super-Merkle Ledger",
        "civic:sealedAtUtc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "civic:packageCount": len(packages),
        "civic:totalSuiteBytes": sum(p["totalBytes"] for p in packages),
        "civic:superMerkleRootSha512Raw": merkle_raw(raw_leaves),
        "civic:superMerkleRootSha512Ascii": merkle_ascii(ascii_leaves),
        "civic:packages": packages,
    }

    out_path = docs / "android_suite_ledger.jsonld"
    payload = json.dumps(suite, indent=2) + "\n"
    out_path.write_text(payload, encoding="utf-8")

    file_digest = hashlib.sha512(payload.encode("utf-8")).hexdigest()
    sidecar_path = docs / "android_suite_ledger.jsonld.sha512"
    sidecar_path.write_text(f"{file_digest}  {out_path.name}\n", encoding="utf-8")

    print(f"SEALED SUITE: {out_path} ({len(packages)} packages)")
    print(f"SUPER-MERKLE (RAW):   {suite['civic:superMerkleRootSha512Raw']}")
    print(f"SUPER-MERKLE (ASCII): {suite['civic:superMerkleRootSha512Ascii']}")
    print(f"FILE SHA-512:         {file_digest}")

if __name__ == "__main__":
    main()
