import re
from collections import Counter

import pytest
from ests import StyleStats
from ests.constants import STYLE_STATS_DESC

from ests_mcp.analysis import Analysis, clean
from ests_mcp.groups.style import MAX_WORDS, MIN_WORDS, STYLE_NOTES, STYLE_REASONS, style_group


def test_style_group(semillas):
    stats, warnings = style_group(Analysis(semillas))
    ss = StyleStats(semillas)
    assert list(STYLE_NOTES) == list(STYLE_STATS_DESC)
    assert list(stats) == ["n_words", "top_words", "nausea_words", *STYLE_STATS_DESC]
    assert stats["n_words"]["value"] == len(ss.words) == 252
    assert stats["top_words"]["value"] == dict(Counter(ss.words).most_common(ss.top_n))
    assert stats["nausea_words"]["value"] == ss.nausea_words()
    metrics = {name: stats[name] for name in STYLE_STATS_DESC}
    assert {name: item["value"] for name, item in metrics.items()} == {
        name: clean(value) for name, value in ss.get_stats().items()
    }
    assert all("interpretation" not in item for item in stats.values())
    for name, item in metrics.items():
        assert item["description"].startswith(f"{STYLE_STATS_DESC[name]}: ")
    assert f"{ss.top_n} most frequent significant" in stats["academic_nausea"]["description"]
    assert all("{" not in item["description"] for item in stats.values())
    assert warnings == []


@pytest.mark.parametrize(
    ("text", "undefined"),
    [
        ("El perro come carne.", ["zipf_naturalness"]),
        ("Sí, sí, sí.", ["zipf_naturalness", "verbal_nouns"]),
        ("Juan quiere a María.", ["zipf_naturalness", "verbal_nouns"]),
    ],
)
def test_style_undefined(text, undefined):
    """An undefined metric comes with the reason in a warning"""
    stats, warnings = style_group(Analysis(text))
    for name in undefined:
        assert stats[name]["value"] is None
    assert warnings[1:] == [
        f"Undefined on this text: {name} - {STYLE_REASONS[name]}" for name in undefined
    ]


@pytest.mark.parametrize(
    ("n_words", "expected"),
    [
        (MIN_WORDS - 1, [f"Words in the text: {MIN_WORDS - 1}, fewer than {MIN_WORDS}."]),
        (MIN_WORDS, []),
        (MAX_WORDS, []),
        (MAX_WORDS + 1, [f"Words in the text: {MAX_WORDS + 1}, more than {MAX_WORDS}."]),
    ],
)
def test_style_length(n_words, expected):
    """The SEO metrics are meant for texts of several hundred words"""
    text = "gato perro " * (n_words // 2) + "gato" * (n_words % 2)
    _, warnings = style_group(Analysis(text))
    assert [w[: len(start)] for w, start in zip(warnings, expected, strict=True)] == expected


def test_style_new_metric(monkeypatch):
    """A metric of a new version of esTS without a note of the server keeps the esTS description"""
    monkeypatch.setitem(StyleStats.stats_desc, "keyword_stuffing", "Keyword stuffing (%)")
    monkeypatch.setattr(StyleStats, "keyword_stuffing", 1.0, raising=False)
    stats, _ = style_group(Analysis("El perro come carne."))
    assert stats["keyword_stuffing"] == {"value": 1.0, "description": "Keyword stuffing (%)"}


def test_style_officialese_markers():
    text = (
        "En el marco de la reunión, se procede a la revisión de las cuentas. Sin embargo, "
        "a efectos de la aprobación, es decir, en virtud de la ley, dar cumplimiento al uso."
    )
    stats, _ = style_group(Analysis(text))
    assert stats["compound_prepositions"]["found"] == {
        "en el marco de": 1,
        "a efectos de": 1,
        "en virtud de": 1,
    }
    assert stats["parentheticals"]["found"] == {"sin embargo": 1, "es decir": 1}
    assert stats["cliches"]["found"] == {"procede a": 1, "dar cumplimiento": 1}
    assert stats["verbal_nouns"]["found"] == {
        "revisión": 1,
        "aprobación": 1,
        "cumplimiento": 1,
        "uso": 1,
    }
    n_words = stats["n_words"]["value"]
    for name in ("compound_prepositions", "parentheticals", "cliches"):
        assert stats[name]["count"] == sum(stats[name]["found"].values())
        assert stats[name]["value"] == clean(100 * stats[name]["count"] / n_words)
    assert "found - the words and phrases found" in stats["cliches"]["description"]
    assert "count" not in stats["water"]


def test_style_found_top(monkeypatch):
    monkeypatch.setattr("ests_mcp.groups.style.TOP_FOUND", 2)
    stats, _ = style_group(
        Analysis("La revisión, la revisión, la revisión, la aprobación, el uso.")
    )
    assert stats["verbal_nouns"]["count"] == 5
    assert stats["verbal_nouns"]["found"] == {"revisión": 3, "aprobación": 1}


def test_verbal_noun_examples():
    """The nouns the note names are counted, all but the frequent nouns of other origins"""
    note = STYLE_NOTES["verbal_nouns"]
    derived, others, sifted = re.findall(r"\((\w+(?:, \w+)+)\)", note)
    text = "\n".join(f"Hay {noun}." for noun in ", ".join((derived, others, sifted)).split(", "))
    found = style_group(Analysis(text))[0]["verbal_nouns"]["found"]
    assert set(found) == {*derived.split(", "), *sifted.split(", ")}
