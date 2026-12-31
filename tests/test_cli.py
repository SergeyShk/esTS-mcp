import importlib
import json
import runpy
import signal
import subprocess
import sys
from importlib.metadata import version

import pytest
from ests.datasets import FreqDict
from ests.exceptions import DownloadError

import ests_mcp
from ests_mcp import inputs
from ests_mcp.cli import main
from ests_mcp.server import mcp


@pytest.fixture(autouse=True)
def interrupt_handler():
    """The server over stdio replaces the handler of Ctrl+C of the whole process"""
    handler = signal.getsignal(signal.SIGINT)
    yield
    signal.signal(signal.SIGINT, handler)


@pytest.fixture
def runs(monkeypatch):
    calls = []
    monkeypatch.setattr(mcp, "run", lambda **kwargs: calls.append(kwargs))
    return calls


def test_version(capsys):
    with pytest.raises(SystemExit) as info:
        main(["--version"])
    assert info.value.code == 0
    expected = f"ests-mcp {ests_mcp.__version__}, ests {version('pyests')}\n"
    assert capsys.readouterr().out == expected


def test_run(runs):
    main([])
    assert runs == [{"show_banner": False}]


def test_run_http(runs, monkeypatch):
    """Over HTTP the server listens at the given address and reads files only from ESTS_MCP_FILES_DIR"""
    monkeypatch.setattr(inputs, "_files_restricted", False)
    main(["--transport", "http", "--port", "9000"])
    assert runs == [
        {
            "transport": "http",
            "host": "127.0.0.1",
            "port": 9000,
            "show_banner": False,
            "host_origin_protection": "auto",
        }
    ]
    assert inputs._files_restricted


def test_invalid_settings(monkeypatch, runs, capsys):
    monkeypatch.setenv("ESTS_MCP_MAX_TEXT_LENGTH", "many")
    with pytest.raises(SystemExit) as info:
        main([])
    assert info.value.code == 2
    assert (
        "ESTS_MCP_MAX_TEXT_LENGTH must be a positive integer, got 'many'"
        in capsys.readouterr().err
    )
    assert runs == []


@pytest.mark.parametrize("port", ["0", "99999"])
def test_invalid_port(runs, capsys, port):
    with pytest.raises(SystemExit) as info:
        main(["--port", port])
    assert info.value.code == 2
    assert f"argument --port: port {port} out of range 1-65535" in capsys.readouterr().err
    assert runs == []


def test_module(monkeypatch, runs):
    monkeypatch.setattr(sys, "argv", ["ests_mcp"])
    monkeypatch.delitem(sys.modules, "ests_mcp.__main__", raising=False)
    runpy.run_module("ests_mcp", run_name="__main__")
    assert runs == [{"show_banner": False}]


def test_module_import(runs):
    importlib.import_module("ests_mcp.__main__")
    assert runs == []


@pytest.mark.parametrize("argv", [[], ["download"]])
def test_interrupted(monkeypatch, capsys, argv):
    """Ctrl+C ends the server and the download with the code 130 without a traceback"""

    def interrupt(*args, **kwargs):
        raise KeyboardInterrupt

    monkeypatch.setattr(mcp, "run", interrupt)
    monkeypatch.setattr(FreqDict, "download", interrupt)
    with pytest.raises(SystemExit) as info:
        main(argv)
    assert info.value.code == 130
    assert capsys.readouterr().err == ""


@pytest.mark.skipif(sys.platform == "win32", reason="SIGINT is not sent to a child on Windows")
def test_interrupt_stdio():
    """Ctrl+C ends the server that waits for the next request"""
    server = subprocess.Popen(
        [sys.executable, "-m", "ests_mcp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE
    )
    params = {
        "protocolVersion": "2025-06-18",
        "capabilities": {},
        "clientInfo": {"name": "test", "version": "1"},
    }
    request = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": params}
    try:
        server.stdin.write(json.dumps(request).encode() + b"\n")
        server.stdin.flush()
        assert json.loads(server.stdout.readline())["id"] == 1
        server.send_signal(signal.SIGINT)
        assert server.wait(10) == -signal.SIGINT
    finally:
        server.kill()
        server.communicate()


@pytest.fixture
def downloads(monkeypatch):
    """A download without the network: writes an empty file and remembers force"""
    calls = []

    def download(self, force=False):
        calls.append((type(self).__name__, force))
        self._filepath.parent.mkdir(parents=True, exist_ok=True)
        self._filepath.touch()

    monkeypatch.setattr(FreqDict, "download", download)
    return calls


def test_download(downloads, runs, capsys, data_dir):
    main(["download"])
    assert capsys.readouterr().out.splitlines() == [
        f"Data directory: {data_dir}",
        "The frequency dictionary of Google Books Ngram: downloading...",
        "The frequency dictionary of Google Books Ngram: downloaded",
    ]
    main(["download", "freq_dict"])
    assert capsys.readouterr().out.splitlines()[1:] == [
        "The frequency dictionary of Google Books Ngram: already downloaded"
    ]
    main(["download", "--force"])
    # What is in place goes to download() too: esTS removes the archives of earlier versions there
    assert downloads == [("FreqDict", False), ("FreqDict", False), ("FreqDict", True)]
    assert runs == []


def test_download_error(downloads, monkeypatch, capsys):
    """A failed download prints its cause and ends with the code 1"""

    def fail(self, force=False):
        url = "https://github.com/SergeyShk/esTS/raw/master/freq_dict_v3.tar.xz"
        raise DownloadError(f"Cannot download the file {url}") from OSError("connection refused")

    monkeypatch.setattr(FreqDict, "download", fail)
    with pytest.raises(SystemExit) as info:
        main(["download"])
    assert info.value.code == 1
    assert capsys.readouterr().err == (
        "The frequency dictionary of Google Books Ngram: cannot download - Cannot download the "
        "file https://github.com/SergeyShk/esTS/raw/master/freq_dict_v3.tar.xz (connection "
        "refused)\n"
    )


def test_download_error_cause_once(downloads, monkeypatch, capsys):
    """A cause that the message of the download has already is not printed twice"""
    cause = OSError("connection refused")

    def fail(self, force=False):
        raise DownloadError(f"Cannot download the file: {cause}") from cause

    monkeypatch.setattr(FreqDict, "download", fail)
    with pytest.raises(SystemExit):
        main(["download"])
    assert capsys.readouterr().err.count("connection refused") == 1


def test_download_os_error(downloads, monkeypatch, capsys):
    def fail(self, force=False):
        raise PermissionError(13, "Permission denied")

    monkeypatch.setattr(FreqDict, "download", fail)
    with pytest.raises(SystemExit) as info:
        main(["download"])
    assert info.value.code == 1
    assert capsys.readouterr().err == (
        "The frequency dictionary of Google Books Ngram: cannot download - [Errno 13] "
        "Permission denied\n"
    )


def test_download_names(downloads, capsys, monkeypatch, literature):
    """Names download their dictionaries and datasets; a downloaded one loses the archive of 0.1.0"""
    from ests.datasets.spanish_literature import ARCHIVE

    archive = literature.parent / ARCHIVE
    archive.write_bytes(b"")
    fetched = []
    monkeypatch.setattr(
        "ests.datasets.SpanishSonnets.download", lambda self, force=False: fetched.append(force)
    )
    main(["download", "freq_dict", "spanish_sonnets", "spanish_literature"])
    assert capsys.readouterr().out.splitlines()[1:] == [
        "The frequency dictionary of Google Books Ngram: downloading...",
        "The frequency dictionary of Google Books Ngram: downloaded",
        "The dataset spanish_sonnets: downloading...",
        "The dataset spanish_sonnets: downloaded",
        "The dataset spanish_literature: already downloaded",
    ]
    assert downloads == [("FreqDict", False)]
    assert fetched == [False]
    assert not archive.exists()


def test_download_unknown(capsys, downloads):
    with pytest.raises(SystemExit) as info:
        main(["download", "freq_dict", "sonnets"])
    assert info.value.code == 2
    assert capsys.readouterr().err.splitlines()[-1] == (
        "ests-mcp download: error: argument DATA: invalid choice: 'sonnets' (choose from "
        "freq_dict, spanish_literature, spanish_sonnets)"
    )
    assert downloads == []
