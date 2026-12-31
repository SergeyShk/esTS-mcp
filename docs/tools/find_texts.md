# Dataset texts

``` {.python .signature}
find_texts(dataset, author=null, title=null, genre=null, period=null, country=null, gender=null, year_from=null, year_to=null, min_len=null, max_len=null, limit=20, offset=0)
```

A search for texts in the esTS datasets: a reference for [`keyness`](keyness.md) and [`compare_texts`](compare_texts.md) or a sample for [`analyze_text`](analyze_text.md) without searching the web. The texts themselves are not in the response: the tool returns [links](#links) to them, which any tool takes instead of a file path.

| Dataset | What it contains | Filters | On disk |
| :------ | :--------------- | :------ | :------ |
| `spanish_literature` | 150 works by 33 authors of Spain, Latin America and the Philippines, from the Golden Age to the 1920s (Project Gutenberg, public domain): prose, poems, drama, publicism; a book of poems is one text; the lines of prose, drama and publicism are wrapped inside paragraphs separated by blank lines | `author`, `genre`, `country`, `year_from`, `year_to` | 67 MB |
| `spanish_sonnets` | 4259 sonnets of the Diachronic Spanish Sonnet Corpus DISCO 5.0 in the public domain, 15th-20th centuries; stanzas are separated by blank lines | `author`, `period`, `country`, `gender` | 4 MB |

Both datasets have the filter `title` and the length filters `min_len` and `max_len`. The author is found by whole words of the name in any order, an initial standing for a word, regardless of case and accents: «Martí» finds José Martí but not Martínez, «B. Pérez Galdós» finds Benito Pérez Galdós. The title and the country are found by a part of the name regardless of case and accents, the title also regardless of punctuation; the country of a sonnet is the country of birth of its author. A filter the dataset does not have gives an error listing the available ones. If nothing is found, `warnings` names the authors and the titles closest to the query and the countries of the dataset. `offset` gives the next page of the response. The descriptions of the datasets and their licenses are on the esTS pages [Spanish-language literature](https://sergeyshk.github.io/esTS/datasets/spanishliterature/) and [Spanish sonnets](https://sergeyshk.github.io/esTS/datasets/spanishsonnets/).

The datasets are not part of the package or of the Docker image. How to download a dataset is described in [Data](../installation.md#data), how to mount it into the image in [Docker image](../installation.md#docker), and the [`ests://datasets`](../resources.md#resources) resource shows what is downloaded.

Errors are the [ones common to the tools](index.md#errors), a dataset not downloaded, a filter the dataset does not have and a wrong filter value: the earliest year later than the latest one or the least length greater than the greatest one.

## Links { #links }

The links are passed to `path`, `reference_path`, `a_paths` and `b_paths` of the other tools:

| Link | Texts |
| :--- | :---- |
| `ests://datasets/<dataset>/<number>` | One text |
| `ests://datasets/<dataset>/<number>?part=<k>` | A part of a text longer than the server limit (Don Quijote has 2 million characters); `parts` in the response is the number of the parts |
| `ests://datasets/<dataset>?<filters>` | All the texts found, `query` in the response |
| `ests://datasets/<dataset>?<filters>&limit=<n>` | The first `n` texts found |

How the tools take the texts of a query link:

- [`analyze_text`](analyze_text.md) - as one text, and with `per_text` as a table of statistics for every text with a summary over the corpus;
- [`kwic`](kwic.md), [`collocations`](collocations.md), [`dispersion`](dispersion.md) and [`keyness`](keyness.md) tell the texts apart: a concordance line names its text, pairs and phrases do not run from one text into another, the texts are the parts of the dispersion;
- [`compare_texts`](compare_texts.md) - as separate texts of the corpus.

The length of the texts together, `query_chars` in the response, is limited by the server limit on a text `max_text_length`.

The paragraphs of prose, drama and publicism are separated by blank lines: the [`cohesion`](analyze_text.md#cohesion) group needs `blank_lines=true` there, and `warnings` reminds of it.

## Parameters

| Parameter | Type | Default | Description |
| :-------- | :--- | :------ | :---------- |
| `dataset` | `string` | - | Dataset: `spanish_literature`, `spanish_sonnets` |
| `author` | `string` | `null` | Author, whole words of the name in any order, an initial standing for a word, regardless of case and accents |
| `title` | `string` | `null` | Title, a part of it regardless of case, accents and punctuation |
| `genre` | `string` | `null` | Genre of `spanish_literature`: `prose`, `poems`, `drama`, `publicism` |
| `period` | `string` | `null` | Period of `spanish_sonnets`: `15th-17th`, `18th`, `19th`, `20th` |
| `country` | `string` | `null` | Country of the author, a part of its Spanish name regardless of case and accents: «España», «México», «Argentina» |
| `gender` | `string` | `null` | Gender of the author of a sonnet: `F`, `M` |
| `year_from` | `integer` | `null` | Earliest year of the first publication in `spanish_literature`; a work published over several years is found if all of them are in `year_from` - `year_to` |
| `year_to` | `integer` | `null` | Latest year of the first publication in `spanish_literature` |
| `min_len` | `integer` | `null` | Least text length in characters |
| `max_len` | `integer` | `null` | Greatest text length in characters |
| `limit` | `integer` | `20` | Number of texts in the response, up to 200 |
| `offset` | `integer` | `0` | How many texts found to skip: the next page of the response |

## Result { #result }

| Field | Type | Description |
| :---- | :--- | :---------- |
| `dataset` | `string` | Dataset |
| `n_found` | `integer` | How many texts were found |
| `query` | `string` | Link to all the texts found |
| `query_chars` | `integer` | Length of all the texts found together in characters |
| `max_text_length` | `integer` | The server limit on a text in characters (`ESTS_MCP_MAX_TEXT_LENGTH`) |
| `texts` | `array[object]` | `limit` texts after the first `offset`, fewer if they take over about 40,000 characters: the link `path`, the fields of the dataset record below, the length `n_chars` in characters and, for a text longer than the limit, the number of parts `parts` |
| `warnings` | `array[string]` | Hints if nothing is found, how many texts are left beyond the page, how to take the texts of a query longer than the limit, the wrapped lines of prose, drama and publicism |

| Dataset | Fields of a record |
| :------ | :----------------- |
| `spanish_literature` | `genre`, `author`, `title`, `year_from` and `year_to` - the years of the first publication, `country` |
| `spanish_sonnets` | `period`, `title`, `author` with the `country` of birth, the `gender` and the years of life `birth` and `death` (`null` - unknown) |
