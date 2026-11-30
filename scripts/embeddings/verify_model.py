"""Verify the pinned model and extract only its static input word vectors."""

import json
import platform
from importlib.metadata import version

import torch
from transformers import AutoModel, AutoTokenizer

from download_model import DATA_DIR, FILES, MODEL_DIR, MODEL_ID, REVISION, sha256, write_json


def load_verified_inputs():
    manifest = json.loads((DATA_DIR / "model_manifest.json").read_text(encoding="utf-8"))
    if (manifest["model_id"], manifest["revision"]) != (MODEL_ID, REVISION):
        raise ValueError("Unexpected model or revision")
    if tuple(entry["name"] for entry in manifest["files"]) != FILES:
        raise ValueError("Unexpected files in the model manifest")
    for entry in manifest["files"]:
        path = MODEL_DIR / entry["name"]
        if path.stat().st_size != entry["bytes"] or sha256(path) != entry["sha256"]:
            raise ValueError(f"Model file failed integrity verification: {path.name}")

    model, loading = AutoModel.from_pretrained(
        MODEL_DIR,
        local_files_only=True,
        use_safetensors=True,
        dtype=torch.float32,
        output_loading_info=True,
    )
    model = model.to(device="cpu").eval()
    tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR, local_files_only=True, use_fast=True)
    if any(loading[key] for key in ("missing_keys", "mismatched_keys", "error_msgs")):
        raise ValueError(f"Model did not load completely: {loading}")
    parameters = tuple(model.parameters())
    if any(parameter.dtype != torch.float32 or parameter.device.type != "cpu" for parameter in parameters):
        raise ValueError("Expected FP32 CPU parameters")
    if any(not torch.isfinite(parameter.detach()).all().item() for parameter in parameters):
        raise ValueError("Model parameters contain NaN or infinity")

    weights = model.get_input_embeddings().weight.detach()
    rows, dimension = weights.shape
    vocab = tokenizer.get_vocab()
    if (
        len(tokenizer) != rows
        or tokenizer.vocab_size != rows
        or model.config.vocab_size != rows
        or sorted(vocab.values()) != list(range(rows))
        or dimension != model.config.dim
    ):
        raise ValueError("Tokenizer, configuration, and embedding matrix disagree")
    if any(tokenizer.convert_ids_to_tokens(token_id) != token for token, token_id in vocab.items()):
        raise ValueError("Tokenizer vocabulary ID round trip failed")

    report = {
        "model_id": MODEL_ID,
        "revision": REVISION,
        "model_class": type(model).__name__,
        "tokenizer_class": type(tokenizer).__name__,
        "parameter_count": sum(parameter.numel() for parameter in parameters),
        "vocabulary_size": rows,
        "embedding_dimension": dimension,
        "embedding_shape": list(weights.shape),
        "dtype": str(weights.dtype),
        "device": str(weights.device),
        "all_parameters_finite": True,
        "tokenizer_matrix_consistent": True,
        "local_files_only": True,
        "unused_checkpoint_keys": sorted(loading["unexpected_keys"]),
        "versions": {
            "python": platform.python_version(),
            **{package: version(package) for package in ("torch", "transformers", "huggingface-hub", "numpy", "tokenizers", "safetensors")},
        },
    }
    return tokenizer, weights, report


def main():
    _, _, report = load_verified_inputs()
    write_json(DATA_DIR / "model_validation.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
