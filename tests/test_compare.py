from pathlib import Path
from typing import get_args

import ests.corpus
import pandas as pd
import pytest
from anyts.constants import G2_CRITICAL_VALUES, KEYNESS_MEASURES as CORE_KEYNESS_MEASURES
from ests.corpus import compare_corpora, keyness as ests_keyness, text_features
from ests.datasets import FreqDict
from fastmcp.exceptions import ToolError

from ests_mcp.analysis import clean
from ests_mcp.compare import (
    COMPARISON_FIELDS,
    KEYNESS_MEASURES,
    KEYWORD_FIELDS,
    KeynessMeasure,
    auto_window,
    compare_texts,
    keyness,
)
from ests_mcp.corpus import sentence_words
from tests.conftest import GATO, REDONDILLAS
from tests.test_corpus import LANGUAGE_WARNING

REFERENCE = "El perro duerme. El gato mira al perro, y el perro duerme en la casa. El perro se va."
# Two redondillas of 39 words, six times: 234 words
POEM = (REDONDILLAS + "\n\n") * 6


def rows(keywords):
    return [
        {"word": item.word} | {field: clean(getattr(item, field)) for field in KEYWORD_FIELDS}
        for item in keywords
    ]


def test_keyness_dictionary(dicts):
    """The default reference is the frequency dictionary: esTS reads the text in context"""
    result = keyness(GATO, min_freq=1)
    expected = ests_keyness(GATO, FreqDict(data_dir=dicts), top_n=20)
    assert result["n_words"] == 6
    assert result["reference"] == (
        "The frequency dictionary of Google Books Ngram (Spanish books of 1980-2019, "
        "63 billion words)"
    )
    assert result["keywords"] == rows(expected)
    assert result["keywords"][0]["word"] == "gato"
    assert result["warnings"] == [
        "Keywords with p_value of 0.05 or more: el, a - their difference from the reference can "
        "be chance; a longer text gives more reliable keywords"
    ]


def test_keyness_without_dictionary(data_dir):
    with pytest.raises(ToolError) as info:
        keyness(GATO)
    message = str(info.value)
    assert message.startswith(
        "The frequency dictionary of Google Books Ngram is not downloaded: the keywords are not "
        "computed"
    )
    assert "ests-mcp download" in message
    assert message.endswith("the reference can also be another text (reference)")


def test_keyness_reference():
    result = keyness(REFERENCE, reference=GATO, min_freq=1)
    expected = ests_keyness(
        sentence_words(REFERENCE, lemmatize=True), sentence_words(GATO, lemmatize=True), top_n=20
    )
    assert result["reference"] == "Reference text, 6 words"
    assert result["keywords"] == rows(expected)
    assert result["keywords"][0]["word"] == "perro"
    negative = keyness(REFERENCE, reference=GATO, positive=False, min_freq=1)
    assert all(item["g2"] < 0 for item in negative["keywords"])


def test_keyness_ngrams():
    """Phrases of n consecutive words within a sentence, with a space, as in the text"""
    result = keyness(REFERENCE, reference=GATO, n=2, min_freq=1, top_n=3)
    expected = ests_keyness(
        sentence_words(REFERENCE, lemmatize=True),
        sentence_words(GATO, lemmatize=True),
        n=2,
        top_n=3,
    )
    assert [item["word"] for item in result["keywords"]] == [
        keyword.word.replace("_", " ") for keyword in expected
    ]
    assert all(" " in item["word"] for item in result["keywords"])


def test_keyness_ngrams_sentences():
    """A phrase does not run across the end of a sentence"""
    result = keyness(
        "Ana canta. Luis baila. " * 3, reference=GATO, n=2, min_freq=1, lemmatize=False
    )
    assert [item["word"] for item in result["keywords"]] == ["ana canta", "luis baila"]
    assert result["n_words"] == 12


def test_keyness_ngrams_dictionary(dicts):
    with pytest.raises(ToolError, match=r"^The frequency dictionary holds words: the n-grams"):
        keyness(REFERENCE, n=2)


def test_keyness_measures():
    assert list(get_args(KeynessMeasure)) == list(KEYNESS_MEASURES)
    assert set(KEYNESS_MEASURES) == set(CORE_KEYNESS_MEASURES)
    measure = keyness(REFERENCE, reference=GATO)["measure"]
    for level, value in G2_CRITICAL_VALUES.items():
        assert f"{value} - p < {level}" in measure
    result = keyness(REFERENCE, reference=GATO, measure="log_ratio", min_freq=1)
    assert result["measure"].startswith("log_ratio: Log Ratio (Hardie 2014)")
    assert "a zero frequency in the reference is replaced with 0.5" in result["measure"]
    assert [item["score"] for item in result["keywords"]] == [
        item["log_ratio"] for item in result["keywords"]
    ]


def test_keyness_no_keywords():
    """With min_freq=1 there is nothing to decrease: the warning says there are no such words"""
    assert keyness(GATO, reference=GATO, min_freq=1)["warnings"] == [
        "No words are more frequent in the text than in the reference"
    ]
    assert keyness(GATO, reference=GATO, positive=False)["warnings"] == [
        "No words are less frequent in the text than in the reference"
    ]


def test_keyness_rare():
    """The advice to decrease min_freq comes only when there are keywords with min_freq=1"""
    result = keyness(REFERENCE, reference="The cat sleeps on the mat and the dog", min_freq=10)
    assert result["warnings"][0].startswith("Reference: Word forms of the Spanish dictionary")
    assert result["warnings"][1:] == [
        "No keywords with a frequency of 10 or more: decrease min_freq"
    ]


def test_keyness_dictionary_words(dicts):
    """Against the dictionary numbers and words with a hyphen are not compared nor counted in n_words"""
    assert keyness(f"{GATO} en 2020 con Wi-Fi", min_freq=1)["n_words"] == 8
    with pytest.raises(ToolError, match=r"^Only the words of Spanish letters are compared"):
        keyness("2020 Wi-Fi 3,5")


@pytest.mark.parametrize(
    ("text", "reference", "message"),
    [
        ("...", GATO, r"^The text has no words$"),
        (GATO, "...", r"^The reference has no words$"),
        (GATO, "", r"^Reference is not given: pass a text or a path to a file$"),
    ],
    ids=["text", "reference", "empty-reference"],
)
def test_keyness_reference_errors(text, reference, message):
    with pytest.raises(ToolError, match=message):
        keyness(text, reference=reference)


def test_keyness_paths(tmp_path):
    text, reference = tmp_path / "text.txt", tmp_path / "reference.txt"
    text.write_text(REFERENCE, encoding="utf-8")
    reference.write_text(GATO, encoding="utf-8")
    result = keyness(path=str(text), reference_path=str(reference), min_freq=1)
    assert result == keyness(REFERENCE, reference=GATO, min_freq=1)


def test_compare_texts(semillas):
    a, b = [semillas] * 5, [POEM] * 5
    result = compare_texts(a, b, window=100, top_n=5)
    table = compare_corpora(a, b, window=100, labels=("A", "B"))
    assert result["window"] == 100
    assert result["n_windows"] == {"a": 10, "b": 10}
    assert result["n_texts"] == {"a": 5, "b": 5}
    by_feature = dict(table.iterrows())
    for item in result["features"]:
        row = by_feature[item["feature"]]
        assert item == {"feature": item["feature"]} | {
            field: clean(float(row[column])) for field, column in COMPARISON_FIELDS.items()
        }
    assert abs(result["features"][0]["cliff_delta"]) == table["cliff_delta"].abs().max()
    assert result["features"][0]["p_holm"] < 0.05


def test_compare_texts_description(semillas):
    """The description names the number of the features of esTS and all their prefixes"""
    features = text_features(semillas)
    assert f"{len(features)} features of esTS are computed" in compare_texts.__doc__
    for prefix in {name.split("_")[0] for name in features}:
        assert f"{prefix}_ - " in compare_texts.__doc__


def test_compare_texts_ties(semillas):
    """With equal Cliff's delta the feature with the larger relative difference of the medians goes first"""
    result = compare_texts([semillas], [POEM], window=100, top_n=10)
    features = result["features"]
    assert all(abs(item["cliff_delta"]) == 1 for item in features)
    relative = [
        abs(item["median_diff"]) / max(abs(item["mean_a"]), abs(item["mean_b"]))
        for item in features
    ]
    assert relative == sorted(relative, reverse=True)
    assert result["warnings"][-1].startswith(
        "Beyond top_n there are 104 more features with the same absolute Cliff's delta 1.0: "
    )
    everything = compare_texts([semillas], [POEM], window=100, top_n=200)
    assert not any(item.startswith("Beyond top_n") for item in everything["warnings"])


def test_compare_texts_significant_first(semillas, monkeypatch):
    """The significant features go first, as in esTS: a rare feature with a chance large delta
    does not overtake them, and a feature without statistics goes last"""
    table = pd.DataFrame(
        {
            "n_texts_A": 2,
            "n_texts_B": 2,
            "mean_A": [1.0, 1.0, 1.0, 1.0],
            "mean_B": [2.0, 2.0, 2.0, 2.0],
            "median_diff": [-1.0, -1.0, -1.0, float("nan")],
            "ci_low": float("nan"),
            "ci_high": float("nan"),
            "cliff_delta": [-1.0, 0.5, -0.8, float("nan")],
            "p_holm": [1.0, 0.02, 0.01, float("nan")],
        },
        index=["rare", "weak", "strong", "empty"],
    )
    monkeypatch.setattr(ests.corpus, "compare_corpora", lambda *args, **kwargs: table)
    result = compare_texts([semillas] * 2, [semillas] * 2, window=100)
    assert [item["feature"] for item in result["features"]] == ["strong", "weak", "rare", "empty"]


def test_compare_texts_single_texts(semillas):
    """Two windows of one text: the caveats about one text and about no significance"""
    result = compare_texts([semillas], [POEM], window=100)
    assert result["n_windows"] == {"a": 2, "b": 2}
    assert result["n_texts"] == {"a": 1, "b": 1}
    assert result["features"][0]["ci_low"] is None
    one_text, not_significant = (
        next(item for item in result["warnings"] if item.startswith(start))
        for start in ("Corpus A has one text", "No difference is significant")
    )
    assert one_text.startswith(
        "Corpus A has one text: the interval of the difference of the medians is undefined"
    )
    assert not_significant.startswith("No difference is significant after Holm's correction")
    assert "windows in A: 2, in B: 2" in not_significant


def test_compare_texts_lost_rests(semillas):
    """The rests of the texts shorter than a window are not compared: the response says how many words"""
    result = compare_texts([semillas], [POEM] * 2, window=125)
    assert [item for item in result["warnings"] if item.startswith("The words")] == [
        "The words of corpus B in the rests of the texts shorter than a window of 125 words are "
        "left out of the comparison: 218 of 468 words; a smaller window loses less text"
    ]
    auto = compare_texts([semillas], [POEM])
    assert not any(item.startswith("The words") for item in auto["warnings"])


def test_compare_texts_lost_words(semillas):
    """The loss is counted over the whole corpus: the texts shorter than a window too"""
    warnings = compare_texts([semillas, REDONDILLAS], [POEM], window=100)["warnings"]
    assert next(item for item in warnings if item.startswith("The words")) == (
        "The words of corpus A in the rests of the texts and the texts shorter than a window of "
        "100 words are left out of the comparison: 91 of 291 words; a window below 100 words is "
        "not allowed, whole_texts=true compares the whole texts"
    )


def test_compare_texts_min_window(semillas):
    """With the smallest window there is no advice to decrease it"""
    warnings = compare_texts([semillas], [POEM], window=100)["warnings"]
    assert [item for item in warnings if item.startswith("The words")] == [
        f"The words of corpus {label} in the rests of the texts shorter than a window of 100 "
        f"words are left out of the comparison: {lost} of {total} words; a window below 100 "
        "words is not allowed, whole_texts=true compares the whole texts"
        for label, lost, total in (("A", 52, 252), ("B", 34, 234))
    ]
    significance = next(item for item in warnings if item.startswith("No difference"))
    assert "it needs more text, and Cliff's delta" in significance


def test_compare_texts_auto_window(semillas):
    """The window by the shortest text: it has 234 words and splits into two windows of 117"""
    result = compare_texts([semillas], [POEM])
    assert result["window"] == auto_window({"A": [234], "B": [234]}) == 117
    assert result["n_windows"] == {"a": 2, "b": 2}


def test_compare_texts_whole(semillas):
    result = compare_texts([semillas, semillas * 2], [POEM, POEM * 2], whole_texts=True)
    assert result["window"] is None
    assert result["n_windows"] == result["n_texts"] == {"a": 2, "b": 2}
    assert any("it needs more texts, and Cliff's delta" in item for item in result["warnings"])


def test_compare_texts_equal(semillas):
    """Without a difference 20 windows of 4000 words are enough to say so, the texts shorter than one do not count"""
    result = compare_texts([semillas * 16], [semillas * 16], window=200)
    assert result["n_windows"] == {"a": 20, "b": 20}
    assert {item["cliff_delta"] for item in result["features"]} == {0.0}
    assert result["warnings"][-1].endswith(
        "in A: 20, in B: 20. There is enough text, and no difference of the corpora is found"
    )
    short = [REDONDILLAS] * 60
    few_words = compare_texts([semillas * 13, *short], [semillas * 16], window=150)
    few_windows = compare_texts([semillas * 16], [semillas * 16], window=250)
    whole = compare_texts([POEM] * 15, [POEM] * 15, whole_texts=True)
    for less, a, needed in (
        (few_words, 21, "more text"),
        (few_windows, 16, "more text"),
        (compare_texts([semillas], [semillas]), 2, "more text"),
        (whole, 15, "more texts"),
    ):
        assert less["n_windows"]["a"] == a
        expected = (
            f"So little text does not show that the corpora are alike: it needs {needed}, and"
        )
        assert any(expected in warning for warning in less["warnings"])


@pytest.mark.parametrize(
    ("a", "b", "window"),
    [
        ([950], [950], 105),
        ([1000], [1000], 100),
        ([4000], [4000], 400),
        ([9500], [9500], 950),
        ([20_000], [20_000], 1000),
        ([600] * 4, [5000], 200),
        ([1500] * 10, [1500] * 10, 750),
        ([300], [5000], 100),
        ([600, 0, *[1000] * 20], [1000] * 20, 300),
    ],
)
def test_auto_window(a, b, window):
    """The default window gives 10 windows; the rests of the texts do not add up, and with few words they are not lost"""
    assert auto_window({"A": a, "B": b}) == auto_window({"A": b, "B": a}) == window


@pytest.fixture
def comparison(semillas, monkeypatch):
    """The comparison without the features: a table of one difference with the given p_holm"""

    def compare(a, b, p_holm=1.0, **kwargs):
        row = dict.fromkeys(COMPARISON_FIELDS.values(), 1.0) | {"p_holm": p_holm}
        counts = {"n_texts_A": len(a), "n_texts_B": len(b)}
        table = pd.DataFrame(row | counts, index=["feature"])
        monkeypatch.setattr(ests.corpus, "compare_corpora", lambda *args, **kwargs: table)
        return compare_texts([semillas * n for n in a], [semillas * n for n in b], **kwargs)

    return compare


@pytest.mark.parametrize("p_holm", [0.01, 1.0])
def test_compare_texts_few_windows_given(comparison, p_holm):
    """With too few windows of a given size the response names the default one, significant or not"""
    default = comparison([8], [8], p_holm)
    assert default["n_windows"] == {"a": 10, "b": 10}
    assert not any("Too few windows" in item for item in default["warnings"])
    given = comparison([8], [8], p_holm, window=300)
    assert 5 <= given["n_windows"]["a"] < 10
    assert any("Too few windows" in item for item in given["warnings"])
    window = default["window"]
    assert any(f"the default window, {window} words," in item for item in given["warnings"])
    enough = comparison([16], [16], p_holm, window=300)
    assert not any("Too few windows" in item for item in enough["warnings"])
    for a, b, window in ((1, 1, 100), (1, 1, None), (2, 16, 200)):
        short = comparison([a], [b], p_holm, window=window)
        assert not any("Too few windows" in item for item in short["warnings"])
    longer = comparison([8], [50], p_holm, window=300)
    assert any("Too few windows" in item for item in longer["warnings"])


def test_compare_texts_lengths(comparison):
    """The response warns about a text twice as long as the other only with significant differences"""
    for a, b, passage in (
        (8, 16, "take a passage of text B"),
        (16, 8, "take a passage of text A"),
    ):
        (warning,) = [w for w in comparison([a], [b], 0.01)["warnings"] if "much longer" in w]
        assert warning.endswith(passage)
        assert not any("much longer" in w for w in comparison([a], [b], 1.0)["warnings"])
    # 2 and 4 windows, but only one and a half times as many words
    given = comparison([10], [15], 0.01, window=900)
    assert given["n_windows"] == {"a": 2, "b": 4}
    for result in (given, comparison([8], [8, 8], 0.01)):
        assert not any("much longer" in w for w in result["warnings"])


def test_compare_texts_paths(tmp_path, semillas):
    paths = []
    for name, text in (("a.txt", semillas), ("b.txt", POEM)):
        paths.append(str(tmp_path / name))
        Path(paths[-1]).write_text(text, encoding="utf-8")
    expected = compare_texts([semillas, semillas], [POEM, POEM], window=100)
    assert (
        compare_texts([semillas], b_paths=[paths[1]], a_paths=[paths[0]], b=[POEM], window=100)
        == expected
    )


def test_compare_texts_dropped(semillas):
    result = compare_texts([semillas, semillas, "Un texto corto."], [POEM] * 2, window=121)
    assert result["n_texts"] == {"a": 2, "b": 2}
    assert (
        "The texts of corpus A shorter than a window of 121 words are left out of the "
        "comparison: 1 of 3" in result["warnings"]
    )
    whole = compare_texts([semillas, semillas, "..."], [semillas, POEM], whole_texts=True)
    assert (
        "The texts of corpus A without words are left out of the comparison: 1 of 3"
        in (whole["warnings"])
    )


def test_compare_texts_text_lengths(semillas):
    """Texts of the corpora of different length: the features that depend on length differ because of it too"""
    whole = compare_texts([semillas * 4] * 2, [REDONDILLAS] * 2, whole_texts=True)
    warning = next(item for item in whole["warnings"] if "mean length" in item)
    assert warning.startswith("The mean length of a text is 1008 words in A and 39 in B: ")
    assert warning.endswith("compare by windows (whole_texts=false)")
    windows = compare_texts([POEM * 2] * 3, [semillas * 4] * 2, window=100)
    assert not any("mean length" in item for item in windows["warnings"])


def test_compare_texts_one_window(semillas):
    with pytest.raises(
        ToolError, match=r"^Windows in A: 1, in B: 1; .*pass two texts with words at least"
    ):
        compare_texts([semillas], [POEM], whole_texts=True)


def test_compare_texts_no_words(semillas):
    with pytest.raises(ToolError, match=r"^Corpus B: the texts have no words$"):
        compare_texts([semillas], ["", "..."])


def test_compare_texts_empty(semillas):
    with pytest.raises(
        ToolError, match=r"^Corpus A is empty: pass texts in a or paths to files in a_paths$"
    ):
        compare_texts(b=[semillas])


def test_compare_texts_language(semillas):
    """The language is checked for every corpus: a short English corpus is not lost in the join"""
    english = "The cat sleeps on the window and the dog barks at the cat. " * 20
    result = compare_texts([semillas] * 2, [english] * 2, window=100)
    assert result["warnings"][0].startswith(f"Corpus B: {LANGUAGE_WARNING}")


def test_compare_texts_short():
    """The window is the smallest already: the advice is to compare the whole texts, not to decrease it"""
    with pytest.raises(
        ToolError,
        match=r"smallest window of 100 words: compare the whole texts \(whole_texts=true",
    ):
        compare_texts(["Un texto corto"], ["Otro texto"])


def test_compare_texts_window_too_large(semillas):
    with pytest.raises(ToolError, match=r"window of 1000 words: set a smaller window"):
        compare_texts([semillas] * 2, [POEM] * 2, window=1000)


def test_compare_texts_limit(monkeypatch, semillas):
    """The length limit applies to the sum of the lengths of the texts of a corpus, without separators"""
    monkeypatch.setenv("ESTS_MCP_MAX_TEXT_LENGTH", str(2 * len(semillas)))
    compare_texts([semillas, semillas], [POEM[: len(semillas)]] * 2, window=100)
    with pytest.raises(
        ToolError,
        match=rf"^Corpus B is longer than the server limit \(characters: {2 * len(semillas) + 1},",
    ):
        compare_texts([semillas, semillas], [semillas, semillas + "."])


def test_keyness_empty_path(dicts):
    """An empty path is a path not given: the reference is the dictionary"""
    assert keyness(GATO, reference_path="") == keyness(GATO)


def test_keyness_damaged_dictionary(damaged_dict):
    with pytest.raises(
        ToolError,
        match=r"^The frequency dictionary of Google Books Ngram is damaged: the keywords are not",
    ):
        keyness(GATO)
