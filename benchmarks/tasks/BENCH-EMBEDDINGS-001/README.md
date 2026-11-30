# BENCH-EMBEDDINGS-001

Actividad de la asignatura LLM de la Maestría en Robótica e Inteligencia Artificial de UTEC. El experimento estudia similitud coseno, analogías y pluralización con los embeddings estáticos de entrada de DistilBERT en inglés.

## Entorno

- Worktree en `~/LocalAI-Lab-embeddings`.
- Entorno de Python 3.12 en `.venv-embeddings/`, dentro del worktree.
- Modelo previsto en `/srv/models/embeddings/distilbert-base-uncased`.
- Datos de ejecución en `/srv/data/embeddings/BENCH-EMBEDDINGS-001`.

Desde el worktree, ejecuta `bash scripts/embeddings/install.sh` para preparar y verificar el entorno. Las versiones directas se declaran en `requirements.txt`. El instalador registra también las dependencias transitivas en el directorio de datos.

## Descarga y validación

Desde el worktree de ia-server, con el entorno instalado:

```bash
python=.venv-embeddings/bin/python
"$python" scripts/embeddings/download_model.py
(
  cd /srv/models/embeddings/distilbert-base-uncased
  sha256sum -c /srv/data/embeddings/BENCH-EMBEDDINGS-001/SHA256SUMS.txt
)
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 "$python" scripts/embeddings/verify_model.py
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 "$python" scripts/embeddings/prepare_embeddings.py
```

El directorio de datos contiene el manifiesto, el informe de validación, el vocabulario con los motivos de exclusión, la auditoría de palabras y ambas matrices de candidatas. Consulta [el protocolo](protocol.md) para interpretar las filas y reproducir el filtro.
