# esTS

The plugin gives Claude the tools of the MCP server [esTS-mcp](https://github.com/SergeyShk/esTS-mcp) for measuring a Spanish text instead of judging it by eye: readability with the school stage and the age of the reader, the administrative style, the meter, rhyme and strophes of a poem, lexical diversity, morphology, syntax, keywords, concordance, collocations, comparison of texts by style, charts of a text and a search for reference texts in the esTS datasets. The skill `ests` tells Claude which tool to call for a task and how to read the response, and holds ready reviews: readability, the administrative style, a poem, a comparison of two texts.

## What the plugin runs

- The MCP server `ests` by the command `uvx ests-mcp` at the version pinned in `.mcp.json`. It needs [uv](https://docs.astral.sh/uv/getting-started/installation/): on the first start it downloads the package `ests-mcp` and its dependencies from PyPI.
- The server runs in Claude Code and in Cowork on the user's computer. In the claude.ai chat and Claude Desktop the plugin gives only the skill, and in Claude Desktop the server is connected by the bundle or by hand, as the [documentation](https://sergeyshk.github.io/esTS-mcp/installation/#clients) describes.
- The server computes the statistics locally and sends the texts nowhere.
- The group `lexical` and `keyness` without a reference need the frequency dictionary, and the search of texts `find_texts` needs the datasets. They are downloaded from GitHub by the command `uvx ests-mcp download` (a dataset - `uvx ests-mcp download <dataset>`), only when the user runs it.

## Installation in Claude Code

```
/plugin marketplace add SergeyShk/esTS-mcp
/plugin install ests@ests-mcp
```

Documentation: https://sergeyshk.github.io/esTS-mcp/. MIT license.

## En español

El plugin da a Claude las herramientas del servidor [esTS-mcp](https://github.com/SergeyShk/esTS-mcp) para medir un texto en español en lugar de juzgarlo a ojo: legibilidad con la etapa escolar y la edad del lector, lenguaje administrativo, métrica, rima y estrofas de un poema, diversidad léxica, morfología, sintaxis, palabras clave, concordancias, colocaciones, comparación de textos por estilo, gráficos de un texto y búsqueda de textos de referencia en los conjuntos de datos de esTS. La skill `ests` indica a Claude qué herramienta llamar para cada tarea y cómo leer la respuesta.

El plugin ejecuta el servidor con `uvx ests-mcp` en la versión fijada en `.mcp.json`; en el primer arranque uv descarga el paquete y sus dependencias de PyPI. El servidor funciona en Claude Code y en Cowork en el ordenador del usuario; en el chat de claude.ai y en Claude Desktop el plugin da solo la skill, y en Claude Desktop el servidor se conecta con el bundle o a mano, como describe la [documentación](https://sergeyshk.github.io/esTS-mcp/es/installation/#clients). El servidor calcula todo localmente y no envía los textos a ninguna parte. El diccionario de frecuencias y los conjuntos de datos se descargan de GitHub solo cuando el usuario ejecuta `uvx ests-mcp download`.
