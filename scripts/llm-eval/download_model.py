"""Download and audit the original files in the pinned Qwen checkpoint."""
import hashlib
import json
import sys
from pathlib import Path

from huggingface_hub import HfApi, snapshot_download

REPO = "Qwen/Qwen2.5-1.5B-Instruct"
REVISION = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
FILES = (
    ".gitattributes", "LICENSE", "README.md", "config.json", "generation_config.json",
    "merges.txt", "model.safetensors", "tokenizer.json", "tokenizer_config.json", "vocab.json",
)


def download(directory, manifest_path):
    info = HfApi().model_info(REPO, revision=REVISION, files_metadata=True)
    if info.sha != REVISION:
        raise RuntimeError("Unexpected Hub revision")
    directory = Path(snapshot_download(REPO, revision=REVISION, local_dir=directory,
                                       allow_patterns=list(FILES)))
    remote = {entry.rfilename: entry for entry in info.siblings}
    files = {}
    for name in FILES:
        path = directory / name
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if path.stat().st_size != remote[name].size or (
            remote[name].lfs and digest != remote[name].lfs.sha256
        ):
            raise RuntimeError(f"Hub integrity mismatch: {name}")
        files[name] = {"sha256": digest, "bytes": path.stat().st_size}
    manifest = {"repository": REPO, "revision": info.sha, "gated": info.gated,
                "private": info.private, "files": files}
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    download(Path(sys.argv[1]), Path(sys.argv[2]))
