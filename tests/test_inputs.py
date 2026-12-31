import subprocess
import sys
import threading
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastmcp.exceptions import ToolError

from ests_mcp import inputs
from ests_mcp.inputs import (
    check_length,
    load_ests,
    normalize,
    prepare_text,
    read_file,
    read_source,
    read_sources,
)

TEXT = "El perro come carne"


def test_load_ests_concurrent(monkeypatch):
    monkeypatch.setattr(inputs, "_imported", set())
    calls = []
    monkeypatch.setattr(inputs, "importlib", SimpleNamespace(import_module=calls.append))
    threads = [threading.Thread(target=load_ests) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert calls == list(inputs.ESTS_MODULES)
    load_ests()
    assert len(calls) == len(inputs.ESTS_MODULES)


def test_load_ests_modules():
    """After load_ests, load_corpus and load_visualizers the tools import no modules of esTS, anyTS and matplotlib outside the lock, and kwic, collocations and dispersion load no pandas and scipy.stats"""
    code = (
        "import sys\n"
        "from ests_mcp.compare import compare_texts, keyness\n"
        "from ests_mcp.corpus import collocations, dispersion, kwic\n"
        "from ests_mcp.groups import GROUPS\n"
        "from ests_mcp.inputs import load_corpus, load_ests, load_visualizers\n"
        "from ests_mcp.tools import analyze_text\n"
        "from ests_mcp.visualize import PLOTS, visualize\n"
        "def new(before, prefixes=('ests.', 'anyts.')):\n"
        "    return sorted(name for name in set(sys.modules) - before if name.startswith(prefixes))\n"
        "load_ests()\n"
        "before = set(sys.modules)\n"
        "text = open(sys.argv[1], encoding='utf-8').read()\n"
        "analyze_text(text, groups=tuple(GROUPS))\n"
        "print(new(before, 'ests.corpus'))\n"
        "calls = [\n"
        "    ('kwic', lambda: kwic('semilla', text, by_lemma=True)),\n"
        "    ('collocations', lambda: collocations(text, node='semilla')),\n"
        "    ('dispersion', lambda: dispersion(text, words=['semilla'])),\n"
        "    ('keyness', lambda: keyness(text, reference=text[:500], n=2)),\n"
        "    ('compare', lambda: compare_texts([text] * 2, [text] * 2, window=100)),\n"
        "]\n"
        "for module, call in calls:\n"
        "    load_corpus(module)\n"
        "    before = set(sys.modules)\n"
        "    call()\n"
        "    print(new(before))\n"
        "    if module == 'dispersion':\n"
        "        print(sorted({'pandas', 'scipy.stats'} & set(sys.modules)))\n"
        "load_visualizers()\n"
        "before = set(sys.modules)\n"
        "for chart in PLOTS:\n"
        "    visualize(chart, text, words=['semilla'])\n"
        "print(new(before, ('ests.', 'anyts.', 'matplotlib', 'mpl_toolkits')))\n"
    )
    semillas = Path(__file__).parent / "data" / "semillas.txt"
    run = subprocess.run(
        [sys.executable, "-c", code, str(semillas)], capture_output=True, text=True, check=True
    )
    assert run.stdout.split() == ["[]"] * 8


@pytest.mark.parametrize(
    ("text", "expected"),
    [("Sí\r\nno\rsí", "Sí\nno\nsí"), (TEXT, TEXT)],
    ids=["newlines", "plain"],
)
def test_normalize(text, expected):
    assert normalize(text) == expected


def test_check_length(monkeypatch):
    monkeypatch.setenv("ESTS_MCP_MAX_TEXT_LENGTH", "1000")
    check_length(1000, "Corpus A")
    with pytest.raises(
        ToolError,
        match=r"^Corpus A is longer than the server limit \(characters: 1001, limit: 1000\)",
    ):
        check_length(1001, "Corpus A")


def test_prepare_text(monkeypatch):
    monkeypatch.setenv("ESTS_MCP_MAX_TEXT_LENGTH", "10")
    assert prepare_text("Año\r\n") == "Año\n"
    with pytest.raises(ToolError, match=r"^Reference is longer than the server limit"):
        prepare_text("a" * 11, "Reference")
    assert prepare_text("a" * 11, check=False) == "a" * 11


@pytest.mark.parametrize(
    ("label", "parameter"),
    [("Text", "path"), ("Reference", "reference_path"), ("Corpus B", "b_paths")],
)
def test_prepare_text_link(label, parameter):
    """A link to a dataset in a text argument is an error: analysed as a text it would give a few words"""
    for link in (
        "ests://datasets/spanish_sonnets/12",
        "ests://datasets/spanish_literature?author=Rubén Darío",
    ):
        with pytest.raises(ToolError) as info:
            prepare_text(f" {link}\n", label)
        assert (
            str(info.value)
            == f"{label}: {link} is a link to a dataset, not a text: pass it in {parameter}"
        )
        assert prepare_text(f"Véase {link}") == f"Véase {link}"


def test_prepare_text_surrogate():
    with pytest.raises(ToolError, match=r"^Text is damaged: it has lone UTF-16 surrogate"):
        prepare_text("Hola \ud800 mundo")


def test_read_file(tmp_path, monkeypatch):
    path = tmp_path / "text.txt"
    path.write_text(TEXT, encoding="utf-8")
    assert read_file(str(path)) == TEXT
    for variable in ("HOME", "USERPROFILE"):
        monkeypatch.setenv(variable, str(tmp_path))
    assert read_file("~/text.txt") == TEXT
    assert read_file(path.as_uri()) == TEXT


@pytest.mark.parametrize(
    ("name", "content", "message"),
    [
        ("missing.txt", None, r"^Text: cannot read the file .*missing\.txt - "),
        (
            "latin1.txt",
            "Año".encode("latin-1"),
            r"^Text: the file .*latin1\.txt is not a UTF-8 text file \(a Word or PDF document, "
            r"or another encoding such as Windows-1252\): save it as plain text in UTF-8 or pass "
            r"the text as an argument$",
        ),
        (
            "big.txt",
            b"a" * 41,
            r"^Text: the file .*big\.txt is larger than the server limit \(41 bytes with a "
            r"limit of 10",
        ),
    ],
    ids=["missing", "not-utf8", "too-big"],
)
def test_read_file_errors(tmp_path, monkeypatch, name, content, message):
    monkeypatch.setenv("ESTS_MCP_MAX_TEXT_LENGTH", "10")
    path = tmp_path / name
    if content is not None:
        path.write_bytes(content)
    with pytest.raises(ToolError, match=message):
        read_file(str(path))


def test_read_file_bom(tmp_path):
    """The mark of UTF-8 is not a character of the text"""
    path = tmp_path / "texto.txt"
    path.write_text(TEXT, encoding="utf-8-sig")
    assert read_file(str(path)) == TEXT


@pytest.mark.parametrize(
    ("content", "message"),
    [
        (r"{\rtf1\ansi El perro come carne.}", r"is an RTF document, and its markup would be"),
        ("<!DOCTYPE html>\n<p>El perro</p>", r"is an HTML document, and its markup would be"),
        ('<?xml version="1.0"?>\n<html><p>El perro</p></html>', r"is an HTML document"),
        ('<?xml version="1.0"?>\n<FictionBook><p>El</p></FictionBook>', r"is an FB2 document"),
        (" \n", r"texto\.txt is empty$"),
    ],
    ids=["rtf", "html", "xhtml", "fb2", "empty"],
)
def test_read_file_content(tmp_path, content, message):
    """A file of a text with markup is not counted as words, an empty one is named"""
    path = tmp_path / "texto.txt"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ToolError, match=message):
        read_file(str(path))


def test_page_address():
    with pytest.raises(ToolError, match=r"^Text: https://example\.org/a is an address of a page"):
        read_file("https://example.org/a")


def test_empty_path():
    """An empty path is a path not given"""
    assert read_source(TEXT, "") == TEXT
    assert [item.text for item in read_sources(TEXT, "")] == [TEXT]
    with pytest.raises(ToolError, match=r"^Text is not given"):
        read_source("", "")


@pytest.mark.parametrize(
    ("label", "parameter"),
    [("Text", "path"), ("Reference", "reference_path"), ("Corpus A", "a_paths")],
)
@pytest.mark.parametrize(
    "path",
    [
        "/datos/mi carta.txt",
        "~/carta.md",
        "file:///datos/a.txt",
        r"C:\textos\a.txt",
        "C:/textos/mi carta.txt",
    ],
)
def test_prepare_text_path(path, label, parameter):
    """A path passed as a text is not read as a text of a few words"""
    with pytest.raises(ToolError, match=rf"a path to a file, not a text: pass it in {parameter}$"):
        prepare_text(f"{path}\n", label)
    for text in (f"Mira {path}", f"{path} es un archivo.", f"{path}\n{path}"):
        assert prepare_text(text) == text


def test_read_file_files_dir(tmp_path, monkeypatch):
    """With ESTS_MCP_FILES_DIR a file is read only from the directory, and a link does not lead out of it"""
    root, outside = tmp_path / "texts", tmp_path / "secret.txt"
    root.mkdir()
    (root / "text.txt").write_text(TEXT, encoding="utf-8")
    outside.write_text("contraseña", encoding="utf-8")
    monkeypatch.setenv("ESTS_MCP_FILES_DIR", str(root))
    assert read_file(str(root / "text.txt")) == TEXT
    outer = r"^Text: the file .* is outside the directory .*ESTS_MCP_FILES_DIR"
    for path in (outside, root / ".." / "secret.txt"):
        with pytest.raises(ToolError, match=outer):
            read_file(str(path))
    try:
        (root / "link.txt").symlink_to(outside)
    except OSError:
        pytest.skip("symbolic links are created only by a Windows administrator")
    with pytest.raises(ToolError, match=outer):
        read_file(str(root / "link.txt"))


def test_read_file_restricted(tmp_path, monkeypatch):
    """Over HTTP without ESTS_MCP_FILES_DIR no files are read, with it - only from the directory"""
    monkeypatch.setattr(inputs, "_files_restricted", False)
    inputs.restrict_files()
    path = tmp_path / "text.txt"
    path.write_text(TEXT, encoding="utf-8")
    with pytest.raises(ToolError, match=r"^Reference: the server runs over HTTP .* not set"):
        read_file(str(path), "Reference")
    monkeypatch.setenv("ESTS_MCP_FILES_DIR", str(tmp_path))
    assert read_file(str(path)) == TEXT


def test_read_file_relative():
    with pytest.raises(ToolError, match=r"^Reference: the path text\.txt is relative"):
        read_file("text.txt", "Reference")


def test_read_source(tmp_path):
    path = tmp_path / "text.txt"
    path.write_bytes("Año\r\n".encode())
    assert read_source("", str(path)) == "Año\n"
    assert read_source(TEXT, None) == TEXT


@pytest.mark.parametrize(
    ("text", "path", "message"),
    [
        (TEXT, "/tmp/text.txt", r"^Text: give either the text or the path to a file, not both$"),
        ("", None, r"^Text is not given: pass a text or a path to a file$"),
    ],
    ids=["both", "none"],
)
def test_read_source_errors(text, path, message):
    with pytest.raises(ToolError, match=message):
        read_source(text, path)
