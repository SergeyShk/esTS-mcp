import pytest

from ests_mcp.language import NO_LETTERS, language_warnings

SPANISH = "No hay mal que por bien no venga. El perro come carne — y el gato, leche."
PORTUGUESE = "O gato está em cima da mesa e não quer descer agora."


@pytest.mark.parametrize(
    ("text", "start"),
    [
        (
            "The cat sat on the mat and looked at the birds",
            "Word forms of the Spanish dictionary - only 20% of the words in lower case: ",
        ),
        (
            PORTUGUESE,
            "Word forms of the Spanish dictionary - only 63% of the words in lower case: ",
        ),
        ("Мама мыла раму", "Letters of the Latin alphabet - only 0%: "),
        ("Ελλάδα Hola", "Letters of the Latin alphabet - only 40%: "),
    ],
    ids=["english", "portuguese", "cyrillic", "greek"],
)
def test_language_warnings(text, start):
    (warning,) = language_warnings(text)
    assert warning.startswith(start)


@pytest.mark.parametrize(
    "text",
    [
        SPANISH,
        "María y Juan viven en Madrid con Pedro y Lucía García.",
        "Hello world",
        "Ελλάδα España",
        "En un lugar de la Mancha, de cuyo nombre no quiero acordarme",
    ],
    ids=["spanish", "names", "few-words", "half-latin", "quijote"],
)
def test_no_language_warnings(text):
    assert language_warnings(text) == []


def test_no_letters():
    assert language_warnings("123 456 7.89 2024") == [NO_LETTERS]


def test_threshold():
    """Three of four words of the dictionary, 75%, are not below the threshold"""
    assert language_warnings("perro gato casa xyzzy " * 2) == []
    assert language_warnings("perro gato xyzzy plugh " * 2)
