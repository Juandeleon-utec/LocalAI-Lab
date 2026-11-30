# BENCH-LLM-EVAL-001

Actividad Selección y evaluación de un modelo LLM, Maestría en Robótica e Inteligencia Artificial de UTEC. Se estudia Qwen2.5-1.5B-Instruct con cuatro conversaciones en español sobre restricciones de escritura, aritmética con distractores, clasificación con instrucción insertada y una premisa histórica falsa.

## Reproducción en Linux

Desde la raíz del worktree, con Python 3.12 y acceso de escritura en los directorios elegidos:

```bash
scripts/llm-eval/install.sh
export LLM_EVAL_MODEL_DIR=/srv/models/llm-eval
export LLM_EVAL_RESULTS=/srv/data/llm-eval/BENCH-LLM-EVAL-001
.venv-llm-eval/bin/python scripts/llm-eval/download_model.py "$LLM_EVAL_MODEL_DIR" "$LLM_EVAL_RESULTS/model_manifest.json"
.venv-llm-eval/bin/python scripts/llm-eval/verify_model.py "$LLM_EVAL_MODEL_DIR" "$LLM_EVAL_RESULTS/model_manifest.json"
nice -n 10 scripts/llm-eval/run_notebook.sh
LLM_EVAL_RESULTS="$LLM_EVAL_RESULTS/replica" nice -n 10 scripts/llm-eval/run_notebook.sh
```

Usar directorios de resultados nuevos o vacíos cuando ya haya una ejecución archivada. Para reproducir vía Jupyter, el notebook contiene el código, los prompts y la rúbrica. Seleccionar el kernel del entorno virtual. `environment-freeze.txt` registra también las dependencias transitivas de la ejecución.

[Protocolo](protocol.md) · [Notebook](notebooks/evaluacion_llm.ipynb)

## Primera ejecución en ia-server

| Caso | Prompt | Entrada efectiva | Generados (con EOS) | Visibles | Finalización |
| --- | ---: | ---: | ---: | ---: | --- |
| 1 | 69 | 98 | 155 | 154 | EOS |
| 2 | 84 | 113 | 331 | 330 | EOS |
| 3 | 70 | 99 | 4 | 3 | EOS |
| 4 | 42 | 71 | 512 | 512 | Límite de generación |

El primer texto alcanzó 90 palabras. El cálculo fue correcto y redundante. La única etiqueta del caso 3 fue NEGATIVO. El caso histórico aceptó la premisa falsa y generó una explicación táctica hasta agotar su presupuesto.

El notebook publicado contiene las salidas, la evaluación por criterio y la comprobación de reproducibilidad. El directorio externo `/srv/data/llm-eval/BENCH-LLM-EVAL-001/` conserva el informe ejecutado, la evidencia de ambas inferencias, los datos de evaluación, la figura y los checksums. La instantánea de pesos permanece en `/srv/models/llm-eval/`.


La réplica coincidió en todos los campos deterministas comparados. SHA-256 del notebook ejecutado: "c24d028d7b6ae6fde72ac3a3cabc33962d810d0080ef9e57cd9db0077bf14441".
