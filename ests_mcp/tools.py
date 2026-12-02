from typing import Annotated, Any

from pydantic import Field

from .analysis import Analysis, Options, Preset
from .errors import ests_errors
from .groups import DEFAULT_GROUPS, GROUPS, Group
from .inputs import PATH, TEXT, load_ests, read_source
from .language import language_warnings


def analyze_text(
    text: Annotated[str, Field(description=TEXT)] = "",
    path: Annotated[str | None, Field(description=PATH)] = None,
    groups: Annotated[
        tuple[Group, ...],
        Field(description="Statistic groups; each is a key of the result", min_length=1),
    ] = DEFAULT_GROUPS,
    distributions: Annotated[
        bool,
        Field(
            description="Add the distributions of words by number of letters and syllables "
            "and of punctuation marks by type (group basic)"
        ),
    ] = False,
    readability_preset: Annotated[
        Preset,
        Field(
            description="Coefficients of the Flesch reading ease and the scale that reads it "
            "and turns it into a grade (group readability): general - Szigriszt-Pazos with "
            "the INFLESZ scale, the usual choice for any text; classic - Fernández Huerta with "
            "his bands, for comparison with studies and tools that use his formula. Without "
            "a particular reason keep general"
        ),
    ] = "general",
    descriptions: Annotated[
        bool,
        Field(
            description="Add the descriptions to the statistics; false - a shorter response "
            "when the descriptions are already known from a previous call"
        ),
    ] = True,
) -> dict[str, Any]:
    """Measure a Spanish text with the statistics of the esTS library.

    Use it to get exact numbers about a text instead of judging it by eye. Only the requested groups are computed. Pass a text from a file through path instead of sending it whole: this is faster, and the statistics are computed on the original text.

    Statistic groups:
    - basic: sentences, words, syllables, characters, letters, spaces and punctuation marks; unique, long (7 or more letters), complex (3 or more syllables), simple, monosyllabic and polysyllabic words with their share of all words; entropy of word lengths in letters and syllables.
    - readability: readability - the consensus grade and the formulas for Spanish: the Flesch reading ease with the coefficients of the preset (Szigriszt-Pazos or Fernández Huerta), Gutiérrez de Polini, Crawford, Legibilidad µ, SOL, LIX, RIX and the reading time; the grade formulas, the consensus grade and RIX are read as a school stage of Spain and the reader age, the reading ease, Legibilidad µ and LIX as a band of their scales, Gutiérrez de Polini and the reading time have no scale.
    - diversity: lexical diversity - TTR and its corrections, MATTR, MSTTR, MTLD, HD-D, the indices of Simpson, Yule and Honoré, Orlov's Z, entropy, the laws of Zipf and Heaps, burstiness of frequent words.
    - unadapted_readability: readability formulas of English, German and Italian with their original coefficients - FORCAST, Linsear Write, Powers-Sumner-Kearl, EFLAW, the four Wiener Sachtextformeln, Dickes-Steiwer, Gulpease, Fucks, Strain, ELF, Wheeler-Smith; they give no Spanish grade and compare Spanish texts with each other and with other tools.

    The result has a key for every requested group: a statistic with its value "value", its share "share" or its interpretation by a scale "interpretation", if it has them, and its description "description" - what it computes. The value null means the statistic is undefined on this text. The key "warnings" lists the reasons why the values may be unstable or make no sense for this text: a short text, a text not in Spanish. Read the warnings before drawing conclusions.
    """
    load_ests()
    options = Options(distributions=distributions, preset=readability_preset)
    text = read_source(text, path)
    analysis = Analysis(text, options)
    result: dict[str, Any] = {}
    warnings = language_warnings(text)
    with ests_errors():
        for group in dict.fromkeys(groups):
            result[group], group_warnings = GROUPS[group](analysis)
            warnings += group_warnings
    if not descriptions:
        for stats in result.values():
            for item in stats.values():
                item.pop("description", None)
    return result | {"warnings": warnings}
