from collections import defaultdict
from typing import Any

from ..analysis import Analysis, GroupResult, stat, undefined_warnings

# Notes to the descriptions of esTS where the name alone does not say how to read a metric
PHON_NOTES = {
    "p_vowels": "a, e, i, o, u among the sounds",
    "p_sonorants": "m, n, ñ, l, r among the sounds",
    "p_voiced": "b and v, d, g, y and ll among the sounds",
    "p_voiceless": "p, t, k, f, s, the θ of c and z, the jota of j and g and the ch among "
    "the sounds",
    "p_heavy_clusters": "among the runs of consonant sounds inside a word, single consonants "
    "included",
    "hiatuses_per_word": "two vowels of a word in two syllables (poeta, día, búho)",
    "cv_entropy": "the higher, the more varied the phonetic shape of the words",
    "hardness": "voiceless obstruents to vowels and sonorants; the higher, the harder the sound",
    "alliteration": "windows of {window} words with a repeated consonant sound against a random "
    "order of the words: about 1 - as in a random order (whole books give 0.90 to 0.99), "
    "well above 1 - alliteration",
    "assonance": "the same for the vowels: about 1 - as in a random order, well above 1 - "
    "assonance",
    "p_junction_hiatus": "a junction is two words of a sentence in a row without a sign or "
    "a line break between them, with a hiatus when the first ends and the second starts "
    "with a vowel (la abuela); Spanish mostly reads such vowels as one syllable, so this is "
    "the share of the junctions open to a synalepha; from 0 to 1",
    "p_junction_clusters": "consonants of the end of the first word and the start of the "
    "second; rare in Spanish; from 0 to 1",
    "p_open_syllables": "syllables ending in a vowel, from 0 to 1",
}
JUNCTION_REASON = "the text has no two words of a sentence in a row without a sign or a line break"
PHON_REASONS = {"p_junction_hiatus": JUNCTION_REASON, "p_junction_clusters": JUNCTION_REASON}
OTHER_REASON = (
    "the text is shorter than the window of the alliteration, no sound occurs in two words "
    "of the text or the text has no sounds the metric is computed from"
)


def phon_group(analysis: Analysis) -> GroupResult:
    """
    Phonostatistics of a text

    Description:
        The metrics of PhonStats of esTS by the transcription of the words in
        the pronunciation of Spain (yeísmo and distinción): ch, ll, rr and qu
        are one sound, h and the u of que and gui none, x two. The description
        of esTS gets a note where the name alone does not say how to read the
        metric. The metrics undefined on the text (a text shorter than the
        window of the alliteration, no sound in two words of the text, no
        vowels, no junctions of words) are None and listed in a warning with
        the reason

    Arguments:
        analysis (Analysis): Text and settings

    Returns:
        tuple[dict[str, Any], list[str]]: Name of an esTS metric - its value and
            description; warnings

    Raises:
        SourceError: If the text has no words

    Example:
        >>> stats, warnings = phon_group(Analysis("Mi mamá me mima"))
        >>> stats["p_vowels"]
        {'value': 0.5, 'description': 'Share of vowels: a, e, i, o, u among the sounds'}
    """
    from ests import PhonStats

    ps = PhonStats(analysis.text)
    stats: dict[str, Any] = {}
    for name, value in ps.get_stats().items():
        description = ps.stats_desc[name]
        if name in PHON_NOTES:
            description = f"{description}: {PHON_NOTES[name].format(window=ps.window_len)}"
        stats[name] = stat(value, description)
    by_reason: dict[str, dict[str, Any]] = defaultdict(dict)
    for name, item in stats.items():
        by_reason[PHON_REASONS.get(name, OTHER_REASON)][name] = item
    warnings = []
    for reason, items in by_reason.items():
        warnings += undefined_warnings(items, reason)
    return stats, warnings
