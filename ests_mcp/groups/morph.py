from collections import defaultdict
from typing import Any

from ..analysis import Analysis, GroupResult, clean, stat, undefined_warnings

# Names of the bases of the shares (MORPHOLOGY_MARKERS_BASE of esTS) for the warnings
MARKER_BASES = {
    "finite_forms": "finite forms",
    "verb_forms": "verb forms",
    "copulas": "copulas ser and estar",
    "adverbs": "adverbs",
    "nouns_adjectives_adverbs": "nouns, adjectives and adverbs",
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

    ms = MorphStats(analysis.text)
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
    by_base: dict[str, dict[str, Any]] = defaultdict(dict)
    for name, share in ms.get_markers().items():
        description = ms.markers_desc[name]
        note = "; ".join(filter(None, ("from 0 to 1", MARKER_NOTES.get(name))))
        result[name] = stat(share, f"{description}, {note}")
        by_base[MARKER_BASES[MORPHOLOGY_MARKERS_BASE[name]]][name] = result[name]
    warnings = [
        warning
        for base, markers in by_base.items()
        for warning in undefined_warnings(
            markers, f"the text has no {base}, of which the share is taken"
        )
    ]
    return result, warnings
