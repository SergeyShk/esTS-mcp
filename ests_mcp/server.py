from fastmcp import FastMCP

from . import __version__
from .tools import analyze_text

INSTRUCTIONS = """Statistics of Spanish texts computed by the esTS library. The tools measure a text so that it is not judged by eye: every value comes with a description of what it computes, and the warnings of the result say when the values make no sense for the text.

Which tasks to call them for:
- for which age and school stage a text is, how hard it is - analyze_text with the groups basic and readability (and syntax);
- the administrative style and plain language - analyze_text with the groups style and syntax;
- meter, metrical syllables, rhyme, line endings, strophes and sound patterns of a poem - analyze_text with the groups verse and phon;
- morphology, lexical diversity, cohesion, word frequency - analyze_text with the groups morph, diversity, cohesion, lexical;
- SEO metrics of a text for a site (nausea, water, spam) - analyze_text with the group style;
- readability formulas of other languages for comparison with other tools - analyze_text with the group unadapted_readability.

Pass a text from a file through path instead of sending it whole."""
READ_ONLY = {"readOnlyHint": True, "idempotentHint": True, "openWorldHint": False}

mcp = FastMCP("esTS-mcp", instructions=INSTRUCTIONS, version=__version__)
mcp.tool(analyze_text, title="Analysis of a Spanish text", annotations=READ_ONLY)
