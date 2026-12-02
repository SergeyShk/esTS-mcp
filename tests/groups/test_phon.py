from anyts.constants import PHON_STATS_DESC
from ests import PhonStats

from ests_mcp.analysis import Analysis, clean
from ests_mcp.groups.phon import JUNCTION_REASON, PHON_NOTES, PHON_REASONS, phon_group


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


def test_phon_undefined():
    """A text shorter than the window of the alliteration gives no repetition indices"""
    stats, warnings = phon_group(Analysis("Sí"))
    assert stats["alliteration"]["value"] is None
    assert stats["assonance"]["value"] is None
    assert warnings[0].startswith(
        "Undefined on this text: alliteration, assonance - the text is shorter than the window"
    )


def test_phon_no_junctions():
    """The shares of the junctions are undefined if a sign or a line break parts every two words"""
    stats, warnings = phon_group(Analysis("Sol, luna, mar.\nCielo"))
    assert stats["p_junction_hiatus"]["value"] is None
    assert stats["p_junction_clusters"]["value"] is None
    assert warnings == [
        f"Undefined on this text: p_junction_hiatus, p_junction_clusters - {JUNCTION_REASON}"
    ]
