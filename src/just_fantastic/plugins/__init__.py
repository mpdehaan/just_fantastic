# just_fantastic: learn music at the keyboard
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Plugins bring songs into just_fantastic from a URL.

just_fantastic ships with one: ``ScoreFilePlugin`` reads a single MIDI (or
MusicXML, ABC, Humdrum) file from a URL you type. It downloads that one file
into the cache and nothing else: it never searches, browses or crawls.

Other plugins are added in any of three ways:

- folders named in the environment variable ``JUST_FANTASTIC_PLUGINS``
  (separated by ``:``, or ``;`` on Windows), then ``~/.just_fantastic/plugins``
  (where plugin installers put plugin files; fine if it doesn't exist): every
  ``.py`` file there whose name doesn't start with ``_`` is loaded and its
  ``plugins()`` called; the folder is put on the import path, so files can
  share ``_helper.py`` modules;
- an entry point in a package's pyproject.toml, found automatically::

      [project.entry-points."just_fantastic.plugins"]
      mysite = "mypackage.plugins:plugins"   # a callable returning a list of Plugin

- or ``register(plugin)`` at import time.

Plugins are told apart by ``name``: the first loaded with a name wins, so the
same file found in two folders counts once. ``JUST_FANTASTIC_NO_PLUGINS=1``
(``just_fantastic serve --no-plugins``) turns every plugin off except the
built-in one.

A plugin subclasses ``Plugin`` (``matches(url)`` and ``load(url, cache)``) and
fetches only through the ``DiskCache`` it is given.
"""

from __future__ import annotations

from pathlib import Path

from just_fantastic import JustFantasticError
from just_fantastic.fetch import DiskCache
from just_fantastic.model import Song
from just_fantastic.plugins.base import API_VERSION, Plugin, PluginError
from just_fantastic.plugins.score_file import ScoreFilePlugin

__all__ = ["API_VERSION", "Plugin", "PluginError", "find_plugin", "load_song", "plugins", "problems", "register", "is_builtin", "disabled", "default_folder"]

ENTRY_POINT_GROUP = "just_fantastic.plugins"
PATH_VARIABLE = "JUST_FANTASTIC_PLUGINS"
DISABLE_VARIABLE = "JUST_FANTASTIC_NO_PLUGINS"


def default_folder() -> Path:
    """Where plugin installers put plugin files."""
    return Path.home() / ".just_fantastic" / "plugins"


def disabled() -> bool:
    """Whether plugins are turned off (only the built-in URL plugin works)."""
    import os
    return os.environ.get(DISABLE_VARIABLE, "").strip().lower() not in ("", "0", "no", "false")

_registered: list[Plugin] = []
_loaded = {"done": False}
_problems: list[str] = []  # plugins that couldn't be loaded, and why (for the log)


def register(plugin: Plugin) -> None:
    """Add a plugin; it is asked before the built-in ones. Its ``polite``
    hosts are spaced out by the download cache."""
    from just_fantastic import fetch
    if any(p.name == plugin.name for p in _registered):
        return  # the first plugin with a name wins (the same file may sit in two folders)
    if getattr(plugin, "api_version", API_VERSION) > API_VERSION:
        _problems.append(f"{type(plugin).__name__} needs a newer just_fantastic (plugin API {plugin.api_version})")
        return
    _registered.append(plugin)
    fetch.POLITE_HOSTS.update(getattr(plugin, "polite", {}) or {})


def _load_folder(folder: Path, must_exist: bool = True) -> None:
    import importlib.util
    import sys
    if not folder.is_dir():
        if must_exist:
            _problems.append(f"{PATH_VARIABLE}: no such folder {folder}")
        return
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))
    for file in sorted(folder.glob("*.py")):
        if file.name.startswith("_"):
            continue
        name = f"just_fantastic_plugin_{abs(hash(str(folder))):x}_{file.stem}"
        try:
            spec = importlib.util.spec_from_file_location(name, file)
            module = importlib.util.module_from_spec(spec)
            sys.modules[name] = module
            spec.loader.exec_module(module)
            if not hasattr(module, "plugins"):
                continue  # a helper, not a plugin
            for plugin in module.plugins():
                register(plugin)
        except Exception as exc:  # a broken plugin is reported and skipped, never fatal
            _problems.append(f"{file}: {type(exc).__name__}: {exc}")


def _load() -> None:
    if _loaded["done"] or disabled():
        return
    _loaded["done"] = True
    import os
    for entry in filter(None, os.environ.get(PATH_VARIABLE, "").split(os.pathsep)):
        _load_folder(Path(entry).expanduser().resolve())
    _load_folder(default_folder(), must_exist=False)
    from importlib.metadata import entry_points
    for ep in entry_points(group=ENTRY_POINT_GROUP):
        try:
            for plugin in ep.load()():
                register(plugin)
        except Exception as exc:
            _problems.append(f"entry point {ep.name}: {type(exc).__name__}: {exc}")


def problems() -> list[str]:
    """Plugins that couldn't be loaded, and why."""
    _load()
    return list(_problems)


def plugins() -> list[Plugin]:
    """Every plugin, registered ones first, then the built-in URL plugin (only
    that one when plugins are turned off)."""
    if disabled():
        return [ScoreFilePlugin()]
    _load()
    return [*_registered, ScoreFilePlugin()]


def find_plugin(url: str) -> Plugin:
    for plugin in plugins():
        if plugin.matches(url):
            return plugin
    raise JustFantasticError(f"can't read {url}: give the address of a MIDI or score file "
                             "(.mid, .midi, .abc, .xml, .musicxml, .mxl, .krn)")


def is_builtin(plugin: Plugin) -> bool:
    """Whether a plugin is the built-in URL plugin (songs from any other carry ``via_plugin``)."""
    return isinstance(plugin, ScoreFilePlugin)


def load_song(url: str, cache: DiskCache, part: str | None = None) -> Song:
    return find_plugin(url).load(url, cache, part=part)
