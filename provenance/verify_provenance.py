#!/usr/bin/env python3
"""Verify a file against a Clio Provenance Manifest.

Usage:
    python3 verify_provenance.py <manifest.json> <file>
    python3 verify_provenance.py --check-manifest <manifest.json>

Exit codes: 0 = MATCH (or manifest self-hash OK), 1 = MISMATCH / manifest
self-hash FAIL, 2 = file not listed in the manifest / usage error.

A MATCH means the file is byte-identical to the version recorded in the
manifest. A MISMATCH means the file was changed, is a different version, or
is not the recorded file at all. Nothing here proves anything about a file
that is not listed in the manifest.
"""

import hashlib
import json
import os
import sys


def sha256_file(path, chunk=1024 * 1024):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def check_manifest(manifest):
    """Recompute the manifest's own top-level sha256."""
    expected = manifest.get("manifest_sha256")
    if not expected:
        return False, "manifest has no manifest_sha256 field"
    body = {k: v for k, v in manifest.items()
            if k not in ("manifest_sha256", "manifest_sha256_method")}
    actual = hashlib.sha256(canonical(body).encode("utf-8")).hexdigest()
    return actual == expected, actual


def main():
    args = sys.argv[1:]
    if len(args) == 2 and args[0] == "--check-manifest":
        with open(args[1], encoding="utf-8") as f:
            manifest = json.load(f)
        ok, actual = check_manifest(manifest)
        if ok:
            print(f"MANIFEST OK: self-hash matches ({actual[:16]}...)")
            return 0
        print(f"MANIFEST FAIL: self-hash mismatch (computed {actual[:16]}..., "
              f"recorded {str(manifest.get('manifest_sha256'))[:16]}...)")
        return 1

    if len(args) != 2:
        print(__doc__)
        return 2

    manifest_path, file_path = args
    with open(manifest_path, encoding="utf-8") as f:
        manifest = json.load(f)

    if not os.path.exists(file_path):
        print(f"ERROR: file not found: {file_path}")
        return 2

    actual = sha256_file(file_path)
    base = os.path.basename(file_path)

    candidates = list(manifest.get("artifacts", [])) + \
        list(manifest.get("artifacts_public", [])) + \
        list(manifest.get("artifacts_private", [])) + \
        list(manifest.get("family_private", {}).get("artifacts", []))
    entry = next((a for a in candidates if a["name"] == base), None)
    if entry is None:
        # also try matching by recorded relative path
        entry = next((a for a in candidates
                      if a.get("path") and os.path.basename(a["path"]) == base), None)

    if entry is None:
        print(f"NOT IN MANIFEST: {base} is not listed in {manifest_path}")
        print(f"  sha256 of the file as given: {actual}")
        return 2

    if entry["sha256"] == actual:
        print(f"MATCH: {entry['name']} is byte-identical to the recorded version")
        print(f"  sha256: {actual}")
        print(f"  role: {entry['role']}")
        print(f"  manifest: {manifest.get('author')} / "
              f"{manifest.get('generated_at_utc')} / status {manifest.get('status')}")
        return 0

    print(f"MISMATCH: {entry['name']} does NOT match the manifest")
    print(f"  expected: {entry['sha256']}")
    print(f"  actual:   {actual}")
    print("  The file was changed, is a different version, or is not the recorded file.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
