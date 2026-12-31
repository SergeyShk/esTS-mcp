<p align="center">
  <img src="https://raw.githubusercontent.com/SergeyShk/esTS-mcp/master/docs/img/ests-mcp.png" alt="esTS-mcp" width="480">
</p>

<h1 align="center">esTS-mcp</h1>

<p align="center">
  <b>MCP server for <a href="https://github.com/SergeyShk/esTS">esTS</a></b> - statistics of Spanish texts as tools for LLM agents
</p>

<p align="center">
  <a href="https://sergeyshk.github.io/esTS-mcp/">Documentation</a> ·
  <a href="https://pypi.org/project/ests-mcp/">PyPI</a> ·
  <a href="https://github.com/SergeyShk/esTS-mcp/blob/master/README.es.md">Español</a>
</p>

<p align="center">
  <a href="https://pypi.org/project/ests-mcp/"><img src="https://img.shields.io/pypi/v/ests-mcp?logo=pypi&logoColor=FFE873" alt="Version"></a>
  <a href="https://pypi.org/project/ests-mcp/"><img src="https://img.shields.io/pypi/pyversions/ests-mcp.svg?logo=python&logoColor=FFE873" alt="Supported Python versions"></a>
  <a href="https://github.com/SergeyShk/esTS-mcp/actions/workflows/ci.yml"><img src="https://github.com/SergeyShk/esTS-mcp/actions/workflows/ci.yml/badge.svg" alt="Build"></a>
  <a href="https://github.com/astral-sh/ruff"><img src="https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json" alt="Ruff"></a>
  <a href="https://github.com/SergeyShk/esTS-mcp/blob/master/LICENSE.txt"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License"></a>
  <a href="https://glama.ai/mcp/servers/SergeyShk/esTS-mcp"><img src="https://glama.ai/mcp/servers/SergeyShk/esTS-mcp/badges/score.svg" alt="Glama score"></a>
</p>

---

**esTS-mcp** gives an LLM agent the tools of the [esTS](https://github.com/SergeyShk/esTS) library to measure a Spanish text instead of judging it by eye. Every value comes with a description, a reading by a scale where there is one, and warnings when the value is unstable or meaningless for the text. The server answers in English.

* **[`analyze_text`](https://sergeyshk.github.io/esTS-mcp/tools/analyze_text/)** - statistics of a text by groups: basic, readability with the school stage and the reader age, lexical diversity, morphology, phonostatistics, cohesion, style and the administrative style, lexical sophistication, verse, syntax, readability formulas of other languages
* **[`kwic`](https://sergeyshk.github.io/esTS-mcp/tools/kwic/)** - occurrences of a word or a phrase with their context
* **[`collocations`](https://sergeyshk.github.io/esTS-mcp/tools/collocations/)** - set phrases and the company of a word
* **[`dispersion`](https://sergeyshk.github.io/esTS-mcp/tools/dispersion/)** - how evenly words are spread over a text
* **[`keyness`](https://sergeyshk.github.io/esTS-mcp/tools/keyness/)** - keywords against Spanish books or another text
* **[`compare_texts`](https://sergeyshk.github.io/esTS-mcp/tools/compare_texts/)** - how two corpora of texts differ by style features
* **[`visualize`](https://sergeyshk.github.io/esTS-mcp/tools/visualize/)** - a chart of a text as an image: Zipf's law, sentence lengths, places of words, the rhythm of a verse
* **[`find_texts`](https://sergeyshk.github.io/esTS-mcp/tools/find_texts/)** - reference texts from the esTS datasets: works of Spanish-language classics from the Golden Age to the 1920s, sonnets of the 15th-20th centuries
* **[Resources and prompts](https://sergeyshk.github.io/esTS-mcp/resources/)** - the readability scales, ready reviews: readability, the administrative style, a poem, a comparison of two texts

## Installation

The server runs with `uvx` from [uv](https://docs.astral.sh/uv/getting-started/installation/), which downloads the package and Python itself. Connecting to Claude Code:

```bash
claude mcp add ests -- uvx ests-mcp
```

The `lexical` group and `keyness` against the language need the frequency dictionary, downloaded by one command:

```bash
uvx ests-mcp download
```

The esTS datasets for `find_texts` are downloaded by the same command by name: `uvx ests-mcp download spanish_sonnets` (4 MB on disk) or `spanish_literature` (67 MB).

Instead of `claude mcp add`, the Claude Code plugin installs the server together with the [skill](https://sergeyshk.github.io/esTS-mcp/installation/#skill) that tells the agent how to use it:

```
/plugin marketplace add SergeyShk/esTS-mcp
/plugin install ests@ests-mcp
```

Connecting to Claude Desktop, Cursor and other clients, the server over HTTP and the Docker image, and the settings are in the [documentation](https://sergeyshk.github.io/esTS-mcp/installation/).

## License

[MIT](https://github.com/SergeyShk/esTS-mcp/blob/master/LICENSE.txt). Of what the server installs, the list of frequent lemmas of esTS from Google Books Ngram is under CC BY 3.0, the dictionary of [esMorph](https://github.com/SergeyShk/esMorph) and the model of [esSyntax](https://github.com/SergeyShk/esSyntax) are under CC BY-SA 4.0. The data that `ests-mcp download` downloads are distributed on the terms of their authors: the frequency dictionary of [Google Books Ngram](https://storage.googleapis.com/books/ngrams/books/datasetsv3.html) (CC BY 3.0), the sonnets of [DISCO](https://github.com/pruizf/disco) (CC BY 4.0), the works of [Project Gutenberg](https://www.gutenberg.org) (public domain).

<!-- mcp-name: io.github.SergeyShk/ests-mcp -->
