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

## Instalación

La conexión a Claude Code con [uv](https://docs.astral.sh/uv/getting-started/installation/):

```bash
claude mcp add ests -- uvx ests-mcp
```

Los demás clientes, el diccionario de frecuencias, el servidor por HTTP y los ajustes se describen en la [documentación](https://sergeyshk.github.io/esTS-mcp/es/installation/).
