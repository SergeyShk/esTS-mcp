from fastmcp import FastMCP

from . import __version__
from .compare import compare_texts, keyness
from .corpus import collocations, dispersion, kwic
from .datasets import datasets_status, find_texts
from .prompts import compare_review, officialese_review, readability_review, verse_review
from .resources import data_status, readability_scales
from .tools import analyze_text
from .visualize import visualize

INSTRUCTIONS = """Statistics of Spanish texts computed by the esTS library. The tools measure a text so that it is not judged by eye: every value comes with a description of what it computes, and the warnings of the result say when the values make no sense for the text.

Which tasks to call them for:
- for which age and school stage a text is, how hard it is - analyze_text with the groups basic and readability (and syntax);
- the administrative style and plain language - analyze_text with the groups style and syntax;
- meter, metrical syllables, rhyme, line endings, strophes and sound patterns of a poem - analyze_text with the groups verse and phon;
- morphology, lexical diversity, cohesion, word frequency - analyze_text with the groups morph, diversity, cohesion, lexical;
- SEO metrics of a text for a site (nausea, water, spam) - analyze_text with the group style;
- readability formulas of other languages for comparison with other tools - analyze_text with the group unadapted_readability;
- keywords of a text against the language or another text - keyness;
- how a word is used, quotations with context - kwic;
- set phrases and the company of a word - collocations; how evenly a word is spread over a text - dispersion;
- how two texts or corpora differ in style, authorship, a text by a person or by a model - compare_texts;
- show a distribution as a picture (Zipf's law, sentence lengths, places of words, the rhythm of a verse) - visualize;
- a reference text or corpus (the sonnets of a poet, the prose of a classic, the drama of an epoch) - find_texts, then its links in path, reference_path, a_paths or b_paths.

Pass a text from a file through path instead of sending it whole. The scales of the readability metrics are in the resource ests://scales/readability, whether the dictionaries are downloaded - in ests://data, the datasets of esTS - in ests://datasets."""
READ_ONLY = {"readOnlyHint": True, "idempotentHint": True, "openWorldHint": False}

mcp = FastMCP("esTS-mcp", instructions=INSTRUCTIONS, version=__version__)
mcp.tool(analyze_text, title="Analysis of a Spanish text", annotations=READ_ONLY)
mcp.tool(kwic, title="Concordance", annotations=READ_ONLY)
mcp.tool(collocations, title="Collocations", annotations=READ_ONLY)
mcp.tool(dispersion, title="Dispersion of words", annotations=READ_ONLY)
mcp.tool(keyness, title="Keywords", annotations=READ_ONLY)
mcp.tool(compare_texts, title="Comparison of corpora", annotations=READ_ONLY)
mcp.tool(visualize, title="Charts of a text", annotations=READ_ONLY)
mcp.tool(find_texts, title="Texts of the datasets", annotations=READ_ONLY)

mcp.resource(
    "ests://scales/readability",
    title="Readability scales",
    description="School stages and reader ages of the grade formulas, the bands of the reading "
    "ease of both presets, Legibilidad µ and LIX, the grades of RIX",
    mime_type="text/markdown",
)(readability_scales)
mcp.resource(
    "ests://data",
    title="Data of the server",
    description="The data directory and the state of the dictionaries: what is downloaded and "
    "how to download it",
    mime_type="text/markdown",
)(data_status)
mcp.resource(
    "ests://datasets",
    title="Datasets",
    description="Datasets of esTS: what is in them, the filters of find_texts and whether they "
    "are downloaded",
    mime_type="text/markdown",
)(datasets_status)

mcp.prompt(readability_review, title="Readability of a text")
mcp.prompt(officialese_review, title="Administrative style")
mcp.prompt(verse_review, title="Review of a poem")
mcp.prompt(compare_review, title="Comparison of two texts")
