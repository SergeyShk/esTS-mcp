import json
from collections import Counter
from collections.abc import Sequence
from itertools import chain, groupby
from math import log2
from typing import TYPE_CHECKING, Annotated, Any, Literal

from fastmcp.exceptions import ToolError
from pydantic import Field

from .analysis import clean
from .errors import ests_errors
from .inputs import PATH, TEXT, load_corpus, read_sources
from .language import language_warnings, morph_analyzer

if TYPE_CHECKING:
    from anyseg import Token
    from anyts.corpus.dispersion import Dispersion

CollocationMeasure = Literal[
    "logdice", "mi", "mi3", "t_score", "dice", "log_likelihood", "npmi", "min_sensitivity"
]
COLLOCATION_MEASURES = {
    "logdice": "logDice (Rychlý 2008): the higher, the stronger the pair, independent of the "
    "size of the text; a pair that always stands side by side gets {logdice_max}, the maximum "
    "14 goes to a pair found at every distance in the window, below zero is a weak link",
    "mi": "mutual information MI (Church and Hanks 1990): overrates rare pairs",
    "mi3": "MI³ (Oakes 1998): favours frequent pairs",
    "t_score": "t-score (Church et al. 1991): favours frequent pairs",
    "dice": "Dice coefficient: from 0 to 1, independent of the size of the text; a pair that "
    "always stands side by side gets {adjacent}, 1 - a pair found at every distance in the "
    "window",
    "log_likelihood": "log-likelihood G² (Dunning 1993)",
    "npmi": "normalized pointwise mutual information NPMI (Bouma 2009): from -1 to 1; 1 - the "
    "words occur only together and at every distance in the window, with window above 1 a "
    "pair that always stands side by side gets less than 1",
    "min_sensitivity": "minimum sensitivity (Pedersen 1998): from 0 to 1; a pair that always "
    "stands side by side gets {adjacent}, 1 - a pair found at every distance in the window",
}
KWIC_LIMIT = 500
KWIC_BUDGET = 40_000
DISPERSION_FIELDS = (
    "dp",
    "dp_norm",
    "juilland_d",
    "carroll_d2",
    "rosengren_s",
    "kl_divergence",
)


def sentence_words(text: str, lemmatize: bool) -> list[tuple[str, ...]]:
    """
    Words of a text by sentences, in lower case and without punctuation

    Description:
        The words are the tokens of WordsExtractor of esTS; with lemmatize - the
        lemmas of esMorph by the part of speech in the context of the sentence,
        as kwic of esTS compares them with by_lemma (vino de Rioja - vino, vino a
        casa - venir; dámelo - dar). The period of an abbreviation is dropped, as
        kwic of esTS does: Sr. and Sr at the end of a sentence are one word

    Arguments:
        text (str): Text
        lemmatize (bool): Replace the words with their lemmas

    Returns:
        list[tuple[str]]: Words of every sentence in their order

    Example:
        >>> sentence_words("¿Vino el vino? Dámelo ya.", lemmatize=True)
        [('venir', 'el', 'vino'), ('dar', 'ya')]
    """
    from anyts.utils import has_words
    from ests.utils import get_document, lemmatize as lemma

    document = get_document(text)
    if lemmatize:
        document = morph_analyzer().annotate(document)
    tokens = (token for token in document.tokens if has_words(token.text))

    def word(token: "Token") -> str:
        form = token.text.removesuffix(".")
        return (lemma(form, pos=token.words[0].upos or "") if lemmatize else form).lower()

    return [
        tuple(map(word, sent))
        for _, sent in groupby(tokens, key=lambda token: token.sentence.start)
    ]


def text_words(text: str, lemmatize: bool) -> tuple[str, ...]:
    """
    Words of a text in their order, as sentence_words

    Arguments:
        text (str): Text
        lemmatize (bool): Replace the words with their lemmas

    Returns:
        tuple[str]: Words in their order

    Example:
        >>> text_words("Los gatos duermen. Sueñan.", lemmatize=True)
        ('el', 'gato', 'dormir', 'soñar')
    """
    return tuple(chain.from_iterable(sentence_words(text, lemmatize)))


def one_word(word: str, lemmatize: bool, words: Sequence[str] = ()) -> str:
    """
    Word of a query in the form the words of a text are compared in (text_words)

    Description:
        A word of a query has no context. Its analyses are those of the word form
        and of its capitalized spelling, which alone gets the analysis of a name
        (Bailén, not bailar). If the word form is the lemma of one of them and
        occurs among the words of the text, it is taken (vino, not venir), else
        the most frequent in the text of their lemmas (vino in a text with venir
        and no vino - venir), and without them the lemma of text_words

    Arguments:
        word (str): Word passed to a tool
        lemmatize (bool): Replace the word with its lemma
        words (list[str]): Words of the text (text_words)

    Returns:
        str: Word in lower case or its lemma

    Raises:
        ToolError: If the string holds not one word

    Example:
        >>> one_word("vino", True, ["el", "vino", "tinto"]), one_word("vino", True, ["venir"])
        ('vino', 'venir')
    """
    found = text_words(word, lemmatize)
    if len(found) != 1:
        raise ToolError(f"One word is needed, got {word!r}")
    if not lemmatize or not words:
        return found[0]
    counts = Counter(words)
    (form,) = text_words(word, lemmatize=False)
    known = [
        lemma
        for spelling in (form, form.capitalize())
        for analysis in morph_analyzer().analyze(spelling)
        if counts[lemma := analysis.lemma.lower()]
    ]
    if form in known:
        return form
    return max(known, key=counts.__getitem__) if known else found[0]


def dispersion_warnings(found: Sequence["Dispersion"], parts: int, tip: str = "") -> list[str]:
    """
    Warnings about the words whose measures of dispersion say nothing

    Arguments:
        found (list[Dispersion]): Dispersion of the words by esTS
        parts (int): Number of the parts of the text
        tip (str): Advice for the words less frequent than the parts, with its separator

    Returns:
        list[str]: The words absent from the text and the words less frequent than the parts
    """
    warnings = []
    absent = [item.word for item in found if not item.freq]
    if absent:
        warnings.append(f"The words are not in the text: {', '.join(absent)}")
    rare = [item.word for item in found if 0 < item.freq < parts]
    if rare:
        warnings.append(
            f"The frequency of the words is below the number of parts ({parts}): "
            f"{', '.join(rare)}. Such a word cannot get into every part, and the measures of "
            f"dispersion show concentration even with the most even spread{tip}"
        )
    return warnings


def kwic(
    keyword: Annotated[str, Field(description="Word or phrase", min_length=1)],
    text: Annotated[str, Field(description=TEXT)] = "",
    path: Annotated[str | None, Field(description=PATH)] = None,
    window: Annotated[
        int,
        Field(description="Number of words of context on the left and on the right", ge=0, le=50),
    ] = 5,
    by_lemma: Annotated[
        bool,
        Field(
            description="Find every form of a word by its lemma: gato finds gatos, cantar finds cantaba"
        ),
    ] = False,
    limit: Annotated[
        int, Field(description="Largest number of lines in the response", ge=1, le=KWIC_LIMIT)
    ] = 50,
) -> dict[str, Any]:
    """Find every occurrence of a word or a phrase in a text with its context (KWIC concordance).

    Use it to see how a word is used in the text and to quote it exactly. Words are compared ignoring case; accents are part of the word (solo and sólo are two words); with by_lemma - by the lemmas of esMorph in the context of the sentence (a word of the query by any lemma of its analyses: vino finds both the wine and the forms of venir). A phrase does not run across the end of a sentence. The texts of a query link ests://datasets/...?<filters> are searched one by one: the context does not run into the next text.

    The result has "n_matches" - the number of occurrences, and "matches" - the lines in the order of the text: the left context "left", the occurrence "keyword" as written in the text and the right context "right"; a line of a query link with several texts also has the link "path" and the title "title" of its text. The lines are limited by the parameter limit and by about 40 thousand characters of the response in all. The key "warnings" lists the warnings: a text not in Spanish, not all occurrences shown.
    """
    load_corpus("kwic")
    from ests.corpus import kwic as ests_kwic

    sources = read_sources(text, path)
    warnings = language_warnings("\n\n".join(source.text for source in sources))
    with ests_errors():
        lines = [
            (source, line)
            for source in sources
            for line in ests_kwic(source.text, keyword, window=window, by_lemma=by_lemma)
        ]
    matches: list[dict[str, str]] = []
    size = 0
    for source, line in lines[:limit]:
        match = {"left": line.left, "keyword": line.keyword, "right": line.right}
        if len(sources) > 1:
            match = {"path": source.link or "", "title": source.title or ""} | match
        size += len(json.dumps(match, ensure_ascii=False))
        if matches and size > KWIC_BUDGET:
            break
        matches.append(match)
    if len(matches) < min(limit, len(lines)):
        warnings.append(
            f"Occurrences: {len(lines)}, the first {len(matches)} are shown: the response is "
            f"limited to {KWIC_BUDGET} characters of lines; decrease window to see more lines"
        )
    elif len(lines) > limit:
        more = (
            "the parameter limit gives more lines"
            if limit < KWIC_LIMIT
            else f"no more than {KWIC_LIMIT} lines are shown per call"
        )
        warnings.append(f"Occurrences: {len(lines)}, the first {limit} are shown; {more}")
    if not lines and not by_lemma:
        warnings.append(
            "No occurrences. The search went by the word form: by_lemma finds the other forms "
            "of the word"
        )
    return {"n_matches": len(lines), "matches": matches, "warnings": warnings}


def collocations(
    text: Annotated[str, Field(description=TEXT)] = "",
    path: Annotated[str | None, Field(description=PATH)] = None,
    window: Annotated[
        int,
        Field(
            description="Largest distance between the words of a pair; 1 - bigrams", ge=1, le=10
        ),
    ] = 5,
    measure: Annotated[
        CollocationMeasure,
        Field(
            description="Association measure: logdice - the strength of a pair, independent of "
            "the size of the text; mi overrates rare pairs; mi3 and t_score favour frequent ones"
        ),
    ] = "logdice",
    min_freq: Annotated[
        int,
        Field(
            description="Smallest freq_pair - the number of pairs of positions in the window", ge=1
        ),
    ] = 2,
    node: Annotated[
        str | None,
        Field(description="Word whose company is needed; not set - all the pairs"),
    ] = None,
    side: Annotated[
        Literal["left", "right"] | None,
        Field(
            description="Side of the company of node: left - the words before it, right - after "
            "it; not set - on both sides"
        ),
    ] = None,
    lemmatize: Annotated[
        bool,
        Field(description="Compare lemmas: estado de ánimo and estados de ánimo give one pair"),
    ] = True,
    top_n: Annotated[
        int, Field(description="Number of collocations in the response", ge=1, le=200)
    ] = 20,
) -> dict[str, Any]:
    """Find the collocations of a text - pairs of words that occur together more often than by chance.

    Use it for set phrases, terminology and the company of a word (the parameter node; side - only the words before or after it). A pair is ordered: the right word stands at most window words after the left one. The lemmas are those of esMorph in the context of the sentence, as kwic finds them with by_lemma. The texts of a query link ests://datasets/...?<filters> are read separately: a pair is not made of the words of two texts.

    The result has "n_words" - the number of words of the text, "measure" - the measure and how to read it, and "collocations" - the pairs by decreasing measure: the left word "left", the right word "right", their frequencies "freq_left" and "freq_right", the frequency of the pair "freq_pair" and the value of the measure "score". freq_pair is the number of pairs of positions where the right word stands in the window after the left one: a word repeated in the window gives several pairs, so freq_pair can exceed the frequency of a word, and such a pair is a repetition, not a set phrase. The key "warnings" lists the warnings: a text not in Spanish, the word node is not in the text, no pairs of such frequency.
    """
    load_corpus("collocations")
    from ests.corpus import collocations as ests_collocations

    sources = read_sources(text, path)
    warnings = language_warnings("\n\n".join(source.text for source in sources))
    with ests_errors():
        by_text = [text_words(source.text, lemmatize) for source in sources]
        words = tuple(chain.from_iterable(by_text))
        node_word = None if node is None else one_word(node, lemmatize, words)
        found = ests_collocations(
            by_text,
            window=window,
            measure=measure,
            min_freq=min_freq,
            node=node_word,
            top_n=top_n,
            side=side,
        )
    if node is not None and node_word not in words:
        shown = node_word if node_word == node.strip().lower() else f"{node} ({node_word})"
        warnings.append(f"The word is not in the text: {shown}")
    elif not found:
        warnings.append(
            f"No pairs occur together {min_freq} times or more at a distance of up to {window} "
            "words: decrease min_freq or increase window"
        )
    description = COLLOCATION_MEASURES[measure].format(
        logdice_max=f"{14 - log2(window):.1f}", adjacent=f"{1 / window:.2g}"
    )
    return {
        "n_words": len(words),
        "measure": f"{measure}: {description}",
        "collocations": [
            {
                "left": pair.left,
                "right": pair.right,
                "freq_left": pair.freq_left,
                "freq_right": pair.freq_right,
                "freq_pair": pair.freq_pair,
                "score": clean(pair.score),
            }
            for pair in found
        ],
        "warnings": warnings,
    }


def dispersion(
    text: Annotated[str, Field(description=TEXT)] = "",
    path: Annotated[str | None, Field(description=PATH)] = None,
    words: Annotated[
        list[str] | None,
        Field(
            description="Words whose dispersion is needed; not set - the most frequent words",
            max_length=200,
        ),
    ] = None,
    parts: Annotated[
        int,
        Field(
            description="Number of parts of the text of about equal size; for a query link "
            "ests://datasets/...?<filters> its texts are the parts",
            ge=2,
            le=100,
        ),
    ] = 10,
    lemmatize: Annotated[
        bool, Field(description="Compare lemmas: the forms of a word count as one word")
    ] = True,
    top_n: Annotated[
        int,
        Field(description="Number of the most frequent words if words is not set", ge=1, le=200),
    ] = 20,
) -> dict[str, Any]:
    """Measure how evenly words are spread over a text (Gries's dispersion).

    Use it to tell a word that runs through the whole text from a word gathered in one place: frequency does not tell them apart. The text is divided into the given number of parts of about equal size, and the texts of a query link ests://datasets/...?<filters> are the parts themselves, so the measure shows whether a word runs through the texts of the corpus.

    The result has "n_words" - the number of words of the text, "n_parts" - the number of parts, and "words" - the words in the order of the query or by decreasing frequency, with the frequency "freq" and the measures of dispersion:
    - dp: Gries's deviation of proportions DP, the main measure; 0 - the word is spread in proportion to the sizes of the parts, the largest value of about 1 - 1/n_parts - every occurrence in one part.
    - dp_norm: DP divided by its largest possible value; 1 - every occurrence in the smallest part.
    - juilland_d: Juilland's D; 1 - even, 0 - in one part.
    - carroll_d2: Carroll's D2 by the entropy of the distribution; 1 - even, 0 - in one part.
    - rosengren_s: Rosengren's S; 1 - proportional, about 1/n_parts - in one part.
    - kl_divergence: Kullback-Leibler divergence in bits; 0 - proportional, grows with concentration.
    A word absent from the text has the frequency 0 and the measures null. A word less frequent than n_parts cannot get into every part, and its measures show concentration even with the most even spread. The key "warnings" lists the warnings: a text not in Spanish, words absent from the text, words less frequent than the number of parts.
    """
    load_corpus("dispersion")
    from ests.corpus import dispersion as ests_dispersion

    sources = read_sources(text, path)
    warnings = language_warnings("\n\n".join(source.text for source in sources))
    with ests_errors():
        by_text = [text_words(source.text, lemmatize) for source in sources]
        sequence = tuple(chain.from_iterable(by_text))
        sizes: int | list[int] = parts
        if len(sources) > 1:
            sizes = [len(items) for items in by_text if items]
        table = ests_dispersion(sequence, parts=sizes)
        if words:
            by_word = {item.word: item for item in table}
            targets = dict.fromkeys(one_word(word, lemmatize, sequence) for word in words)
            found = [
                by_word.get(target) or ests_dispersion(sequence, parts=sizes, word=target)[0]
                for target in targets
            ]
        else:
            found = table[:top_n]
    n_parts = parts if isinstance(sizes, int) else len(sizes)
    tip = "; for them decrease parts" if isinstance(sizes, int) else ""
    warnings += dispersion_warnings(found, n_parts, tip)
    return {
        "n_words": len(sequence),
        "n_parts": n_parts,
        "words": [
            {"word": item.word, "freq": item.freq}
            | {field: clean(getattr(item, field)) for field in DISPERSION_FIELDS}
            for item in found
        ],
        "warnings": warnings,
    }
