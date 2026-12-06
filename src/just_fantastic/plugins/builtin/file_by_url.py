# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The built-in plugin: a song from the address of a single file, a MIDI file
(.mid, .midi) or a score (MusicXML .xml/.musicxml/.mxl, ABC .abc, Humdrum .krn).

It is an ordinary plugin, written against the same public interface as any
other: the address is matched by its file extension, the file is downloaded
once into the cache, and the song is read from it. It never searches or browses.
"""

from __future__ import annotations

from pathlib import PurePosixPath
from urllib.parse import urlparse

from just_fantastic.fetch import DiskCache, slug
from just_fantastic.importer import SCORE_SUFFIXES, load_score_file
from just_fantastic.model import Song
from just_fantastic.plugins import Plugin, PluginError


class FileByUrl(Plugin):
    name = "score file"

    def matches(self, url: str) -> bool:
        """An http(s) address whose path ends in a MIDI or score file's extension."""
        parsed = urlparse(url)
        return parsed.scheme in ("http", "https") and PurePosixPath(parsed.path).suffix.lower() in SCORE_SUFFIXES

    def load(self, url: str, cache: DiskCache, part: str | None = None) -> Song:
        if part:
            raise PluginError("a single file is always imported whole")
        parsed = urlparse(url)
        path = PurePosixPath(parsed.path)
        # cached as files/<site>/<folder>/<file>: downloaded the first time only
        relpath = f"files/{slug(parsed.netloc)}/{slug(path.parent.name or 'root')}/{path.name}"
        return load_score_file(cache.get_file(url, relpath), name=path.name)


def plugins() -> list[Plugin]:
    return [FileByUrl()]
