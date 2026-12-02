from pathlib import Path
from typing import TYPE_CHECKING

from .settings import Settings

if TYPE_CHECKING:
    from ests.datasets import FreqDict

FREQ_DICT_TITLE = "The frequency dictionary of Google Books Ngram"


def dicts_dir() -> Path:
    """Directory of the dictionaries: the subdirectory dicts of the data directory, as in esTS"""
    return Settings.from_env().data_dir / "dicts"


def freq_dict() -> "FreqDict":
    """Frequency dictionary of esTS from the directory of the dictionaries of the server"""
    from ests.datasets import FreqDict

    return FreqDict(dicts_dir())


def missing_warning(title: str, consequence: str) -> str:
    """
    Warning about a dictionary that is not downloaded

    Arguments:
        title (str): Name of the dictionary
        consequence (str): What is not computed without it

    Returns:
        str: Warning with the command that downloads the dictionary

    Example:
        >>> missing_warning("The dictionary", "the metrics are not computed")[:64]
        'The dictionary is not downloaded: the metrics are not computed. '
    """
    return (
        f"{title} is not downloaded: {consequence}. The command ests-mcp download (uvx "
        f"ests-mcp download when the server runs through uvx) downloads it to the directory "
        f"{Settings.from_env().data_dir}"
    )
