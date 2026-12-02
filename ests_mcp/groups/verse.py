from collections import Counter, defaultdict
from string import ascii_lowercase
from typing import Any

from ..analysis import NO_WORDS_WARNING, Analysis, GroupResult, stat, undefined_warnings

TOP_SCHEMES = 10
MAX_SCHEME = 32

# Notes to the descriptions of esTS: what a statistic computes
VERSE_NOTES = {
    "n_lines": "lines with Spanish words",
    "n_stanzas": "the stanzas are split by blank lines",
    "meter": "the name of the verse by its metrical syllables (octosílabo, endecasílabo, "
    "alejandrino), counted with the synalephas and the law of the final stress; a compound "
    "verse is read by its hemistichs",
    "n_feet": "metrical syllables of the meter",
    "p_deviations": "lines of another length, at most 0.1 for a poem with a meter",
    "p_pyrrhics": "lines of the meter without the stresses it asks for besides the last one "
    "(the endecasílabo on the 6th syllable or on the 4th and the 8th or the 7th, a compound "
    "verse on the last stress of its first hemistich); 0 for a meter with the last stress "
    "alone, such as the octosílabo; from 0 to 1",
    "p_rhymed": "lines that rhyme with another line at most {window} lines away, across the "
    "stanzas, both lines of a pair counted: in full (consonante), or by assonance (asonante) in "
    "a poem whose rhyme is the assonance or on alternate lines (romance, copla) - an assonance "
    "of neighbouring lines is no rhyme; {seseo}; from 0 to 1",
    "p_masculine": "the stress on the last syllable of the line, from 0 to 1",
    "p_feminine": "one syllable after the last stress of the line, from 0 to 1",
    "p_dactylic": "two syllables after the last stress of the line, from 0 to 1",
}
SESEO = {
    False: "z, and c before e and i, rhyme as θ, apart from s (distinción)",
    True: "z, and c before e and i, rhyme as s (seseo)",
}
RHYME_SCHEMES = (
    "Most frequent rhyme schemes of the stanzas, up to {top}, with the number of stanzas each: "
    "the rhyming lines get one letter in the order of the rhyme groups of the stanza, "
    "upper-case for lines of arte mayor (9 syllables or more), lower-case for arte menor, an "
    "unrhymed line a hyphen (ABBA, -a-a); the letters start anew in every stanza, so the "
    "stanzas of one strophe share a scheme (the tercets CDC DCD of a sonnet are both ABA) and "
    "the rhymes across the stanzas are not shown; a scheme longer than "
    f"{MAX_SCHEME} lines is cut with an ellipsis"
)
RHYMES = "Number of the rhymed lines by the kind of the rhyme: consonante (full) or asonante"
STROPHES = (
    "Strophes of the stanzas by their lines, lengths, rhyme schemes and rhymes (cuarteto, "
    "redondilla, terceto, lira, décima...) with the number of stanzas each; a stanza that "
    "fits no strophe is not counted"
)
FORM = (
    "Form of the poem: soneto, romance, the strophe of all its stanzas or silva; null if no "
    "form fits"
)
METER_REASON = (
    "the meter is not determined: more than a tenth of the lines stay off the most common "
    "length (a polymetric poem such as a silva, free verse, prose) or the text has one line"
)
VERSE_REASONS = {
    "meter": METER_REASON,
    "n_feet": METER_REASON,
    "p_deviations": METER_REASON,
    "p_pyrrhics": METER_REASON,
}
NO_LINES_REASON = "the text has no lines with Spanish words"
OTHER_REASON = "the value is undefined on such a text"


def stanza_scheme(scheme: str) -> str:
    """
    Rhyme scheme of a stanza with its letters in the order of its own rhyme groups

    Description:
        esTS letters the rhyme groups of the whole poem, so the stanzas of one
        strophe get different schemes (abba, cddc); here every stanza starts
        from a, and the case of a letter and the hyphen of an unrhymed line stay

    Arguments:
        scheme (str): Rhyme scheme of a stanza by esTS

    Returns:
        str: Scheme with the letters of the stanza

    Example:
        >>> stanza_scheme("cddc"), stanza_scheme("-DDe-FFe")
        ('abba', '-AAb-CCb')
    """
    letters: dict[str, str] = {}
    chars = []
    for char in scheme:
        if char.isalpha():
            letter = letters.setdefault(char.lower(), ascii_lowercase[len(letters) % 26])
            char = letter.upper() if char.isupper() else letter
        chars.append(char)
    return "".join(chars)


def verse_group(analysis: Analysis) -> GroupResult:
    """
    Verse statistics of a text: meter, rhyme, line endings and strophes

    Description:
        The statistics of VerseStats of esTS: the syllables and stresses come
        from the spelling, the metrical syllables are counted with the
        synalephas and the law of the final stress, the rhyme is read by the
        ending from the last stressed vowel, with seseo when the option is set.
        No dictionary is needed. The group adds the most frequent rhyme schemes
        of the stanzas, the rhymed lines by the kind of the rhyme, the strophes
        of the stanzas and the form of the poem. A text without letters gets an
        empty group with a warning. The statistics undefined on the text (no
        meter found, no lines with Spanish words) are None with the reason

    Arguments:
        analysis (Analysis): Text and settings

    Returns:
        tuple[dict[str, Any], list[str]]: Name of an esTS statistic - its value and
            description; warnings

    Example:
        >>> stats, warnings = verse_group(Analysis("La luz del día\\ny la alegría"))
        >>> stats["meter"]["value"], stats["rhyme_schemes"]["value"], stats["form"]["value"]
        ('pentasílabo', {'aa': 1}, 'pareado')
    """
    from ests import VerseStats
    from ests.constants import RHYME_WINDOW
    from ests.exceptions import SourceError

    try:
        vs = VerseStats(analysis.text, seseo=analysis.options.seseo)
    except SourceError:
        return {}, [NO_WORDS_WARNING.format(group="verse")]
    stats: dict[str, Any] = {}
    for name, value in vs.get_stats().items():
        note = VERSE_NOTES.get(name, "").format(window=RHYME_WINDOW, seseo=SESEO[vs.seseo])
        stats[name] = stat(value, ": ".join(filter(None, (vs.stats_desc[name], note))))
    schemes = Counter(
        scheme if len(scheme) <= MAX_SCHEME else scheme[: MAX_SCHEME - 1] + "…"
        for scheme in map(stanza_scheme, vs.rhyme_schemes)
    )
    stats["rhyme_schemes"] = stat(
        dict(schemes.most_common(TOP_SCHEMES)), RHYME_SCHEMES.format(top=TOP_SCHEMES)
    )
    stats["rhymes"] = stat(dict(vs.c_rhymes), RHYMES)
    strophes = Counter(name for name in vs.strophes if name is not None)
    stats["strophes"] = stat(dict(strophes.most_common()), STROPHES)
    stats["form"] = stat(vs.form, FORM)
    if not vs.n_lines:
        return stats, undefined_warnings(stats, NO_LINES_REASON)
    by_reason: dict[str, dict[str, Any]] = defaultdict(dict)
    for name, item in stats.items():
        if name != "form":
            by_reason[VERSE_REASONS.get(name, OTHER_REASON)][name] = item
    warnings = []
    for reason, items in by_reason.items():
        warnings += undefined_warnings(items, reason)
    return stats, warnings
