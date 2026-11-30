#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
venv="$root/.venv-llm-eval"
python3 -m venv "$venv"
"$venv/bin/python" -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.7.1+cpu
"$venv/bin/python" -m pip install -r "$root/benchmarks/tasks/BENCH-LLM-EVAL-001/requirements.txt"
