#!/usr/bin/env python3
import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

TARGETS = [
    ("com.android.chrome", "chrome_apk_ledger.jsonld"),
    ("com.google.android.webview", "webview_apk_ledger.jsonld"),
]

def adb(*args):
    res = subprocess.run(["adb", *args], capture_output=True, text=True, check=True)
    return res.stdout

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

def audit_package(pkg: str, out_name: str):
    paths = [
        line.replace("package:", "").strip()
        for line in adb("shell", "pm", "path", pkg).splitlines()
        if line.startswith("package:")
    ]
    if not paths:
        print(f"SKIP: {pkg} not installed on device")
        return False

    components = []
    for p in paths:
        sha_out = adb("shell", "sha512sum", p).strip().split()[0]
        size_out = int(adb("shell", "stat", "-c", "%s", p).strip())
        components.append({
            "name": Path(p).name,
            "bytes": size_out,
            "sha512": sha_out,
        })

    dump = adb("shell", "dumpsys", "package", pkg)
    v_name = re.search(r"versionName=([^\s]+)", dump)
    v_code = re.search(r"versionCode=(\d+)", dump)
    min_sdk = re.search(r"minSdk=(\d+)", dump)
    target_sdk = re.search(r"targetSdk=(\d+)", dump)
    first_inst = re.search(r"firstInstallTime=([^\n\r]+)", dump)
    last_upd = re.search(r"lastUpdateTime=([^\n\r]+)", dump)
    sig_block = re.search(r"signatures=PackageSignatures\{[^\}]+\}", dump)

    hashes = [c["sha512"] for c in components]
    version_str = v_name.group(1) if v_name else "unknown"

    ledger = {
        "@context": ["https://schema.org", {"civic": "https://civicadvocate.os"}],
        "@type": "SoftwareApplication",
        "@id": f"urn:android:package:{pkg}:{version_str}",
        "identifier": pkg,
        "softwareVersion": version_str,
        "civic:versionCode": int(v_code.group(1)) if v_code else None,
        "civic:minSdk": int(min_sdk.group(1)) if min_sdk else None,
        "civic:targetSdk": int(target_sdk.group(1)) if target_sdk else None,
        "civic:firstInstallTime": first_inst.group(1).strip() if first_inst else None,
        "civic:lastUpdateTime": last_upd.group(1).strip() if last_upd else None,
        "civic:packageSignatures": sig_block.group(0) if sig_block else None,
        "civic:sealedAtUtc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "civic:totalBytes": sum(c["bytes"] for c in components),
        "civic:merkleRootSha512Raw": merkle_raw(hashes),
        "civic:merkleRootSha512Ascii": merkle_ascii(hashes),
        "civic:components": components,
    }

    docs = Path("docs")
    out_path = docs / out_name
    payload = json.dumps(ledger, indent=2) + "\n"
    out_path.write_text(payload, encoding="utf-8")

    file_digest = hashlib.sha512(payload.encode("utf-8")).hexdigest()
    sidecar = docs / f"{out_name}.sha512"
    sidecar.write_text(f"{file_digest}  {out_name}\n", encoding="utf-8")
    print(f"SEALED: {pkg} ({version_str}) | {len(components)} APKs | {ledger['civic:totalBytes']} bytes | {file_digest[:16]}...")
    return True

def main():
    for pkg, out_name in TARGETS:
        audit_package(pkg, out_name)

if __name__ == "__main__":
    main()
