import importlib
import runpy
import sys
from importlib.metadata import version

import pytest

import ests_mcp
from ests_mcp import inputs
from ests_mcp.cli import main
from ests_mcp.server import mcp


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


def test_interrupted(monkeypatch, capsys):
    """Ctrl+C ends the server with the code 130 without a traceback"""

    def interrupt(*args, **kwargs):
        raise KeyboardInterrupt

    monkeypatch.setattr(mcp, "run", interrupt)
    with pytest.raises(SystemExit) as info:
        main([])
    assert info.value.code == 130
    assert capsys.readouterr().err == ""
