from ..analysis import (
    NO_WORDS_WARNING,
    Analysis,
    GroupResult,
    StatsWarning,
    sentence_warnings,
    stat,
    undefined_warnings,
)

MIN_SENTS = 30
READING_EASE = {
    "general": "Flesch reading ease with the coefficients of Szigriszt-Pazos (fórmula de "
    "perspicuidad): nominally 0 to 100, the higher the easier the text; read by the INFLESZ "
    "scale of Barrio-Cantalejo et al.",
    "classic": "Flesch reading ease with the coefficients of Fernández Huerta: nominally 0 to "
    "100, the higher the easier the text; read by the bands of Fernández Huerta",
}

READABILITY_STATS = {
    "consensus_grade": "Consensus grade: median of the grade formulas (Crawford, SOL) and the "
    "Flesch reading ease turned into a grade by the scale of the preset; years of schooling "
    "needed to understand the text",
    "flesch_reading_ease": "{reading_ease}",
    "gutierrez_polini_index": "Comprehensibility of Gutiérrez de Polini by the word length in "
    "letters and the sentence length: the higher the easier the text; it has no scale, "
    "ordinary prose lies between 30 and 50, a text above 70 is read by a young child",
    "crawford_grade": "Crawford grade: years of schooling by the sentences and the syllables "
    "per 100 words; fitted on primary school readers, so values above grade 6 saturate",
    "mu_index": "Legibilidad µ of Muñoz Baquedano and Muñoz Urra: mean word length in letters against its "
    "variance, the higher the easier the text; read by the bands of the authors",
    "sol_grade": "SOL grade: the SMOG index by the words of {smog_syllables} or more syllables "
    "per sentence, converted to Spanish by Contreras et al.; years of schooling",
    "lix": "LIX: mean sentence length plus the percentage of words of {lix_letters} or more "
    "letters; read by the scale of Björnsson",
    "rix": "RIX: words of {lix_letters} or more letters per sentence; the grades of Anderson "
    "read as a stage of the Spanish school system",
    "reading_time": "Reading time in minutes at {speed} words per minute, the silent reading "
    "speed of adults in Spanish",
}
FORMULAS = tuple(name for name in READABILITY_STATS if name != "reading_time")
# Legibilidad µ does not rest on the sentences
SENTENCE_FORMULAS = tuple(name for name in FORMULAS if name != "mu_index")


def readability_group(analysis: Analysis) -> GroupResult:
    """
    Readability metrics of a text with the school stage and the reader age of Spain

    Description:
        The metrics of ReadabilityStats of esTS with the coefficient preset of the
        settings; numbers are not counted as words, and a text of numbers only
        gives an empty group. The consensus grade comes first. The interpretation
        of a metric is given by esTS (describe): the grade formulas, the consensus
        grade and RIX - the school stage of Spain and the reader age, the reading
        ease - the band of the scale of the preset, Legibilidad µ and LIX - the
        bands of their scales; the formula of Gutiérrez de Polini and the reading
        time have no scale. Legibilidad µ undefined on the text (fewer than two
        words or all of one length) is None and named in the warnings. A text shorter than 30 sentences gets a warning: the
        formulas are unstable on it

    Arguments:
        analysis (Analysis): Text and settings

    Returns:
        tuple[dict[str, Any], list[str]]: Name of the esTS metric - its value,
            interpretation and description; warnings

    Example:
        >>> stats, warnings = readability_group(Analysis("El perro come carne."))
        >>> stats["consensus_grade"]["interpretation"]
        'primary school, grades 1-3 (6-9 years)'
    """
    from ests import ReadabilityStats
    from ests.exceptions import SourceError

    preset = analysis.options.preset
    try:
        rs = ReadabilityStats(analysis.text, preset=preset)
    except SourceError:
        return {}, [NO_WORDS_WARNING.format(group="readability")]
    values = rs.get_stats()
    params = {
        "reading_ease": READING_EASE[preset],
        "smog_syllables": rs.smog_complex_syl_factor,
        "lix_letters": rs.lix_long_word_letter_factor,
        "speed": rs.reading_speed,
    }
    stats = {
        name: stat(values[name], description.format(**params), interpretation=rs.describe(name))
        for name, description in READABILITY_STATS.items()
    }
    warnings = undefined_warnings(
        stats, "Legibilidad µ needs two or more words, not all of one length"
    )
    warnings += sentence_warnings(rs.bs.n_words / rs.bs.n_sents, SENTENCE_FORMULAS)
    if rs.bs.n_sents < MIN_SENTS:
        warnings.append(
            StatsWarning(
                f"Sentences in the text: {rs.bs.n_sents}, fewer than {MIN_SENTS}. The readability "
                "formulas rest on the mean sentence length, SMOG and SOL on a sample of 30 "
                "sentences, Legibilidad µ on the variance of the word lengths: on a short text "
                "the values are unstable, the consensus grade included, it is a rough estimate",
                FORMULAS,
            )
        )
    return stats, warnings
