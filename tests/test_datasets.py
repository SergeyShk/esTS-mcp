import sys

import pytest
from ests.corpus import collocations as ests_collocations
from fastmcp.exceptions import ToolError

from ests_mcp.compare import compare_texts, keyness
from ests_mcp.corpus import collocations, text_words
from ests_mcp.datasets import (
    DATASETS,
    FILTERS,
    WRAPPED_LINES,
    author_hint,
    dataset_filters,
    datasets_status,
    find_texts,
    is_writable,
    split_parts,
)
from ests_mcp.inputs import read_file, read_sources, restrict_files
from ests_mcp.tools import analyze_text
from tests.conftest import GATO, LITERATURE, SONETO

LITERATURE_QUERY = "ests://datasets/spanish_literature?author=galdós"


def test_find_texts(literature):
    """The filters of esTS select the records, the links lead to their texts, the text is not in the response"""
    result = find_texts("spanish_literature", author="galdós", limit=1)
    assert result["dataset"] == "spanish_literature"
    assert result["n_found"] == 2
    assert result["query"] == LITERATURE_QUERY
    (first,) = result["texts"]
    assert first == {
        "path": "ests://datasets/spanish_literature/0",
        "genre": "prose",
        "author": "Benito Pérez Galdós",
        "title": "Texto 1",
        "year_from": 1880,
        "year_to": 1880,
        "country": "España",
        "n_chars": len(read_file(first["path"])),
    }
    assert result["query_chars"] == len(read_file(result["query"])) - 2 * (result["n_found"] - 1)
    assert result["warnings"] == [
        "Texts found: 2, shown 1-1; offset=1 gives the next ones",
        WRAPPED_LINES,
    ]


def test_find_sonnets(sonnets):
    """A sonnet comes with the fields of DISCO, without the annotation by line"""
    result = find_texts("spanish_sonnets", period="15th-17th", gender="F")
    assert result["query"] == "ests://datasets/spanish_sonnets?period=15th-17th&gender=F"
    assert result["texts"] == [
        {
            "path": "ests://datasets/spanish_sonnets/1",
            "period": "15th-17th",
            "author": "Sor Juana Inés de la Cruz",
            "title": "Redondillas",
            "country": "México",
            "gender": "F",
            "birth": 1648,
            "death": 1695,
            "n_chars": result["query_chars"],
        }
    ]
    assert read_file("ests://datasets/spanish_sonnets/0") == SONETO


def test_query_text(literature):
    """A query joins the texts of all the records found by a blank line"""
    text = read_file(LITERATURE_QUERY)
    assert text.count(GATO) == 2 + 12
    assert text.count("\n\n") == 1
    assert analyze_text(path="ests://datasets/spanish_literature/0")["basic"]["n_words"]["value"]
    result = keyness(GATO, reference_path=LITERATURE_QUERY, min_freq=1)
    assert result["reference"] == "Reference text, 84 words"


def test_collocations_query_texts(literature):
    """The texts of a query link are read separately: no pair is made across two texts"""
    by_text = [text_words(source.text, True) for source in read_sources("", LITERATURE_QUERY)]
    expected = ests_collocations(by_text, min_freq=1, top_n=50)
    assert expected != ests_collocations(
        [word for words in by_text for word in words], min_freq=1, top_n=50
    )
    result = collocations(path=LITERATURE_QUERY, min_freq=1, top_n=50)
    assert [
        (pair["left"], pair["right"], pair["freq_pair"]) for pair in result["collocations"]
    ] == [(pair.left, pair.right, pair.freq_pair) for pair in expected]


def test_dataset_links_over_http(literature, monkeypatch):
    """The links to the datasets are not files of the machine: over HTTP they are read without ESTS_MCP_FILES_DIR"""
    from ests_mcp import inputs

    monkeypatch.setattr(inputs, "_files_restricted", False)
    restrict_files()
    assert GATO in read_file("ests://datasets/spanish_literature/0")


@pytest.mark.parametrize(
    ("uri", "message"),
    [
        ("ests://datasets/unknown/1", r"has an unknown dataset; there are: spanish_literature"),
        ("ests://datasets/spanish_literature/5", r"has no record 5, the numbers are from 0 to 4"),
        ("ests://datasets/spanish_literature/abc", r"has no record abc"),
        (
            "ests://datasets/spanish_literature?period=19th",
            r"has no filters period; it has: author, title, genre, country, year_from",
        ),
        ("ests://datasets/spanish_literature?genre=novel", r"^Unknown genre novel"),
        ("ests://datasets/spanish_literature?min_len=100000", r"the query .* finds no texts"),
        (
            "ests://datasets/spanish_literature?year_from=XIX",
            r"the parameter year_from in the link .* is not an integer: 'XIX'",
        ),
    ],
)
def test_link_errors(literature, uri, message):
    with pytest.raises(ToolError, match=message):
        read_file(uri, "Reference")


def test_not_downloaded(data_dir):
    with pytest.raises(
        ToolError,
        match=r"^The dataset spanish_sonnets is not downloaded\. The command ests-mcp download "
        r"spanish_sonnets \(uvx ests-mcp download spanish_sonnets when",
    ):
        find_texts("spanish_sonnets", author="Darío")
    with pytest.raises(ToolError, match=r"^The dataset spanish_literature is not downloaded"):
        read_file("ests://datasets/spanish_literature/0")


def test_unknown_filter(literature):
    with pytest.raises(
        ToolError, match=r"^The dataset spanish_literature has no filters period, gender"
    ):
        find_texts("spanish_literature", period="19th", gender="F")


def test_filters():
    """Every filter of find_texts belongs to a dataset, every dataset has filters"""
    by_dataset = {name: dataset_filters(name) for name in DATASETS}
    assert {key for keys in by_dataset.values() for key in keys} == set(FILTERS)
    assert by_dataset == {
        "spanish_literature": [
            "author",
            "title",
            "genre",
            "country",
            "year_from",
            "year_to",
            "min_len",
            "max_len",
        ],
        "spanish_sonnets": [
            "author",
            "title",
            "period",
            "country",
            "gender",
            "min_len",
            "max_len",
        ],
    }


def test_datasets_status(literature):
    text = datasets_status()
    assert "| spanish_literature | 150 works" in text
    assert (
        "| author, title, genre, country, year_from, year_to, min_len, max_len | downloaded |"
        in text
    )
    assert text.count("| not downloaded |") == len(DATASETS) - 1
    assert "The command ests-mcp download <dataset> (uvx ests-mcp download <dataset> when" in text


def test_query_limit(literature, monkeypatch):
    """The length limit is checked before the texts are joined, and the error advises a narrower query"""
    monkeypatch.setenv("ESTS_MCP_MAX_TEXT_LENGTH", "100")
    with pytest.raises(ToolError, match=r"finds 4 texts of \d+ characters with a limit of 100"):
        read_file("ests://datasets/spanish_literature?genre=prose")


def test_compare_query_texts(literature):
    """In the corpus of compare_texts a query link gives separate texts, not one"""
    result = compare_texts(
        a_paths=(LITERATURE_QUERY,),
        b_paths=("ests://datasets/spanish_literature?author=pardo",),
        whole_texts=True,
        top_n=1,
    )
    assert result["n_texts"] == {"a": 2, "b": 2}


def test_offset(literature):
    """offset turns the pages of the texts found, the warning says how many are left"""
    result = find_texts("spanish_literature", genre="prose", limit=2, offset=1)
    assert [item["title"] for item in result["texts"]] == ["Texto 2", "Texto 3"]
    assert result["warnings"] == [
        "Texts found: 4, shown 2-3; offset=3 gives the next ones",
        WRAPPED_LINES,
    ]
    assert find_texts("spanish_literature", genre="prose", offset=3)["warnings"] == [WRAPPED_LINES]
    result = find_texts("spanish_literature", genre="prose", offset=10)
    assert result["texts"] == []
    assert result["warnings"] == ["Texts found: 4, and offset=10 skips them all", WRAPPED_LINES]


def test_empty_hints(literature):
    """An empty result names the authors of the dataset with the words of the author of the query"""
    result = find_texts("spanish_literature", author="Emilia Pardo", genre="poems")
    assert result["n_found"] == 0
    assert result["warnings"] == [
        "Authors of the dataset spanish_literature with the words of «Emilia Pardo»: Emilia "
        "Pardo Bazán"
    ]
    assert find_texts("spanish_literature", author="Shakespeare")["warnings"] == [
        "No author of the dataset spanish_literature has a word of «Shakespeare»"
    ]
    assert find_texts("spanish_literature", genre="drama")["warnings"] == []


@pytest.mark.parametrize(
    ("author", "hint"),
    [
        ("Sor Juana", "Authors of the dataset spanish_sonnets with the words of «Sor Juana»"),
        (
            "Lope de Vega",
            "No author of the dataset spanish_sonnets has a word of «Lope de Vega»",
        ),
        (
            "Juana Darío",
            "No author of the dataset spanish_sonnets has all the words of «Juana Darío»; with "
            "some of them",
        ),
    ],
    ids=["all", "none", "some"],
)
def test_author_hint(sonnets, author, hint):
    """The words of the query are whole words of the names: «sor» is not in «Osorio»"""
    assert author_hint("spanish_sonnets", author).startswith(hint)


def test_author_hint_limit(sonnets, monkeypatch):
    monkeypatch.setattr("ests_mcp.datasets.HINT_AUTHORS", 1)
    assert author_hint("spanish_sonnets", "Rubén Sor") == (
        "No author of the dataset spanish_sonnets has all the words of «Rubén Sor»; with some "
        "of them: Rubén Darío and 1 more"
    )


def test_country_hint(literature):
    """A country that matches nothing gives the countries of the dataset: they are in Spanish"""
    result = find_texts("spanish_literature", country="Spain")
    assert result["warnings"] == [
        "No country of the dataset spanish_literature matches «Spain»; the countries are in "
        "Spanish: España, Nicaragua"
    ]
    assert find_texts("spanish_literature", country="España", genre="drama")["warnings"] == []


def test_text_parts(literature, monkeypatch):
    """A text longer than the limit is taken by parts: a link to a part, errors of a link to the whole text"""
    monkeypatch.setenv("ESTS_MCP_MAX_TEXT_LENGTH", "100")
    (item,) = find_texts("spanish_literature", author="galdós", min_len=100)["texts"]
    link = item["path"]
    pieces = split_parts(LITERATURE[1][-1].strip(), 100)
    assert item["parts"] == len(pieces) > 1
    with pytest.raises(
        ToolError, match=rf"by parts - {link}\?part=1 \.\.\. {link}\?part={len(pieces)}"
    ):
        read_file(link)
    (source,) = read_sources("", f"{link}?part=2")
    assert source.text == pieces[1]
    assert source.title == f"Texto 2, part 2 of {len(pieces)}"
    assert source.link == f"{link}?part=2"
    with pytest.raises(ToolError, match=rf"has {len(pieces)} parts, not 99$"):
        read_file(f"{link}?part=99")
    with pytest.raises(ToolError, match=r"spanish_literature/0\?part=2 has 1 part, not 2$"):
        read_file("ests://datasets/spanish_literature/0?part=2")
    with pytest.raises(ToolError, match=r"the parameter part .* is not an integer: 'x'$"):
        read_file(f"{link}?part=x")
    with pytest.raises(ToolError, match=r"has the parameter part only$"):
        read_file(f"{link}?genre=prose")
    with pytest.raises(ToolError, match=rf"by parts - {link}\?part=1 "):
        read_file("ests://datasets/spanish_literature?author=galdós&min_len=100")
    with pytest.raises(ToolError, match=r"only a link to a record has a part, not a query"):
        read_file("ests://datasets/spanish_literature?genre=prose&part=1")


def test_repeated_filter(literature):
    with pytest.raises(ToolError, match=r"the filter author is repeated .* and it has one value"):
        read_file("ests://datasets/spanish_literature?author=galdós&author=pardo")


def test_read_only_data_dir(data_dir, monkeypatch):
    """In a Docker image the directory is read-only: the error advises mounting the datasets"""
    monkeypatch.setattr("ests_mcp.datasets.is_writable", lambda path: False)
    with pytest.raises(ToolError, match=r"is read-only\. For a Docker image .* -v <dir>/texts:"):
        find_texts("spanish_sonnets")
    text = datasets_status()
    assert "uvx ests-mcp download <dataset>) and mounted as a directory: -v <dir>/texts:" in text
    assert "The command" not in text


def test_is_writable(tmp_path):
    assert is_writable(tmp_path / "data" / "texts")
    if sys.platform != "win32":
        tmp_path.chmod(0o500)
        try:
            assert not is_writable(tmp_path / "data")
        finally:
            tmp_path.chmod(0o700)
