import base64
import re
import struct
from typing import get_args

import pytest
from ests import DiversityStats
from ests.corpus import dispersion as ests_dispersion
from fastmcp.exceptions import ToolError

from ests_mcp.corpus import dispersion_warnings, text_words
from ests_mcp.groups.diversity import DIVERSITY_STATS, length_warnings
from ests_mcp.visualize import PLOTS, Chart, visualize
from tests.conftest import REDONDILLAS, SONETO


def unpack(result):
    """Size of a PNG image by its IHDR header and the text of the summary"""
    image, summary = result.content
    png = base64.b64decode(image.data)
    assert png.startswith(b"\x89PNG\r\n\x1a\n")
    width, height = struct.unpack(">II", png[16:24])
    return (width, height), len(png), summary.text


def test_charts_listed():
    assert set(get_args(Chart)) == set(PLOTS)
    for chart in PLOTS:
        assert f"- {chart}: " in visualize.__doc__


@pytest.mark.parametrize(
    "chart", ["zipf", "heaps", "spectrum", "sentence_lengths", "fingerprinting"]
)
def test_charts(semillas, chart):
    """An image of the given size and a summary with the numbers of esTS"""
    size, _, summary = unpack(visualize(chart, semillas, width=640, height=400))
    assert size == (640, 400)
    assert summary


def test_summaries(semillas):
    ds = DiversityStats(semillas)
    assert unpack(visualize("zipf", semillas))[2].startswith(
        f"zipf_alpha: 0.5236 - {DIVERSITY_STATS['zipf_alpha']}\nWords: 252, unique: 157; "
        "the most frequent: la (14)"
    )
    assert unpack(visualize("heaps", semillas))[2].startswith(
        f"heaps_beta: {round(ds.heaps_beta, 4)} - {DIVERSITY_STATS['heaps_beta']}"
    )
    assert unpack(visualize("spectrum", semillas))[2].endswith(
        "Unique words with frequency 1: 120, 2: 19, 3: 7"
    )
    assert (
        "the light grey cells after the last segment are empty"
        in unpack(visualize("fingerprinting", semillas))[2]
    )
    assert unpack(visualize("sentence_lengths", semillas))[2] == (
        "Sentences: 34; words per sentence - mean 7.412, median 7, standard deviation 1.682, "
        "smallest 4, largest 11; the line is the moving average over 10 sentences"
    )


def test_dispersion(semillas):
    """The words are compared by their lemmas, as in the tool dispersion"""
    _, _, summary = unpack(visualize("dispersion", semillas, words=("Semillas", "el", "perro")))
    lines = summary.splitlines()
    assert lines[0] == "semilla: 4 occurrences, DP 0.7024"
    assert lines[1].startswith("el: ")
    assert lines[3:] == dispersion_warnings(
        [
            ests_dispersion(text_words(semillas, True), parts=10, word=word)[0]
            for word in ("semilla", "el", "perro")
        ],
        10,
    )
    assert lines[3] == "The words are not in the text: perro"
    with pytest.raises(ToolError, match=r"^chart=dispersion needs the words in words$"):
        visualize("dispersion", semillas)


def test_dispersion_lemma():
    """The summary says how many occurrences of a form have another lemma"""
    text = "El vino tinto es bueno. El vino está frío. Mi padre vino tarde."
    _, _, summary = unpack(visualize("dispersion", text, words=("vino",)))
    assert "2 of the 3 occurrences of the form have the lemma vino" in summary


def test_rhythm():
    """The rhythm needs no dictionary: the stress comes from the spelling"""
    _, _, summary = unpack(visualize("rhythm", SONETO))
    assert summary.startswith(
        "Lines: 14; meter (meter of the group verse): endecasílabo, 11 metrical syllables\n"
    )
    _, _, summary = unpack(visualize("rhythm", REDONDILLAS))
    assert "octosílabo, 8 metrical syllables" in summary


def test_largest_image(semillas):
    """The largest image stays small: the response does not swell the context of the agent"""
    size, length, _ = unpack(visualize("sentence_lengths", semillas * 20, width=1200, height=900))
    assert size == (1200, 900)
    assert length < 250_000


def test_errors():
    with pytest.raises(ToolError, match=r"^The text has no sentences with words$"):
        visualize("sentence_lengths", "...")
    with pytest.raises(ToolError, match=r"^The data source has no words$"):
        visualize("zipf", "...")


def test_language_warning():
    _, _, summary = unpack(visualize("heaps", "The cat sat on the mat and looked at the birds"))
    assert summary.splitlines()[-1].startswith("Word forms of the Spanish dictionary - only ")


def test_short_text_warning():
    """The summaries of the measures of diversity warn about a short text, as the group diversity"""
    text = "El gato miraba a los pájaros desde la ventana, y los pájaros cantaban en el árbol."
    _, _, summary = unpack(visualize("zipf", text))
    assert summary.splitlines()[-1] == length_warnings(len(DiversityStats(text).words))[0]


def test_sentence_window(semillas):
    """The window of the moving average grows with the number of sentences: 2%, at least 10"""
    _, _, summary = unpack(visualize("sentence_lengths", semillas * 20))
    assert summary.endswith("the line is the moving average over 14 sentences")


def test_sentence_window_short():
    """A text shorter than the window has no line of the moving average, and the summary says nothing of it"""
    _, _, summary = unpack(visualize("sentence_lengths", "El gato duerme. El perro ladra."))
    assert summary == (
        "Sentences: 2; words per sentence - mean 3, median 3, standard deviation 0, smallest 3, "
        "largest 3"
    )


def test_rhythm_prose(semillas):
    """In prose a line is a paragraph, and the rhythm warns that the picture says nothing about the meter"""
    _, _, summary = unpack(visualize("rhythm", semillas))
    assert re.search(
        r"\nLines longer than 25 syllables: \d+ of \d+\. This happens in prose", summary
    )


def test_rhythm_without_meter():
    _, _, summary = unpack(
        visualize("rhythm", "El gato\ny el perro grande\nbajo la ventana abierta")
    )
    assert summary.splitlines()[-1].startswith("The meter is not determined: more than a tenth")


def test_rhythm_one_line():
    """One line has no meter for its count, not for the lengths of the lines"""
    _, _, summary = unpack(visualize("rhythm", SONETO.splitlines()[0]))
    assert summary.startswith("Lines: 1; meter (meter of the group verse): not determined\n")
    assert summary.splitlines()[-1] == (
        "The meter is not determined: it needs 2 lines at least, and the picture shows the "
        "syllables of one line"
    )
