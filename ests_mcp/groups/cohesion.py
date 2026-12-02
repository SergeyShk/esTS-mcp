from collections import defaultdict
from typing import Any

from ..analysis import Analysis, GroupResult, stat, undefined_warnings

# Definitions of the metrics table of the esTS documentation where the short description is not enough
COHESION_NOTES = {
    "noun_overlap_adjacent": "share of the pairs of adjacent sentences with a shared noun",
    "noun_overlap_all": "share of all the pairs of sentences with a shared noun",
    "argument_overlap_adjacent": "share of the pairs of adjacent sentences with a shared noun "
    "or pronoun",
    "argument_overlap_all": "share of all the pairs of sentences with a shared noun or pronoun",
    "content_overlap_adjacent": "share of the pairs of adjacent sentences with a shared "
    "content word",
    "content_overlap_all": "share of all the pairs of sentences with a shared content word",
    "content_overlap_prop_adjacent": "mean share of the shared content words (Dice) over the "
    "pairs of adjacent sentences",
    "content_overlap_prop_all": "mean share of the shared content words (Dice) over all the "
    "pairs of sentences",
    "noun_overlap_2_sent": "share of the nouns of a sentence repeated in one of the next two "
    "sentences",
    "argument_overlap_2_sent": "share of the nouns and pronouns of a sentence repeated in one "
    "of the next two sentences",
    "content_overlap_2_sent": "share of the content words of a sentence repeated in one of the "
    "next two sentences",
    "noun_overlap_para": "share of the nouns of a paragraph ({paragraph}) repeated in the next "
    "paragraph",
    "argument_overlap_para": "share of the nouns and pronouns of a paragraph ({paragraph}) "
    "repeated in the next paragraph",
    "content_overlap_para": "share of the content words of a paragraph ({paragraph}) repeated "
    "in the next paragraph",
    "p_pronouns": "pronouns and the possessive, demonstrative and personal determiners (mi "
    "libro, este libro) among the words",
    "p_demonstratives": "among the words",
    "p_given": "share of the content words whose lemma was used before in the text",
    "tense_repetition": "share of the pairs of adjacent sentences with the same dominant tense",
    "mood_repetition": "share of the pairs of adjacent sentences with the same dominant mood",
    "temporal_cohesion": "mean of the repetitions of the tense and of the mood",
}
CONNECTOR_NOTES = {
    "connectors": "discourse markers and conjunctions of the dictionary of esTS (porque, sin "
    "embargo, es decir), found by their context rules",
    "connectors_inter": "at the start of a sentence - Sin embargo, Por lo tanto, Además, "
    "Porque after a question; besides the subordinating conjunctions and prepositions that "
    "belong to their own sentence (Cuando llegó, A pesar de la lluvia)",
    "connectors_intra": "all the others - inside a sentence (Él, sin embargo, se fue) and the "
    "subordinating conjunctions and prepositions at its start (Cuando llegó)",
    "connectors_additive": "ordinals included (en primer lugar)",
    "connectors_reformulative": "the operators of concretion included (por ejemplo, en "
    "particular)",
    "connectors_primary": "conjunctions, conjunctive locutions and adverbs (porque, aunque, "
    "además)",
    "connectors_secondary": "lexicalized phrases (sin embargo, por lo tanto, es decir)",
}
OVERLAP_REASON = "the overlaps are computed over pairs of sentences, and the text has one sentence"
FEW_SENTS_REASON = (
    "the repetition in the next two sentences is computed for the sentences followed by two "
    "more, and the text has fewer than three sentences"
)
ONE_PARAGRAPH_REASON = (
    "the repetition in adjacent paragraphs is computed over pairs of paragraphs, and the text "
    "has one paragraph (a paragraph is {paragraph}; a paragraph without content words, such "
    "as the number of a chapter, joins its neighbour)"
)
# A paragraph of the cohesion: a line of the text or, with blank_lines, a part between blank lines
PARAGRAPHS = {False: "a line of the text", True: "a part of the text between blank lines"}
OVERLAP_ITEMS = {
    "noun": "nouns",
    "argument": "nouns or pronouns",
    "content": "content words",
}
TEMPORAL_REASON = (
    "the text has one sentence or no two adjacent sentences with verb forms that have a tense "
    "and a mood (the infinitive, the gerund and the participle have neither)"
)
COHESION_REASONS = {
    "pronoun_noun_ratio": "the text has no nouns",
    "p_given": "the text has no content words",
    "tense_repetition": TEMPORAL_REASON,
    "mood_repetition": TEMPORAL_REASON,
    "temporal_cohesion": TEMPORAL_REASON,
}
OTHER_REASON = "the value is undefined on such a text"


def cohesion_group(analysis: Analysis) -> GroupResult:
    """
    Cohesion statistics of a text in the manner of Coh-Metrix

    Description:
        The metrics of CohesionStats of esTS on a string: the parts of speech,
        tense and mood by esMorph in the context of the sentence, the connectors
        by the dictionary of esTS with its context rules, apart for the links
        between and inside sentences; a paragraph is a line of the text, and
        with blank_lines - a part of the text between blank lines. The overlaps
        and shares of pairs lie from 0 to 1. The metrics undefined on the text
        are None and listed in warnings by reason: one sentence, fewer than
        three sentences, one paragraph, no nouns or content words, no verb
        forms with a tense and a mood in adjacent sentences

    Arguments:
        analysis (Analysis): Text and settings

    Returns:
        tuple[dict[str, Any], list[str]]: Name of an esTS metric - its value and
            description; warnings

    Raises:
        SourceError: If the text has no words

    Example:
        >>> stats, warnings = cohesion_group(Analysis("El perro come. El perro duerme."))
        >>> stats["noun_overlap_adjacent"]["value"]
        1.0
    """
    from ests import CohesionStats

    blank_lines = analysis.options.blank_lines
    cs = CohesionStats(analysis.text, blank_lines=blank_lines)
    stats = {}
    for name, value in cs.get_stats().items():
        description = cs.stats_desc[name]
        if name in COHESION_NOTES:
            note = COHESION_NOTES[name].format(paragraph=PARAGRAPHS[blank_lines])
            description = f"{description}: {note}, from 0 to 1"
        elif name in CONNECTOR_NOTES:
            description = f"{description}: {CONNECTOR_NOTES[name]}"
        stats[name] = stat(value, description)
    by_reason: dict[str, dict[str, Any]] = defaultdict(dict)
    for name, item in stats.items():
        kind = OVERLAP_ITEMS.get(name.split("_")[0])
        if name.endswith("_2_sent"):
            reason = (
                FEW_SENTS_REASON
                if cs.n_sents < 3
                else f"the sentences of the text but the last two have no {kind}"
            )
        elif name.endswith("_para"):
            reason = (
                ONE_PARAGRAPH_REASON.format(paragraph=PARAGRAPHS[blank_lines])
                if cs.n_paragraphs < 2
                else f"the paragraphs of the text but the last one have no {kind}"
            )
        elif "_overlap_" in name:
            reason = OVERLAP_REASON
        else:
            reason = COHESION_REASONS.get(name, OTHER_REASON)
        by_reason[reason][name] = item
    warnings = [
        warning
        for reason, items in by_reason.items()
        for warning in undefined_warnings(items, reason)
    ]
    return stats, warnings
