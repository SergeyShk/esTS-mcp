import pytest
from ests import MorphStats
from ests.constants import (
    MORPHOLOGY_MARKERS_BASE,
    MORPHOLOGY_MARKERS_DESC,
    MORPHOLOGY_STATS_DESC,
)

from ests_mcp.analysis import Analysis, clean
from ests_mcp.groups.morph import MARKER_BASES, MARKER_NOTES, morph_group


def test_morph_group(semillas):
    stats, warnings = morph_group(Analysis(semillas))
    ms = MorphStats(semillas)
    features = ms.get_stats(filter_none=True)
    assert list(stats) == [*features, *ms.get_markers()]
    for name, counts in features.items():
        value, share = stats[name]["value"], stats[name]["share"]
        assert value == {ms.value_desc(name, code): count for code, count in counts.items()}
        assert list(value.values()) == sorted(value.values(), reverse=True)
        assert share == {label: clean(count / len(ms.words)) for label, count in value.items()}
        assert stats[name]["description"].startswith(f"{MORPHOLOGY_STATS_DESC[name]['name']}: ")
    for name, share in ms.get_markers().items():
        assert stats[name]["value"] == clean(share)
        assert stats[name]["description"].startswith(
            f"{MORPHOLOGY_MARKERS_DESC[name]}, from 0 to 1"
        )
    assert set(MARKER_NOTES) <= set(MORPHOLOGY_MARKERS_DESC)
    assert stats["p_imperative"]["description"].endswith("under-reports the orders")
    assert warnings == []


def test_morph_shares_compare_lengths(semillas):
    """The share compares texts of different lengths, where the number of words misleads"""
    whole = morph_group(Analysis(semillas))[0]["pos"]
    start = morph_group(Analysis(" ".join(semillas.split()[:40])))[0]["pos"]
    assert whole["value"]["Noun"] > start["value"]["Noun"]
    assert whole["share"]["Noun"] != start["share"]["Noun"]


@pytest.mark.parametrize(
    ("text", "bases"),
    [
        (
            "Quiero salir. Hay que dormir.",
            ["copulas ser and estar", "adverbs", "common nouns, adjectives and adverbs"],
        ),
        (
            "Juan quiere a María.",
            ["copulas ser and estar", "adverbs", "common nouns, adjectives and adverbs"],
        ),
        (
            "La casa blanca del río.",
            ["finite forms", "verb forms", "copulas ser and estar", "adverbs"],
        ),
    ],
    ids=["no-copulas", "no-verbs", "proper-nouns"],
)
def test_morph_undefined_by_base(text, bases):
    """The warning names the base that is missing, and the shares of another base stay"""
    stats, warnings = morph_group(Analysis(text))
    assert [warning.split(" - ", 1)[1] for warning in warnings] == [
        f"the text has no {base}, of which the share is taken" for base in bases
    ]
    assert (stats["p_infinitive"]["value"] is None) == ("verb forms" in bases)


def test_morph_without_verbs():
    stats, _ = morph_group(Analysis("La casa blanca del río."))
    assert stats["tense"] == {
        "value": {},
        "share": {},
        "description": "Tense: number of words with each value and their share of all the words",
    }


def test_morph_clitics():
    """A verb with clitics is the verb and its pronouns, the imperative is read by its form"""
    stats, _ = morph_group(Analysis("Dámelo ahora."))
    assert stats["case"]["value"] == {"Dative": 1, "Accusative": 1}
    assert stats["p_imperative"]["value"] == 1.0
    assert stats["p_enclitics"]["value"] == 1.0


def test_marker_bases():
    """Every base of the shares of esTS has a name for the warning"""
    assert set(MARKER_BASES) == set(MORPHOLOGY_MARKERS_BASE.values())
    for name, base in MORPHOLOGY_MARKERS_BASE.items():
        # esTS does not say that its nouns are the common ones
        described = MARKER_BASES[base].removeprefix("common ")
        assert MORPHOLOGY_MARKERS_DESC[name].endswith(f" among the {described}")
