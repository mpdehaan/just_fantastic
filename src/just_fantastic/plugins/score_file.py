# just_fantastic: learn music at the keyboard
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Single score files by URL: MIDI, ABC, MusicXML (.xml/.musicxml/.mxl) and
Humdrum (.krn), e.g. one piece from the Mutopia Project. The file is cached
like any other download (``files/<site>/<folder>/<file>``) and read with
music21; chords are estimated when the file has none.
"""

from __future__ import annotations

from pathlib import PurePosixPath
from urllib.parse import urlparse

from just_fantastic import JustFantasticError
from just_fantastic.fetch import DiskCache, slug
from just_fantastic.model import Song
from just_fantastic.plugins.base import Plugin

from just_fantastic.importer import SCORE_SUFFIXES as SUFFIXES  # noqa: E402


class ScoreFilePlugin(Plugin):
    name = "score file"

    def matches(self, url: str) -> bool:
        return PurePosixPath(urlparse(url).path).suffix.lower() in SUFFIXES

    def load(self, url: str, cache: DiskCache, part: str | None = None) -> Song:
        from just_fantastic.importer import load_score_file

        if part:
            raise JustFantasticError("--part is not supported for single score files")
        parsed = urlparse(url)
        path = PurePosixPath(parsed.path)
        relpath = f"files/{slug(parsed.netloc or 'local')}/{slug(path.parent.name or 'root')}/{path.name}"
        return load_score_file(cache.get_file(url, relpath), name=path.name)
