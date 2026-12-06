# just_fantastic: learn music at the keyboard
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from abc import ABC, abstractmethod

from just_fantastic import JustFantasticError
from just_fantastic.fetch import DiskCache
from just_fantastic.model import Song

API_VERSION = 1  # the plugin interface described in docs/guide/plugins.md


class PluginError(JustFantasticError):
    """A problem a plugin reports to the user in plain words ("this page has no
    melody"), shown as is; any other exception is reported as a plugin failure."""


class Plugin(ABC):
    """Brings songs into just_fantastic from one kind of address.

    ``name`` identifies the plugin in logs (the app never shows it). ``polite``
    lists hosts whose requests must be spaced out, as {host: (seconds, (extra
    random seconds from, to))}; the download cache waits accordingly."""

    name: str = "base"
    api_version: int = API_VERSION
    polite: dict[str, tuple[float, tuple[float, float]]] = {}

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
