from typing import Any

from ..analysis import Analysis, GroupResult, clean, reason_warnings, stat

# Names of the bases of the shares (MORPHOLOGY_MARKERS_BASE of esTS) for the warnings
MARKER_BASES = {
    "finite_forms": "finite forms",
    "verb_forms": "verb forms",
    "copulas": "copulas ser and estar",
    "adverbs": "adverbs",
    "nouns_adjectives_adverbs": "common nouns, adjectives and adverbs",
}
# Limits of the annotation of esMorph that a share inherits, by the esTS documentation
MARKER_NOTES = {
    "p_imperative": "esMorph reads the imperative of tú that has the form of the indicative "
    "(Abre la ventana) as indicative, so the share under-reports the orders",
}


def morph_group(analysis: Analysis) -> GroupResult:
    """
    Morphological profile of a text: parts of speech, grammatical features and shares of forms

    Description:
        The features of MorphStats of esTS by the analysis of esMorph in the
        context of the sentence. The value of a feature is the number of words
        with each of its values in decreasing order, with the labels of the
        values of esTS, the share is taken of all the words; the words without
        the feature are not counted. The shares of the forms are get_markers;
        a share without the forms it is taken of (its base MORPHOLOGY_MARKERS_BASE
        of esTS: finite forms, verb forms, copulas, adverbs, nouns, adjectives and
        adverbs) is None and listed in a warning

    Arguments:
        analysis (Analysis): Text and settings

    Returns:
        tuple[dict[str, Any], list[str]]: Name of an esTS feature or share - value,
            share and description; warnings

    Raises:
        SourceError: If the text has no words

    Example:
        >>> stats, warnings = morph_group(Analysis("La casa blanca del río."))
        >>> stats["pos"]["value"], stats["pos"]["share"]["Adjective"]
        ({'Determiner': 2, 'Noun': 2, 'Adjective': 1, 'Adposition': 1}, 0.1667)
        >>> stats["p_subjunctive"]["value"], len(warnings)
        (None, 4)
    """
    from ests import MorphStats
    from ests.constants import MORPHOLOGY_MARKERS_BASE

    ms = MorphStats(analysis.source)
    n_words = len(ms.words)
    result: dict[str, Any] = {}
    for name, counts in ms.get_stats(filter_none=True).items():
        ranked = [
            (ms.value_desc(name, code), count)
            for code, count in sorted(counts.items(), key=lambda item: -item[1])
        ]
        result[name] = {
            "value": dict(ranked),
            "share": {label: clean(count / n_words) for label, count in ranked},
            "description": f"{ms.stats_desc[name]}: number of words with each value and their "
            "share of all the words",
        }
    markers = {
        name: stat(
            share,
            f"{ms.markers_desc[name]}, "
            + "; ".join(filter(None, ("from 0 to 1", MARKER_NOTES.get(name)))),
        )
        for name, share in ms.get_markers().items()
    }
    reasons = {
        name: f"the text has no {MARKER_BASES[base]}, of which the share is taken"
        for name, base in MORPHOLOGY_MARKERS_BASE.items()
    }
    return result | markers, reason_warnings(markers, reasons)
