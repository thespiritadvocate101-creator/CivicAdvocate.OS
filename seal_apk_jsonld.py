#!/usr/bin/env python3
import base64
from datetime import datetime, timezone
import hashlib
import json
import os
import subprocess
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519


def get_package_metadata(package_name: str) -> dict[str, str]:
    dump = subprocess.check_output(
        ["adb", "shell", "dumpsys", "package", package_name],
        text=True,
    )
    version_name = "unknown"
    version_code = "unknown"
    for line in dump.splitlines():
        stripped = line.strip()
        if stripped.startswith("versionName="):
            version_name = stripped.split("=", 1)[1]
        elif stripped.startswith("versionCode="):
            version_code = stripped.split("=", 1)[1].split()[0]
        if version_name != "unknown" and version_code != "unknown":
            break
    return {"versionName": version_name, "versionCode": version_code}


def get_split_hashes(package_name: str) -> list[dict[str, str]]:
    raw_paths = subprocess.check_output(
        ["adb", "shell", "pm", "path", package_name],
        text=True,
    ).splitlines()
    apk_paths = [
        line.split(":", 1)[1].strip() for line in raw_paths if ":" in line
    ]

    entries: list[dict[str, str]] = []
    for path in apk_paths:
        digest_out = subprocess.check_output(
            ["adb", "shell", "sha512sum", path],
            text=True,
        ).strip()
        digest_hex = digest_out.split()[0]
        entries.append({"fileName": os.path.basename(path), "sha512": digest_hex})

    return sorted(entries, key=lambda item: item["fileName"])


def build_merkle_root(hex_hashes: list[str]) -> str:
    if not hex_hashes:
        return hashlib.sha512(b"EMPTY_BLOCK").hexdigest()
    level = [bytes.fromhex(h) for h in hex_hashes]
    while len(level) > 1:
        if len(level) % 2 != 0:
            level.append(level[-1])
        level = [
            hashlib.sha512(level[i] + level[i + 1]).digest()
            for i in range(0, len(level), 2)
        ]
    return level[0].hex()


def load_or_create_key(key_path: str) -> ed25519.Ed25519PrivateKey:
    if os.path.exists(key_path):
        with open(key_path, "rb") as f:
            return serialization.load_pem_private_key(f.read(), password=None)
    private_key = ed25519.Ed25519PrivateKey.generate()
    pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    with open(key_path, "wb") as f:
        f.write(pem)
    os.chmod(key_path, 0o600)
    return private_key


def main() -> None:
    base_dir = os.path.expanduser("~/CivicAdvocate.OS")
    docs_dir = os.path.join(base_dir, "docs")
    os.makedirs(docs_dir, exist_ok=True)

    package = "com.google.android.apps.bard"
    meta = get_package_metadata(package)
    splits = get_split_hashes(package)

    merkle_root = build_merkle_root([item["sha512"] for item in splits])
    manifest_payload = "".join(
        f"{item['sha512']}  {item['fileName']}\n" for item in splits
    ).encode("utf-8")
    manifest_hash = hashlib.sha512(manifest_payload).hexdigest()

    issued_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    key_path = os.path.join(base_dir, "ed25519_private.pem")
    private_key = load_or_create_key(key_path)
    public_key_bytes = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    public_key_hex = public_key_bytes.hex()

    credential = {
        "@context": [
            "https://w3.org",
            {
                "civic": "urn:did:civicadvocate:os:vocab#",
                "packageName": "civic:packageName",
                "versionName": "civic:versionName",
                "versionCode": "civic:versionCode",
                "splitCount": "civic:splitCount",
                "merkleRootSha512": "civic:merkleRootSha512",
                "manifestSha512": "civic:manifestSha512",
                "splits": "civic:splits",
                "fileName": "civic:fileName",
                "sha512": "civic:sha512",
            },
        ],
        "id": f"urn:uuid:civicadvocate-apk-audit-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}",
        "type": ["VerifiableCredential", "ApkIntegrityAuditCredential"],
        "issuer": "urn:did:civicadvocate:os:core",
        "issuanceDate": issued_at,
        "credentialSubject": {
            "id": f"android:package:{package}",
            "packageName": package,
            "versionName": meta["versionName"],
            "versionCode": meta["versionCode"],
            "splitCount": len(splits),
            "merkleRootSha512": merkle_root,
            "manifestSha512": manifest_hash,
            "splits": splits,
        },
    }

    canonical_unsigned = json.dumps(
        credential, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    payload_digest = hashlib.sha512(canonical_unsigned).digest()
    signature_bytes = private_key.sign(payload_digest)

    credential["proof"] = {
        "type": "Ed25519Signature2020",
        "created": issued_at,
        "verificationMethod": f"urn:did:civicadvocate:os:core#ed25519-{public_key_hex[:16]}",
        "proofPurpose": "assertionMethod",
        "payloadSha512": payload_digest.hex(),
        "publicKeyHex": public_key_hex,
        "signatureHex": signature_bytes.hex(),
        "jws": base64.urlsafe_b64encode(signature_bytes).rstrip(b"=").decode("ascii"),
    }

    out_jsonld = os.path.join(docs_dir, "bard_apk_ledger.jsonld")
    out_sidecar = f"{out_jsonld}.sha512"

    final_bytes = (
        json.dumps(credential, indent=2, ensure_ascii=False) + "\n"
    ).encode("utf-8")
    with open(out_jsonld, "wb") as f:
        f.write(final_bytes)

    file_sha512 = hashlib.sha512(final_bytes).hexdigest()
    with open(out_sidecar, "w", encoding="utf-8") as f:
        f.write(f"{file_sha512}  bard_apk_ledger.jsonld\n")

    print(f"JSONLD_PATH:   {out_jsonld}")
    print(f"SIDECAR_PATH:  {out_sidecar}")
    print(f"FILE_SHA512:   {file_sha512}")
    print(f"MERKLE_ROOT:   {merkle_root}")
    print(f"ED25519_SIG:   {signature_bytes.hex()}")


if __name__ == "__main__":
    main()

