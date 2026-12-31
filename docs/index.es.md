# esTS-mcp

![esTS-mcp](img/ests-mcp.svg)

**esTS-mcp** es un servidor [MCP](https://modelcontextprotocol.io) para [esTS](https://sergeyshk.github.io/esTS/es/), una biblioteca de estadísticas de textos en español. Da a un agente LLM herramientas para medir un texto en lugar de juzgarlo a ojo: legibilidad, diversidad léxica, morfología, sintaxis, metro y rima, comparación de corpus; cada valor con la escala para interpretarlo y los límites de su aplicabilidad.

## Funcionalidad { #features }

<div class="grid cards" markdown>

-   :material-chart-box-outline:{ .lg .middle } __Estadísticas del texto__

    ---

    Once grupos de estadísticas de esTS: básicas, legibilidad con la etapa escolar y la edad del lector de España, diversidad léxica, morfología, fonoestadística, cohesión, estilo y lenguaje administrativo, complejidad léxica, verso, sintaxis, fórmulas de legibilidad de otros idiomas

    [:octicons-arrow-right-24: `analyze_text`](tools/analyze_text.md)

-   :material-text-search:{ .lg .middle } __Concordancia__

    ---

    Todas las apariciones de una palabra o de una expresión con su contexto, por la forma o por el lema

    [:octicons-arrow-right-24: `kwic`](tools/kwic.md)

-   :material-link-variant:{ .lg .middle } __Colocaciones__

    ---

    Expresiones fijas y la compañía de una palabra según ocho medidas de asociación

    [:octicons-arrow-right-24: `collocations`](tools/collocations.md)

-   :material-chart-scatter-plot:{ .lg .middle } __Dispersión de las palabras__

    ---

    Cuán uniformemente se reparten las palabras por el texto: las medidas de Gries y otras

    [:octicons-arrow-right-24: `dispersion`](tools/dispersion.md)

-   :material-key-variant:{ .lg .middle } __Palabras clave__

    ---

    Palabras más frecuentes en el texto que en los libros en español o que en otro texto

    [:octicons-arrow-right-24: `keyness`](tools/keyness.md)

-   :material-compare-horizontal:{ .lg .middle } __Comparación de corpus__

    ---

    En qué se diferencian dos corpus de textos por los rasgos de estilo: atribución de autoría, géneros, textos humanos y de modelos

    [:octicons-arrow-right-24: `compare_texts`](tools/compare_texts.md)

-   :material-chart-line:{ .lg .middle } __Gráficos del texto__

    ---

    La ley de Zipf, las longitudes de las oraciones, los lugares de las palabras, el ritmo del verso: una imagen con un resumen en cifras

    [:octicons-arrow-right-24: `visualize`](tools/visualize.md)

-   :material-bookshelf:{ .lg .middle } __Textos de los conjuntos de datos__

    ---

    Textos de referencia de los conjuntos de datos de esTS: prosa, poesía y teatro de los clásicos en español, sonetos del siglo XV a principios del XX

    [:octicons-arrow-right-24: `find_texts`](tools/find_texts.md)

-   :material-ruler:{ .lg .middle } __Recursos__

    ---

    Las escalas de legibilidad, el estado del diccionario y de los conjuntos de datos

    [:octicons-arrow-right-24: Recursos](resources.md#resources)

-   :material-message-text-outline:{ .lg .middle } __Prompts__

    ---

    Revisiones típicas: legibilidad, estilo administrativo, un poema, la comparación de dos textos

    [:octicons-arrow-right-24: Prompts](resources.md#prompts)

</div>

## Ejemplo { #example }

Ante la pregunta «¿para qué lector está escrito este texto?», el agente llama a `analyze_text` con el grupo `readability` y recibe no solo las cifras, sino también su interpretación y sus salvedades. El texto es la primera oración del Quijote:

=== "Llamada"

    ``` json
    {
      "name": "analyze_text",
      "arguments": {
        "text": "En un lugar de la Mancha, de cuyo nombre no quiero acordarme, no ha mucho tiempo que vivía un hidalgo de los de lanza en astillero, adarga antigua, rocín flaco y galgo corredor.",
        "groups": ["readability"],
        "descriptions": false
      }
    }
    ```

=== "Resultado"

    ``` json
    {
      "readability": {
        "consensus_grade": {"value": 8.0, "interpretation": "ESO (12-16 years)"},
        "flesch_reading_ease": {"value": 60.56, "interpretation": "normal"},
        "gutierrez_polini_index": {"value": 42.5},
        "crawford_grade": {"value": 4.881, "interpretation": "primary school, grades 4-6 (9-12 years)"},
        "mu_index": {"value": 80.78, "interpretation": "un poco fácil"},
        "sol_grade": {"value": 10.99, "interpretation": "bachillerato (16-18 years)"},
        "lix": {"value": 48.15, "interpretation": "texts of medium difficulty, magazine articles"},
        "rix": {"value": 5.0, "interpretation": "ESO (12-16 years)"},
        "reading_time": {"value": 0.1187}
      },
      "warnings": [
        "Sentences in the text: 1, fewer than 30. The readability formulas rest on the mean sentence length, SMOG and SOL on a sample of 30 sentences, Legibilidad µ on the variance of the word lengths: on a short text the values are unstable, the consensus grade included, it is a rough estimate"
      ]
    }
    ```

## Inicio rápido { #quickstart }

La conexión a Claude Code y la descarga del diccionario de frecuencias para el grupo `lexical` y `keyness`:

```bash
claude mcp add ests -- uvx ests-mcp
uvx ests-mcp download
```

La conexión a Claude Desktop, Cursor y otros clientes y los ajustes del servidor están en la página [Instalación](installation.md).
