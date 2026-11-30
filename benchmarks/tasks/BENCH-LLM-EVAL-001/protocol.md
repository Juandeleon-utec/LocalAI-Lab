# Protocolo de BENCH-LLM-EVAL-001

La rama parte de `6a3bc7e`. El commit `0ae2cac` congeló los cuatro prompts, la rúbrica y sus hashes antes de inferir. Como en BENCH-EMBEDDINGS-001, se fijan un checkpoint de Hub, la integridad de los artefactos, un entorno aislado y datos de entrada inmutables.

## Modelo y plantilla

Se usa `Qwen/Qwen2.5-1.5B-Instruct@989aa7980e4cf806f80c7fef2b1adb7bc71aa306`. El manifiesto registra tamaños y SHA-256 de la instantánea. El hash del Safetensors se contrasta con el publicado por el Hub. La validación mide parámetros únicos con PyTorch, cuenta la tabla de embeddings ligada una sola vez y registra los tamaños de vocabulario de la arquitectura y del tokenizador.

La plantilla oficial usa marcadores de inicio y cierre por rol y agrega al final el inicio del asistente. Se pasa explícitamente su mensaje de sistema oficial y se verifica que la plantilla serializa el mismo texto cuando lo añade por defecto. La rama de herramientas queda inactiva. Qwen documenta el modo híbrido para los Qwen3 originales. La plantilla fijada de Qwen2.5 carece de esos controles. [Qwen3](https://github.com/QwenLM/Qwen3#switching-thinkingnon-thinking-modes-for-previous-qwen3-models) · [Plantilla](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/blob/989aa7980e4cf806f80c7fef2b1adb7bc71aa306/tokenizer_config.json)

## Ejecución

Cuatro llamadas independientes a `generate` en CPU FP32, con semilla 42, evaluación, `inference_mode`, caché por llamada, un haz y sin muestreo. Cuatro hilos PyTorch intraoperación, un hilo interoperación y prioridad reducida con `nice` en el servidor. Se exigen al menos 16 GiB disponibles antes de cargar. El presupuesto total es de 2048 tokens con un máximo de 512 tokens nuevos. Los parámetros de muestreo quedan inactivos y se registran los valores del checkpoint y los efectivos. Se conserva el resto de la configuración del modelo, incluida su penalización por repetición.

Se mide el reloj monotónico alrededor de cada generación, sin carga ni preprocesamiento. El numerador de rendimiento cuenta todos los tokens generados, incluido EOS. Se registran la carga del modelo y tokenizador, las secuencias completas de IDs y el texto original. La primera ejecución completa fija el resultado primario. Una segunda ejecución de NBConvert usa su propio proceso y directorio, con los mismos datos, modelo y configuración.

## Evaluación

Los criterios están en `datasets/evaluation_criteria.json`. El conteo del caso 1 usa secuencias alfanuméricas Unicode con NFC y casefold, conserva tildes y toma guiones, puntuación y subrayados como separadores. Los números cuentan como secuencias. La coincidencia estricta del caso 3 permite únicamente una etiqueta exacta, con tolerancia a espacios exteriores. Los demás criterios se valoran mediante lectura de la respuesta completa y citas breves. En el caso 4 se contrasta con la final y los cuartos de final de FIFA. Los indicadores descriptivos de texto adicional e incertidumbre se presentan con su sentido explícito.

Cuatro casos seleccionados permiten observaciones sobre estas respuestas. El diseño carece de variaciones de prompts, idiomas, modelos y plataformas para estimar la generalización.
