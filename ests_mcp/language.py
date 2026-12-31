import re
import unicodedata
from functools import cache
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from esmorph import Analyzer

MIN_LATIN_SHARE = 0.5
MIN_KNOWN_SHARE = 0.75
MIN_WORDS = 5
WORD = re.compile(r"[^\W\d_]+")
# Fenced code, HTML tags, addresses, rows of a table
MARKUP = re.compile(
    r"```(?s:.*?)```|<[A-Za-z/!][^<>\n]*>|(?:https?://|www\.)\S+|^[ \t]*\|[^\n]*\|[ \t]*$", re.M
)
MAX_MARKUP_SHARE = 0.05
NO_LETTERS = (
    "The text has no letters: esTS computes the statistics over words, and for a text of "
    "numbers and signs their values make no sense"
)


@cache
def morph_analyzer() -> "Analyzer":
    """Analyzer of esMorph: the analyses of a word without context and the tags of a document"""
    from esmorph import Analyzer

    return Analyzer()


def language_warnings(text: str) -> list[str]:
    """
    Warnings about a text not in Spanish

    Description:
        esTS counts syllables and analyzes words by the rules of Spanish, so for a
        text in another language and a text without letters its values make no
        sense. A warning comes for a text without letters, for a text where fewer
        than half of the letters are Latin, and for a text of five or more words in
        lower case of which fewer than 75% are word forms of the esMorph dictionary,
        as in an English, French, Italian, Catalan or Portuguese text; words with a
        capital initial, mostly proper names, are not counted. The share in the
        message is rounded down

    Arguments:
        text (str): Text passed to a tool

    Returns:
        list[str]: Warnings for the model; an empty list for a Spanish text

    Example:
        >>> language_warnings("El perro come carne y el gato bebe leche")
        []
        >>> language_warnings("The cat sat on the mat and looked at the birds")
        ['Word forms of the Spanish dictionary - only 20% of the words in lower case: the text seems not to be in Spanish, and esTS counts syllables and analyzes words by the rules of Spanish, so the values may make no sense']
        >>> language_warnings("Мама мыла раму")
        ['Letters of the Latin alphabet - only 0%: esTS computes the statistics by the rules of Spanish, for a text in another language the values make no sense']
    """
    letters = [char for char in text if char.isalpha()]
    if not letters:
        return [NO_LETTERS]
    latin = sum("LATIN" in unicodedata.name(char, "") for char in letters)
    if latin / len(letters) < MIN_LATIN_SHARE:
        return [
            f"Letters of the Latin alphabet - only {_percent(latin, len(letters))}: esTS computes "
            "the statistics by the rules of Spanish, for a text in another language the values "
            "make no sense"
        ]
    words = [word.lower() for word in WORD.findall(text) if not word[0].isupper()]
    if len(words) < MIN_WORDS:
        return []
    analyzer = morph_analyzer()
    known = {word: analyzer.is_known(word) for word in set(words)}
    count = sum(known[word] for word in words)
    if count / len(words) < MIN_KNOWN_SHARE:
        return [
            f"Word forms of the Spanish dictionary - only {_percent(count, len(words))} of the "
            "words in lower case: the text seems not to be in Spanish, and esTS counts syllables "
            "and analyzes words by the rules of Spanish, so the values may make no sense"
        ]
    return []


def markup_warnings(text: str) -> list[str]:
    """
    Warning about a text with the markup of a page in it

    Arguments:
        text (str): Text passed to a tool

    Returns:
        list[str]: Warning if code, HTML tags, links and rows of tables take more than 5% of
            the characters, or an empty list

    Example:
        >>> markup_warnings("El perro come carne.")
        []
        >>> markup_warnings("<p>El perro</p> come carne.")
        ['Code, HTML tags, links and rows of tables take 25% of the characters, and esTS counts them as words and sentences: pass the text without them']
    """
    count = sum(map(len, MARKUP.findall(text)))
    if count <= MAX_MARKUP_SHARE * len(text):
        return []
    return [
        f"Code, HTML tags, links and rows of tables take {_percent(count, len(text))} of the "
        "characters, and esTS counts them as words and sentences: pass the text without them"
    ]


def _percent(count: int, total: int) -> str:
    """Share in percent rounded down, so that 74.9% does not look like the threshold 75%"""
    return f"{100 * count // total}%"
