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
