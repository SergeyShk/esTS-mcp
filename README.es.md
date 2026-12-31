<p align="center">
  <img src="https://raw.githubusercontent.com/SergeyShk/esTS-mcp/master/docs/img/ests-mcp.png" alt="esTS-mcp" width="480">
</p>

<h1 align="center">esTS-mcp</h1>

<p align="center">
  <b>Servidor MCP para <a href="https://github.com/SergeyShk/esTS">esTS</a></b> - estadísticas de textos en español como herramientas para agentes LLM
</p>

<p align="center">
  <a href="https://sergeyshk.github.io/esTS-mcp/es/">Documentación</a> ·
  <a href="https://pypi.org/project/ests-mcp/">PyPI</a> ·
  <a href="https://github.com/SergeyShk/esTS-mcp/blob/master/README.md">English</a>
</p>

<p align="center">
  <a href="https://pypi.org/project/ests-mcp/"><img src="https://img.shields.io/pypi/v/ests-mcp?logo=pypi&logoColor=FFE873" alt="Versión"></a>
  <a href="https://pypi.org/project/ests-mcp/"><img src="https://img.shields.io/pypi/pyversions/ests-mcp.svg?logo=python&logoColor=FFE873" alt="Versiones de Python"></a>
  <a href="https://github.com/SergeyShk/esTS-mcp/actions/workflows/ci.yml"><img src="https://github.com/SergeyShk/esTS-mcp/actions/workflows/ci.yml/badge.svg" alt="Compilación"></a>
  <a href="https://github.com/astral-sh/ruff"><img src="https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json" alt="Ruff"></a>
  <a href="https://github.com/SergeyShk/esTS-mcp/blob/master/LICENSE.txt"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="Licencia"></a>
  <a href="https://glama.ai/mcp/servers/SergeyShk/esTS-mcp"><img src="https://glama.ai/mcp/servers/SergeyShk/esTS-mcp/badges/score.svg" alt="Puntuación de Glama"></a>
</p>

---

**esTS-mcp** da a un agente LLM las herramientas de la biblioteca [esTS](https://github.com/SergeyShk/esTS) para medir un texto en español en lugar de juzgarlo a ojo. Cada valor llega con una descripción, una interpretación según una escala si la hay, y advertencias cuando el valor es inestable o carece de sentido para el texto. El servidor responde en inglés.

* **[`analyze_text`](https://sergeyshk.github.io/esTS-mcp/es/tools/analyze_text/)** - estadísticas de un texto por grupos: básicas, legibilidad con la etapa escolar y la edad del lector, diversidad léxica, morfología, fonoestadística, cohesión, estilo y lenguaje administrativo, complejidad léxica, verso, sintaxis, fórmulas de legibilidad de otros idiomas
* **[`kwic`](https://sergeyshk.github.io/esTS-mcp/es/tools/kwic/)** - apariciones de una palabra o una frase con su contexto
* **[`collocations`](https://sergeyshk.github.io/esTS-mcp/es/tools/collocations/)** - expresiones fijas y la compañía de una palabra
* **[`dispersion`](https://sergeyshk.github.io/esTS-mcp/es/tools/dispersion/)** - con qué regularidad se reparten las palabras por un texto
* **[`keyness`](https://sergeyshk.github.io/esTS-mcp/es/tools/keyness/)** - palabras clave frente a los libros en español o a otro texto
* **[`compare_texts`](https://sergeyshk.github.io/esTS-mcp/es/tools/compare_texts/)** - en qué se diferencian dos corpus de textos por los rasgos de estilo
* **[`visualize`](https://sergeyshk.github.io/esTS-mcp/es/tools/visualize/)** - un gráfico de un texto como imagen: la ley de Zipf, las longitudes de las oraciones, los lugares de las palabras, el ritmo de un verso
* **[`find_texts`](https://sergeyshk.github.io/esTS-mcp/es/tools/find_texts/)** - textos de referencia de los conjuntos de datos de esTS: obras de los clásicos en español del Siglo de Oro a los años 1920, sonetos de los siglos XV-XX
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

Los conjuntos de datos de esTS para `find_texts` se descargan con el mismo comando por su nombre: `uvx ests-mcp download spanish_sonnets` (4 MB en disco) o `spanish_literature` (67 MB).

En lugar de `claude mcp add`, el plugin de Claude Code instala el servidor junto con la [skill](https://sergeyshk.github.io/esTS-mcp/es/installation/#skill) que indica al agente cómo usarlo:

```
/plugin marketplace add SergeyShk/esTS-mcp
/plugin install ests@ests-mcp
```

La conexión a Claude Desktop, Cursor y otros clientes, el servidor por HTTP, la imagen de Docker y los ajustes se describen en la [documentación](https://sergeyshk.github.io/esTS-mcp/es/installation/).

## Licencia

[MIT](https://github.com/SergeyShk/esTS-mcp/blob/master/LICENSE.txt). De lo que instala el servidor, la lista de lemas frecuentes de esTS, extraída de Google Books Ngram, tiene la licencia CC BY 3.0, y el diccionario de [esMorph](https://github.com/SergeyShk/esMorph) y el modelo de [esSyntax](https://github.com/SergeyShk/esSyntax), CC BY-SA 4.0. Los datos que descarga `ests-mcp download` se distribuyen en los términos de sus autores: el diccionario de frecuencias de [Google Books Ngram](https://storage.googleapis.com/books/ngrams/books/datasetsv3.html) (CC BY 3.0), los sonetos de [DISCO](https://github.com/pruizf/disco) (CC BY 4.0), las obras del [Proyecto Gutenberg](https://www.gutenberg.org) (dominio público).
