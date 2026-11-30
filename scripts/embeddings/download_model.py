"""Download the exact upstream DistilBERT snapshot and hash its payload."""

import hashlib
import json
from pathlib import Path

from huggingface_hub import HfApi, snapshot_download


MODEL_ID = "distilbert/distilbert-base-uncased"
REVISION = "12040accade4e8a0f71eabdb258fecc2e7e948be"
SOURCE = f"https://huggingface.co/{MODEL_ID}"
MODEL_DIR = Path("/srv/models/embeddings/distilbert-base-uncased")
DATA_DIR = Path("/srv/data/embeddings/BENCH-EMBEDDINGS-001")
FILES = (
    "LICENSE",
    "config.json",
    "model.safetensors",
    "tokenizer.json",
    "tokenizer_config.json",
    "vocab.txt",
)


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path, data):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def main():
    info = HfApi().model_info(MODEL_ID, revision=REVISION, token=False)
    if info.sha != REVISION or not info.card_data or not info.card_data.license:
        raise RuntimeError("The requested Hub revision or license could not be verified")

    snapshot_download(
        MODEL_ID, revision=REVISION, allow_patterns=FILES, local_dir=MODEL_DIR, token=False
    )
    files = [
        {"name": name, "bytes": (MODEL_DIR / name).stat().st_size, "sha256": sha256(MODEL_DIR / name)}
        for name in FILES
    ]
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "SHA256SUMS.txt").write_text(
        "".join(f"{entry['sha256']}  {entry['name']}\n" for entry in files), encoding="utf-8"
    )
    write_json(
        DATA_DIR / "model_manifest.json",
        {
            "model_id": MODEL_ID,
            "revision": REVISION,
            "license": info.card_data.license,
            "source_url": SOURCE,
            "snapshot_url": f"{SOURCE}/tree/{REVISION}",
            "files": files,
        },
    )
    print(f"{MODEL_ID}@{REVISION} ({info.card_data.license})")


if __name__ == "__main__":
    main()
