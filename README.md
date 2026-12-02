<p align="center">
  <img src="https://raw.githubusercontent.com/SergeyShk/esTS-mcp/master/docs/img/ests-mcp.png" alt="esTS-mcp" width="480">
</p>

<h1 align="center">esTS-mcp</h1>

<p align="center">
  <b>MCP server for <a href="https://github.com/SergeyShk/esTS">esTS</a></b> - statistics of Spanish texts as tools for LLM agents
</p>

<p align="center">
  <a href="https://sergeyshk.github.io/esTS-mcp/">Documentation</a> ·
  <a href="https://github.com/SergeyShk/esTS-mcp/blob/master/README.es.md">Español</a>
</p>

<p align="center">
  <a href="https://github.com/SergeyShk/esTS-mcp/blob/master/LICENSE.txt"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License"></a>
</p>

---

**esTS-mcp** gives an LLM agent the tools of the [esTS](https://github.com/SergeyShk/esTS) library to measure a Spanish text instead of judging it by eye: readability with the school stage and reader age of Spain, lexical diversity, morphology, syntax, meter and rhyme, keywords, collocations, comparison of corpora, charts. Every value comes with a description, a reading by a scale where there is one, and warnings when the value is unstable or meaningless for the text.

## Installation

Connecting to Claude Code with [uv](https://docs.astral.sh/uv/getting-started/installation/):

```bash
claude mcp add ests -- uvx ests-mcp
```

Other clients, the frequency dictionary, the server over HTTP and the settings are described in the [documentation](https://sergeyshk.github.io/esTS-mcp/installation/).
