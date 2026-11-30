# BENCH-EMBEDDINGS-001

Actividad de la asignatura LLM de la Maestría en Robótica e Inteligencia Artificial de UTEC. El experimento estudia similitud coseno, analogías y pluralización con los embeddings estáticos de entrada de DistilBERT en inglés.

## Entorno

- Worktree en `~/LocalAI-Lab-embeddings`.
- Entorno de Python 3.12 en `.venv-embeddings/`, dentro del worktree.
- Modelo previsto en `/srv/models/embeddings/distilbert-base-uncased`.
- Datos de ejecución en `/srv/data/embeddings/BENCH-EMBEDDINGS-001`.

Desde el worktree, ejecuta `bash scripts/embeddings/install.sh` para preparar y verificar el entorno. Las versiones directas se declaran en `requirements.txt`. El instalador registra también las dependencias transitivas en el directorio de datos.

La descarga del modelo, el protocolo experimental y la ejecución del notebook corresponden a etapas posteriores.
