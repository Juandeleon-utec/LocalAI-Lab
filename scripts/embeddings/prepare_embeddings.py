"""Build the shared candidate universe and audit the supplied words."""

import csv
import json
import re
from collections import Counter

import numpy as np

from download_model import DATA_DIR, write_json
from verify_model import load_verified_inputs


AUDIT_WORDS = (
    "cat cats dog dogs book books box boxes bus buses city cities baby babies child "
    "children mouse mice happy joyful sad keyboard king queen man woman france paris italy rome"
).split()
ASCII_WORD = re.compile(r"[a-z]+")


def exclusion_reason(token, token_id, special_ids, tokenizer):
    if token_id in special_ids:
        return "special_token"
    if token.startswith("##"):
        return "wordpiece_fragment"
    if not ASCII_WORD.fullmatch(token):
        return "outside_ascii_lowercase_letters"
    ids = tokenizer.encode(token, add_special_tokens=False)
    if len(ids) != 1:
        return "multiple_tokens" if ids else "no_tokens"
    if ids != [token_id] or tokenizer.convert_ids_to_tokens(ids) != [token]:
        return "token_id_mismatch"
    return ""


def main():
    tokenizer, weights, report = load_verified_inputs()
    special_ids = set(tokenizer.all_special_ids)
    reasons = Counter()
    candidate_rows = {}
    with (DATA_DIR / "vocabulary.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["token_id", "token", "valid", "exclusion_reason", "embedding_row"])
        for token_id in range(report["vocabulary_size"]):
            token = tokenizer.convert_ids_to_tokens(token_id)
            reason = exclusion_reason(token, token_id, special_ids, tokenizer)
            if reason:
                row = ""
                reasons[reason] += 1
            else:
                row = len(candidate_rows)
                candidate_rows[token_id] = row
            writer.writerow([token_id, token, not reason, reason, row])

    with (DATA_DIR / "tokenization_audit.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["word", "tokens", "token_ids", "token_count", "valid", "exclusion_reason"])
        for word in AUDIT_WORDS:
            ids = tokenizer.encode(word, add_special_tokens=False)
            tokens = tokenizer.convert_ids_to_tokens(ids)
            if len(ids) != 1:
                reason = "multiple_tokens" if ids else "no_tokens"
            elif tokens != [word] or ids[0] not in candidate_rows:
                reason = exclusion_reason(tokens[0], ids[0], special_ids, tokenizer) or "token_id_mismatch"
            else:
                reason = ""
            writer.writerow([word, json.dumps(tokens), json.dumps(ids), len(ids), not reason, reason])

    vectors = weights[list(candidate_rows)].numpy()
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    if np.any(norms <= 0) or not np.isfinite(norms).all():
        raise ValueError("The candidate matrix contains an invalid L2 norm")
    normalized = vectors / norms
    max_norm_error = float(np.abs(np.linalg.norm(normalized, axis=1) - 1).max())
    if normalized.dtype != np.float32 or max_norm_error > 1e-6:
        raise ValueError("FP32 L2 normalization did not meet tolerance")
    np.save(DATA_DIR / "embeddings.npy", vectors, allow_pickle=False)
    np.save(DATA_DIR / "embeddings_normalized.npy", normalized, allow_pickle=False)
    report["candidates"] = {
        "initial_tokens": report["vocabulary_size"],
        "valid": len(candidate_rows),
        "excluded": sum(reasons.values()),
        "exclusions_by_reason": dict(sorted(reasons.items())),
        "matrix_shape": list(vectors.shape),
        "matrix_dtype": str(vectors.dtype),
        "maximum_l2_norm_error": max_norm_error,
    }
    write_json(DATA_DIR / "model_validation.json", report)
    print(json.dumps(report["candidates"], indent=2))


if __name__ == "__main__":
    main()
