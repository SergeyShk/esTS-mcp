import pytest
from ests import VerseStats
from ests.constants import VERSE_STATS_DESC

from ests_mcp.analysis import UNDEFINED_PREFIX, Analysis, Options, clean
from ests_mcp.groups.verse import (
    MAX_SCHEME,
    METER_REASON,
    NO_LINES_REASON,
    SESEO,
    VERSE_NOTES,
    verse_group,
)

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


def test_verse_group():
    stats, warnings = verse_group(Analysis(SONETO))
    assert list(VERSE_NOTES) == list(VERSE_STATS_DESC)
    assert {name: stats[name]["value"] for name in VERSE_STATS_DESC} == {
        name: clean(value) for name, value in VerseStats(SONETO).get_stats().items()
    }
    for name in VERSE_STATS_DESC:
        assert stats[name]["description"].startswith(f"{VERSE_STATS_DESC[name]}: ")
    assert stats["meter"]["value"] == "endecasílabo"
    assert stats["rhyme_schemes"]["value"] == {"ABBA": 2, "ABA": 2}
    assert stats["rhymes"]["value"] == {"consonante": 14}
    assert stats["strophes"]["value"] == {"cuarteto": 2, "terceto": 2}
    assert stats["form"]["value"] == "soneto"
    assert "at most 4 lines away" in stats["p_rhymed"]["description"]
    assert SESEO[False] in stats["p_rhymed"]["description"]
    assert warnings == []


# Sor Juana Inés de la Cruz, Hombres necios que acusáis (1689), the first two redondillas
REDONDILLAS = """Hombres necios que acusáis
a la mujer sin razón,
sin ver que sois la ocasión
de lo mismo que culpáis:

si con ansia sin igual
solicitáis su desdén,
¿por qué queréis que obren bien
si las incitáis al mal?"""


def test_verse_stanza_schemes():
    """The stanzas of one strophe share a scheme, though esTS letters the whole poem"""
    stats, _ = verse_group(Analysis(REDONDILLAS))
    assert VerseStats(REDONDILLAS).rhyme_schemes == ("abba", "cddc")
    assert stats["rhyme_schemes"]["value"] == {"abba": 2}
    assert stats["strophes"]["value"] == {"redondilla": 2}


@pytest.mark.parametrize(
    "text", ["Escucho tu voz\ny somos los dos", "Bebo en la taza\ny voy a mi casa"]
)
def test_verse_seseo(text):
    """With seseo z, and c before e and i, rhyme with s"""
    plain, _ = verse_group(Analysis(text))
    seseo, _ = verse_group(Analysis(text, Options(seseo=True)))
    assert plain["p_rhymed"]["value"] == 0.0
    assert seseo["p_rhymed"]["value"] == 1.0
    assert seseo["rhyme_schemes"]["value"] == {"aa": 1}
    assert SESEO[True] in seseo["p_rhymed"]["description"]


def test_verse_prose():
    """Prose has no meter, and the warning says why"""
    stats, warnings = verse_group(
        Analysis(
            "Era una tarde tranquila en el pueblo. Los niños jugaban.\n"
            "Las madres conversaban en la plaza con calma."
        )
    )
    assert stats["meter"]["value"] is None
    assert stats["form"]["value"] is None
    assert warnings == [
        f"{UNDEFINED_PREFIX}meter, n_feet, p_deviations, p_pyrrhics - {METER_REASON}"
    ]


def test_verse_no_lines():
    """A text with letters but without Spanish syllables has no lines"""
    stats, warnings = verse_group(Analysis("Ελλάδα"))
    assert stats["n_lines"]["value"] == 0
    assert warnings == [
        f"{UNDEFINED_PREFIX}meter, n_feet, p_deviations, p_pyrrhics, p_rhymed, p_masculine, "
        f"p_feminine, p_dactylic, form - {NO_LINES_REASON}"
    ]


def test_verse_long_scheme():
    """A scheme longer than MAX_SCHEME lines is cut with an ellipsis"""
    stats, _ = verse_group(Analysis("\n".join(["Canta la luz del día"] * 40)))
    assert stats["rhyme_schemes"]["value"] == {"a" * (MAX_SCHEME - 1) + "…": 1}


def test_verse_new_metric(monkeypatch):
    """A statistic of a new version of esTS without a note of the server keeps its description"""
    stats_desc = {**VERSE_STATS_DESC, "n_hemistichs": "Number of hemistichs"}
    monkeypatch.setattr(VerseStats, "stats_desc", stats_desc)
    monkeypatch.setattr(VerseStats, "n_hemistichs", 2, raising=False)
    stats, _ = verse_group(Analysis(SONETO))
    assert stats["n_hemistichs"] == {"value": 2, "description": "Number of hemistichs"}
