import inspect
import os
import re
from functools import lru_cache
from pathlib import Path
from typing import TYPE_CHECKING, Annotated, Any, Literal
from urllib.parse import parse_qsl, urlsplit

from fastmcp.exceptions import ToolError
from pydantic import Field

from .analysis import plural
from .data import download_hint
from .errors import ests_errors
from .inputs import DATASET_SCHEME, Source, load_ests
from .settings import Settings

if TYPE_CHECKING:
    from ests.datasets.dataset import Dataset

DatasetName = Literal["spanish_literature", "spanish_sonnets"]
# The esTS class and what the dataset is good for to an agent
DATASETS = {
    "spanish_literature": (
        "SpanishLiterature",
        "150 works by 33 authors of Spain, Latin America and the Philippines, from the Golden "
        "Age to the 1920s (Project Gutenberg, public domain): prose, poems, drama, publicism; "
        "a book of poems is one text; the lines of prose, drama and publicism are wrapped inside "
        "the paragraphs, separated by blank lines; authorship attribution and comparison of "
        "genres",
    ),
    "spanish_sonnets": (
        "SpanishSonnets",
        "4259 sonnets of the Diachronic Spanish Sonnet Corpus DISCO 5.0 in the public domain, "
        "15th-20th centuries (CC BY 4.0): author, title, period, country of birth, gender, "
        "years of life; metrics and comparison of poets",
    ),
}
FILTERS = (
    "author",
    "genre",
    "period",
    "country",
    "gender",
    "year_from",
    "year_to",
    "min_len",
    "max_len",
)
INT_FILTERS = ("year_from", "year_to", "min_len", "max_len")
# The characters parse_qsl reads; accents and spaces stay as they are, so that an agent reads the link
QUERY_ESCAPES = str.maketrans({"%": "%25", "&": "%26", "=": "%3D", "#": "%23", "+": "%2B"})
# The text, the file and the annotation of DISCO by line (metrical pattern, rhyme label)
HIDDEN_FIELDS = ("text", "file", "meter", "rhyme")
MIN_HINT_WORD = 3
HINT_AUTHORS = 30
WORD = re.compile(r"\w+")
WRAPPED_LINES = (
    "The lines of prose, drama and publicism of spanish_literature are wrapped inside the "
    "paragraphs, and a paragraph ends with a blank line: for the paragraphs of the group "
    "cohesion of analyze_text pass blank_lines=true"
)


def texts_dir() -> Path:
    """Directory of the datasets: the subdirectory texts of the data directory, as in esTS"""
    return Settings.from_env().data_dir / "texts"


def open_dataset(name: str) -> "Dataset":
    """
    Dataset of esTS from the directory of the datasets of the server

    Arguments:
        name (str): Dataset

    Returns:
        Dataset: esTS object of the dataset
    """
    from ests import datasets

    dataset: Dataset = getattr(datasets, DATASETS[name][0])(texts_dir())
    return dataset


def dataset_filters(name: str) -> list[str]:
    """
    Filters of find_texts the dataset has: the filters of get_records of esTS

    Arguments:
        name (str): Dataset

    Returns:
        list[str]: Filters in the order of the parameters of find_texts
    """
    parameters = inspect.signature(open_dataset(name).get_records).parameters
    return [key for key in FILTERS if key in parameters]


def is_downloaded(name: str) -> bool:
    """
    Whether the whole dataset is downloaded

    Arguments:
        name (str): Dataset

    Returns:
        bool: True - the dataset is downloaded
    """
    from ests.exceptions import DatasetNotFoundError

    try:
        return bool(open_dataset(name).check_data())
    except DatasetNotFoundError:
        return False


def is_writable(path: Path) -> bool:
    """Whether files can be created in the directory: in a Docker image the data directory belongs to root"""
    while not path.exists():
        path = path.parent
    return os.access(path, os.W_OK)


def check_downloaded(name: str) -> None:
    """
    Checking that the dataset is downloaded

    Arguments:
        name (str): Dataset

    Raises:
        ToolError: If the dataset is not downloaded, with the command that downloads it,
            and if the directory of the datasets is read-only (a Docker image) - with how
            to mount it
    """
    if is_downloaded(name):
        return
    raise ToolError(f"The dataset {name} is not downloaded. {dataset_download_hint(name)}")


def dataset_download_hint(name: str, what: str = "it") -> str:
    """
    How to download a dataset: the command, and for a read-only directory of the datasets
    (a Docker image) - how to mount it

    Arguments:
        name (str): Dataset; «<dataset>» - any dataset
        what (str): What is downloaded: «it», «a dataset»

    Returns:
        str: Sentences without the final period
    """
    if is_writable(texts_dir()):
        return download_hint(what, name)
    return (
        f"The directory {texts_dir()} is read-only. For a Docker image the datasets are "
        f"downloaded on the machine (ESTS_DATA_DIR=<dir> uvx ests-mcp download {name}) and "
        f"mounted as a directory: -v <dir>/texts:{texts_dir()}:ro"
    )


def dataset_records(name: str) -> tuple[dict[str, Any], ...]:
    """
    All the records of the dataset in order; the number of a record is its index in this order

    Arguments:
        name (str): Dataset

    Returns:
        tuple[dict[str, Any]]: esTS records with the texts
    """
    return _records(name, texts_dir())


@lru_cache(maxsize=1)
def _records(name: str, directory: Path) -> tuple[dict[str, Any], ...]:
    """Records of the dataset from the directory, one dataset in memory: the literature takes 65 million characters"""
    return tuple(open_dataset(name).get_records())


def record_key(record: dict[str, Any]) -> Any:
    """
    Key by which a record of a filter of esTS is found among all the records of the dataset

    Arguments:
        record (dict[str, Any]): esTS record

    Returns:
        Any: File of a work of the literature, identifier of a sonnet of DISCO
    """
    return record.get("file") or record["id"]


def find_records(name: str, filters: dict[str, Any]) -> list[int]:
    """
    Numbers of the records of the dataset that pass the filters of get_records of esTS

    Arguments:
        name (str): Dataset
        filters (dict[str, Any]): Filters of find_texts

    Returns:
        list[int]: Numbers of the records in the order of the dataset

    Raises:
        ToolError: If the dataset has no such filter or the value of a filter is wrong
    """
    allowed = dataset_filters(name)
    unknown = [key for key in filters if key not in allowed]
    if unknown:
        raise ToolError(
            f"The dataset {name} has no filters {', '.join(unknown)}; it has: {', '.join(allowed)}"
        )
    index = {record_key(record): number for number, record in enumerate(dataset_records(name))}
    with ests_errors():
        return [index[record_key(record)] for record in open_dataset(name).get_records(**filters)]


def empty_hints(name: str, filters: dict[str, Any]) -> list[str]:
    """
    Hints to an empty result: the authors with the words of the author of the query and the
    countries of the dataset

    Arguments:
        name (str): Dataset
        filters (dict[str, Any]): Filters with which nothing was found

    Returns:
        list[str]: Hints
    """
    hints = []
    if "author" in filters:
        hints.append(author_hint(name, str(filters["author"])))
    if "country" in filters and not find_records(name, {"country": filters["country"]}):
        countries = sorted({str(record["country"]) for record in dataset_records(name)} - {""})
        hints.append(
            f"No country of the dataset {name} matches «{filters['country']}»; the countries "
            f"are in Spanish: {', '.join(countries)}"
        )
    return hints


def author_hint(name: str, query: str) -> str:
    """
    Authors of the dataset with the most words of the author of the query

    Description:
        The words of the query of MIN_HINT_WORD letters or more are compared
        with the words of the names regardless of case and accents; the authors
        are named up to HINT_AUTHORS in alphabetical order

    Arguments:
        name (str): Dataset
        query (str): Author of the query

    Returns:
        str: Hint: the authors with all the words of the query, else with some of them, else
            that no author has them
    """
    from anyts.datasets import fold_diacritics

    words = {word for word in WORD.findall(fold_diacritics(query)) if len(word) >= MIN_HINT_WORD}
    found: dict[str, int] = {}
    for record in dataset_records(name):
        author = str(record["author"])
        found[author] = len(words & set(WORD.findall(fold_diacritics(author))))
    best = max(found.values(), default=0)
    if not best:
        return f"No author of the dataset {name} has a word of «{query}»"
    matched = sorted(author for author, count in found.items() if count == best)
    authors = ", ".join(matched[:HINT_AUTHORS])
    if len(matched) > HINT_AUTHORS:
        authors += f" and {len(matched) - HINT_AUTHORS} more"
    if best == len(words):
        return f"Authors of the dataset {name} with the words of «{query}»: {authors}"
    return (
        f"No author of the dataset {name} has all the words of «{query}»; with some of them: "
        f"{authors}"
    )


def split_parts(text: str, size: int) -> list[str]:
    """
    Parts of a text at most size characters long, at the boundaries of lines

    Description:
        A part is made of whole lines; a line longer than size is cut at a space or at the length

    Arguments:
        text (str): Text
        size (int): Largest length of a part

    Returns:
        list[str]: Parts in order; together they give the text

    Example:
        >>> split_parts("aa bb\\ncc\\ndd", 6), split_parts("aa\\nbbbb cccc", 6)
        (['aa bb\\n', 'cc\\ndd'], ['aa\\n', 'bbbb ', 'cccc'])
    """
    parts: list[str] = []
    current = ""
    for line in text.splitlines(keepends=True):
        while len(line) > size:
            cut = line.rfind(" ", 0, size) + 1 or size
            if current:
                parts.append(current)
                current = ""
            parts.append(line[:cut])
            line = line[cut:]
        if len(current) + len(line) > size:
            parts.append(current)
            current = ""
        current += line
    return [*parts, current] if current else parts


def record_link(name: str, number: int, part: int | None = None) -> str:
    """Link to a record of a dataset or to its part"""
    link = f"{DATASET_SCHEME}{name}/{number}"
    return link if part is None else f"{link}?part={part}"


def dataset_sources(uri: str, label: str) -> list[Source]:
    """
    Texts by a link to a dataset with their links and titles

    Description:
        ests://datasets/<dataset>/<number> - the text of the record, ?part=<k> -
        its k-th part at most the server limit long (for the texts longer than
        the limit); ests://datasets/<dataset>?<filters> - the texts of all the
        records that pass the filters (find_records). The length of the texts
        together is checked before they are collected

    Arguments:
        uri (str): Link to a record, its part or a query to a dataset
        label (str): What texts they are, for the error messages

    Returns:
        list[Source]: Texts in the order of the dataset

    Raises:
        ToolError: If the link is wrong, the dataset is not downloaded, there is no
            such record or the texts are longer than the limit
    """
    load_ests()
    parts = urlsplit(uri)
    name, _, number = parts.path.strip("/").partition("/")
    if name not in DATASETS:
        raise ToolError(
            f"{label}: the link {uri} has an unknown dataset; there are: {', '.join(DATASETS)}"
        )
    check_downloaded(name)
    records = dataset_records(name)
    limit = Settings.from_env().max_text_length
    query: dict[str, Any] = {}
    for key, value in parse_qsl(parts.query):
        if key in query:
            raise ToolError(
                f"{label}: the filter {key} is repeated in the link {uri}, and it has one value; "
                "the texts of two authors are two links in a_paths or b_paths"
            )
        if key in INT_FILTERS or key == "part":
            try:
                query[key] = int(value)
            except ValueError:
                raise ToolError(
                    f"{label}: the parameter {key} in the link {uri} is not an integer: {value!r}"
                ) from None
        else:
            query[key] = value
    if number:
        if not number.isdigit() or int(number) >= len(records):
            raise ToolError(
                f"{label}: the dataset {name} has no record {number}, the numbers are from 0 to "
                f"{len(records) - 1}"
            )
        record = records[int(number)]
        text = str(record["text"])
        pieces = split_parts(text, limit) if len(text) > limit else [text]
        part = query.pop("part", None)
        if query:
            raise ToolError(f"{label}: a link to a record {uri} has the parameter part only")
        if part is None and len(pieces) > 1:
            raise ToolError(
                f"{label}: the text {uri} is longer than the server limit ({len(text)} characters "
                f"with a limit of {limit}): take it by parts - {record_link(name, int(number), 1)} "
                f"... {record_link(name, int(number), len(pieces))}, or raise the limit with the "
                "variable ESTS_MCP_MAX_TEXT_LENGTH"
            )
        if part is not None and not 1 <= part <= len(pieces):
            raise ToolError(
                f"{label}: the text {uri} has {plural(len(pieces), 'part')}, not {part}"
            )
        title = str(record["title"])
        if part is None:
            return [Source(text, uri, title)]
        return [Source(pieces[part - 1], uri, f"{title}, part {part} of {len(pieces)}")]
    if "part" in query:
        raise ToolError(f"{label}: only a link to a record has a part, not a query")
    found = find_records(name, query)
    if not found:
        raise ToolError(f"{label}: the query {uri} finds no texts")
    if len(found) == 1:
        return dataset_sources(record_link(name, found[0]), label)
    length = sum(len(records[number]["text"]) for number in found)
    if length > limit:
        raise ToolError(
            f"{label}: the query {uri} finds {len(found)} texts of {length} characters with a "
            f"limit of {limit}; narrow the filters or raise the limit with the variable "
            "ESTS_MCP_MAX_TEXT_LENGTH"
        )
    return [
        Source(str(records[n]["text"]), record_link(name, n), str(records[n]["title"]))
        for n in found
    ]


def dataset_texts(uri: str, label: str) -> list[str]:
    """
    Texts by a link to a dataset (dataset_sources)

    Arguments:
        uri (str): Link to a record, its part or a query to a dataset
        label (str): What texts they are, for the error messages

    Returns:
        list[str]: Texts in the order of the dataset
    """
    return [source.text for source in dataset_sources(uri, label)]


def dataset_text(uri: str, label: str) -> str:
    """
    Text by a link to a dataset: the texts of a query joined by a blank line

    Arguments:
        uri (str): Link to a record, its part or a query to a dataset
        label (str): What text it is, for the error messages

    Returns:
        str: Text
    """
    return "\n\n".join(dataset_texts(uri, label))


def find_texts(
    dataset: Annotated[DatasetName, Field(description="Dataset of esTS")],
    author: Annotated[
        str | None,
        Field(description="Author, a part of the name regardless of case and accents"),
    ] = None,
    genre: Annotated[
        Literal["prose", "poems", "drama", "publicism"] | None,
        Field(description="Genre of spanish_literature"),
    ] = None,
    period: Annotated[
        Literal["15th-17th", "18th", "19th", "20th"] | None,
        Field(description="Period of spanish_sonnets"),
    ] = None,
    country: Annotated[
        str | None,
        Field(
            description="Country of the author (of birth in spanish_sonnets), a part of its "
            "Spanish name regardless of case and accents: España, México, Argentina"
        ),
    ] = None,
    gender: Annotated[
        Literal["F", "M"] | None, Field(description="Gender of the author in spanish_sonnets")
    ] = None,
    year_from: Annotated[
        int | None,
        Field(description="Earliest year of the first publication in spanish_literature"),
    ] = None,
    year_to: Annotated[
        int | None,
        Field(description="Latest year of the first publication in spanish_literature"),
    ] = None,
    min_len: Annotated[
        int | None, Field(description="Smallest length of a text in characters", ge=1)
    ] = None,
    max_len: Annotated[
        int | None, Field(description="Largest length of a text in characters", ge=1)
    ] = None,
    limit: Annotated[int, Field(description="Number of texts in the response", ge=1, le=200)] = 20,
    offset: Annotated[
        int, Field(description="How many texts found to skip: the next page", ge=0)
    ] = 0,
) -> dict[str, Any]:
    """Find texts in the datasets of esTS and get links to them for the other tools.

    Use it when a reference text or corpus is needed: the sonnets of a poet, the prose of a classic, the drama of an epoch. The texts do not come in the response: pass the link "path" (ests://datasets/<dataset>/<number>) to path, reference_path, a_paths or b_paths of any tool instead of a path to a file, or the link "query" to take all the texts found: analyze_text and collocations take them as one text (analyze_text with per_text - a table of the statistics of every text), kwic, dispersion and keyness tell the texts apart, in a_paths and b_paths of compare_texts they are separate texts of the corpus. A text longer than the server limit is taken by parts: "path" with ?part=<k>, k from 1 to "parts". Datasets: spanish_literature - 150 works by 33 authors of Spain, Latin America and the Philippines from the Golden Age to the 1920s (a book of poems is one text; the lines of prose, drama and publicism are wrapped inside the paragraphs, separated by blank lines); spanish_sonnets - 4259 sonnets of DISCO from the 15th to the 20th century, the stanzas separated by blank lines. Each dataset has its own filters; a filter the dataset does not have gives an error with the list of those it has. A dataset needs downloading by the command ests-mcp download <dataset>; the resource ests://datasets shows what is downloaded.

    The result has "dataset" - the dataset, "n_found" - how many texts were found, "query" - the link to all the texts found, "query_chars" - their length together in characters, "max_text_length" - the server limit for a text, and "texts" - limit texts after the first offset: the link "path", the fields of the record of the dataset (author, title, genre, country, years; the period, gender and years of life of the author of a sonnet), the length "n_chars" in characters and, for a text longer than the limit, the number of parts "parts". The key "warnings" lists the hints if nothing was found (the authors and the countries of the dataset that match the query), how many texts are left beyond the page and, for prose, drama and publicism, that the paragraphs of cohesion need blank_lines.
    """
    load_ests()
    check_downloaded(dataset)
    values = (author, genre, period, country, gender, year_from, year_to, min_len, max_len)
    filters = {key: value for key, value in zip(FILTERS, values, strict=True) if value is not None}
    found = find_records(dataset, filters)
    records = dataset_records(dataset)
    max_length = Settings.from_env().max_text_length
    texts = []
    for number in found[offset : offset + limit]:
        record = records[number]
        n_chars = len(record["text"])
        item: dict[str, Any] = {"path": record_link(dataset, number)}
        item |= {key: value for key, value in record.items() if key not in HIDDEN_FIELDS}
        item["n_chars"] = n_chars
        if n_chars > max_length:
            item["parts"] = len(split_parts(str(record["text"]), max_length))
        texts.append(item)
    pairs = "&".join(
        f"{key}={str(value).translate(QUERY_ESCAPES)}" for key, value in filters.items()
    )
    query = f"{DATASET_SCHEME}{dataset}" + (f"?{pairs}" if pairs else "")
    total = sum(len(records[number]["text"]) for number in found)
    warnings = [] if found else empty_hints(dataset, filters)
    if offset + limit < len(found):
        warnings.append(
            f"Texts found: {len(found)}, shown {offset + 1}-{offset + len(texts)}; offset="
            f"{offset + limit} gives the next ones"
        )
    elif found and offset >= len(found):
        warnings.append(f"Texts found: {len(found)}, and offset={offset} skips them all")
    if any(records[number].get("genre") not in (None, "poems") for number in found):
        warnings.append(WRAPPED_LINES)
    return {
        "dataset": dataset,
        "n_found": len(found),
        "query": query,
        "query_chars": total,
        "max_text_length": max_length,
        "texts": texts,
        "warnings": warnings,
    }


def datasets_status() -> str:
    """
    Datasets of esTS: what is in them, their filters and whether they are downloaded

    Returns:
        str: Markdown text with the table of the datasets and the command that downloads them
    """
    load_ests()
    rows = ["| Dataset | What is in it | Filters of find_texts | State |", "|---|---|---|---|"]
    for name, (_, description) in DATASETS.items():
        state = "downloaded" if is_downloaded(name) else "not downloaded"
        rows.append(f"| {name} | {description} | {', '.join(dataset_filters(name))} | {state} |")
    return (
        "# Datasets of esTS\n\n"
        f"Directory of the datasets: {texts_dir()}\n\n"
        + "\n".join(rows)
        + "\n\nThe tool find_texts looks for texts; a link ests://datasets/<dataset>/<number> or "
        "a query ests://datasets/<dataset>?<filters> goes to path, reference_path, a_paths and "
        f"b_paths of the other tools. {dataset_download_hint('<dataset>', 'a dataset')}.\n"
    )
