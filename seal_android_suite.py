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

def deep_find(obj, keys):
    if isinstance(obj, dict):
        for k in keys:
            if k in obj and obj[k] is not None:
                return obj[k]
        for v in obj.values():
            found = deep_find(v, keys)
            if found is not None:
                return found
    elif isinstance(obj, list):
        for item in obj:
            found = deep_find(item, keys)
            if found is not None:
                return found
    return None

def main():
    docs = Path("docs")
    ledger_files = sorted(docs.glob("*_apk_ledger.jsonld"))
    if not ledger_files:
        raise FileNotFoundError("No docs/*_apk_ledger.jsonld files found.")

    packages = []
    for lf in ledger_files:
        raw_bytes = lf.read_bytes()
        doc = json.loads(raw_bytes.decode("utf-8"))
        subject = doc.get("credentialSubject", doc)

        pkg_id = deep_find(subject, ["identifier", "packageName", "civic:packageName", "package", "name"])
        if not pkg_id:
            raw_id = str(deep_find(doc, ["@id", "id"]) or lf.stem)
            pkg_id = raw_id.split(":")[-2] if ":" in raw_id and len(raw_id.split(":")) >= 2 else raw_id

        version = deep_find(subject, ["softwareVersion", "versionName", "civic:versionName", "version"]) or "unknown"
        version_code = deep_find(subject, ["civic:versionCode", "versionCode"])
        components = deep_find(subject, ["civic:components", "components", "hasPart", "artifacts", "files"]) or []
        total_bytes = deep_find(subject, ["civic:totalBytes", "totalBytes", "sizeBytes"])
        if total_bytes is None and isinstance(components, list):
            total_bytes = sum(c.get("bytes", c.get("size", 0)) for c in components if isinstance(c, dict))

        raw_root = deep_find(subject, [
            "civic:merkleRootSha512Raw", "merkleRootSha512Raw",
            "civic:merkleRootSha512", "merkleRootSha512", "merkleRoot"
        ])
        ascii_root = deep_find(subject, ["civic:merkleRootSha512Ascii", "merkleRootSha512Ascii"])

        if isinstance(components, list) and components:
            comp_hashes = [c["sha512"] for c in components if isinstance(c, dict) and "sha512" in c]
            if comp_hashes:
                if not raw_root:
                    raw_root = merkle_raw(comp_hashes)
                if not ascii_root:
                    ascii_root = merkle_ascii(comp_hashes)

        if not raw_root:
            raise KeyError(f"No Merkle root or component hashes found in {lf.name}. Subject keys: {list(subject.keys()) if isinstance(subject, dict) else type(subject)}")

        packages.append({
            "identifier": pkg_id,
            "softwareVersion": version,
            "versionCode": version_code,
            "ledgerFile": lf.name,
            "ledgerSha512": hashlib.sha512(raw_bytes).hexdigest(),
            "totalBytes": total_bytes or 0,
            "componentCount": len(components) if isinstance(components, list) else 0,
            "merkleRootSha512Raw": raw_root,
            "merkleRootSha512Ascii": ascii_root,
        })

    raw_leaves = [p["merkleRootSha512Raw"] for p in packages]
    ascii_leaves = [(p["merkleRootSha512Ascii"] or p["merkleRootSha512Raw"]) for p in packages]

    suite = {
        "@context": ["https://schema.org", {"civic": "https://civicadvocate.os"}],
        "@type": "SoftwareSourceCode",
        "@id": "urn:civicadvocate:os:android-suite-ledger",
        "name": "CivicAdvocate.OS Android Suite Super-Merkle Ledger",
        "civic:sealedAtUtc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "civic:packageCount": len(packages),
        "civic:totalSuiteBytes": sum(p["totalBytes"] for p in packages),
        "civic:superMerkleRootSha512Raw": merkle_raw(raw_leaves),
        "civic:superMerkleRootSha512Ascii": merkle_ascii(ascii_leaves) if len(ascii_leaves) == len(packages) else None,
        "civic:packages": packages,
    }

    out_path = docs / "android_suite_ledger.jsonld"
    payload = json.dumps(suite, indent=2) + "\n"
    out_path.write_text(payload, encoding="utf-8")

    file_digest = hashlib.sha512(payload.encode("utf-8")).hexdigest()
    sidecar_path = docs / "android_suite_ledger.jsonld.sha512"
    sidecar_path.write_text(f"{file_digest}  {out_path.name}\n", encoding="utf-8")

    print(f"SEALED SUITE: {out_path} ({len(packages)} packages)")
    for p in packages:
        print(f"  - {p['identifier']} ({p['softwareVersion']}): {p['merkleRootSha512Raw'][:24]}...")
    print(f"SUPER-MERKLE (RAW):   {suite['civic:superMerkleRootSha512Raw']}")
    print(f"SUPER-MERKLE (ASCII): {suite['civic:superMerkleRootSha512Ascii']}")
    print(f"FILE SHA-512:         {file_digest}")

if __name__ == "__main__":
    main()
