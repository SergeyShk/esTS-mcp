import argparse
import signal
import sys
from collections.abc import Sequence
from importlib.metadata import version
from typing import Any

from . import __version__
from .data import FREQ_DICT_TITLE, freq_dict
from .datasets import DATASETS, is_downloaded, open_dataset
from .inputs import restrict_files
from .server import mcp
from .settings import Settings

INTERRUPTED = 130
HTTP_HOST = "127.0.0.1"
HTTP_PORT = 8000
MAX_PORT = 65535
DICTIONARIES = {"freq_dict": (FREQ_DICT_TITLE, freq_dict)}


def main(argv: Sequence[str] | None = None) -> None:
    """
    Running the server over stdio or HTTP or the command download

    Description:
        The settings are checked before the start: a wrong environment variable
        stops the command with its message. Over HTTP the server takes calls at
        http://<host>:<port>/mcp and reads files by path only from the directory
        ESTS_MCP_FILES_DIR; on loopback it rejects requests with foreign Host and
        Origin. Ctrl+C ends the command without a traceback

    Arguments:
        argv (list[str]): Command line arguments; None - sys.argv
    """
    parser = argparse.ArgumentParser(
        prog="ests-mcp",
        description="MCP server for esTS: statistics of Spanish texts as tools for LLM "
        "agents. Without a command it runs the server, over stdio by default; the settings "
        "are given by the environment variables ESTS_MCP_*, the data directory by ESTS_DATA_DIR",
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
    commands = parser.add_subparsers(dest="command", title="commands", metavar="COMMAND")
    download_parser = commands.add_parser(
        "download",
        help="download the dictionary of the group lexical and the datasets of find_texts",
        prog="ests-mcp download",
        description="Downloads the data of esTS to the data directory (ESTS_DATA_DIR if it is "
        "set, otherwise the user data directory). Without arguments - all the dictionaries: "
        "the frequency dictionary of Google Books Ngram freq_dict (0.8 MB, 3 MB on disk) for "
        "the group lexical and the tool keyness. The datasets of find_texts are downloaded by "
        "name: spanish_literature (19 MB, 67 MB on disk) and spanish_sonnets (0.9 MB, 4 MB on "
        "disk)",
    )
    download_parser.add_argument(
        "data",
        nargs="*",
        metavar="DATA",
        help=f"dictionaries {', '.join(DICTIONARIES)} or datasets {', '.join(DATASETS)}; all "
        "the dictionaries by default",
    )
    download_parser.add_argument(
        "--force", action="store_true", help="download again even if the data are downloaded"
    )
    args = parser.parse_args(argv)
    if not 1 <= args.port <= MAX_PORT:
        parser.error(f"argument --port: port {args.port} out of range 1-{MAX_PORT}")
    try:
        Settings.from_env()
    except ValueError as error:
        parser.error(str(error))
    try:
        if args.command == "download":
            known = (*DICTIONARIES, *DATASETS)
            for name in args.data:
                if name not in known:
                    download_parser.error(
                        f"argument DATA: invalid choice: {name!r} (choose from {', '.join(known)})"
                    )
            download(args.data, force=args.force)
        elif args.transport == "http":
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
            # Reading stdin does not end by KeyboardInterrupt
            signal.signal(signal.SIGINT, signal.SIG_DFL)
            mcp.run(show_banner=False)
    except KeyboardInterrupt:
        sys.exit(INTERRUPTED)


def download(names: Sequence[str] = (), force: bool = False) -> None:
    """
    Downloading the dictionaries of the statistic groups and the datasets of find_texts

    Description:
        Without names all the dictionaries are downloaded. What is downloaded
        already is not downloaded again unless force is set, and the archives of
        earlier versions next to it are removed. The downloads are independent:
        an error is printed with its cause, and the command ends with the code 1
        after trying all of them

    Arguments:
        names (Sequence[str]): Dictionaries and datasets; empty - all the dictionaries
        force (bool): Download again even if the data are downloaded
    """
    from ests import EstsError

    print(f"Data directory: {Settings.from_env().data_dir}")
    failed = False
    for name in dict.fromkeys(names or DICTIONARIES):
        item: Any
        if name in DICTIONARIES:
            title, open_dictionary = DICTIONARIES[name]
            item = open_dictionary()
            done = bool(item.filepath)
        else:
            title, item, done = f"The dataset {name}", open_dataset(name), is_downloaded(name)
        if not done or force:
            print(f"{title}: downloading...", flush=True)
        try:
            # esTS does not download what is in place, but removes the archive esTS 0.12 left
            item.download(force=force)
        except (EstsError, OSError) as error:
            # The message of an esTS download often has the cause already: it is not printed twice
            reason = error.__cause__
            cause = f" ({reason})" if reason and str(reason) not in str(error) else ""
            print(f"{title}: cannot download - {error}{cause}", file=sys.stderr)
            failed = True
        else:
            print(f"{title}: {'already downloaded' if done and not force else 'downloaded'}")
    if failed:
        sys.exit(1)
