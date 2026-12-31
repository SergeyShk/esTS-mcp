---
name: ests
description: Exact statistics of a Spanish text through the MCP server esTS-mcp - readability with the school stage and the age of the reader (INFLESZ, Fernández Huerta, Legibilidad µ), the administrative style and plain language, the review of a poem (meter by metrical syllables, synalepha, rhyme consonante and asonante, strophes, sound patterns), lexical diversity, morphology, syntax, cohesion, keywords, concordance, collocations, comparison of texts and of authorial style, charts of a text (Zipf's law, sentence lengths, the rhythm of a verse), reference texts of the esTS datasets (the prose of Spanish and Latin American classics, the sonnets of DISCO). Use it when a text in Spanish is to be assessed, measured, checked, simplified or compared, so as to rely on numbers rather than an impression.
---

# Statistics of a Spanish text

The tools of the MCP server [esTS-mcp](https://sergeyshk.github.io/esTS-mcp/) compute the statistics of the esTS library. Every value comes with a description, a reading by a scale if it has one, and warnings when the value is unstable. Draw the conclusions about a text from these values, not by eye.

## Connection

The tools of the server are `analyze_text`, `kwic`, `collocations`, `dispersion`, `keyness`, `compare_texts`, `visualize`, `find_texts` (in Claude Code `mcp__ests__analyze_text` and so on, from the plugin `ests` - `mcp__plugin_ests_ests__analyze_text`). If they are missing, do not replace the measurements with an estimate by eye: suggest that the user connect the server. It needs [uv](https://docs.astral.sh/uv/getting-started/installation/), which downloads the package and Python itself; the bundle for Claude Desktop, pip and the Docker image do without it.

- The plugin `ests` connects the server by itself in Claude Code and in Cowork on the user's computer. In the claude.ai chat and Claude Desktop the server of the plugin does not start: in Claude Desktop it is connected by the bundle `ests-mcp-<version>.mcpb` of the [latest release](https://github.com/SergeyShk/esTS-mcp/releases/latest) or by hand, as below. If in Claude Code the tools are missing even with the plugin, either uv is not installed or the first start, which downloads the package, took longer than the 30 seconds Claude Code waits: then the user reconnects the server in `/mcp`.
- Claude Code without the plugin: `claude mcp add ests -- uvx ests-mcp` - for the current project, `claude mcp add --scope user ests -- uvx ests-mcp` - for all projects; then start a new session.
- Claude Desktop, Cursor and other clients: the entry `"ests": {"command": "uvx", "args": ["ests-mcp"]}` in `mcpServers` of the configuration of the client.

The group `lexical` and `keyness` without a reference need the frequency dictionary, downloaded by the command `uvx ests-mcp download`, and `find_texts` needs the datasets, downloaded by name: `uvx ests-mcp download <dataset>`. If a response says that the dictionary or a dataset is not downloaded, suggest the command as the response gives it, with the variable `ESTS_DATA_DIR` if it is there. What is downloaded is shown by the resources `ests://data` and `ests://datasets`. More - in the [documentation](https://sergeyshk.github.io/esTS-mcp/installation/).

## Which tool to call

| Task | Call |
| :--- | :--- |
| For which age and school stage a text is, how hard it is | `analyze_text`, groups `basic`, `readability`, `syntax` |
| The administrative style, plain language | `analyze_text`, groups `style`, `syntax`; examples in context - `kwic` |
| Meter, rhyme, strophes, line endings, sound patterns of a poem | `analyze_text`, groups `verse`, `phon`; `seseo: true` for a poet who rhymes with seseo |
| Lexical diversity, morphology, cohesion, word frequency | `analyze_text`, groups `diversity`, `morph`, `cohesion`, `lexical` |
| SEO metrics of a text for a site (nausea, water, spam) | `analyze_text`, group `style`: there are no Spanish norms, compare texts with each other |
| Readability formulas of other languages for comparison with other tools | `analyze_text`, group `unadapted_readability` |
| Keywords against the language or another text | `keyness`; the reference - `reference` or `reference_path`, without them the frequency dictionary |
| How a word is used, quotations with context | `kwic`; `by_lemma` - all the forms of the word |
| Set phrases, the company of a word | `collocations`; `node` - the company of one word |
| Whether a word runs through the whole text or sits in one place | `dispersion` |
| How two texts or corpora differ, authorship, a text by a person or by a model | `compare_texts`, then `keyness` with the other text as the reference |
| Show a distribution as a picture: Zipf's law, sentence lengths, places of words, the rhythm of a verse | `visualize`; show the picture to the user, draw the conclusions from the summary |
| A reference text or corpus: the sonnets of a poet, the prose of a classic | `find_texts`, then the link `path` or `query` in `path`, `reference_path`, `a_paths`, `b_paths` (`query` in `reference_path` is one reference, in `a_paths`/`b_paths` separate texts of the corpus); the statistics of every text of a query - `analyze_text` with `per_text` |

## How to call

- Pass a text from a file by its absolute path: `path`, for `keyness` also `reference_path`, for `compare_texts` - `a_paths` and `b_paths`. Do not send the content of the file in an argument.
- Request only the groups needed: every group is a key of the response, extra ones swell it.
- In repeated calls of `analyze_text` with the same groups pass `descriptions: false`: the descriptions are known from the first response.
- Pass `readability_preset: classic` (Fernández Huerta) only when the user asks for it: without it the reading ease is read by the INFLESZ scale.
- Leave the title and the name of the author out of a poem, of one from a file too: pass its lines in `text`. They count as lines of verse, and the meter and the form may stay undetermined because of them.

## How to read the response

- First read `warnings`: a short text, a text not in Spanish, a dictionary not downloaded. Draw no conclusions from the values the warnings put in doubt, and tell the user so.
- A statistic has its value `value`, a share `share` or a reading `interpretation`, and a description `description`; `null` - the statistic is undefined on this text.
- Answer with the reading, not bare numbers: the school stage and the age of the reader, the band of the scale. The readability scales are in the resource `ests://scales/readability`.
- The SEO metrics of the group `style` have no Spanish norms: compare texts with each other, not with a threshold.
- Choose the statistics that answer the question of the user, and do not retell the whole response.
- Support the conclusions with quotations from the text: the words found by the markers of the administrative style are in `found`, the context of a word is given by `kwic`.

## Reviews

The same reviews are prompts of the server `readability_review`, `officialese_review`, `verse_review` and `compare_review`, called by the user (in Claude Code from the menu `/`, for example `/mcp__ests__readability_review`, from the plugin `ests` - `/mcp__plugin_ests_ests__readability_review`).

### Readability

1. `analyze_text` with the groups `basic`, `readability`, `syntax`.
2. By the consensus grade and its reading name the school stage and the age of the reader. If the grade formulas and the reading ease disagree markedly, say so.
3. Explain what makes the text hard: the length of the sentences, long words and words of many syllables, the dependency distance and the depth of the tree, subordinate, participial and gerund clauses.
4. Suggest specific edits with quotations: which sentences to split, which words to replace.

### Administrative style

1. `analyze_text` with the groups `style` and `syntax`.
2. Assess the markers: verbal nouns (the count also takes rarer words with the same suffixes that do not come from verbs - pimiento, verdura, vocación: leave them out), compound prepositions, parenthetical expressions and clichés (`style`, with the words found in `found`), split predicates, chains of de, the passive and the impersonal se, participial and gerund clauses and the ratio of nouns to verbs (`syntax`, find the constructions in the text yourself).
3. All the occurrences of a word in context are shown by `kwic`.
4. For every example suggest a plain replacement: «realizar una revisión» - «revisar», «en el marco de» - «en», «proceder a la firma» - «firmar».

### Poem

1. `analyze_text` with the groups `verse` and `phon`; `seseo: true` for a poet of Latin America, the Canary Islands or Andalusia who rhymes with seseo.
2. Name the meter and its metrical syllables, assess the lines of another length and the lines without the stresses of the meter. If the meter is not determined, suggest what verse it is: a silva, a polymetric poem, free verse.
3. Describe the rhyme by the schemes of the stanzas and the strophes: consonante or asonante, the form of the poem; and the line endings: aguda, llana, esdrújula.
4. Quote the lines where sounds are repeated. The indices of alliteration and assonance of the group `phon` tell only whether the repetitions gather in places, and only in a text of 100 words and more: they do not say that a poem has no alliteration.
5. If the rhythm is worth showing, call `visualize` with `chart: rhythm`.

### Comparison of two texts

1. `compare_texts` with `a` = [text A] and `b` = [text B]: the window size is chosen by the length of the texts. If one text is at least twice as long as the other, take a passage of it as long as the shorter one, but of at least 1000 words (of a file - as a text in `a` or `b`, not by its path). If there are fewer than two windows (a text of fewer than 200 words), compare the results of `analyze_text` for both texts with the groups `basic`, `style`, `morph`, `syntax`.
2. `keyness` with the text A and `reference` = the text B, then with `positive: false`: these are the words more and less frequent in A than in B.
3. With one text per corpus the differences may be features of the text, not of the author or the genre.
4. If no difference is significant, say so first and give the features as observations on these texts, not as differences of style. Otherwise describe the differences with `p_holm` below 0.05, the largest absolute Cliff's delta first, and the keywords, with quotations from both texts.
