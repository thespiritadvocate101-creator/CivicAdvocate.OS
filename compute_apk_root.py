#!/usr/bin/env python3
import hashlib
import os
import subprocess


def get_split_hashes(package_name: str) -> list[tuple[str, str]]:
    raw_paths = subprocess.check_output(
        ["adb", "shell", "pm", "path", package_name],
        text=True,
    ).splitlines()
    apk_paths = [line.split(":", 1)[1].strip() for line in raw_paths if ":" in line]

    entries: list[tuple[str, str]] = []
    for path in apk_paths:
        digest_out = subprocess.check_output(
            ["adb", "shell", "sha512sum", path],
            text=True,
        ).strip()
        digest_hex = digest_out.split()[0]
        entries.append((os.path.basename(path), digest_hex))

    return sorted(entries, key=lambda item: item[0])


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


def main() -> None:
    package = "com.google.android.apps.bard"
    sorted_splits = get_split_hashes(package)
    merkle_root = build_merkle_root([h for _, h in sorted_splits])
    manifest_payload = "".join(f"{h}  {name}\n" for name, h in sorted_splits).encode("utf-8")
    manifest_hash = hashlib.sha512(manifest_payload).hexdigest()

    print(f"PACKAGE:       {package}")
    print(f"SPLIT_COUNT:   {len(sorted_splits)}")
    print(f"MERKLE_ROOT:   {merkle_root}")
    print(f"MANIFEST_HASH: {manifest_hash}")


if __name__ == "__main__":
    main()

