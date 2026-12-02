import importlib
import importlib.metadata
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

import pytest

import ests_mcp

ROOT = Path(__file__).parents[1]


def test_version():
    assert re.fullmatch(r"\d+\.\d+\.\d+(\.dev\d+)?", ests_mcp.__version__)
    assert ests_mcp.__version__ != "0.0.0"


def test_metadata():
    assert "Spanish texts" in ests_mcp.__description__
    assert "__version__" in ests_mcp.__all__
    assert ests_mcp.__all__ == sorted(ests_mcp.__all__)


def test_version_fallback(monkeypatch):
    def missing(name):
        raise importlib.metadata.PackageNotFoundError(name)

    monkeypatch.setattr(importlib.metadata, "version", missing)
    try:
        assert importlib.reload(ests_mcp).__version__ == "0.0.0"
    finally:
        monkeypatch.undo()
        importlib.reload(ests_mcp)
    assert ests_mcp.__version__ != "0.0.0"


def test_entry_point():
    (point,) = importlib.metadata.entry_points(group="console_scripts", name="ests-mcp")
    assert point.value == "ests_mcp.cli:main"


def test_package_data():
    assert (Path(ests_mcp.__file__).parent / "py.typed").is_file()


@pytest.mark.skipif(shutil.which("uv") is None, reason="the wheel is built by uv")
def test_wheel_contents(tmp_path):
    subprocess.run(
        ["uv", "build", "--wheel", "--out-dir", str(tmp_path), str(ROOT)],
        capture_output=True,
        check=True,
    )
    (wheel,) = tmp_path.glob("*.whl")
    with zipfile.ZipFile(wheel) as archive:
        names = set(archive.namelist())
    assert "ests_mcp/py.typed" in names
    assert all(name.startswith(("ests_mcp/", "ests_mcp-")) for name in names)


def test_image():
    """The image carries the name of the server in the MCP registry and runs the server over HTTP"""
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert 'io.modelcontextprotocol.server.name="io.github.SergeyShk/ests-mcp"' in dockerfile
    assert (
        'CMD ["ests-mcp", "--transport", "http", "--host", "0.0.0.0", "--port", "8000"]'
        in dockerfile
    )
    assert "ESTS_DATA_DIR=/opt/ests-mcp/data" in dockerfile
