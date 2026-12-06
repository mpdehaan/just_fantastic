# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Add the downloaded collections' songs to the song library.

Songs go in a tree under the library's "Collections" category:
Collections / <collection> / <composer or tune type> / <song>, each song's
folder holding its song.json and a copy of its own file (original.krn,
original.abc, original.mxl ...). Every downloaded collection is added except
The Session (23,000 tunes), which is added only when named.

Nothing is downloaded except Mutopia pieces' MIDI files, each once, spaced out.
Each song added is noted in the library's .collections_index.json by a stable
key (collection:<name>:<file>#<tune>), so a rerun skips it without reading it
again; a song once added and later deleted from the library is not added back.
"""

from __future__ import annotations

import datetime
import json
import os
import re
import tempfile
import time
from pathlib import Path

from just_fantastic import JustFantasticError
from just_fantastic.collections import catalog as cat
from just_fantastic.collections.sources import BY_NAME, OPT_IN

TOP = "Collections"
INDEX = ".collections_index.json"
ERRORS = "errors.txt"  # in the collections folder, unless $JUST_FANTASTIC_ERRORS names a file
SMALL = {"a", "an", "and", "of", "the", "in", "on", "for", "to", "with"}
MUTOPIA_HOST = "www.mutopiaproject.org"


def collection_name(name: str) -> str:
    """'Beethoven piano sonatas (KernScores)' -> 'Beethoven Piano Sonatas'."""
    title = re.sub(r"\s*\(.*?\)\s*", " ", BY_NAME[name].title).strip()
    words = title.split()  # title case, keeping 'OpenEWLD' and small words as they are
    return " ".join(w[:1].upper() + w[1:] if w.islower() and (i == 0 or w not in SMALL) else w
                    for i, w in enumerate(words))


def nice(text: str) -> str:
    """Capitalize names written all in lower case ('slip jigs' -> 'Slip Jigs');
    names that already have capitals ('Ludwig van Beethoven') are kept."""
    if text != text.lower():
        return text.strip() or "Unknown"
    words = text.split()
    return " ".join(w if i and w in SMALL else w[:1].upper() + w[1:] for i, w in enumerate(words)) or "Unknown"


def source_key(entry: cat.Entry) -> str:
    return f"collection:{entry.corpus}:{entry.path}" + (f"#{entry.locator}" if entry.locator else "")


def errors_file(corpus_dir: Path) -> Path:
    """Where songs that couldn't be added are listed."""
    named = os.environ.get("JUST_FANTASTIC_ERRORS")
    return Path(named).expanduser() if named else corpus_dir / ERRORS


def log_error(corpus_dir: Path, entry: cat.Entry, exc: Exception) -> None:
    message = " ".join(str(exc).split()) or type(exc).__name__
    try:
        errors_file(corpus_dir).parent.mkdir(parents=True, exist_ok=True)
        with errors_file(corpus_dir).open("a", encoding="utf-8") as fh:
            fh.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M}  {entry.title} ({entry.corpus}, {entry.composer}): "
                     f"could not be added to the library: {message}\n")
    except OSError:
        pass


class Categories:
    """Find or make the category folders of the tree, by display name."""

    def __init__(self, library):
        self.library = library
        self.known: dict[tuple[str, str], str] = {}

    def get(self, parent: str, name: str) -> str:
        key = (parent, name)
        if key not in self.known:
            folder = self.library.resolve(parent)
            found = next((self.library.rel(c) for c in sorted(folder.iterdir())
                          if c.is_dir() and not c.name.startswith(".") and not self.library.is_song(c)
                          and self.library.category_name(c) == name), None)
            self.known[key] = found or self.library.add_category(parent, name)
        return self.known[key]


def chosen_collections(corpus_dir: Path, corpus: str | list[str] | None) -> list[str]:
    """The named collections (each must be downloaded), or every downloaded one but The Session."""
    have = cat.downloaded(corpus_dir)
    names = [corpus] if isinstance(corpus, str) else list(corpus or [])
    for name in names:
        if name not in BY_NAME:
            raise JustFantasticError(f"no collection called {name!r}; choose from: {', '.join(BY_NAME)}")
        if name not in have:
            raise JustFantasticError(f"{name} isn't downloaded yet: just_fantastic collections download {name}")
    return names or [n for n in have if n not in OPT_IN]


def save_song(library, parent: str, song, corpus_dir: Path, entry: cat.Entry) -> str:
    """Add the song with a copy of its own file in its folder."""
    from just_fantastic.collections.readers import original_file
    name, data = original_file(corpus_dir, entry)
    with tempfile.TemporaryDirectory() as tmp:
        original = Path(tmp) / name
        original.write_bytes(data)
        return library.add_song(parent, song, original=original, source=source_key(entry))


def add_to_library(corpus_dir: str | Path, library_dir: str | Path, corpus: str | list[str] | None = None,
                   composer: str | None = None, progress_every: int = 100, say=print) -> dict:
    """Add the songs; returns counts {"added", "skipped", "failed"}."""
    from just_fantastic import fetch
    from just_fantastic.collections.readers import load_entry
    from just_fantastic.server.library import Library

    corpus_dir = Path(corpus_dir).expanduser()
    library = Library(library_dir)
    index_path = library.root / INDEX
    index: dict[str, str] = json.loads(index_path.read_text()) if index_path.is_file() else {}
    categories = Categories(library)
    fetch.POLITE_HOSTS.setdefault(MUTOPIA_HOST, (2.0, (0.0, 2.0)))

    work, skipped = [], 0
    for name in chosen_collections(corpus_dir, corpus):
        entries = cat.catalog(corpus_dir, name)
        if composer:
            c = cat.normalize(composer)
            entries = [e for e in entries if c == e.composer_key or c in cat.normalize(e.composer)]
        work += [e for e in entries if source_key(e) not in index]
        skipped += sum(1 for e in entries if source_key(e) in index)
    counts = {"added": 0, "skipped": skipped, "failed": 0}
    say(f"{len(work)} songs to add" + (" (the rest are already in the library)" if skipped else ""))
    start = time.monotonic()

    def save():
        index_path.write_text(json.dumps(index))

    try:
        for n, entry in enumerate(work, start=1):
            try:
                with fetch.one_song():
                    song = load_entry(corpus_dir, entry)
                song.title = entry.title or song.title
                if not song.artist or song.artist == "Unknown":
                    song.artist = entry.composer
                if not song.melody and not song.chords:
                    raise JustFantasticError("no chords or melody found")
                parent = categories.get(categories.get(categories.get("", TOP), collection_name(entry.corpus)),
                                        nice(entry.composer or "Unknown"))
                index[source_key(entry)] = save_song(library, parent, song, corpus_dir, entry)
                counts["added"] += 1
            except Exception as exc:  # a reader can fail in many ways; note it and go on
                log_error(corpus_dir, entry, exc)
                counts["failed"] += 1
            if n % progress_every == 0:
                save()
                left = (len(work) - n) * (time.monotonic() - start) / n
                say(f"{n}/{len(work)} songs, about {left / 60:.0f} min left")
    finally:
        save()
    failed = f", failed {counts['failed']} (see {errors_file(corpus_dir)})" if counts["failed"] else ""
    say(f"added {counts['added']}{failed}, already there {counts['skipped']}; "
        f"{time.monotonic() - start:.0f} s; library: {library.root}")
    return counts
