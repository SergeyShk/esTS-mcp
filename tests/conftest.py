from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def semillas():
    """A short story in Spanish written for the tests: 252 words, 34 sentences, three paragraphs"""
    return (Path(__file__).parent / "data" / "semillas.txt").read_text(encoding="utf-8")


@pytest.fixture(autouse=True)
def data_dir(tmp_path, monkeypatch):
    """Data directory of the test instead of the user one: it holds no data until it is written"""
    path = tmp_path / "data"
    monkeypatch.setenv("ESTS_DATA_DIR", str(path))
    return path
