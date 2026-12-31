import json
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


GATO = "El gato miraba a los pájaros"
# Luis de Góngora, Mientras por competir con tu cabello (1582)
SONETO = """Mientras por competir con tu cabello,
oro bruñido al sol relumbra en vano;
mientras con menosprecio en medio el llano
mira tu blanca frente el lilio bello;

mientras a cada labio, por cogello,
siguen más ojos que al clavel temprano,
y mientras triunfa con desdén lozano
de el luciente cristal tu gentil cuello,

goza cuello, cabello, labio y frente,
antes que lo que fue en tu edad dorada
oro, lilio, clavel, cristal luciente,

no sólo en plata o vïola troncada
se vuelva, mas tú y ello juntamente
en tierra, en humo, en polvo, en sombra, en nada."""
# Sor Juana Inés de la Cruz, Hombres necios que acusáis (1689), the first two redondillas
REDONDILLAS = """Hombres necios que acusáis
a la mujer sin razón,
sin ver que sois la ocasión
de lo mismo que culpáis:

si con ansia sin igual
solicitáis su desdén,
¿por qué queréis que obren bien
si las incitáis al mal?"""
# Lemma, part of speech, ipm, range in years, dispersion, books - as in the dictionary of esTS
FREQ_ROWS = (
    ("el", "DET", 96989.49, 40, 99, 905361),
    ("gato", "NOUN", 24.83, 40, 95, 232841),
    ("mirar", "VERB", 342.43, 40, 88, 487157),
    ("a", "ADP", 25916.52, 40, 99, 903455),
    ("pájaro", "NOUN", 30.73, 40, 99, 268077),
    ("y", "CONJ", 29287.43, 40, 100, 905263),
    ("de", "ADP", 83651.39, 40, 99, 909115),
)


@pytest.fixture
def dicts(data_dir):
    """A small frequency dictionary in the data directory of the test"""
    from ests.datasets.freq_dict import FILENAME, NAME, VERSION

    path = data_dir / "dicts" / f"{NAME}_v{VERSION}"
    path.mkdir(parents=True)
    rows = ["lemma\tpos\tipm\trange\tdispersion\tdocs"]
    rows += ["\t".join(map(str, row)) for row in FREQ_ROWS]
    path.joinpath(FILENAME).write_text("\n".join(rows) + "\n", encoding="utf-8")
    return data_dir / "dicts"


FREQ_HEADER = "lemma\tpos\tipm\trange\tdispersion\tdocs\n"


@pytest.fixture(
    params=[
        "",
        f"{FREQ_HEADER}el\tDET\t96989.49\t40\t99\t9091",
        f"{FREQ_HEADER}el\tDET{chr(0) * 200_000}",
    ],
    ids=["empty", "cut row", "zero bytes"],
)
def damaged_dict(data_dir, request):
    """A damaged file of the frequency dictionary"""
    from ests.datasets.freq_dict import FILENAME, NAME, VERSION

    path = data_dir / "dicts" / f"{NAME}_v{VERSION}"
    path.mkdir(parents=True)
    path.joinpath(FILENAME).write_text(request.param, encoding="utf-8")
    return data_dir / "dicts"


GALDOS = "Benito Pérez Galdós"
PARDO = "Emilia Pardo Bazán"
# File, genre, author, title, year, country, text: the list of works of SpanishLiterature
LITERATURE = (
    ("prose/galdos/1.txt", "prose", GALDOS, "Texto 1", 1880, "España", f"{GATO}. " * 2),
    ("prose/galdos/2.txt", "prose", GALDOS, "Texto 2", 1884, "España", f"{GATO}. " * 12),
    ("prose/pardo_bazan/3.txt", "prose", PARDO, "Texto 3", 1886, "España", f"{GATO}. " * 3),
    ("prose/pardo_bazan/4.txt", "prose", PARDO, "Texto 4", 1891, "España", f"{GATO}. " * 4),
    ("poems/dario/5.txt", "poems", "Rubén Darío", "Versos", 1896, "Nicaragua", REDONDILLAS),
)
# Identifier, period, author, title, country, gender, years of life, text: the sonnets of DISCO
SONNETS = (
    ("1a", "15th-17th", "Luis de Góngora", "Mientras", "España", "M", 1561, 1627, SONETO),
    (
        "2a",
        "15th-17th",
        "Sor Juana Inés de la Cruz",
        "Redondillas",
        "México",
        "F",
        1648,
        1695,
        REDONDILLAS,
    ),
    ("3a", "19th", "Rubén Darío", "Gatos", "Nicaragua", "M", 1867, 1916, f"{GATO}.\n" * 14),
)


@pytest.fixture
def literature(data_dir):
    """The dataset SpanishLiterature in the format of esTS: the list of works and a short text each"""
    from ests.datasets.spanish_literature import METADATA, NAME, VERSION

    from ests_mcp.datasets import _records

    _records.cache_clear()
    root = data_dir / "texts" / f"{NAME}_v{VERSION}"
    rows = ["file\tgenre\tauthor\ttitle\tyear_from\tyear_to\tcountry\tgutenberg"]
    for file, genre, author, title, year, country, text in LITERATURE:
        root.joinpath(file).parent.mkdir(parents=True, exist_ok=True)
        root.joinpath(file).write_text(text, encoding="utf-8")
        rows.append("\t".join((file, genre, author, title, str(year), str(year), country, "0")))
    root.joinpath(METADATA).write_text("\n".join(rows) + "\n", encoding="utf-8")
    yield root
    _records.cache_clear()


@pytest.fixture
def sonnets(data_dir):
    """The dataset SpanishSonnets in the format of esTS: one file of the sonnets"""
    from ests.datasets.spanish_sonnets import FILENAME, NAME, VERSION

    from ests_mcp.datasets import _records

    _records.cache_clear()
    path = data_dir / "texts" / f"{NAME}_v{VERSION}" / FILENAME
    path.parent.mkdir(parents=True)
    fields = ("id", "period", "author", "title", "country", "gender", "birth", "death", "text")
    lines = [
        json.dumps(
            dict(zip(fields, row, strict=True)) | {"meter": [], "rhyme": []}, ensure_ascii=False
        )
        for row in SONNETS
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    yield path
    _records.cache_clear()
