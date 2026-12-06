# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""just_fantastic's command line: turn MIDI files into learning material.

    just_fantastic song.mid --output-directory output --output-all
    just_fantastic https://example.com/tune.mid --output-all     (one file, by URL)
    just_fantastic serve                                          (the app, in your browser)
    just_fantastic import URL... --category "Rock/1980s"          (songs into the library)
    just_fantastic collections list|download|add                 (public-domain collections)

A song can be a MIDI file on disk (or MusicXML, ABC, Humdrum), or the URL of
one, which is downloaded once into --cache-dir. Installed plugins can read
other kinds of URL. The study sheets are made by ``python -m just_fantastic.study``.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from urllib.parse import urlparse

from just_fantastic import JustFantasticError, __version__
from just_fantastic.build import add_output_arguments, build_song, select_outputs
from just_fantastic.model import Song


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="just_fantastic", description=__doc__.split("\n\n")[0])
    p.add_argument("songs", nargs="+", metavar="SONG", help="MIDI files (or score files), or URLs of them")
    p.add_argument("--title", help="the song's title, when the file doesn't name it (one song only)")
    p.add_argument("--artist", help="the song's artist or composer, when the file doesn't name it")
    p.add_argument("--cache-dir", default=None,
                   help="where downloads are kept for good (default: $JUST_FANTASTIC_CACHE or ~/.cache/just_fantastic/downloads)")
    add_output_arguments(p)
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def load(song: str, args: argparse.Namespace) -> Song:
    if urlparse(song).scheme in ("http", "https"):
        from just_fantastic.fetch import DiskCache, HttpFetcher
        from just_fantastic.plugins import load_song
        from just_fantastic.fetch import default_cache_dir
        loaded = load_song(song, DiskCache(args.cache_dir or default_cache_dir(), HttpFetcher()))
        if args.title:
            loaded.title = args.title
        if args.artist:
            loaded.artist = args.artist
        return loaded
    from just_fantastic.importer import SCORE_SUFFIXES, load_score_file
    path = Path(song).expanduser()
    if not path.is_file():
        raise JustFantasticError(f"no such file: {song}")
    if path.suffix.lower() not in SCORE_SUFFIXES:
        raise JustFantasticError(f"{song}: not a MIDI or score file ({', '.join(SCORE_SUFFIXES)})")
    return load_score_file(path, title=args.title, artist=args.artist)


def run(argv: list[str] | None = None) -> list[Path]:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.title and len(args.songs) > 1:
        parser.error("--title names one song; give one SONG with it")
    selected = select_outputs(args, parser)
    written = []
    for song in args.songs:
        written += build_song(load(song, args), args, selected)
    return written


def serve_main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(prog="just_fantastic serve", description="Start the app in your browser.")
    p.add_argument("--library", default="~/just_fantastic_library",
                   help="the folder your songs are kept in (default: ~/just_fantastic_library)")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--soundfont", help="the SoundFont to play with (default: found automatically)")
    p.add_argument("--no-browser", action="store_true", help="don't open a browser window")
    p.add_argument("--no-plugins", action="store_true",
                   help="load no plugins except the built-in one; songs that came in through another plugin are "
                        "hidden until it is loaded again")
    p.add_argument("--only", action="append", default=[], help=argparse.SUPPRESS)  # the docs' screenshots
    args = p.parse_args(argv)
    if args.no_plugins:
        from just_fantastic.plugins import builtin_only
        builtin_only(True)
    from just_fantastic.server.app import serve
    serve(args.library, port=args.port, soundfont=args.soundfont, open_browser=not args.no_browser, only=args.only)
    return 0


def import_main(argv: list[str]) -> int:
    """just_fantastic import URL... --category "Rock/1980s": songs into the library."""
    p = argparse.ArgumentParser(prog="just_fantastic import", description="Add songs to the library from addresses.")
    p.add_argument("urls", nargs="+", metavar="URL", help="addresses of songs (a MIDI file, or a page a plugin reads)")
    p.add_argument("--category", default="", help='the category, by name, made if missing (e.g. "Rock/1980s")')
    p.add_argument("--library", default="~/just_fantastic_library", help="the library folder (default: ~/just_fantastic_library)")
    p.add_argument("--cache-dir", default=None, help="where downloads are kept (default: ~/.cache/just_fantastic/downloads)")
    p.add_argument("--title", default="", help="the song's title (one address only)")
    p.add_argument("--artist", default="", help="the song's artist (one address only)")
    args = p.parse_args(argv)
    if (args.title or args.artist) and len(args.urls) > 1:
        p.error("--title and --artist name one song; give one URL with them")
    from just_fantastic.fetch import default_cache_dir
    from just_fantastic.server.imports import ADDED, FAILED, SKIPPED, import_one
    from just_fantastic.server.library import Library
    library = Library(args.library)
    try:
        category = library.ensure_category(args.category)
    except JustFantasticError as exc:
        print(f"just_fantastic: error: {exc}", file=sys.stderr)
        return 1
    failed = 0
    for url in args.urls:
        status, detail = import_one(library, url, category, Path(args.cache_dir) if args.cache_dir else default_cache_dir(),
                                    args.title, args.artist)
        label = {ADDED: "added", SKIPPED: "already in the library", FAILED: "failed"}[status]
        print(f"{label}: {url}" + (f" -> {detail}" if status != FAILED else f": {detail}"), flush=True)
        failed += status == FAILED
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["serve"]:
        return serve_main(argv[1:])
    if argv[:1] == ["import"]:
        return import_main(argv[1:])
    if argv[:1] == ["collections"]:
        from just_fantastic.collections.cli import main as collections_main
        return collections_main(argv[1:])
    try:
        run(argv)
    except JustFantasticError as exc:
        print(f"just_fantastic: error: {exc}", file=sys.stderr)
        return 1
    return 0
