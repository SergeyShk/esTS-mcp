from collections import Counter

from ..analysis import Analysis, GroupResult, StatsWarning, reason_warnings, stat

MIN_WORDS = 200
MAX_WORDS = 1000
TOP_FOUND = 20
SEO_METRICS = ("classic_nausea", "academic_nausea", "water", "spam", "zipf_naturalness")

OFFICIALESE = (
    "a marker of the administrative style the Spanish-language guides to plain language warn about"
)
# Notes to the descriptions of esTS: what a metric computes
STYLE_NOTES = {
    "classic_nausea": "square root of the occurrences of the most frequent word form; grows "
    "with the length of the text",
    "academic_nausea": "share of the occurrences of the {top_n} most frequent significant "
    "word forms (nausea_words) among all the words",
    "water": "share of the words without content - articles and other determiners, pronouns, "
    "prepositions, conjunctions, interjections, the adverbs that point, ask, negate, affirm "
    "or focus (aquí, así, no, también) and the one-word parenthetical expressions",
    "spam": "share of the repetitions - the occurrences of a word form but the first; grows "
    "with the length of the text",
    "zipf_naturalness": "agreement of the frequencies of the {top_n} most frequent word forms "
    "with Zipf's law",
    "verbal_nouns": "nouns in -ción, -sión, -miento, -anza, -encia, -ancia, -aje, -dura, -azgo "
    "and the nouns of a verb without a suffix (uso, pago, envío), by lemma, without the frequent "
    f"nouns of other origins (ciencia, distancia); {OFFICIALESE}. The suffix also catches rarer "
    "nouns that come from no verb (pimiento, vocación): sift them out of found",
    "compound_prepositions": f"en el marco de, a efectos de, en virtud de and the like; "
    f"{OFFICIALESE}",
    "parentheticals": "sin embargo, es decir, por ejemplo, finalmente and the like, whatever "
    "the punctuation around them; a marker of the formal and administrative style",
    "cliches": f"dar cumplimiento, proceder a, a la mayor brevedad and the like; {OFFICIALESE}",
}
FOUND_NOTE = (
    "count - the number of occurrences, found - the words and phrases found with their "
    "frequencies (up to {top} most frequent)"
)
STYLE_REASONS = {
    "zipf_naturalness": "every word of the text occurs once or the text repeats one word",
    "verbal_nouns": "the text has no common nouns",
}


def style_group(analysis: Analysis) -> GroupResult:
    """
    SEO metrics of style and markers of the administrative style

    Description:
        The metrics of StyleStats of esTS over the word forms in lower case,
        without lemmatization; the description of esTS gets a note on what
        the metric computes. The metrics have no norms for Spanish and no
        interpretation; the markers of the administrative style also give the
        number of occurrences and the words and phrases found
        (StyleStats.markers). The group adds the number of words, the most
        frequent word forms, which the classic nausea and the naturalness by
        Zipf's law are computed from, and the most frequent significant word
        forms, which the academic nausea is computed from
        (StyleStats.nausea_words). A text shorter than 200 or longer than 1000
        words gets a warning: the metrics of the SEO services are meant for
        texts of several hundred words, and the classic nausea and the spam
        grow with the length of the text

    Arguments:
        analysis (Analysis): Text and settings

    Returns:
        tuple[dict[str, Any], list[str]]: Name of an esTS metric - its value
            and description; warnings

    Raises:
        SourceError: If the text has no words

    Example:
        >>> stats, warnings = style_group(Analysis("En el marco de la reunión, se procede a votar."))
        >>> stats["compound_prepositions"]["found"], stats["cliches"]["found"]
        ({'en el marco de': 1}, {'procede a': 1})
    """
    from ests import StyleStats

    ss = StyleStats(analysis.source)
    n_words = len(ss.words)
    found = ss.markers()
    stats = {
        "n_words": stat(n_words, "Number of words the metrics are computed over"),
        "top_words": stat(
            dict(Counter(ss.words).most_common(ss.top_n)),
            f"{ss.top_n} most frequent word forms with their frequencies: the naturalness "
            "by Zipf's law is computed from them, the classic nausea from the first one",
        ),
        "nausea_words": stat(
            ss.nausea_words(),
            f"{ss.top_n} most frequent significant word forms with their frequencies, without "
            "articles, prepositions, conjunctions, pronouns and other stopwords: the academic "
            "nausea is computed from them",
        ),
    }
    for name, value in ss.get_stats().items():
        note = STYLE_NOTES.get(name, "").format(top_n=ss.top_n)
        details = None
        if name in found:
            note += "; " + FOUND_NOTE.format(top=TOP_FOUND)
            counts = Counter(found[name])
            details = {"count": len(found[name]), "found": dict(counts.most_common(TOP_FOUND))}
        description = ": ".join(filter(None, (ss.stats_desc[name], note)))
        stats[name] = stat(value, description, details=details)
    warnings: list[str] = []
    if n_words < MIN_WORDS:
        warnings.append(
            StatsWarning(
                f"Words in the text: {n_words}, fewer than {MIN_WORDS}. The SEO metrics are meant "
                "for texts of several hundred words: on a short text the nausea, the spam and the "
                "naturalness by Zipf's law are uninformative",
                SEO_METRICS,
            )
        )
    elif n_words > MAX_WORDS:
        warnings.append(
            StatsWarning(
                f"Words in the text: {n_words}, more than {MAX_WORDS}. The classic nausea and the "
                "spam grow with the length of the text: compare them only between texts of "
                "a similar length",
                ("classic_nausea", "spam"),
            )
        )
    return stats, warnings + reason_warnings(stats, STYLE_REASONS)
