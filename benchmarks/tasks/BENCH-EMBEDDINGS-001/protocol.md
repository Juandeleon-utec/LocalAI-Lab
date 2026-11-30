# Protocolo de BENCH-EMBEDDINGS-001

## Modelo y revisión

Usar `distilbert/distilbert-base-uncased` en la revisión `12040accade4e8a0f71eabdb258fecc2e7e948be`, con licencia Apache 2.0. Descargar los pesos originales Safetensors, la licencia, `config.json`, `tokenizer.json`, `tokenizer_config.json` y `vocab.txt`. Registrar tamaño y SHA-256 de cada archivo. [Instantánea en Hugging Face](https://huggingface.co/distilbert/distilbert-base-uncased/tree/12040accade4e8a0f71eabdb258fecc2e7e948be)

Verificar integridad y cargar la arquitectura base con `AutoModel` y el tokenizador con `AutoTokenizer` usando `local_files_only=True`. Trabajar en CPU con FP32. La representación de cada token es la fila de `model.get_input_embeddings().weight`. El análisis usa esa tabla estática de entrada y prescinde de las posiciones, las capas contextuales y las operaciones de pooling.

## Universo de candidatas

Recorrer todos los identificadores en orden ascendente. Aplicar el primer motivo de exclusión que corresponda y registrarlo en `vocabulary.csv`.

1. Excluir los identificadores marcados como especiales por el tokenizador.
2. Excluir continuaciones WordPiece que empiezan por `##`.
3. Exigir la coincidencia completa con `[a-z]+`. La regla excluye dígitos, puntuación, símbolos, caracteres no ASCII y cualquier otro carácter fuera del rango.
4. Tokenizar la forma aislada con `add_special_tokens=False`. Exigir un único identificador y comprobar que coincide con el identificador y el token originales.

Estas reglas determinan la elegibilidad técnica. El universo puede contener nombres propios, abreviaturas y secuencias que un diccionario de inglés no considere palabras.

`embedding_row` indica la fila de la candidata en ambas matrices FP32. `embeddings.npy` conserva los vectores de entrada y `embeddings_normalized.npy` contiene los mismos vectores divididos por su norma L2. El producto escalar entre vectores de norma unitaria será la similitud coseno.

## Auditoría preliminar

Auditar las 30 formas inglesas de la lista original en el orden recibido, sin añadir tokens especiales. Registrar palabra, tokens, identificadores, cantidad, validez y motivo de exclusión en `tokenization_audit.csv`. Si una palabra se divide en varios tokens, conservar la segmentación completa como evidencia. La admisión depende únicamente de la tokenización y del filtro del vocabulario.

## Diseño experimental congelado

El commit `7027ab5` fijó los cuatro conjuntos de `datasets/` y sus SHA-256 antes de calcular similitudes. La auditoría vuelve a verificar todas las formas y conserva los descartes por caso. El notebook comprueba además el hash de los 21.745 identificadores, serializados como enteros de 32 bits en orden ascendente con el byte menos significativo primero.

En los tres tests se calcula la aritmética en los vectores originales y se normaliza la consulta antes de puntuar. El ranking ordena por coseno descendente e ID de token ascendente. En vecinos se excluye la consulta. En analogías se excluyen las tres entradas tanto para la consulta transformada como para la referencia. En pluralización se excluye solo el singular. Las direcciones promedio de Leave-One-Out excluyen el par evaluado, y la comparación directa usa los casos evaluables por los tres métodos. Para la consistencia de direcciones se considera cada pareja no ordenada de diferencias una sola vez.
