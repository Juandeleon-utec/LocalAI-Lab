"""Verify the downloaded files against their recorded hashes."""
import hashlib
import json
import sys
from pathlib import Path

from download_model import FILES, REPO, REVISION


def verify(directory, manifest_path):
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if (manifest["repository"], manifest["revision"]) != (REPO, REVISION):
        raise RuntimeError("Model identity mismatch")
    if set(manifest["files"]) != set(FILES):
        raise RuntimeError("Unexpected manifest file set")
    for name, entry in manifest["files"].items():
        path = directory / name
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest != entry["sha256"] or path.stat().st_size != entry["bytes"]:
            raise RuntimeError(f"Integrity mismatch: {name}")
    print(f"Verified {len(FILES)} files for {REPO}@{REVISION}")


if __name__ == "__main__":
    verify(Path(sys.argv[1]), Path(sys.argv[2]))
