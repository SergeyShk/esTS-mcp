from collections.abc import Iterable, Sequence

from .data import FREQ_DICT_TITLE, download_hint, freq_dict, freq_dict_damaged
from .groups.readability import READING_EASE
from .inputs import load_ests
from .settings import Settings


def scale_table(headers: Sequence[str], bands: Iterable[tuple[float, Sequence[object]]]) -> str:
    """
    Markdown table of the bands of a scale of esTS with the intervals of the values

    Description:
        A band of esTS starts at its lower bound and ends before the bound of the
        band above it; the last band is open below

    Arguments:
        headers (list[str]): Headers of the columns after the interval
        bands (list[tuple[float, list]]): Lower bounds and the cells of their bands in
            descending order

    Returns:
        str: Table: the interval of the values of a band and its cells

    Example:
        >>> print(scale_table(["Level"], [(80, ["easy"]), (40, ["normal"]), (0, ["hard"])]))
        | Interval | Level |
        |---|---|
        | [80, ∞) | easy |
        | [40, 80) | normal |
        | (-∞, 40) | hard |
    """
    bands = list(bands)
    rows = [f"| Interval | {' | '.join(headers)} |", "|---" * (len(headers) + 1) + "|"]
    for index, (value, cells) in enumerate(bands):
        lower = "(-∞" if index == len(bands) - 1 else f"[{value:g}"
        upper = f"{bands[index - 1][0]:g})" if index else "∞)"
        rows.append(f"| {lower}, {upper} | {' | '.join(map(str, cells))} |")
    return "\n".join(rows)


def readability_scales() -> str:
    """
    Scales of the interpretation of the readability metrics of esTS

    Description:
        The school stages and reader ages of the grade formulas and the consensus
        grade, the bands of the reading ease of both presets with the grade the
        consensus takes from it, the bands of Legibilidad µ and LIX and the
        grades of RIX - by the data of esTS (GRADE_AGE_LEVELS, the scales of
        ReadabilityStats)

    Returns:
        str: Markdown text
    """
    load_ests()
    from ests import ReadabilityStats
    from ests.constants import (
        GRADE_AGE_LEVELS,
        POSTGRADUATE_LEVEL,
        PRESET_SCALES,
        READABILITY_GRADE_STATS,
        READABILITY_STATS_DESC,
    )
    from ests.readability_stats import grade_to_age

    formulas = ", ".join(READABILITY_STATS_DESC[name] for name in READABILITY_GRADE_STATS)
    grades = ["| Years of schooling | Stage | Age |", "|---|---|---|"]
    grades += [
        f"| {f'up to {last}' if index == 0 else f'{first}-{last}'} | {stage} | {age} |"
        for index, (first, last, stage, age) in enumerate(GRADE_AGE_LEVELS)
    ]
    grades.append(f"| over {GRADE_AGE_LEVELS[-1][1]} | {' | '.join(POSTGRADUATE_LEVEL)} |")
    sections = [
        "# Readability scales of esTS",
        "## Grade and reader age",
        f"The grade formulas ({formulas}) and the consensus grade give the years of schooling "
        "needed to understand the text. The number is rounded half up (6.5 - to 7), a value "
        "below 1 counts as the first stage, and it is read by the stages of the Spanish school "
        "system:",
        "\n".join(grades),
        "## Flesch reading ease",
        "The preset of analyze_text (readability_preset) chooses the coefficients of the "
        "formula and the scale. The consensus grade takes the years of schooling from the "
        "reading ease by the second table of the preset.",
    ]
    for preset in PRESET_SCALES:
        levels = ReadabilityStats.preset_level_scales[preset]["flesch_reading_ease"]
        reading_grades = ReadabilityStats.preset_reading_ease_grades[preset]
        sections += [
            f"### {preset}",
            f"{READING_EASE[preset]}:",
            scale_table(["Level"], ((value, [label]) for value, label in levels)),
            scale_table(
                ["Grade in the consensus"], ((value, [grade]) for value, grade in reading_grades)
            ),
        ]
    rix = ReadabilityStats.grade_scales["rix"]
    sections += [
        f"## {READABILITY_STATS_DESC['mu_index']} (Muñoz Baquedano and Muñoz Urra)",
        "The higher the easier the text:",
        scale_table(
            ["Level"],
            ((value, [label]) for value, label in ReadabilityStats.level_scales["mu_index"]),
        ),
        f"## {READABILITY_STATS_DESC['lix']}",
        scale_table(
            ["Texts"], ((value, [label]) for value, label in ReadabilityStats.level_scales["lix"])
        ),
        f"## {READABILITY_STATS_DESC['rix']}",
        "The grades of Anderson read as a stage of the Spanish school system:",
        scale_table(
            ["Grade", "Stage"], ((value, [grade, grade_to_age(grade)]) for value, grade in rix)
        ),
        "The formula of Gutiérrez de Polini and the reading time have no scale.",
    ]
    return "\n\n".join(sections) + "\n"


def data_status() -> str:
    """
    Which dictionaries of the server are downloaded

    Returns:
        str: Markdown text with the data directory, the state of the dictionaries and
            the command that downloads them if they are not downloaded or damaged
    """
    load_ests()
    dictionary = freq_dict()
    state, hint = "downloaded", ""
    if dictionary.filepath is None:
        state, hint = "not downloaded", f"{download_hint('the dictionaries')}. "
    elif freq_dict_damaged(dictionary):
        state, hint = "damaged", f"{download_hint('the dictionaries again', '--force')}. "
    rows = [
        "| Data | Groups and tools | State |",
        "|---|---|---|",
        f"| {FREQ_DICT_TITLE} | lexical, keyness | {state} |",
    ]
    return (
        "# Data of esTS-mcp\n\n"
        f"Data directory: {Settings.from_env().data_dir}\n\n"
        + "\n".join(rows)
        + f"\n\n{hint}The datasets of find_texts are in the resource ests://datasets.\n"
    )
