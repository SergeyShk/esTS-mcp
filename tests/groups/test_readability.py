from ests import BasicStats, ReadabilityStats

from ests_mcp.analysis import NO_WORDS_WARNING, Analysis, Options, clean
from ests_mcp.groups.basic import basic_group
from ests_mcp.groups.readability import READABILITY_STATS, readability_group

RIDDLE = (
    "Pies no tengo, ando; boca no tengo, hablo: cuándo dormir, cuándo levantarse, "
    "cuándo empezar labores"
)


def test_readability_group():
    stats, _ = readability_group(Analysis(RIDDLE))
    rs = ReadabilityStats(RIDDLE)
    assert list(stats) == list(READABILITY_STATS)
    assert set(READABILITY_STATS) == set(ReadabilityStats.stats_desc)
    assert {name: item["value"] for name, item in stats.items()} == {
        name: clean(value) for name, value in rs.get_stats().items()
    }
    assert stats["sol_grade"]["description"] == (
        f"SOL grade: the SMOG index by the words of {rs.smog_complex_syl_factor} or more "
        "syllables per sentence, converted to Spanish by Contreras et al.; years of schooling"
    )
    assert f"{rs.lix_long_word_letter_factor} or more letters" in stats["rix"]["description"]
    assert f"at {rs.reading_speed} words per minute" in stats["reading_time"]["description"]
    assert all("{" not in item["description"] for item in stats.values())
    for name, item in stats.items():
        assert item.get("interpretation") == rs.describe(name)
    assert stats["consensus_grade"]["interpretation"] == "ESO (12-16 years)"
    assert stats["crawford_grade"]["interpretation"] == "primary school, grades 4-6 (9-12 years)"
    assert stats["flesch_reading_ease"]["interpretation"] == "normal"
    assert stats["mu_index"]["interpretation"] == "muy fácil"
    assert stats["lix"]["interpretation"] == "easy texts, fiction, newspaper articles"
    assert "interpretation" not in stats["gutierrez_polini_index"]
    assert "interpretation" not in stats["reading_time"]


def test_readability_preset():
    """The preset sets the coefficients and the scale of the reading ease"""
    stats, _ = readability_group(Analysis(RIDDLE, Options(preset="classic")))
    classic = ReadabilityStats(RIDDLE, preset="classic")
    assert stats["flesch_reading_ease"]["value"] == clean(classic.flesch_reading_ease)
    assert classic.flesch_reading_ease != ReadabilityStats(RIDDLE).flesch_reading_ease
    assert stats["flesch_reading_ease"]["interpretation"] == classic.describe(
        "flesch_reading_ease"
    )
    assert "Fernández Huerta" in stats["flesch_reading_ease"]["description"]
    general, _ = readability_group(Analysis(RIDDLE))
    assert "Szigriszt-Pazos" in general["flesch_reading_ease"]["description"]


def test_readability_numbers():
    """Numbers are not words of the formulas, as in ReadabilityStats of esTS, while basic counts them"""
    text = "En 2026 el 3.º curso leyó 1 250 000 páginas. Es mucho."
    analysis = Analysis(text)
    stats, _ = readability_group(analysis)
    grade = stats["crawford_grade"]["value"]
    assert grade == clean(ReadabilityStats(text).crawford_grade)
    assert grade != clean(ReadabilityStats(BasicStats(text)).crawford_grade)
    assert basic_group(analysis)[0]["n_words"]["value"] == BasicStats(text).n_words


def test_readability_numbers_only():
    """Numbers are not words for the formulas: the group is empty, the call does not fail"""
    expected = ({}, [NO_WORDS_WARNING.format(group="readability")])
    assert readability_group(Analysis("123 456 7.89 2024")) == expected


def test_readability_warnings(semillas):
    _, warnings = readability_group(Analysis(RIDDLE))
    (sentences,) = warnings
    assert sentences.startswith("Sentences in the text: 1, fewer than 30. The readability")
    assert "the consensus grade included" in sentences
    assert readability_group(Analysis(semillas))[1] == []


def test_readability_mu_undefined():
    """Legibilidad µ is undefined on one word or words of one length"""
    stats, warnings = readability_group(Analysis("Hola."))
    assert stats["mu_index"]["value"] is None
    assert "interpretation" not in stats["mu_index"]
    assert warnings[0] == (
        "Undefined on this text: mu_index - Legibilidad µ needs two or more words, not all of "
        "one length"
    )


def test_readability_no_punctuation():
    """A text without periods has no sentences to measure"""
    warning = readability_group(Analysis("gato perro " * 101))[1][0]
    assert warning.startswith("The sentences have more than 100 words on average")
    assert "consensus_grade" in warning.names
    assert "mu_index" not in warning.names
