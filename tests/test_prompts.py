from pathlib import Path

import pytest

from ests_mcp.compare import MIN_WINDOW
from ests_mcp.prompts import (
    COMPARE_FROM_CONVERSATION,
    COMPARE_ONE_FROM_CONVERSATION,
    COMPARE_PATHS,
    COMPARE_SOURCE,
    FROM_CONVERSATION,
    LIKE_FILE,
    QUOTES,
    READ_WARNINGS,
    SOURCE,
    TRUNCATED,
    compare_review,
    officialese_review,
    readability_review,
    verse_review,
)

TEXT = "El perro come carne."
# Without a drive a path is not absolute in Windows
FILE = str(Path(__file__).with_name("carta.txt"))
TEXT_PROMPTS = [readability_review, officialese_review, verse_review]


@pytest.mark.parametrize(
    ("prompt", "calls"),
    [
        (readability_review, ["analyze_text with the groups basic, readability and syntax"]),
        (officialese_review, ["analyze_text with the groups style and syntax", "kwic"]),
        (verse_review, ["analyze_text with the groups verse and phon", "seseo: true"]),
    ],
)
def test_text_prompts(prompt, calls):
    message = prompt(TEXT)
    assert message.endswith(f"Text:\n\n{TEXT}")
    assert READ_WARNINGS in message
    for call in calls:
        assert call in message


def test_compare_review():
    message = compare_review("El primer texto.", "El segundo texto.")
    assert "compare_texts with a = [text A] and b = [text B]: the window size is chosen" in message
    assert "keyness with the text A and reference = the text B" in message
    assert "fewer than two windows (a text of fewer than 200 words)" in message
    assert message.endswith("Text A:\n\nEl primer texto.\n\nText B:\n\nEl segundo texto.")


@pytest.mark.parametrize("prompt", TEXT_PROMPTS)
def test_text_from_conversation(prompt):
    """Without a text the prompt takes it from the conversation: Claude Code splits the arguments by spaces"""
    assert prompt().endswith(FROM_CONVERSATION)
    assert prompt("  ") == prompt()
    assert "Text:" not in prompt()


@pytest.mark.parametrize("prompt", TEXT_PROMPTS)
def test_truncated_argument(prompt):
    """Claude Code splits the arguments by spaces: of a text in quotes the first word comes"""
    message = prompt(' "Mi ')
    assert message.endswith(TRUNCATED.format(arguments='"Mi', from_conversation=FROM_CONVERSATION))
    assert "Text:" not in message


@pytest.mark.parametrize(
    ("arguments", "truncated"),
    [((), None), (('"texto', 'A"'), '"texto, A"')],
    ids=["empty", "truncated"],
)
def test_compare_from_conversation(arguments, truncated):
    """Without whole texts the comparison takes both texts from the conversation; a word counts as cut"""
    message = compare_review(*arguments)
    if truncated is None:
        assert message.endswith(COMPARE_FROM_CONVERSATION)
    else:
        assert message.endswith(
            TRUNCATED.format(arguments=truncated, from_conversation=COMPARE_FROM_CONVERSATION)
        )
    assert "Text A:" not in message


@pytest.mark.parametrize(
    ("arguments", "given", "missing", "truncated"),
    [
        (("El primer texto.",), "A", "B", None),
        (("", "El segundo texto."), "B", "A", None),
        (('"texto', "El segundo texto."), "B", "A", '"texto'),
    ],
    ids=["a", "b", "truncated-a"],
)
def test_compare_one_text(arguments, given, missing, truncated):
    """A whole argument is a text of the comparison, and only the missing one comes from the conversation"""
    message = compare_review(*arguments)
    instruction = COMPARE_ONE_FROM_CONVERSATION.format(label=missing)
    if truncated is not None:
        instruction = TRUNCATED.format(arguments=truncated, from_conversation=instruction)
    text = next(argument for argument in arguments if len(argument.split()) > 1)
    assert message.endswith(f"{instruction}\n\nText {given}:\n\n{text}")
    assert f"Text {missing}:" not in message


@pytest.mark.parametrize("prompt", TEXT_PROMPTS)
@pytest.mark.parametrize(
    "argument",
    [
        FILE,
        "~/cartas/carta.txt",
        "~/Mis ensayos/carta.txt",
        "ests://datasets/spanish_sonnets/12",
        "ests://datasets/spanish_literature?author=Rubén Darío",
    ],
)
def test_text_source(prompt, argument):
    """A path to a file or a link to a dataset in the argument goes to the tools in path"""
    message = prompt(f" {argument} ")
    assert message.endswith(f"\n\n{SOURCE.format(source=argument)} {QUOTES}")
    assert "came incomplete" not in message


def test_compare_sources():
    """The paths of the comparison go to a_paths and path, b_paths and reference_path"""
    message = compare_review("~/a.txt", "ests://datasets/spanish_sonnets?author=Darío")
    assert message.endswith(
        f"\n\n{QUOTES}\n\n"
        + COMPARE_SOURCE.format(label="A", source="~/a.txt", paths=COMPARE_PATHS["A"])
        + "\n\n"
        + COMPARE_SOURCE.format(
            label="B",
            source="ests://datasets/spanish_sonnets?author=Darío",
            paths=COMPARE_PATHS["B"],
        )
    )
    message = compare_review("~/a.txt", "El segundo texto.")
    assert message.endswith(
        "pass it in a_paths of compare_texts and path of keyness, not as a text.\n\nText B:\n\nEl segundo texto."
    )
    assert QUOTES in message
    assert QUOTES not in compare_review("El primer texto.", "El segundo texto.")
    message = compare_review('"texto', "~/b.txt")
    assert message.endswith(
        TRUNCATED.format(
            arguments='"texto', from_conversation=COMPARE_ONE_FROM_CONVERSATION.format(label="A")
        )
        + f"\n\n{QUOTES}\n\n"
        + COMPARE_SOURCE.format(label="B", source="~/b.txt", paths=COMPARE_PATHS["B"])
    )


@pytest.mark.parametrize("text", ["~ Capítulo primero ~", "~/carta.txt\nLa segunda línea"])
def test_text_not_source(text):
    """A line that starts with a tilde and is not a path and a text of several lines are texts"""
    assert readability_review(text).endswith(f"Text:\n\n{text}")


@pytest.mark.parametrize("quote", ["'", '"'])
def test_quoted_source(quote):
    """The quotes around a path are not a part of it"""
    message = verse_review(f"{quote}~/carta.txt{quote}")
    assert f"\n\n{SOURCE.format(source='~/carta.txt')} " in message
    message = compare_review(f"{quote}~/carta.txt{quote}", "El segundo texto.")
    assert (
        COMPARE_SOURCE.format(label="A", source="~/carta.txt", paths=COMPARE_PATHS["A"]) in message
    )


@pytest.mark.parametrize(
    "argument",
    [
        "notas.txt",
        "./notas",
        "@cartas/notas",
        "cartas\\notas.md",
        "https://example.org/a",
        "es.wikipedia.org/wiki/Gato",
    ],
)
def test_like_file(argument):
    """The name of a file is not a text the client cut: the model looks for its path"""
    note = LIKE_FILE.format(argument=argument)
    assert readability_review(argument).endswith(f"{note} {QUOTES}")
    message = compare_review(argument, "El segundo texto.")
    assert message.endswith(f"\n\nText A. {note}\n\n{QUOTES}\n\nText B:\n\nEl segundo texto.")


@pytest.mark.parametrize("argument", ["Estimado/a", "Sr./Sra.", "y/o", "@juan"])
def test_slash_in_word(argument):
    """The first word of a letter the client cut is not the name of a file"""
    assert "came incomplete" in readability_review(argument)


def test_compare_like_file():
    """The name of a file for one text leaves the place of the other: the conversation"""
    note = LIKE_FILE.format(argument="carta.txt")
    for texts, label, other in ((("carta.txt", ""), "A", "B"), (("", "carta.txt"), "B", "A")):
        conversation = COMPARE_ONE_FROM_CONVERSATION.format(label=other)
        end = f"Text {label}. {note}\n\n{conversation}\n\n{QUOTES}"
        assert compare_review(*texts).endswith(end)
    message = compare_review("carta.txt", "El")
    assert f"Text A. {note}\n\nThe argument of the prompt came incomplete (El)" in message
    both = compare_review("a.txt", "b.txt")
    assert "Text A. " in both and "Text B. " in both and "conversation" not in both


def test_compare_smaller_window():
    """Without a significant difference compare_texts is called once more with the smallest window"""
    assert f"call compare_texts once more with window = {MIN_WINDOW}" in compare_review()
