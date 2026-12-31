import base64
import io
import struct
from collections import Counter
from typing import get_args

import pytest
from ests import DiversityStats, VerseStats
from ests.corpus import dispersion as ests_dispersion
from ests.visualizers import sentence_lengths
from fastmcp.exceptions import ToolError
from matplotlib.image import imread

from ests_mcp.corpus import dispersion_warnings, text_words
from ests_mcp.groups.diversity import DIVERSITY_STATS, length_warnings
from ests_mcp.visualize import PLOTS, Chart, chart_figure, visualize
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


@pytest.mark.parametrize(
    ("chart", "text", "message"),
    [
        ("sentence_lengths", "...", "The text has no sentences with words"),
        ("zipf", "...", "The data source has no words"),
        ("rhythm", "...", "The data source has no words"),
        ("rhythm", "Мама мыла раму", "The text has no lines with Spanish words"),
    ],
)
def test_errors(chart, text, message):
    with pytest.raises(ToolError, match=f"^{message}$"):
        visualize(chart, text)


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
    """In prose a line is a paragraph: no meter, and a title does not cut the picture"""
    text = f"Las semillas\n\n{semillas}"
    _, _, summary = unpack(visualize("rhythm", text))
    lines = summary.splitlines()
    assert lines[0] == "Lines: 4; meter (meter of the group verse): not determined"
    assert lines[2].startswith("The meter is not determined: more than a tenth of the lines")
    assert lines[2].endswith("; the picture shows the syllables without a meter")
    assert lines[3:] == [
        "Lines longer than 30 syllables, as the paragraphs of prose and the long lines of free "
        "verse: 3 of 4"
    ]
    right = max(map(len, VerseStats(text).patterns)) + 0.5
    assert axes("rhythm", text).get_xlim()[1] == right


def test_rhythm_dedication():
    """A line of prose among the verses does not squeeze them: the picture is cut at the longest verse"""
    text = (
        "Al que con su generosidad hizo posible que estos versos, escritos a lo largo de muchos "
        f"años, llegaran por fin a la imprenta.\n\n{SONETO}"
    )
    _, _, summary = unpack(visualize("rhythm", text))
    assert "meter (meter of the group verse): endecasílabo, 11 metrical syllables" in summary
    assert summary.splitlines()[2:] == [
        "Lines longer than 30 syllables, as the paragraphs of prose and the long lines of free "
        "verse: 1 of 15; the picture is cut at the longest of the other lines"
    ]
    assert axes("rhythm", text).get_xlim()[1] == 11.5


def test_rhythm_without_meter():
    _, _, summary = unpack(
        visualize("rhythm", "El gato\ny el perro grande\nbajo la ventana abierta")
    )
    assert summary.splitlines()[-1].startswith("The meter is not determined: more than a tenth")


def axes(chart, text, words=(), width=800, height=500):
    """Axes with the chart, laid out as in a picture of the given size"""
    draw, _ = PLOTS[chart](text, words)
    figure = chart_figure(draw, width, height)
    figure.draw_without_rendering()
    return figure.axes[0]


def test_zipf_picture():
    """The frequencies of all the words by rank with the fit"""
    ax = axes("zipf", REDONDILLAS)
    curve, fit = ax.get_lines()
    counts = sorted(Counter(DiversityStats(REDONDILLAS).words).values(), reverse=True)
    assert list(curve.get_ydata()) == counts
    assert fit.get_label().startswith("Zipf-Mandelbrot")


@pytest.mark.parametrize("chart", ["zipf", "heaps", "sentence_lengths", "rhythm"])
def test_legend(semillas, chart):
    """In a small picture the whole legend is under the chart and does not narrow the axes"""
    ax = axes(chart, semillas, width=400, height=300)
    (legend,) = ax.figure.legends
    extent = legend.get_window_extent()
    assert ax.get_legend() is None
    assert len(legend.get_texts()) == 2
    assert not extent.overlaps(ax.get_tightbbox())
    assert 0 <= extent.x0 < extent.x1 <= 400
    assert ax.get_window_extent().width > 250


def test_heaps_picture(semillas):
    curve, _ = axes("heaps", semillas).get_lines()
    words = DiversityStats(semillas).words
    assert (curve.get_xdata()[-1], curve.get_ydata()[-1]) == (len(words), len(set(words)))


def test_spectrum_picture(semillas):
    (points,) = axes("spectrum", semillas).get_lines()
    spectrum = Counter(Counter(DiversityStats(semillas).words).values())
    assert dict(zip(points.get_xdata(), points.get_ydata(), strict=True)) == spectrum


def test_sentence_lengths_picture(semillas):
    """All the sentences and the window of the summary"""
    curve, average = axes("sentence_lengths", semillas * 20).get_lines()
    assert list(curve.get_ydata()) == sentence_lengths(semillas * 20)
    assert average.get_label() == "Moving average (14)"


def test_dispersion_picture(semillas):
    """A row for every lemma of the query with a tick for every occurrence"""
    ax = axes("dispersion", semillas, ("Semillas", "abuela"))
    assert [label.get_text() for label in ax.get_yticklabels()] == ["semilla", "abuelo"]
    assert len(ax.collections[0].get_positions()) == 4


def test_fingerprinting_picture(semillas):
    """The block of the segments of the summary fills the axes"""
    ax = axes("fingerprinting", semillas)
    (mesh,) = ax.collections
    values = mesh.get_array()
    # 252 words: 41 segments of 50 words shifted by 5 and the last one up to the end of the text
    assert values.count() == 42
    n_rows, n_cols = values.shape
    width, height = (abs(high - low) for low, high in (ax.get_xlim(), ax.get_ylim()))
    assert width / height == pytest.approx(n_cols / n_rows)


def test_rhythm_picture():
    """The cells of the stressed syllables are 1"""
    grid = axes("rhythm", SONETO).get_images()[0].get_array()
    patterns = ["".join("+" if cell else "-" for cell in row) for row in grid]
    assert patterns == list(VerseStats(SONETO).patterns)


@pytest.mark.parametrize(("width", "height"), [(800, 500), (400, 300), (1200, 900)])
@pytest.mark.parametrize("times", [1, 5], ids=["narrow", "wide"])
def test_color_bar_labels(semillas, times, width, height):
    """The labels of the color bar are not cut: the image has empty edges"""
    image, _ = visualize("fingerprinting", semillas * times, width=width, height=height).content
    pixels = imread(io.BytesIO(base64.b64decode(image.data)))
    assert (pixels[-2:] == 1).all()
    assert (pixels[:, -2:] == 1).all()
