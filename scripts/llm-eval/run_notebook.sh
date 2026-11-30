#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
venv="$root/.venv-llm-eval"
task="$root/benchmarks/tasks/BENCH-LLM-EVAL-001"
export LLM_EVAL_MODEL_DIR="${LLM_EVAL_MODEL_DIR:-/srv/models/llm-eval}"
export LLM_EVAL_RESULTS="${LLM_EVAL_RESULTS:-/srv/data/llm-eval/BENCH-LLM-EVAL-001}"
export PATH="$venv/bin:$PATH"
mkdir -p "$LLM_EVAL_RESULTS"
(cd "$task/datasets" && sha256sum -c SHA256SUMS.txt)
"$venv/bin/jupyter" nbconvert --to notebook --execute   --ExecutePreprocessor.kernel_name=python3 --ExecutePreprocessor.timeout=7200   --output-dir="$LLM_EVAL_RESULTS" --output="${LLM_EVAL_NOTEBOOK:-evaluacion_llm_ejecutado.ipynb}"   "$task/notebooks/evaluacion_llm.ipynb"
