import pytest
from fastmcp.exceptions import ToolError

from ests_mcp.analysis import NO_WORDS_WARNING, Analysis, Options
from ests_mcp.groups import GROUPS
from ests_mcp.tools import analyze_text

TEXT = "El perro come carne. La niña juega en el parque."


def test_analyze_text():
    analysis = Analysis(TEXT)
    basic, _ = GROUPS["basic"](analysis)
    readability, readability_warnings = GROUPS["readability"](analysis)
    assert analyze_text(TEXT) == {
        "basic": basic,
        "readability": readability,
        "warnings": readability_warnings,
    }


def test_analyze_text_options():
    result = analyze_text(
        TEXT,
        groups=("diversity", "basic", "basic"),
        distributions=True,
        readability_preset="classic",
    )
    assert list(result) == ["diversity", "basic", "warnings"]
    assert result["basic"] == GROUPS["basic"](Analysis(TEXT, Options(distributions=True)))[0]
    classic = analyze_text(TEXT, groups=("readability",), readability_preset="classic")
    assert (
        classic["readability"]
        == GROUPS["readability"](Analysis(TEXT, Options(preset="classic")))[0]
    )


def test_analyze_text_group_options():
    """blank_lines reaches the group cohesion and seseo the group verse"""
    text = "El gato duerme.\nEl gato come.\n\nEscucho tu voz\ny somos los dos"
    result = analyze_text(text, groups=("cohesion", "verse"), blank_lines=True, seseo=True)
    options = Options(blank_lines=True, seseo=True)
    assert result["cohesion"] == GROUPS["cohesion"](Analysis(text, options))[0]
    assert result["verse"] == GROUPS["verse"](Analysis(text, options))[0]
    assert result["cohesion"] != analyze_text(text, groups=("cohesion",))["cohesion"]
    assert result["verse"] != analyze_text(text, groups=("verse",))["verse"]


def test_analyze_text_warnings():
    warnings = analyze_text("123 456 7.89 2024", groups=("basic", "diversity"))["warnings"]
    assert warnings[0].startswith("The text has no letters")
    assert warnings[1].startswith("Words in the text: 4, fewer than 50")


def test_analyze_text_errors(monkeypatch):
    with pytest.raises(ToolError, match=r"^The data source has no words$"):
        analyze_text("...")
    monkeypatch.setenv("ESTS_MCP_MAX_TEXT_LENGTH", "10")
    with pytest.raises(ToolError, match="limit: 10"):
        analyze_text(TEXT)


def test_analyze_text_descriptions():
    groups = tuple(GROUPS)
    result = analyze_text(TEXT, groups=groups, descriptions=False)
    full = analyze_text(TEXT, groups=groups)
    for group in groups:
        assert all("description" not in item for item in result[group].values())
        assert {
            name: item | {"description": full[group][name]["description"]}
            for name, item in result[group].items()
        } == full[group]


def test_analyze_text_path(tmp_path):
    path = tmp_path / "text.txt"
    path.write_text(TEXT, encoding="utf-8")
    assert analyze_text(path=str(path)) == analyze_text(TEXT)


def test_analyze_text_no_letters():
    warnings = analyze_text("123 456 7.89 2024", groups=("basic", "readability"))["warnings"]
    assert warnings[0].startswith("The text has no letters")
    assert NO_WORDS_WARNING.format(group="readability") in warnings
