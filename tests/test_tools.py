import re

import ests
import pytest
from fastmcp.exceptions import ToolError

from ests_mcp.analysis import NO_WORDS_WARNING, UNDEFINED_PREFIX, Analysis, Options
from ests_mcp.groups import GROUPS
from ests_mcp.tools import analyze_text

TEXT = "El perro come carne. La niña juega en el parque."
PROSE = "ests://datasets/spanish_literature?genre=prose"


def test_analyze_text():
    analysis = Analysis(TEXT)
    basic, _ = GROUPS["basic"](analysis)
    readability, readability_warnings = GROUPS["readability"](analysis)
    assert analyze_text(TEXT) == {
        "basic": basic,
        "readability": readability,
        "warnings": readability_warnings,
    }


def test_analyze_text_options():
    result = analyze_text(
        TEXT,
        groups=("diversity", "basic", "basic"),
        distributions=True,
        readability_preset="classic",
    )
    assert list(result) == ["diversity", "basic", "warnings"]
    assert result["basic"] == GROUPS["basic"](Analysis(TEXT, Options(distributions=True)))[0]
    classic = analyze_text(TEXT, groups=("readability",), readability_preset="classic")
    assert (
        classic["readability"]
        == GROUPS["readability"](Analysis(TEXT, Options(preset="classic")))[0]
    )


def test_analyze_text_group_options():
    """blank_lines reaches the group cohesion and seseo the group verse"""
    text = "El gato duerme.\nEl gato come.\n\nEscucho tu voz\ny somos los dos"
    result = analyze_text(text, groups=("cohesion", "verse"), blank_lines=True, seseo=True)
    options = Options(blank_lines=True, seseo=True)
    assert result["cohesion"] == GROUPS["cohesion"](Analysis(text, options))[0]
    assert result["verse"] == GROUPS["verse"](Analysis(text, options))[0]
    assert result["cohesion"] != analyze_text(text, groups=("cohesion",))["cohesion"]
    assert result["verse"] != analyze_text(text, groups=("verse",))["verse"]


@pytest.fixture
def stats_sources(monkeypatch):
    """What the groups morph and style pass to the classes of esTS"""
    sources = []
    for name in ("MorphStats", "StyleStats"):
        stats = getattr(ests, name)
        monkeypatch.setattr(
            ests, name, lambda source, stats=stats: sources.append(source) or stats(source)
        )
    return sources


def test_analyze_text_parsed_once(semillas, stats_sources):
    """The groups morph and style read the parsed document only if another group needs the parse"""
    groups = ("morph", "style", "cohesion", "syntax")
    apart = {group: GROUPS[group](Analysis(semillas))[0] for group in groups}
    assert stats_sources == [semillas, semillas]
    stats_sources.clear()
    result = analyze_text(semillas, groups=groups)
    assert {group: result[group] for group in groups} == apart
    morph, style = stats_sources
    assert morph is style
    assert not isinstance(morph, str)
    stats_sources.clear()
    analyze_text(semillas, groups=("morph", "style"))
    assert stats_sources == [semillas, semillas]


def test_per_text_parsed_once(literature, stats_sources):
    names = ("morph.p_infinitive", "syntax.tree_depth")
    analyze_text(path=PROSE, per_text=names)
    assert stats_sources
    assert not any(isinstance(source, str) for source in stats_sources)


def test_analyze_text_markup():
    text = f"{TEXT}\n\n```\nfor gato in casa:\n    come(gato)\n```"
    (warning,) = analyze_text(text, groups=("basic",))["warnings"]
    assert warning.startswith("Code, HTML tags, links and rows of tables take ")


def test_analyze_text_warnings():
    warnings = analyze_text("123 456 7.89 2024", groups=("basic", "diversity"))["warnings"]
    assert warnings[0].startswith("The text has no letters")
    assert warnings[1].startswith("Words in the text: 4, fewer than 50")


def test_analyze_text_errors(monkeypatch):
    with pytest.raises(ToolError, match=r"^The data source has no words$"):
        analyze_text("...")
    monkeypatch.setenv("ESTS_MCP_MAX_TEXT_LENGTH", "10")
    with pytest.raises(ToolError, match="limit: 10"):
        analyze_text(TEXT)


def test_analyze_text_descriptions():
    groups = tuple(GROUPS)
    result = analyze_text(TEXT, groups=groups, descriptions=False)
    full = analyze_text(TEXT, groups=groups)
    for group in groups:
        assert all("description" not in item for item in result[group].values())
        assert {
            name: item | {"description": full[group][name]["description"]}
            for name, item in result[group].items()
        } == full[group]


def test_analyze_text_path(tmp_path):
    path = tmp_path / "text.txt"
    path.write_text(TEXT, encoding="utf-8")
    assert analyze_text(path=str(path)) == analyze_text(TEXT)


def test_analyze_text_no_letters():
    warnings = analyze_text("123 456 7.89 2024", groups=("basic", "readability"))["warnings"]
    assert warnings[0].startswith("The text has no letters")
    assert NO_WORDS_WARNING.format(group="readability") in warnings


def test_per_text(literature):
    """per_text: a row for every text of a query link with the values of the statistics and a summary over the corpus"""
    result = analyze_text(
        path=PROSE, per_text=("basic.n_words", "readability.consensus_grade", "basic.n_words")
    )
    table = result["per_text"]
    assert table["stats"] == ["basic.n_words", "readability.consensus_grade"]
    assert [(row["title"], row["basic.n_words"]) for row in table["rows"]] == [
        ("Texto 1", 12),
        ("Texto 2", 72),
        ("Texto 3", 18),
        ("Texto 4", 24),
    ]
    first = table["rows"][0]
    expected = analyze_text(path=first["path"])["readability"]["consensus_grade"]["value"]
    assert first["readability.consensus_grade"] == expected
    assert table["summary"]["basic.n_words"] == {"n": 4, "mean": 31.5, "min": 12, "max": 72}
    assert set(result) == {"per_text", "warnings"}


@pytest.mark.parametrize(
    ("arguments", "message"),
    [
        ({"text": TEXT}, r"^per_text is computed by a link to a dataset in path"),
        ({"path": "/texts/1.txt"}, r"^per_text is computed by a link to a dataset"),
        ({"path": PROSE, "names": ("n_words",)}, r"is not «group.key»; the groups: basic,"),
        (
            {"path": PROSE, "names": ("basic.n_word",)},
            r"^No text has the statistic basic.n_word; the group basic gave: n_sents, n_words,",
        ),
        (
            {"path": PROSE, "names": ("basic.c_letters",)},
            r"^No text has the statistic basic.c_letters; .*, syllables_entropy; the distributions "
            r"are given with distributions=true$",
        ),
    ],
)
def test_per_text_errors(literature, arguments, message):
    names = arguments.pop("names", ("basic.n_words",))
    with pytest.raises(ToolError, match=message):
        analyze_text(**arguments, per_text=names)


def test_per_text_links(literature):
    """The table comes both from a query link without filters and from a link to one record"""
    names = ("basic.n_words",)
    rows = analyze_text(path="ests://datasets/spanish_literature", per_text=names)["per_text"]
    assert len(rows["rows"]) == 5
    (row,) = analyze_text(path="ests://datasets/spanish_literature/0", per_text=names)["per_text"][
        "rows"
    ]
    assert row["path"] == "ests://datasets/spanish_literature/0"


def test_per_text_partial_key(literature, monkeypatch):
    """A statistic the group gives not for every text is null for the others, not an error"""

    def group(analysis):
        stats = {"n_words": {"value": len(analysis.text)}}
        if analysis.text.count("gato") > 2:
            stats["extra"] = {"value": 1}
        return stats, []

    monkeypatch.setitem(GROUPS, "basic", group)
    result = analyze_text(path=PROSE, per_text=("basic.extra",))
    assert [row["basic.extra"] for row in result["per_text"]["rows"]] == [None, 1, 1, 1]
    assert result["per_text"]["summary"]["basic.extra"] == {"n": 3, "mean": 1, "min": 1, "max": 1}


def test_per_text_warnings(literature):
    """The warnings of the texts are merged by template, of the undefined statistics only the requested ones"""
    warnings = analyze_text(path=PROSE, per_text=("diversity.ttr",))["warnings"]
    assert all(re.search(r" \(texts: \d\)$", warning) for warning in warnings)
    assert any(
        re.search(r"^Words in the text: 12-24, fewer than 50: .* \(texts: 3\)$", warning)
        for warning in warnings
    )
    assert not any(warning.startswith(UNDEFINED_PREFIX) for warning in warnings)


@pytest.mark.parametrize(
    ("name", "shown"),
    [
        ("readability.consensus_grade", ["Sentences in the text: "]),
        ("readability.reading_time", []),
        ("readability.mu_index", ["Sentences in the text: "]),
        ("lexical.mean_ipm", ["The frequency dictionary of Google Books Ngram is not downloaded"]),
        ("lexical.lexical_density", []),
        ("style.spam", ["Words in the text: 12-72, fewer than 200"]),
        ("style.cliches", []),
        ("diversity.hdd", ["Undefined on this text: hdd - ", "Words in the text: 12-24"]),
    ],
)
def test_per_text_other_warnings(literature, name, shown):
    """The warnings about the statistics that are not in the table are left out"""
    warnings = analyze_text(path=PROSE, per_text=(name,))["warnings"]
    assert all(any(item.startswith(start) for item in warnings) for start in shown)
    assert bool(warnings) is bool(shown)


def test_per_text_dictionary_names(literature):
    """The warning about the dictionary names only the statistics of the table"""
    (warning,) = analyze_text(path=PROSE, per_text=("lexical.mean_ipm",))["warnings"]
    assert "not downloaded: the metrics mean_ipm are not computed" in warning


def test_per_text_dicts(sonnets):
    """The summary of a dictionary statistic is the frequencies summed over the texts, of a string - the counts"""
    result = analyze_text(
        path="ests://datasets/spanish_sonnets",
        per_text=("morph.pos", "verse.rhyme_schemes", "verse.meter"),
    )
    rows = result["per_text"]["rows"]
    summary = result["per_text"]["summary"]
    totals = summary["morph.pos"]["totals"]
    assert totals["Noun"] == sum(row["morph.pos"].get("Noun", 0) for row in rows)
    assert summary["verse.rhyme_schemes"]["totals"]["ABBA"] == 2
    assert summary["verse.meter"] == {
        "n": 3,
        "counts": {"endecasílabo": 1, "octosílabo": 1, "eneasílabo": 1},
    }


def test_per_text_budget(sonnets, monkeypatch):
    """The rows are limited in size, and the summary still covers all the texts"""
    monkeypatch.setattr("ests_mcp.tools.RESPONSE_BUDGET", 200)
    result = analyze_text(path="ests://datasets/spanish_sonnets", per_text=("morph.pos",))
    table = result["per_text"]
    assert 1 <= len(table["rows"]) < 3
    assert table["summary"]["morph.pos"]["n"] == 3
    assert result["warnings"][0] == (
        f"Rows: {len(table['rows'])} of 3 are shown: the response is limited to 200 characters "
        "of rows, and the summary covers all the texts; narrow the query or pass fewer "
        "statistics to see more rows"
    )


def test_repeated_warning():
    """Several groups warn about lost punctuation, and the response has one warning"""
    groups = ("readability", "syntax", "unadapted_readability")
    warnings = analyze_text("gato perro " * 101, groups=groups)["warnings"]
    assert sum(item.startswith("The sentences have more than 100 words") for item in warnings) == 1
