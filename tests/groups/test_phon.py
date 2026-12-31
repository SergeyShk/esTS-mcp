import pytest
from anyts.constants import PHON_STATS_DESC
from ests import PhonStats

from ests_mcp.analysis import Analysis, clean
from ests_mcp.groups.phon import (
    JUNCTION_REASON,
    NO_SOUNDS_REASON,
    PHON_NOTES,
    PHON_REASONS,
    REPETITION_REASON,
    phon_group,
)


def test_phon_group(semillas):
    stats, warnings = phon_group(Analysis(semillas))
    ps = PhonStats(semillas)
    assert set(PHON_NOTES) | set(PHON_REASONS) <= set(PHON_STATS_DESC)
    assert {name: item["value"] for name, item in stats.items()} == {
        name: clean(value) for name, value in ps.get_stats().items()
    }
    for name, item in stats.items():
        assert item["description"].startswith(PHON_STATS_DESC[name])
    assert stats["mean_syllable_len"]["description"] == PHON_STATS_DESC["mean_syllable_len"]
    assert f"windows of {ps.window_len} words" in stats["alliteration"]["description"]
    assert "open to a synalepha" in stats["p_junction_hiatus"]["description"]
    assert warnings == []


def test_phon_sounds():
    """The shares count the sounds of the transcription, not the letters: ch is one, h none"""
    stats, _ = phon_group(Analysis("Mi mamá me mima"))
    assert stats["p_vowels"] == {
        "value": 0.5,
        "description": "Share of vowels: a, e, i, o, u among the sounds",
    }
    stats, _ = phon_group(Analysis("hecho"))
    assert stats["p_voiceless"]["value"] == 0.3333


@pytest.mark.parametrize(
    ("text", "reasons"),
    [
        ("Sí", [JUNCTION_REASON, REPETITION_REASON]),
        ("Sol, luna, mar.\nSol", [JUNCTION_REASON]),
        ("Capítulo 12", [JUNCTION_REASON, REPETITION_REASON]),
        ("123 456 789", [NO_SOUNDS_REASON, JUNCTION_REASON, REPETITION_REASON]),
    ],
    ids=["one-word", "no-junctions", "word-number", "numbers"],
)
def test_phon_undefined(text, reasons):
    """The undefined metrics come with their reason: one word, no junctions, no sounds"""
    stats, warnings = phon_group(Analysis(text))
    warnings = [warning for warning in warnings if warning.startswith("Undefined")]
    assert [warning.split(" - ", 1)[1] for warning in warnings] == reasons
    undefined = {name for name, item in stats.items() if item["value"] is None}
    assert undefined == {name for warning in warnings for name in warning.names}


@pytest.mark.parametrize(("n_words", "expected"), [(99, 1), (100, 0)])
def test_phon_short_text(n_words, expected):
    """The indices of alliteration and assonance are not read on a text shorter than 100 words"""
    text = " ".join(["el gato duerme en la casa"] * 17)
    _, warnings = phon_group(Analysis(" ".join(text.split()[:n_words])))
    assert len(warnings) == expected
    assert all(warning.names == ("alliteration", "assonance") for warning in warnings)
