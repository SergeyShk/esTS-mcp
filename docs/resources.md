# Resources and prompts

## Resources { #resources }

Resources are reference data that a client can attach to a conversation. All of them are in Markdown (in English) and are built from the data of esTS when read.

| URI | Contents |
| :-- | :------- |
| `ests://scales/readability` | School stage and reader age of Spain for the grade formulas, the consensus grade and RIX, the bands of the reading ease of both presets with the grade the consensus takes from them, the bands of Legibilidad µ and LIX |
| `ests://data` | The data directory and whether the frequency dictionary is downloaded and not damaged |
| `ests://datasets` | The text datasets of esTS: what they contain, the [`find_texts`](tools/find_texts.md) filters and whether they are downloaded |

In Claude Code a resource is attached by a mention, for example `@ests:ests://scales/readability`.

## Prompts { #prompts }

Prompts are ready review scenarios: which tools to call, how to read the result and how to conclude.

| Prompt | Arguments | What it does |
| :----- | :-------- | :----------- |
| `readability_review` | `text` | What reader the text is written for and how to simplify it |
| `officialese_review` | `text` | The administrative style in the text and plain replacements |
| `verse_review` | `text` | Meter, rhyme, strophes, line endings and sound patterns of a poem |
| `compare_review` | `text_a`, `text_b` | How two texts differ by style and vocabulary |

The arguments of the prompts are optional: without them a prompt takes the text from the earlier messages of the conversation. This is the way to go in Claude Code, since Claude Code splits the arguments of a command on whitespace and a long text cannot be passed as an argument. Paste the text as a message or attach a file with `@`, then call the prompt without arguments:

```text
/mcp__ests__readability_review
```

A text in a file or in a dataset is passed by an absolute path to the file or a [link](tools/find_texts.md) `ests://datasets/...`. The model then passes it to the tools in `path` and opens the file itself for the quotations:

```text
/mcp__ests__readability_review ~/cartas/carta.txt
```

For a comparison paste both texts, text A first. If one text is passed as a full argument (as happens in clients with an argument form), the prompt compares it and takes the missing text from the conversation. If a text is passed as an argument anyway and a single word that is not a path arrives, the prompt takes it as cut off: the model takes the text from the conversation or asks to paste it as a message; by the name of a file the model looks for its path. Claude Code cuts a path with spaces too: name such a file in a message. Other clients show MCP prompts in their own way.
