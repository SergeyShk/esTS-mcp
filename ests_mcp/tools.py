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
    blank_lines: Annotated[
        bool,
        Field(
            description="A paragraph is a part of the text between blank lines, not a line "
            "(group cohesion): for a text whose lines are wrapped inside its paragraphs"
        ),
    ] = False,
    seseo: Annotated[
        bool,
        Field(
            description="Read the rhyme with seseo (group verse): z, and c before e and i, "
            "rhyme with s, as in Andalusia, the Canary Islands and America (voz - dos, taza - "
            "casa); for a poet who rhymes so"
        ),
    ] = False,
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
    - morph: morphology by esMorph in the context of the sentence - parts of speech and 15 grammatical features (the number and share of words with each value) and the shares of the forms that mark the register: the moods among the finite forms (the imperative under-reported), the infinitive, gerund and participle, verb forms with clitics after and before them, ser against estar, adverbs in -mente, diminutives.
    - phon: phonostatistics by the transcription in the pronunciation of Spain - shares of vowels, sonorants, voiced and voiceless obstruents, the ratio of consonants to vowels, heavy consonant clusters, hiatuses inside words and at the junctions of words, junctions of 4 or more consonants, entropy of the CV patterns, hardness, open syllables and syllable length, alliteration and assonance indices.
    - cohesion: cohesion in the manner of Coh-Metrix - repetition of nouns, arguments and content words between sentences (adjacent, all pairs, the next two) and between adjacent paragraphs (a paragraph is a line of the text, with blank_lines a part between blank lines), pronouns and demonstratives, givenness, repetition of tense and mood, connectors per 1000 words - between and inside sentences, by class (causal, adversative, concessive, temporal, additive, conditional, reformulative) and kind.
    - lexical: lexical sophistication by the frequencies of the language - share of the words found in the frequency dictionary of Google Books Ngram, mean frequency (ipm) and its logarithm, range and dispersion over the years, surprisal and perplexity, shares of the words among the 1000-10,000 most frequent lemmas, lexical density, shares of proper nouns and abbreviations. The metrics by the dictionary need it downloaded.
    - verse: verse - lines and stanzas, the syllabic meter and its metrical syllables counted with synalephas and the law of the final stress, lines off the meter and without its rhythmic stresses, the share of rhymed lines (consonante or asonante; with seseo by the option seseo) and the rhyme schemes, aguda, llana and esdrújula endings, the strophes of the stanzas and the form of the poem (soneto, romance, silva). No dictionary is needed: the stresses come from the spelling.
    - syntax: syntax by the dependency tree of esSyntax - dependency lengths, depth and shape of the tree, words before the root, verb valency, clauses, subordinate and infinitive clauses, the indices of L2SCA (T-units, verb phrases, coordinate phrases, complex nominals), coordination chains, noun modifiers, prepositional chains and chains of de (el aumento de la eficiencia del uso de los recursos), participial and gerund clauses, the passive with ser and with se, impersonal se, infinitives, negations, split predicates (llevar a cabo, hacer una revisión), the order of subjects and objects, similarity of adjacent sentences, the ratio of nouns to verbs. The parser overestimates the passive with se and underestimates the impersonal se: read the two together.
    - style: SEO metrics over word forms - classic and academic nausea, water, spam and naturalness by Zipf's law, with no norms for Spanish (compare texts with each other), the most frequent word forms and the most frequent significant words the academic nausea is computed from, lexical markers of the administrative style with the words and phrases found: verbal nouns, compound prepositions, parenthetical expressions, clichés. The syntactic markers of the administrative style - split predicates, chains of de, the passive, participial and gerund clauses, the ratio of nouns to verbs - are in the group syntax: to check a text for the administrative style take style and syntax.
    - unadapted_readability: readability formulas of English, German and Italian with their original coefficients - FORCAST, Linsear Write, Powers-Sumner-Kearl, EFLAW, the four Wiener Sachtextformeln, Dickes-Steiwer, Gulpease, Fucks, Strain, ELF, Wheeler-Smith; they give no Spanish grade and compare Spanish texts with each other and with other tools.

    The result has a key for every requested group: a statistic with its value "value", its share "share" or its interpretation by a scale "interpretation", if it has them, and its description "description" - what it computes; the markers of the administrative style of the group style also have the number of occurrences "count" and the words and phrases found "found". The value null means the statistic is undefined on this text. The key "warnings" lists the reasons why the values may be unstable or make no sense for this text: a short text, a text not in Spanish, a dictionary not downloaded (then the warning names the command that downloads it). Read the warnings before drawing conclusions.
    """
    load_ests()
    options = Options(
        distributions=distributions,
        preset=readability_preset,
        blank_lines=blank_lines,
        seseo=seseo,
    )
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
