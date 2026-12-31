"""Documentation pages: Spanish pairs, signatures and parameters by the tool schemas, examples"""

import asyncio
import json
import re
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest
from fastmcp import Client

from ests_mcp.datasets import DATASETS, find_texts
from ests_mcp.groups import GROUPS
from ests_mcp.server import mcp
from ests_mcp.tools import analyze_text

ROOT = Path(__file__).parents[1]
DOCS = ROOT / "docs"
PAGES = sorted(path for path in DOCS.rglob("*.md") if not path.name.endswith(".es.md"))
ALL_PAGES = sorted(DOCS.rglob("*.md"))
# A signature block: ``` {.python .signature} with one call on one line
SIGNATURE = re.compile(r"^``` \{\.python \.signature\}\n(\w+)\((.*)\)\n```$", re.MULTILINE)
# An example: a call tab with the JSON of tools/call and a result tab with the response
EXAMPLE = re.compile(
    r'^=== "(?:Call|Llamada)"\n\n    ``` json\n(.*?)\n    ```\n\n'
    r'=== "(?:Result|Resultado)"\n\n    ``` json\n(.*?)\n    ```$',
    re.MULTILINE | re.DOTALL,
)
TAB = re.compile(r'^=== "(?:Call|Llamada)"$', re.MULTILINE)
FIELD = re.compile(r"`(\w+)`")
PARAMETER = re.compile(r"^\| `(\w+)` \| `([\w\[\]]+)` \| (`[^|]+`|-) \| (.+) \|$", re.MULTILINE)
# A page of the navigation of mkdocs.yml and a title of nav_translations
NAV_PAGE = re.compile(r"^ +- (.+?): ([\w/]+\.md)$", re.MULTILINE)
NAV_SECTION = re.compile(r"^ +- ([^:\n]+):$", re.MULTILINE)
NAV_TRANSLATION = re.compile(r"^ {12}(.+?): .+$", re.MULTILINE)


def anchors(text: str) -> set[str]:
    return set(re.findall(r"\{ #([\w-]+) \}", text))


def links(text: str) -> set[str]:
    return set(re.findall(r"\]\(([^)#\s]+\.md)", text))


def page_id(page: Path) -> str:
    return page.relative_to(DOCS).as_posix()


@pytest.fixture(scope="module")
def schemas() -> dict[str, dict[str, Any]]:
    """Schemas of the parameters of the tools of the server"""

    async def listing() -> dict[str, dict[str, Any]]:
        async with Client(mcp) as client:
            return {tool.name: tool.input_schema for tool in await client.list_tools()}

    return asyncio.run(listing())


def value_schema(schema: dict[str, Any]) -> dict[str, Any]:
    """Schema of a parameter without null"""
    (option,) = [item for item in schema.get("anyOf", [schema]) if item.get("type") != "null"]
    return dict(option)


def type_label(schema: dict[str, Any]) -> str:
    """Type of a parameter as the table writes it, an array with its item type"""
    option = value_schema(schema)
    if option["type"] == "array":
        return f"array[{option['items']['type']}]"
    return str(option["type"])


def default_text(schema: dict[str, Any]) -> str | None:
    """Default value in JSON; None - the parameter is required"""
    return json.dumps(schema["default"], ensure_ascii=False) if "default" in schema else None


@pytest.mark.parametrize("page", PAGES, ids=list(map(page_id, PAGES)))
def test_spanish_page(page):
    spanish = page.with_name(page.name[:-3] + ".es.md")
    assert spanish.is_file(), f"no Spanish version {spanish.relative_to(DOCS)}"
    english_text = page.read_text(encoding="utf-8")
    spanish_text = spanish.read_text(encoding="utf-8")
    assert anchors(spanish_text) == anchors(english_text)
    assert links(spanish_text) == links(english_text)
    assert english_text.count("\n## ") == spanish_text.count("\n## ")
    assert SIGNATURE.findall(spanish_text) == SIGNATURE.findall(english_text)
    assert EXAMPLE.findall(spanish_text) == EXAMPLE.findall(english_text)


def test_no_orphan_spanish_pages():
    spanish = {path.relative_to(DOCS) for path in DOCS.rglob("*.es.md")}
    assert spanish == {page.relative_to(DOCS).with_suffix(".es.md") for page in PAGES}


def test_navigation():
    """The navigation names every English page once, and every title has a Spanish translation"""
    config = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    nav = config.split("\nnav:\n")[1].split("\n\n")[0]
    pages = [path for _, path in NAV_PAGE.findall(nav)]
    assert sorted(pages) == [page_id(page) for page in PAGES]
    titles = {title for title, _ in NAV_PAGE.findall(nav)} | set(NAV_SECTION.findall(nav))
    translations = config.split("nav_translations:\n")[1].split("\n\n")[0]
    assert set(NAV_TRANSLATION.findall(translations)) == titles


@pytest.mark.parametrize("page", ALL_PAGES, ids=list(map(page_id, ALL_PAGES)))
def test_signatures_and_parameters(page, schemas):
    """The signature and the table of parameters of a tool page match the schema of the tool"""
    text = page.read_text(encoding="utf-8")
    for name, written in SIGNATURE.findall(text):
        assert name in schemas, f"{name}: no such tool"
        properties = schemas[name]["properties"]
        expected = ", ".join(
            param if default_text(schema) is None else f"{param}={default_text(schema)}"
            for param, schema in properties.items()
        )
        assert written == expected
        section = next(
            part for part in text.split("\n## ") if part.startswith(("Parameters", "Parámetros"))
        )
        rows = {param: (kind, default) for param, kind, default, _ in PARAMETER.findall(section)}
        assert rows == {
            param: (
                type_label(schema),
                f"`{default_text(schema)}`" if "default" in schema else "-",
            )
            for param, schema in properties.items()
        }
        for param, *_, description in PARAMETER.findall(section):
            option = value_schema(properties[param])
            # The thousands separators of both languages
            description = re.sub(r"(\d)[ ,](\d{3})\b", r"\1\2", description)
            limits = {str(option[key]) for key in ("maximum", "maxItems") if key in option}
            assert limits <= set(re.findall(r"\d+", description)), param
            if bounds := re.search(r"(?:from|de) (\d+) (?:to|a) (\d+)", description):
                low, high = map(int, bounds.groups())
                assert (low, high) == (option["minimum"], option["maximum"]), param
            values = option.get("enum", option.get("items", {}).get("enum", []))
            named = set(re.findall(r"`([\w-]+)`", description))
            if param == "groups":
                named = set(re.findall(r"^\| \[`(\w+)`\]", text, re.MULTILINE))
            assert set(values) <= named, param


def test_tool_pages(schemas):
    """Every tool has its own page with a signature"""
    names = {name for page in ALL_PAGES for name, _ in SIGNATURE.findall(page.read_text("utf-8"))}
    assert names == set(schemas)


@pytest.mark.parametrize("page", ALL_PAGES, ids=list(map(page_id, ALL_PAGES)))
def test_examples(page):
    """The result of an example is the server response to its call, the result tables its fields"""
    text = page.read_text(encoding="utf-8")
    examples = EXAMPLE.findall(text)
    assert len(examples) == len(TAB.findall(text)), "an example tab is not parsed"

    async def responses() -> list[Any]:
        async with Client(mcp) as client:
            return [
                (await client.call_tool(**json.loads(dedent(call)))).structured_content
                for call, _ in examples
            ]

    if not examples:
        return
    expected = [json.loads(dedent(result)) for _, result in examples]
    assert asyncio.run(responses()) == expected
    section = result_section(text)
    if section is not None and not page.name.startswith("analyze_text"):
        check_result_tables(section, expected[0])


@pytest.mark.parametrize("name", ["analyze_text.md", "analyze_text.es.md"])
def test_statistic_fields(semillas, name):
    """The table of the fields of a statistic names the fields the groups give, and only them"""
    response = analyze_text(semillas, groups=tuple(GROUPS))
    fields = {key for group in GROUPS for stat in response[group].values() for key in stat}
    table = result_section((DOCS / "tools" / name).read_text(encoding="utf-8")).split("\n\n")[2]
    assert set(re.findall(r"^\| `(\w+)`", table, re.MULTILINE)) == fields


@pytest.mark.parametrize("name", ["find_texts.md", "find_texts.es.md"])
def test_find_texts_result(literature, sonnets, name):
    """The result tables of find_texts name the fields of the response and of the records"""
    section = result_section((DOCS / "tools" / name).read_text(encoding="utf-8"))
    fields, records = [block for block in section.split("\n\n") if block.startswith("| ")]
    response = find_texts("spanish_sonnets")
    assert set(re.findall(r"^\| `(\w+)`", fields, re.MULTILINE)) == set(response)
    described = dict(re.findall(r"^\| `(\w+)` \| (.+) \|$", records, re.MULTILINE))
    assert set(described) == set(DATASETS)
    for dataset, names in described.items():
        record = find_texts(dataset)["texts"][0]
        assert set(FIELD.findall(names)) == set(record) - {"path", "n_chars"}


def result_section(text: str) -> str | None:
    """Section of a page about the response of its tool"""
    parts = text.split("\n## ")
    return next((part for part in parts if part.startswith(("Result", "Resultado"))), None)


def check_result_tables(section: str, response: dict[str, Any]) -> None:
    """
    The tables of the result section describe the fields of the response of the example

    Description:
        The first table is the fields of the response, the others are the fields of the items
        of its lists; every field of an item is named in the section
    """
    tables = [
        [row.split(" | ")[0] for row in block.splitlines()[2:]]
        for block in section.split("\n\n")
        if block.startswith("| ")
    ]
    names = [set(FIELD.findall(" ".join(cells))) for cells in tables]
    assert names[0] == set(response)
    elements = [
        item
        for value in response.values()
        if isinstance(value, list)
        for item in value[:1]
        if isinstance(item, dict)
    ]
    keys = {key for item in elements for key in item}
    for extra in names[1:]:
        assert extra <= keys
    assert all(f"`{key}`" in section for key in keys)
