# just_fantastic: learn music at the keyboard
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Plugins bring songs into just_fantastic from a URL.

just_fantastic ships with one: ``ScoreFilePlugin`` reads a single MIDI (or
MusicXML, ABC, Humdrum) file from a URL you type. It downloads that one file
into the cache and nothing else: it never searches, browses or crawls.

Other packages add plugins (for sites with their own page formats, say) in
either of two ways:

- an entry point in their pyproject.toml, found automatically::

      [project.entry-points."just_fantastic.plugins"]
      mysite = "mypackage.plugins:plugins"   # a callable returning a list of Plugin

- or ``register(plugin)`` at import time.

A plugin subclasses ``Plugin`` (``matches(url)`` and ``load(url, cache)``) and
fetches only through the ``DiskCache`` it is given.
"""

from __future__ import annotations

from just_fantastic import JustFantasticError
from just_fantastic.fetch import DiskCache
from just_fantastic.model import Song
from just_fantastic.plugins.base import Plugin
from just_fantastic.plugins.score_file import ScoreFilePlugin

ENTRY_POINT_GROUP = "just_fantastic.plugins"

_registered: list[Plugin] = []
_loaded_entry_points = {"done": False}


def register(plugin: Plugin) -> None:
    """Add a plugin; it is asked before the built-in ones."""
    if not any(type(p) is type(plugin) for p in _registered):
        _registered.append(plugin)


def _load_entry_points() -> None:
    if _loaded_entry_points["done"]:
        return
    _loaded_entry_points["done"] = True
    from importlib.metadata import entry_points
    for ep in entry_points(group=ENTRY_POINT_GROUP):
        for plugin in ep.load()():
            register(plugin)


def plugins() -> list[Plugin]:
    """Every plugin, registered ones first, then the built-in URL plugin."""
    _load_entry_points()
    return [*_registered, ScoreFilePlugin()]


def find_plugin(url: str) -> Plugin:
    for plugin in plugins():
        if plugin.matches(url):
            return plugin
    raise JustFantasticError(f"can't read {url}: give the address of a MIDI or score file "
                             "(.mid, .midi, .abc, .xml, .musicxml, .mxl, .krn)")


def load_song(url: str, cache: DiskCache, part: str | None = None) -> Song:
    return find_plugin(url).load(url, cache, part=part)
