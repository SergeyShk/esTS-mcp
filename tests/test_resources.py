import pytest
from ests import ReadabilityStats
from ests.constants import GRADE_AGE_LEVELS, POSTGRADUATE_LEVEL

from ests_mcp.data import download_hint
from ests_mcp.groups.readability import READING_EASE
from ests_mcp.resources import data_status, readability_scales
from ests_mcp.settings import DEFAULT_DATA_DIR


def test_readability_scales():
    text = readability_scales()
    _, last, stage, age = GRADE_AGE_LEVELS[0]
    assert f"| up to {last} | {stage} | {age} |" in text
    for first, last, stage, age in GRADE_AGE_LEVELS[1:]:
        assert f"| {first}-{last} | {stage} | {age} |" in text
    assert "rounded half up (6.5 - to 7)" in text
    assert f"| over 16 | {' | '.join(POSTGRADUATE_LEVEL)} |" in text
    for preset, description in READING_EASE.items():
        assert f"### {preset}\n\n{description}:" in text
        for _, label in ReadabilityStats.preset_level_scales[preset]["flesch_reading_ease"]:
            assert f" | {label} |" in text
    for name in ("mu_index", "lix"):
        for _, label in ReadabilityStats.level_scales[name]:
            assert f" | {label} |" in text
    assert "| [80, ∞) | muy fácil |" in text
    assert "| (-∞, 40) | muy difícil |" in text
    assert "| [60, 70) | 8.5 |" in text
    assert "| [7.2, ∞) | 13 | university (18-22 years) |" in text
    assert "| (-∞, 0.2) | 1 | primary school, grades 1-3 (6-9 years) |" in text


def test_data_status(data_dir):
    text = data_status()
    assert f"Data directory: {data_dir}" in text
    assert "| lexical, keyness | not downloaded |" in text
    assert "The command ests-mcp download (uvx ests-mcp download when" in text
    assert "ests://datasets" in text


def test_download_hint(data_dir, monkeypatch):
    """A data directory of the variable ESTS_DATA_DIR is named with the variable: a terminal without it downloads elsewhere"""
    assert download_hint("it", "spanish_sonnets") == (
        "The command ests-mcp download spanish_sonnets (uvx ests-mcp download spanish_sonnets "
        f"when the server runs through uvx) downloads it to the directory {data_dir}; run it with "
        f"the variable ESTS_DATA_DIR={data_dir}, as the server runs, otherwise it downloads to "
        f"{DEFAULT_DATA_DIR}"
    )
    monkeypatch.delenv("ESTS_DATA_DIR")
    assert download_hint("the dictionaries") == (
        "The command ests-mcp download (uvx ests-mcp download when the server runs through uvx) "
        f"downloads the dictionaries to the directory {DEFAULT_DATA_DIR}"
    )


def test_data_status_downloaded(dicts):
    text = data_status()
    assert "| lexical, keyness | downloaded |" in text
    assert "ests-mcp download" not in text


def test_data_status_damaged(damaged_dict, data_dir):
    text = data_status()
    assert "| lexical, keyness | damaged |" in text
    assert "The command ests-mcp download --force (uvx ests-mcp download --force when" in text
    assert f"ESTS_DATA_DIR={data_dir}" in text


@pytest.mark.parametrize("resource", [readability_scales, data_status])
def test_markdown(resource):
    assert resource().startswith("# ")
    assert resource().endswith("\n")
