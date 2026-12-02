<p align="center">
  <img src="https://raw.githubusercontent.com/SergeyShk/esTS-mcp/master/docs/img/ests-mcp.png" alt="esTS-mcp" width="480">
</p>

<h1 align="center">esTS-mcp</h1>

<p align="center">
  <b>Servidor MCP para <a href="https://github.com/SergeyShk/esTS">esTS</a></b> - estadísticas de textos en español como herramientas para agentes LLM
</p>

<p align="center">
  <a href="https://sergeyshk.github.io/esTS-mcp/es/">Documentación</a> ·
  <a href="https://github.com/SergeyShk/esTS-mcp/blob/master/README.md">English</a>
</p>

<p align="center">
  <a href="https://github.com/SergeyShk/esTS-mcp/blob/master/LICENSE.txt"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="Licencia"></a>
</p>

---

**esTS-mcp** da a un agente LLM las herramientas de la biblioteca [esTS](https://github.com/SergeyShk/esTS) para medir un texto en español en lugar de juzgarlo a ojo: la legibilidad con la etapa escolar y la edad del lector de España, la diversidad léxica, la morfología, la sintaxis, el metro y la rima, las palabras clave, las colocaciones, la comparación de corpus, los gráficos. Cada valor llega con una descripción, una interpretación según una escala si la hay, y advertencias cuando el valor es inestable o carece de sentido para el texto.

* **[`analyze_text`](https://sergeyshk.github.io/esTS-mcp/es/tools/analyze_text/)** - estadísticas de un texto por grupos: básicas, legibilidad con la etapa escolar y la edad del lector, diversidad léxica, morfología, fonoestadística, cohesión, estilo y lenguaje administrativo, complejidad léxica, verso, sintaxis, fórmulas de legibilidad de otros idiomas
* **[`kwic`](https://sergeyshk.github.io/esTS-mcp/es/tools/kwic/)** - apariciones de una palabra o una frase con su contexto
* **[`collocations`](https://sergeyshk.github.io/esTS-mcp/es/tools/collocations/)** - expresiones fijas y la compañía de una palabra
* **[`dispersion`](https://sergeyshk.github.io/esTS-mcp/es/tools/dispersion/)** - con qué regularidad se reparten las palabras por un texto
* **[`keyness`](https://sergeyshk.github.io/esTS-mcp/es/tools/keyness/)** - palabras clave frente a los libros en español o a otro texto
* **[`compare_texts`](https://sergeyshk.github.io/esTS-mcp/es/tools/compare_texts/)** - en qué se diferencian dos corpus de textos por los rasgos de estilo
* **[`visualize`](https://sergeyshk.github.io/esTS-mcp/es/tools/visualize/)** - un gráfico de un texto como imagen: la ley de Zipf, las longitudes de las oraciones, los lugares de las palabras, el ritmo de un verso
* **[`find_texts`](https://sergeyshk.github.io/esTS-mcp/es/tools/find_texts/)** - textos de referencia de los conjuntos de datos de esTS: la prosa de los clásicos de España y de América Latina, los sonetos de DISCO
* **[Recursos y prompts](https://sergeyshk.github.io/esTS-mcp/es/resources/)** - las escalas de legibilidad, análisis listos: legibilidad, lenguaje administrativo, un poema, la comparación de dos textos

## Instalación

El servidor se ejecuta con `uvx` de [uv](https://docs.astral.sh/uv/getting-started/installation/), que descarga el paquete y Python por sí mismo. La conexión a Claude Code:

```bash
claude mcp add ests -- uvx ests-mcp
```

El grupo `lexical` y `keyness` frente a la lengua necesitan el diccionario de frecuencias, que descarga un solo comando:

```bash
uvx ests-mcp download
```

Los conjuntos de datos de esTS para `find_texts` se descargan con el mismo comando por su nombre: `uvx ests-mcp download spanish_sonnets` (4 MB en disco) o `spanish_literature` (64 MB).

El plugin de Claude Code instala el servidor junto con la [skill](https://sergeyshk.github.io/esTS-mcp/es/installation/#skill) que indica al agente cómo usarlo:

```
/plugin marketplace add SergeyShk/esTS-mcp
/plugin install ests@ests-mcp
```

La conexión a Claude Desktop, Cursor y otros clientes, el servidor por HTTP y la imagen de Docker, los ajustes - en la [documentación](https://sergeyshk.github.io/esTS-mcp/es/installation/).

## Licencia

[MIT](https://github.com/SergeyShk/esTS-mcp/blob/master/LICENSE.txt). Los datos que descarga `ests-mcp download` se distribuyen en los términos de sus autores: el diccionario de frecuencias de [Google Books Ngram](https://storage.googleapis.com/books/ngrams/books/datasetsv3.html) (CC BY 3.0), los sonetos de [DISCO](https://github.com/pruizf/disco) (CC BY 4.0), las obras del [Proyecto Gutenberg](https://www.gutenberg.org) (dominio público).
