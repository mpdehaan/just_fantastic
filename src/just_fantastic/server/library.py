# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The song library: plain folders on disk, no database.

    <library>/
      .category.json              {"name": "Jazz Standards"}  (the display name; optional)
      jazz_standards/             a category (any folder without song.json)
        bebop/                    a subcategory
          autumn_leaves/          a song: a folder with song.json
            song.json             the Song (model.song_to_dict) plus "title" etc.
            original.mid          the file it was imported from
            print/                PDFs made on demand for printing

Everything is addressed by its path relative to the library ("jazz_standards/
bebop/autumn_leaves"); paths are checked so nothing outside the library can be
reached. Renaming changes the display name and the folder's name to match.
"""

from __future__ import annotations

import json
import re
import shutil
import unicodedata
from datetime import datetime
from pathlib import Path

from just_fantastic import JustFantasticError
from just_fantastic.model import Song, song_from_dict, song_to_dict

SONG_FILE = "song.json"
CATEGORY_FILE = ".category.json"
SEEDED_FILE = ".seeded"  # the example song was offered once; never again (even if deleted)
EXAMPLES = Path(__file__).resolve().parent.parent / "examples"
# the example songs a new library starts with: (category, file in examples/)
SEED = [("Traditional", "drunken_sailor.abc")]


def folder_name(name: str) -> str:
    """'Autumn Leaves (live)' -> 'autumn_leaves_live'."""
    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    text = re.sub(r"[^a-z0-9]+", "_", text.replace("'", "")).strip("_")
    return text or "untitled"


class Library:
    def __init__(self, root: str | Path, only: list[str] | None = None):
        """``only`` limits what is shown to these songs and categories (and the
        categories above them): used for the documentation's screenshots."""
        self.only = [o.strip("/") for o in only or [] if o.strip("/")]
        self.root = Path(root).expanduser().resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self._summaries: dict[str, tuple[int, dict]] = {}  # song folder -> (song.json's mtime, summary)

    # ---- paths

    def resolve(self, rel: str, must_exist: bool = True) -> Path:
        """The folder for a library path; refuses anything outside the library."""
        rel = (rel or "").strip("/")
        path = (self.root / rel).resolve()
        if path != self.root and self.root not in path.parents:
            raise JustFantasticError(f"not in the library: {rel}")
        if must_exist and not path.is_dir():
            raise JustFantasticError(f"no such category or song: {rel}")
        return path

    def rel(self, path: Path) -> str:
        return path.relative_to(self.root).as_posix() if path != self.root else ""

    @staticmethod
    def is_song(path: Path) -> bool:
        return (path / SONG_FILE).is_file()

    def _free(self, parent: Path, name: str, keep: Path | None = None) -> Path:
        """A folder name for ``name`` in ``parent`` that isn't taken (by anything but ``keep``)."""
        base = folder_name(name)
        candidate, n = parent / base, 2
        while candidate.exists() and candidate != keep:
            candidate, n = parent / f"{base}_{n}", n + 1
        return candidate

    # ---- reading

    def category_name(self, path: Path) -> str:
        meta = path / CATEGORY_FILE
        if meta.is_file():
            try:
                return json.loads(meta.read_text())["name"]
            except (ValueError, KeyError):
                pass
        return path.name.replace("_", " ").title() if path != self.root else "Library"

    def song_summary(self, path: Path) -> dict:
        """The song's details for lists (title, artist, key, tempo, length, favorite).
        Kept in memory until its song.json changes, so big libraries list quickly."""
        file = path / SONG_FILE
        stamp = file.stat().st_mtime_ns
        cached = self._summaries.get(str(path))
        if cached and cached[0] == stamp:
            return {**cached[1], "path": self.rel(path)}
        summary = self._read_summary(path)
        self._summaries[str(path)] = (stamp, summary)
        return summary

    def _read_summary(self, path: Path) -> dict:
        data = json.loads((path / SONG_FILE).read_text())
        keys = data.get("keys") or []
        tempos = data.get("tempos") or []
        length = max([n["start"] + n["duration"] for n in data.get("melody", [])]
                     + [c["start"] + c["duration"] for c in data.get("chords", [])] + [0])
        bpm = tempos[0]["bpm"] if tempos else 120.0
        return {"path": self.rel(path), "kind": "song", "title": data.get("title") or path.name,
                "artist": data.get("artist", ""), "key": f"{keys[0]['tonic']} {keys[0]['scale']}" if keys else "",
                "bpm": round(bpm) if tempos else None, "beats": length, "seconds": round(length * 60 / bpm),
                "imported": data.get("imported", ""), "source": data.get("source", ""),
                "favorite": bool(data.get("favorite")), "_plugin": data.get("plugin") or None}

    # ---- what is shown: a song that came in through a plugin only while that
    # plugin is loaded, and only the songs and categories in ``only``, if given

    @staticmethod
    def _loaded_plugins() -> set[str]:
        from just_fantastic.plugins import plugins
        return {p.name for p in plugins()}

    def _allowed(self, rel: str, song: bool) -> bool:
        if not self.only or rel == "":
            return True
        inside = any(rel == o or rel.startswith(o + "/") for o in self.only)
        above = any(o.startswith(rel + "/") for o in self.only)
        return inside or (above and not song)

    def _shown(self, summary: dict) -> bool:
        plugin = summary.get("_plugin")
        return self._allowed(summary["path"], song=True) and (not plugin or plugin in self._loaded_plugins())

    @staticmethod
    def _public(summary: dict) -> dict:
        """A summary as the app sees it (where it came from stays internal)."""
        return {k: v for k, v in summary.items() if k != "_plugin"}

    def _visible(self, path: Path, rel: str) -> None:
        if self.is_song(path):
            if not self._shown(self.song_summary(path)):
                raise JustFantasticError(f"no such song: {rel}")
        elif not self._allowed(self.rel(path), song=False):
            raise JustFantasticError(f"no such category: {rel}")

    def tree(self, path: Path | None = None) -> dict:
        """A category with its subcategories and songs, all the way down."""
        path = path or self.root
        categories, songs = [], []
        for child in sorted(p for p in path.iterdir() if p.is_dir() and not p.name.startswith(".")):
            if self.is_song(child):
                summary = self.song_summary(child)
                if self._shown(summary):
                    songs.append(self._public(summary))
            elif self._allowed(self.rel(child), song=False):
                categories.append(self.tree(child))
        categories.sort(key=lambda c: c["name"].lower())
        songs.sort(key=lambda s: s["title"].lower())
        total = len(songs) + sum(c["songCount"] for c in categories)
        return {"path": self.rel(path), "kind": "category", "name": self.category_name(path),
                "categories": categories, "songs": songs, "songCount": total}

    def trail(self, rel: str) -> list[dict]:
        """The categories from the library down to ``rel`` (for breadcrumbs), each {path, name}."""
        path = self.resolve(rel)
        out, here = [], path
        while True:
            out.append({"path": self.rel(here), "name": self.category_name(here) if not self.is_song(here)
                        else self.song_summary(here)["title"]})
            if here == self.root:
                break
            here = here.parent
        return list(reversed(out))

    def item(self, rel: str) -> dict:
        """A category (with its contents) or a song (its summary), plus the trail to it."""
        path = self.resolve(rel)
        self._visible(path, rel)
        node = self._public(self.song_summary(path)) if self.is_song(path) else self.tree(path)
        return {**node, "trail": self.trail(rel)}

    # ---- the example song, once

    def seed_once(self) -> bool:
        """A brand-new, empty library gets the example songs (SEED), once: a
        marker file remembers it, so a deleted example never comes back.
        Returns whether anything was added."""
        marker = self.root / SEEDED_FILE
        if marker.exists():
            return False
        empty = not any(p for p in self.root.iterdir() if not p.name.startswith("."))
        added = False
        if empty:
            from just_fantastic.importer import load_score_file
            for category, filename in SEED:
                source = EXAMPLES / filename
                if not source.is_file():
                    continue
                cat_path = self.resolve(folder_name(category), must_exist=False)
                cat = self.rel(cat_path) if cat_path.is_dir() else self.add_category("", category)
                self.add_song(cat, load_score_file(source), original=source, source="example song")
                added = True
        marker.write_text("the example songs were added to this library once\n")
        return added

    def load_song(self, rel: str) -> Song:
        path = self.resolve(rel)
        if not self.is_song(path):
            raise JustFantasticError(f"not a song: {rel}")
        self._visible(path, rel)
        song = song_from_dict(json.loads((path / SONG_FILE).read_text()))
        # the file it came from sits beside it, wherever the song has been moved or renamed to
        original = next(iter(sorted(path.glob("original.*"))), None)
        song.source_midi = str(original) if original else ""
        return song

    def song_data(self, rel: str) -> dict:
        path = self.resolve(rel)
        if not self.is_song(path):
            raise JustFantasticError(f"not a song: {rel}")
        self._visible(path, rel)
        return json.loads((path / SONG_FILE).read_text())

    # ---- changing

    def add_category(self, parent: str, name: str) -> str:
        name = name.strip()
        if not name:
            raise JustFantasticError("a category needs a name")
        parent_path = self.resolve(parent)
        if self.is_song(parent_path):
            raise JustFantasticError("a category can't go inside a song")
        path = self._free(parent_path, name)
        path.mkdir()
        (path / CATEGORY_FILE).write_text(json.dumps({"name": name}))
        return self.rel(path)

    def rename(self, rel: str, name: str) -> str:
        """Rename a song or category (its display name and its folder); returns its new path."""
        name = name.strip()
        if not name:
            raise JustFantasticError("the name can't be empty")
        path = self.resolve(rel)
        if path == self.root:
            raise JustFantasticError("the library itself can't be renamed")
        if self.is_song(path):
            data = json.loads((path / SONG_FILE).read_text())
            data["title"] = name
            (path / SONG_FILE).write_text(json.dumps(data))
            shutil.rmtree(path / "print", ignore_errors=True)  # the printed PDFs carry the old title
        else:
            (path / CATEGORY_FILE).write_text(json.dumps({"name": name}))
        new = self._free(path.parent, name, keep=path)
        if new != path:
            path.rename(new)
        return self.rel(new)

    def set_favorite(self, rel: str, favorite: bool) -> None:
        path = self.resolve(rel)
        if not self.is_song(path):
            raise JustFantasticError(f"not a song: {rel}")
        data = json.loads((path / SONG_FILE).read_text())
        data["favorite"] = bool(favorite)
        (path / SONG_FILE).write_text(json.dumps(data))

    def search(self, query: str = "", favorites_only: bool = False, limit: int = 300) -> dict:
        """Songs whose title, artist, key or categories contain every word of
        ``query`` (any case), favorites only if asked; each with the names of
        the categories it's in. Returns {songs, total} (songs cut at ``limit``)."""
        words = query.lower().split()
        found = []
        for file in sorted(self.root.rglob(SONG_FILE)):
            song = self.song_summary(file.parent)
            if not self._shown(song) or (favorites_only and not song["favorite"]):
                continue
            parents = [p for p in file.parent.relative_to(self.root).parents if str(p) != "."][::-1]
            where = [self.category_name(self.root / p) for p in parents]
            text = " ".join([song["title"], song["artist"], song["key"], *where]).lower()
            if all(w in text for w in words):
                found.append({**self._public(song), "where": " / ".join(where)})
        found.sort(key=lambda s: s["title"].lower())
        return {"songs": found[:limit], "total": len(found)}

    def move(self, rel: str, to: str) -> str:
        """Move a song or category into the category ``to`` ("" is the top level);
        returns its new path. A song can't hold anything, and a category can't
        go into itself or one of its own subcategories."""
        path = self.resolve(rel)
        if path == self.root:
            raise JustFantasticError("the library itself can't be moved")
        target = self.resolve(to)
        if self.is_song(target):
            raise JustFantasticError("songs and categories go into a category, not into a song")
        if target == path or path in target.parents:
            raise JustFantasticError("a category can't go inside itself")
        if target == path.parent:
            return self.rel(path)  # already there
        name = self.song_summary(path)["title"] if self.is_song(path) else self.category_name(path)
        new = self._free(target, name)
        path.rename(new)
        return self.rel(new)

    def contents(self, rel: str) -> dict:
        """What deleting ``rel`` would remove: {kind, name, songs, categories}."""
        path = self.resolve(rel)
        if self.is_song(path):
            return {"kind": "song", "name": self.song_summary(path)["title"], "songs": 1, "categories": 0}
        songs = categories = 0
        for p in path.rglob("*"):
            if p.is_dir() and not p.name.startswith(".") and p.name != "print":
                if self.is_song(p):
                    songs += 1
                elif not any(self.is_song(a) for a in p.parents if self.root in a.parents or a == self.root):
                    categories += 1
        return {"kind": "category", "name": self.category_name(path), "songs": songs, "categories": categories}

    def delete(self, rel: str) -> str:
        """Delete a song or a category (with everything in it) from the disk;
        returns the path of the category it was in."""
        path = self.resolve(rel)
        if path == self.root:
            raise JustFantasticError("the library itself can't be deleted")
        parent = self.rel(path.parent)
        shutil.rmtree(path)
        return parent

    def find_by_source(self, source: str) -> str | None:
        """The path of a song imported from ``source`` (an address), if any."""
        source = source.strip()
        if not source:
            return None
        for file in self.root.rglob(SONG_FILE):
            if self.song_summary(file.parent).get("source") == source:
                return self.rel(file.parent)
        return None

    def ensure_category(self, names: str) -> str:
        """The category at a path of display names ("Rock/1980s"), made where
        missing (an existing category matches its name or folder, any case)."""
        rel = ""
        for name in [n.strip() for n in names.split("/") if n.strip()]:
            parent = self.resolve(rel)
            match = next((c for c in sorted(parent.iterdir()) if c.is_dir() and not c.name.startswith(".")
                          and not self.is_song(c) and c.name != "print"
                          and name.lower() in (self.category_name(c).lower(), c.name.lower(), folder_name(name))), None)
            rel = self.rel(match) if match else self.add_category(rel, name)
        return rel

    def add_song(self, category: str, song: Song, original: Path | None = None, source: str = "",
                 plugin: str | None = None) -> str:
        """Save an imported Song into a category; returns its path. ``plugin``
        names the plugin (other than a built-in one) it came in through: kept in
        its song.json, never shown, and the song is shown only while that plugin
        is loaded."""
        parent = self.resolve(category)
        if self.is_song(parent):
            raise JustFantasticError("songs go in a category, not inside another song")
        path = self._free(parent, song.title or "untitled")
        path.mkdir()
        if original is not None:
            shutil.copyfile(original, path / f"original{Path(original).suffix.lower()}")
            song.source_midi = str(path / f"original{Path(original).suffix.lower()}")
        data = song_to_dict(song)
        data.update({"imported": datetime.now().isoformat(timespec="seconds"), "source": source})
        if plugin:
            data["plugin"] = plugin
        (path / SONG_FILE).write_text(json.dumps(data))
        return self.rel(path)
