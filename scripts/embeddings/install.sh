#!/usr/bin/env bash
set -euo pipefail

worktree=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
venv="$worktree/.venv-embeddings"
task="$worktree/benchmarks/tasks/BENCH-EMBEDDINGS-001"
data_dir=/srv/data/embeddings/BENCH-EMBEDDINGS-001
model_dir=/srv/models/embeddings/distilbert-base-uncased

mkdir -p -- "$data_dir" "$model_dir"
python3 -m venv "$venv"
python="$venv/bin/python"
"$python" -m pip --disable-pip-version-check install -r "$task/requirements.txt"
"$python" -m pip check
"$python" -m ipykernel install --sys-prefix --name bench-embeddings-001 --display-name "Python (BENCH-EMBEDDINGS-001)"
"$python" "$worktree/scripts/embeddings/verify_environment.py"
"$python" -m pip freeze --all | LC_ALL=C sort > "$data_dir/environment-freeze.txt"
