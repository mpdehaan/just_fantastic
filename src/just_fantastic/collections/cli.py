# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The collections script: public-domain song collections into the library.

    just_fantastic collections list                     what there is, and what is downloaded
    just_fantastic collections download [NAME...]       download (asks before each one)
    just_fantastic collections download mutopia --composer grieg
    just_fantastic collections add [NAME...] [--composer reels]  add the songs to the library

Before each download it shows the collection, where it comes from and its
license, and asks; --yes answers yes for scripted runs. Collections already
downloaded are not asked about or fetched again, unless --force-redownload.
Nothing here runs inside the app or its server.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from just_fantastic import JustFantasticError
from just_fantastic.collections import sources
from just_fantastic.collections.sources import BY_NAME, COLLECTIONS


def describe(c: sources.Collection) -> str:
    return (f"{c.name}: {c.title} - {c.about}\n"
            f"  source:  {c.url}\n"
            f"  license: {c.license}\n"
            f"  size:    about {c.megabytes} MB")


def ask(c: sources.Collection, yes: bool, interactive: bool, read=input, say=print) -> bool:
    """Show the collection and ask before downloading it (default no)."""
    say(describe(c))
    if yes:
        return True
    if not interactive:
        say("  skipped: not asked (no terminal); add --yes to download without asking")
        return False
    try:
        return read("  Download it? [y/N] ").strip().lower() in ("y", "yes")
    except EOFError:
        return False


def download(root: Path, names: list[str], composers: list[str], yes: bool = False, force: bool = False,
             interactive: bool | None = None, read=input, say=print) -> int:
    if interactive is None:
        interactive = sys.stdin.isatty()
    unknown = [n for n in names if n not in BY_NAME]
    if unknown:
        raise JustFantasticError(f"no collection called {', '.join(unknown)}; choose from: {', '.join(BY_NAME)}")
    chosen = [BY_NAME[n] for n in names] if names else list(COLLECTIONS)
    for c in chosen:
        if c.kind == "mutopia":
            if not composers:
                say("mutopia: downloaded one composer at a time: "
                    "just_fantastic collections download mutopia --composer grieg")
                continue
            if sources.is_downloaded(c, root, composers) and not force:
                say(f"mutopia: already downloaded for {', '.join(composers)}")
                continue
            if ask(c, yes, interactive, read, say):
                say(f"mutopia: {sources.fetch_mutopia(root, composers, force)} composer listings in {root / c.name}")
            continue
        if sources.is_downloaded(c, root) and not force:
            say(f"{c.name}: already downloaded ({sources.file_count(c, root)} files)")
            continue
        if ask(c, yes, interactive, read, say):
            say(f"{c.name}: {sources.fetch(c, root, force)} files in {root / c.name}")
    return 0


def list_collections(root: Path, say=print) -> int:
    for c in COLLECTIONS:
        have = "downloaded" if (root / c.name / sources.DONE_MARKER).exists() else "not downloaded"
        say(f"{describe(c)}\n  {have}" + ("; added only when named" if c.name in sources.OPT_IN else ""))
    say(f"collections folder: {root}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="just_fantastic collections", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dir", help=f"where collections are downloaded (default: {sources.default_dir()}, "
                                 "or $JUST_FANTASTIC_COLLECTIONS)")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="the collections, their licenses, and which are downloaded")
    d = sub.add_parser("download", help="download collections (asks before each one)")
    d.add_argument("names", nargs="*", help="collections to download (default: every one, asking for each)")
    d.add_argument("--composer", action="append", default=[], help="for mutopia: a composer, e.g. grieg (repeatable)")
    d.add_argument("--yes", action="store_true", help="download without asking")
    d.add_argument("--force-redownload", action="store_true",
                   help="download again even if already downloaded (the old copy is replaced once the new one is complete)")
    a = sub.add_parser("add", help="add the downloaded collections' songs to the library")
    a.add_argument("names", nargs="*", help="collections to add (default: every downloaded one but thesession)")
    a.add_argument("--composer", help="one composer or tune type in it, e.g. reels")
    a.add_argument("--library", default="~/just_fantastic_library", help="the library folder (default: ~/just_fantastic_library)")
    args = p.parse_args(argv)
    root = Path(args.dir).expanduser() if args.dir else sources.default_dir()
    try:
        if args.command == "list":
            return list_collections(root)
        if args.command == "download":
            root.mkdir(parents=True, exist_ok=True)
            return download(root, args.names, args.composer, yes=args.yes, force=args.force_redownload)
        from just_fantastic.collections.to_library import add_to_library
        counts = add_to_library(root, args.library, args.names, args.composer)
        return 0 if counts["added"] or not counts["failed"] else 1
    except JustFantasticError as exc:
        print(f"just_fantastic: error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
