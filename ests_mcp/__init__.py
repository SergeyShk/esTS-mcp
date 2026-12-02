# Spanish Texts Statistics MCP server (esTS-mcp)
#
# Copyright (C) 2026
# Author: Sergey Shkarin <kouki.sergey@gmail.com>
# URL: <https://github.com/SergeyShk/esTS-mcp>

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("ests-mcp")
except PackageNotFoundError:
    __version__ = "0.0.0"
__description__ = """MCP server for esTS: statistics of Spanish texts as tools for LLM agents.
Requires Python 3.11 or newer"""
__author__ = "Sergey Shkarin"
__author_email__ = "kouki.sergey@gmail.com"

__all__ = ["__version__"]
