import argparse
import sys
from collections.abc import Sequence
from importlib.metadata import version

from . import __version__
from .inputs import restrict_files
from .server import mcp
from .settings import Settings

INTERRUPTED = 130
HTTP_HOST = "127.0.0.1"
HTTP_PORT = 8000
MAX_PORT = 65535


def main(argv: Sequence[str] | None = None) -> None:
    """
    Running the server over stdio or HTTP

    Description:
        The settings are checked before the start: a wrong environment variable
        stops the command with its message. Over HTTP the server takes calls at
        http://<host>:<port>/mcp and reads files by path only from the directory
        ESTS_MCP_FILES_DIR; on loopback it rejects requests with foreign Host and
        Origin. Ctrl+C ends the command with the code 130 without a traceback

    Arguments:
        argv (list[str]): Command line arguments; None - sys.argv
    """
    parser = argparse.ArgumentParser(
        prog="ests-mcp",
        description="MCP server for esTS: statistics of Spanish texts as tools for LLM "
        "agents. Without a command it runs the server, over stdio by default; the settings "
        "are given by the environment variables ESTS_MCP_*",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"ests-mcp {__version__}, ests {version('pyests')}",
        help="show the versions of ests-mcp and esTS and exit",
    )
    parser.add_argument(
        "--transport",
        choices=("stdio", "http"),
        default="stdio",
        help="server transport: stdio (default) or http - Streamable HTTP at "
        "http://HOST:PORT/mcp; over HTTP files by path are read only from the directory "
        "ESTS_MCP_FILES_DIR",
    )
    parser.add_argument(
        "--host", default=HTTP_HOST, metavar="HOST", help=f"HTTP host (default {HTTP_HOST})"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=HTTP_PORT,
        metavar="PORT",
        help=f"HTTP port (default {HTTP_PORT})",
    )
    args = parser.parse_args(argv)
    if not 1 <= args.port <= MAX_PORT:
        parser.error(f"argument --port: port {args.port} out of range 1-{MAX_PORT}")
    try:
        Settings.from_env()
    except ValueError as error:
        parser.error(str(error))
    try:
        if args.transport == "http":
            restrict_files()
            # On loopback the server checks Host and Origin: protection against DNS rebinding from a browser
            mcp.run(
                transport="http",
                host=args.host,
                port=args.port,
                show_banner=False,
                host_origin_protection="auto",
            )
        else:
            mcp.run(show_banner=False)
    except KeyboardInterrupt:
        sys.exit(INTERRUPTED)
