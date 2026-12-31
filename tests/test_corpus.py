import json
from collections import Counter
from typing import get_args

import pytest
from anyts.constants import (
    COLLOCATION_MEASURES as CORE_COLLOCATION_MEASURES,
    DISPERSION_STATS_DESC,
)
from ests.corpus import collocations as ests_collocations, dispersion as ests_dispersion
from fastmcp.exceptions import ToolError

from ests_mcp.analysis import clean
from ests_mcp.corpus import (
    COLLOCATION_MEASURES,
    DISPERSION_FIELDS,
    CollocationMeasure,
    collocations,
    dispersion,
    kwic,
    lemma_warnings,
    one_word,
    sentence_words,
    text_words,
)

TEXT = (
    "El gato duerme. Los gatos juegan en el jardín, y el gato mira a los gatos. El perro duerme."
)
LANGUAGE_WARNING = "Word forms of the Spanish dictionary - only "


def test_kwic():
    result = kwic("gato", TEXT, window=2)
    assert result == {
        "n_matches": 2,
        "matches": [
            {"left": "El", "keyword": "gato", "right": "duerme. Los"},
            {"left": "y el", "keyword": "gato", "right": "mira a"},
        ],
        "warnings": [],
    }
    assert kwic("gato", TEXT, by_lemma=True)["n_matches"] == 4


def test_kwic_accents():
    """An accent is part of the word form: solo and sólo are two words"""
    assert kwic("sólo", "Solo vino. Sólo vino.")["n_matches"] == 1


def test_kwic_limit():
    result = kwic("gato", TEXT, by_lemma=True, limit=3)
    assert len(result["matches"]) == 3
    assert result["warnings"] == [
        "Occurrences: 4, the first 3 are shown; the parameter limit gives more lines"
    ]


def test_kwic_max_limit(monkeypatch):
    monkeypatch.setattr("ests_mcp.corpus.KWIC_LIMIT", 3)
    result = kwic("gato", TEXT, by_lemma=True, limit=3)
    assert result["warnings"] == [
        "Occurrences: 4, the first 3 are shown; no more than 3 lines are shown per call"
    ]


def test_kwic_budget(monkeypatch):
    """The size of the response is limited: fewer lines than limit, and the warning advises a smaller window"""
    monkeypatch.setattr("ests_mcp.corpus.RESPONSE_BUDGET", 40)
    result = kwic("gato", TEXT, by_lemma=True, window=3)
    assert 1 <= len(result["matches"]) < 4
    assert result["warnings"] == [
        f"Occurrences: 4, the first {len(result['matches'])} are shown: the response is limited "
        "to 40 characters of lines; decrease window to see more lines"
    ]


def test_kwic_budget_json(monkeypatch):
    """The budget counts the lines as JSON, with the keys and the quotes"""
    lines = kwic("gato", TEXT, by_lemma=True, window=3)["matches"]
    sizes = [len(json.dumps(line, ensure_ascii=False)) for line in lines]
    monkeypatch.setattr("ests_mcp.corpus.RESPONSE_BUDGET", sizes[0] + sizes[1])
    assert kwic("gato", TEXT, by_lemma=True, window=3)["matches"] == lines[:2]


def test_kwic_not_found():
    """Without occurrences of the word form the warning points to the search by lemma"""
    assert kwic("gatas", TEXT)["warnings"] == [
        "No occurrences. The search went by the word form: by_lemma finds the other forms of "
        "the word"
    ]
    assert kwic("caballo", TEXT, by_lemma=True)["warnings"] == []


def test_kwic_errors():
    with pytest.raises(ToolError):
        kwic("...", TEXT)


def test_text_words_abbreviations():
    """An abbreviation has one lemma with the period and without it, which the end of a sentence splits off"""
    assert text_words("Vino el Sr. Hoy el Sr. García come.", lemmatize=True) == (
        "venir",
        "el",
        "sr",
        "hoy",
        "el",
        "sr",
        "garcía",
        "comer",
    )
    assert text_words("Vino el Sr. Hoy el Sr. García come.", lemmatize=False)[2:6] == (
        "sr",
        "hoy",
        "el",
        "sr",
    )


def test_words_typeset():
    """The ligatures, soft hyphens and decomposed letters of a PDF are those of a plain text"""
    plain = "La edición final de la oficina. Una canción."
    typeset = "La edicio\u0301n ﬁnal de la o\u00adﬁcina. Una can\u00adción."
    for lemmatize in (True, False):
        assert sentence_words(typeset, lemmatize) == sentence_words(plain, lemmatize)


def test_query_abbreviation():
    """An abbreviation of the query is the word of the text with and without lemmatize"""
    text = "Vino D. Pedro. Habló con D. Pedro. Luego habló D."
    for lemmatize in (True, False):
        found = dispersion(text, words=["D."], parts=2, lemmatize=lemmatize)["words"][0]
        assert (found["word"], found["freq"]) == ("d", 3)


def test_lemma_warnings():
    """The occurrences of a form with another lemma are left out, and the response says how many"""
    text = "El vino tinto es bueno. El vino está frío. Mi padre vino tarde."
    expected = (
        "vino: 2 of the 3 occurrences of the form have the lemma vino and are counted, the "
        "others are read as venir (1); lemmatize=false counts the form"
    )
    assert expected in dispersion(text, words=["vino"])["warnings"]
    assert expected in collocations(text, node="vino", min_freq=1)["warnings"]
    for result in (
        dispersion(text, words=["vino"], lemmatize=False),
        collocations(text, node="vino", min_freq=1, lemmatize=False),
        dispersion(text, words=["padre", "mar"]),
    ):
        assert not any("occurrences of the form" in item for item in result["warnings"])


@pytest.mark.parametrize("window", [1, 5])
def test_collocations_chance(semillas, window):
    """The pairs below the critical value of G², divided by the window as the frequency of a pair"""
    result = collocations(semillas, measure="log_likelihood", window=window, top_n=200)
    critical = 3.84 / window
    chance = sum(abs(item["score"]) < critical for item in result["collocations"])
    assert 0 < chance < len(result["collocations"])
    assert result["warnings"][-1].endswith(
        f"{critical:.3g}): {chance} of {len(result['collocations'])}"
    )
    assert f"window of {window}: {critical:.3g} - p < 0.05, " in result["measure"]
    strong = collocations(semillas, measure="log_likelihood", window=window, top_n=1)
    assert strong["warnings"] == []


def test_collocations(semillas):
    result = collocations(semillas, top_n=5)
    expected = ests_collocations(text_words(semillas, lemmatize=True), top_n=5)
    assert result["n_words"] == 252
    assert [
        (pair["left"], pair["right"], pair["freq_pair"], pair["score"])
        for pair in result["collocations"]
    ] == [(pair.left, pair.right, pair.freq_pair, clean(pair.score)) for pair in expected]
    assert result["measure"].startswith("logdice: logDice (Rychlý 2008)")
    assert "always stands side by side gets 11.7," in result["measure"]
    assert result["warnings"] == []


def test_collocations_node(semillas):
    """The node goes to its lemma, as the words of the text"""
    result = collocations(semillas, node="Semillas", min_freq=1, top_n=3)
    assert result["collocations"]
    assert all("semilla" in (pair["left"], pair["right"]) for pair in result["collocations"])
    assert collocations(semillas, node="Semilla", lemmatize=False, min_freq=1)["collocations"]
    with pytest.raises(ToolError, match=r"^One word is needed, got 'una semilla'$"):
        collocations(semillas, node="una semilla")


def test_collocations_side(semillas):
    """side keeps the words on one side of node; without node it is an error of esTS"""
    left = collocations(semillas, node="semilla", side="left", min_freq=1)["collocations"]
    right = collocations(semillas, node="semilla", side="right", min_freq=1)["collocations"]
    assert left and right
    assert all(pair["right"] == "semilla" for pair in left)
    assert all(pair["left"] == "semilla" for pair in right)
    with pytest.raises(ToolError, match=r"^A side needs a node$"):
        collocations(semillas, side="left")


def test_collocations_measures():
    assert list(get_args(CollocationMeasure)) == list(COLLOCATION_MEASURES)
    assert set(COLLOCATION_MEASURES) == set(CORE_COLLOCATION_MEASURES)
    result = collocations(TEXT, window=1, measure="mi", min_freq=1)
    assert result["measure"].startswith("mi: mutual information MI")


def test_collocations_window_scales():
    """The scales of the Dice measures depend on the window: the frequency of a pair is divided by window"""
    assert "always stands side by side gets 0.2," in collocations(TEXT, measure="dice")["measure"]
    assert "gets 1," in collocations(TEXT, window=1, measure="min_sensitivity")["measure"]


def test_collocations_absent_node(semillas):
    assert collocations(semillas, node="perro", min_freq=1)["warnings"] == [
        "The word is not in the text: perro"
    ]
    assert collocations(semillas, node="Perros", min_freq=1)["warnings"] == [
        "The word is not in the text: Perros (perro)"
    ]


def test_collocations_not_found():
    result = collocations(TEXT, min_freq=10)
    assert result["collocations"] == []
    assert result["warnings"] == [
        "No pairs occur together 10 times or more at a distance of up to 5 words: decrease "
        "min_freq or increase window"
    ]


def test_dispersion(semillas):
    result = dispersion(semillas, words=["Semillas", "semilla", "el", "perro"], parts=5)
    sequence = text_words(semillas, lemmatize=True)
    assert result["n_words"] == len(sequence)
    assert [item["word"] for item in result["words"]] == ["semilla", "el", "perro"]
    expected = ests_dispersion(sequence, parts=5, word="el")[0]
    assert result["words"][1] == {"word": "el", "freq": expected.freq} | {
        field: clean(getattr(expected, field)) for field in DISPERSION_FIELDS
    }
    assert result["words"][2]["freq"] == 0
    assert result["words"][2]["dp"] is None
    assert result["warnings"] == [
        "The words are not in the text: perro",
        "The frequency of the words is below the number of parts (5): semilla. Such a word "
        "cannot get into every part, and the measures of dispersion show concentration even "
        "with the most even spread; for them decrease parts",
    ]


def test_dispersion_frequent(semillas):
    """A word at least as frequent as the number of parts gets no warning"""
    assert dispersion(semillas, words=["el"], parts=5)["warnings"] == []


def test_dispersion_top(semillas):
    result = dispersion(semillas, top_n=3)
    assert [item["word"] for item in result["words"]] == ["el", "uno", "él"]
    assert set(DISPERSION_FIELDS) == set(DISPERSION_STATS_DESC)


def test_dispersion_errors():
    with pytest.raises(ToolError, match=r"^There must be at least two parts"):
        dispersion("El gato", parts=5)


def test_query_lemma_in_text():
    """A word of the query without context is the one of its lemmas that occurs in the text"""
    came = "¿Vino tu hermano? No vino nadie. Mi hermano vino tarde."
    assert collocations(came, node="vino", min_freq=1)["warnings"] == []
    found = dispersion(came, words=["vino"], parts=2)["words"][0]
    assert (found["word"], found["freq"]) == ("venir", 3)
    # The word form of the query is a lemma itself and occurs in the text: it goes before the other lemma
    wine = "El vino tinto es bueno. Bebo vino. Mi padre vino."
    assert dispersion(wine, words=["vino"], parts=2)["words"][0]["word"] == "vino"
    # The lemma that is spelled as the form belongs to another word: every vino here is venir
    other = "¿Vino tu hermano? No vino nadie. Me gustan los vinos."
    found = dispersion(other, words=["vino"], parts=2)["words"][0]
    assert (found["word"], found["freq"]) == ("venir", 2)
    # One occurrence of the form with another lemma does not outweigh the lemma of the query
    works = "Los trabajos de campo son duros. Estos trabajos cansan, y otros trabajos no. Yo trabajo mucho."
    result = dispersion(works, words=["trabajo"], parts=2)
    assert (result["words"][0]["word"], result["words"][0]["freq"]) == ("trabajo", 3)
    assert any("are read as trabajar (1)" in item for item in result["warnings"])
    # Without the form in the text the lemma of the query goes before a more frequent one
    absent = "Me gustan los vinos. Viene mi padre. Vienen mis hermanos."
    assert dispersion(absent, words=["vino"], parts=2)["words"][0]["word"] == "vino"


def test_query_name():
    """A name of the query is the name of the text, not the lemma of another word (Bailén - bailar)"""
    text = (
        "La batalla de Bailén fue en julio. Después de Bailén, el general batió a los franceses."
    )
    for word in ("Bailén", "bailén"):
        found = dispersion(text, words=[word], parts=2)["words"][0]
        assert (found["word"], found["freq"]) == ("bailén", 2)


def test_query_lemma_of_form():
    """A word of the query goes by the lemma its form has in the text, not by a frequent lemma of another word"""
    text = "Yo sé que él es alto. Es mi amigo y es bueno. Sé que las armas pesan. Armó la mesa. Armaba sillas."
    result = dispersion(text, words=["sé", "armas"], parts=2)
    assert [item["word"] for item in result["words"]] == ["saber", "arma"]
    assert not any("occurrences of the form" in item for item in result["warnings"])
    # A form absent from the text goes by the most frequent there of its lemmas
    came = dispersion("Viene mi padre. Vienen mis hermanos.", words=["vino"], parts=2)
    assert came["words"][0]["word"] == "venir"


def test_lemma_warnings_share():
    """One occurrence of a hundred with another lemma is not worth a warning"""
    assert lemma_warnings({"fue": "ser"}, {"fue": Counter(ser=99, ir=1)}) == []
    assert lemma_warnings({"fue": "ser"}, {"fue": Counter(ser=95, ir=5)}) != []


def test_one_word():
    assert one_word("Gatos", lemmatize=True) == "gato"
    assert one_word("Gatos", lemmatize=False) == "gatos"
    with pytest.raises(ToolError):
        one_word("...", lemmatize=True)


def test_language_warnings():
    for tool in (kwic, collocations, dispersion):
        arguments = {"keyword": "cat"} if tool is kwic else {}
        result = tool(text="The cat sleeps and the cat eats and the cat runs", **arguments)
        assert result["warnings"][0].startswith(LANGUAGE_WARNING)


def test_kwic_query_texts(literature):
    """The texts of a query link are searched apart: a line names its text"""
    result = kwic("pájaros", path="ests://datasets/spanish_literature?author=galdós", window=3)
    assert result["n_matches"] == 2 + 12
    first, second, third = result["matches"][:3]
    assert (first["title"], second["title"], third["title"]) == ("Texto 1", "Texto 1", "Texto 2")
    assert first["path"] == "ests://datasets/spanish_literature/0"
    assert second["right"] == ""
    assert third["left"] == "miraba a los"
    assert "path" not in kwic("gato", TEXT)["matches"][0]
    (line,) = kwic("pájaros", path="ests://datasets/spanish_literature/0")["matches"][:1]
    assert "path" not in line


def test_dispersion_query_texts(literature):
    """The parts of the dispersion of a query link are its texts, not parts"""
    result = dispersion(
        path="ests://datasets/spanish_literature?genre=prose", words=["gato"], parts=5
    )
    assert result["n_parts"] == 4
    assert result["words"][0]["freq"] == 2 + 12 + 3 + 4
    assert result["words"][0]["dp"] == 0
    assert result["warnings"] == []
    assert dispersion(TEXT, parts=2)["n_parts"] == 2
