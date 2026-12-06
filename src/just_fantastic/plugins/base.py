# just_fantastic: learn music at the keyboard
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from abc import ABC, abstractmethod

from just_fantastic.fetch import DiskCache
from just_fantastic.model import Song


class Plugin(ABC):
    name: str = "base"

    @abstractmethod
    def matches(self, url: str) -> bool:
        """Return True if this plugin understands the URL."""

    @abstractmethod
    def load(self, url: str, cache: DiskCache, part: str | None = None) -> Song:
        """Fetch the URL (and anything it references) through ``cache`` and
        build a Song. Cache paths should start with the plugin name, then the
        band and song, e.g. ``score_file/example-com/songs/tune.mid``.

        ``part`` selects a fragment of the song (e.g. "chorus"); None means
        the whole song.
        """

    def questions(self) -> list[dict]:
        """Questions this plugin needs answered before it can import (none by
        default). For later use: each a dict such as {"id": "part", "label":
        "Which part?", "choices": [...]}, shown by the app's import dialog and
        passed back with the URL."""
        return []
