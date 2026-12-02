import pytest
from ests import CohesionStats
from ests.constants import COHESION_STATS_DESC

from ests_mcp.analysis import UNDEFINED_PREFIX, Analysis, Options, clean
from ests_mcp.groups.cohesion import (
    COHESION_NOTES,
    CONNECTOR_NOTES,
    FEW_SENTS_REASON,
    ONE_PARAGRAPH_REASON as PARAGRAPH_REASON,
    OVERLAP_REASON,
    TEMPORAL_REASON,
    cohesion_group,
)

NO_NOUNS = "the text has no nouns"
NO_SENT_NOUNS = "the sentences of the text but the last two have no nouns"
ONE_PARAGRAPH_REASON = PARAGRAPH_REASON.format(paragraph="a line of the text")


def test_cohesion_group(semillas):
    stats, warnings = cohesion_group(Analysis(semillas))
    assert set(COHESION_NOTES) | set(CONNECTOR_NOTES) <= set(stats)
    assert {name: item["value"] for name, item in stats.items()} == {
        name: clean(value) for name, value in CohesionStats(semillas).get_stats().items()
    }
    for name, item in stats.items():
        assert item["description"].startswith(COHESION_STATS_DESC[name])
        assert item["description"].endswith(", from 0 to 1") == (name in COHESION_NOTES)
    assert stats["noun_overlap_adjacent"]["description"] == (
        "Noun overlap in adjacent sentences: share of the pairs of adjacent sentences with "
        "a shared noun, from 0 to 1"
    )
    assert stats["noun_overlap_para"]["description"] == (
        "Share of the nouns of a paragraph repeated in the next one: share of the nouns of "
        "a paragraph (a line of the text) repeated in the next paragraph, from 0 to 1"
    )
    assert stats["connectors_intra"]["description"].startswith(
        "Connectors linking the parts of a sentence per 1000 words: all the others"
    )
    assert warnings == []


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "El perro come.",
            {OVERLAP_REASON: 8, FEW_SENTS_REASON: 3, ONE_PARAGRAPH_REASON: 3, TEMPORAL_REASON: 3},
        ),
        (
            "Él se fue. Ella llegó. Nosotros dormimos.",
            {NO_SENT_NOUNS: 1, ONE_PARAGRAPH_REASON: 3, NO_NOUNS: 1},
        ),
        (
            "Él se fue.\nElla llegó.\nNosotros dormimos.",
            {
                NO_SENT_NOUNS: 1,
                "the paragraphs of the text but the last one have no nouns": 1,
                NO_NOUNS: 1,
            },
        ),
        (
            "123 456 789",
            {
                OVERLAP_REASON: 8,
                FEW_SENTS_REASON: 3,
                ONE_PARAGRAPH_REASON: 3,
                NO_NOUNS: 1,
                "the text has no content words": 1,
                TEMPORAL_REASON: 3,
            },
        ),
    ],
    ids=["one-sentence", "no-nouns", "lines", "numbers"],
)
def test_cohesion_reasons(text, expected):
    """Every warning names the reason of its metrics"""
    stats, warnings = cohesion_group(Analysis(text))
    reasons = {}
    for warning in warnings:
        names, reason = warning.removeprefix(UNDEFINED_PREFIX).split(" - ", 1)
        reasons[reason] = len(names.split(", "))
        assert all(stats[name]["value"] is None for name in names.split(", "))
    assert reasons == expected


def test_cohesion_blank_lines():
    """With blank_lines a paragraph is a part between blank lines: two lines of it are no pair"""
    text = (
        "El gato dormía en la ventana.\nEl gato miraba la calle.\n\n"
        "El perro ladraba en el patio.\nEl perro corría."
    )
    lines, _ = cohesion_group(Analysis(text))
    blocks, _ = cohesion_group(Analysis(text, Options(blank_lines=True)))
    assert lines["noun_overlap_para"]["value"] == clean(CohesionStats(text).noun_overlap_para)
    assert blocks["noun_overlap_para"]["value"] == clean(
        CohesionStats(text, blank_lines=True).noun_overlap_para
    )
    assert lines["noun_overlap_para"]["value"] != blocks["noun_overlap_para"]["value"]
    description = blocks["noun_overlap_para"]["description"]
    assert "(a part of the text between blank lines)" in description
    _, warnings = cohesion_group(
        Analysis("El gato duerme.\nEl gato come.", Options(blank_lines=True))
    )
    assert any(
        "a paragraph is a part of the text between blank lines" in item for item in warnings
    )
