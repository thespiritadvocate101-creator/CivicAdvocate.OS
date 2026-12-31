#!/usr/bin/env python3
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

def main():
    suite_path = Path("docs/android_suite_ledger.jsonld")
    suite_bytes = suite_path.read_bytes()
    suite_sha512 = hashlib.sha512(suite_bytes).hexdigest()
    suite_doc = json.loads(suite_bytes.decode("utf-8"))

    manifest_path = Path("earmark_routing_manifest.json")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}

    manifest["android_suite_ledger_binding"] = {
        "ledger_path": "docs/android_suite_ledger.jsonld",
        "ledger_sha512": suite_sha512,
        "super_merkle_root_sha512_raw": suite_doc["civic:superMerkleRootSha512Raw"],
        "package_count": suite_doc["civic:packageCount"],
        "total_suite_bytes": suite_doc["civic:totalSuiteBytes"],
        "packages": [
            {
                "identifier": p["identifier"],
                "softwareVersion": p["softwareVersion"],
                "merkleRootSha512Raw": p["merkleRootSha512Raw"],
            }
            for p in suite_doc["civic:packages"]
        ],
        "bound_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    payload = json.dumps(manifest, indent=2) + "\n"
    manifest_path.write_text(payload, encoding="utf-8")
    manifest_sha512 = hashlib.sha512(payload.encode("utf-8")).hexdigest()

    sidecar = Path("earmark_routing_manifest.json.sha512")
    if sidecar.exists():
        sidecar.write_text(f"{manifest_sha512}  earmark_routing_manifest.json\n", encoding="utf-8")

    print(f"BOUND: earmark_routing_manifest.json ({manifest_sha512[:16]}...)")
    print(f"SUITE SHA-512: {suite_sha512}")

if __name__ == "__main__":
    main()
