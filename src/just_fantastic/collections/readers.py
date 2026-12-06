# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Read one catalog entry from a downloaded collection into a Song."""

from __future__ import annotations

import json
import re
from pathlib import Path

from just_fantastic import JustFantasticError
from just_fantastic.collections.catalog import Entry
from just_fantastic.importer import score_to_song
from just_fantastic.model import Song


def _nottingham_abc(path: Path, number: str) -> str:
    for block in re.split(r"\n(?=X:)", path.read_text(encoding="utf-8", errors="replace")):
        if re.match(rf"X:\s*{re.escape(number)}\s*$", block.splitlines()[0] if block else ""):
            return block
    raise JustFantasticError(f"tune X:{number} not found in {path}")


def _thesession_abc(path: Path, tune_id: str) -> str:
    """The tune's first setting that has chords, else its first setting, as
    a complete ABC tune."""
    settings = [t for t in json.loads(path.read_text(encoding="utf-8")) if t["tune_id"] == tune_id]
    if not settings:
        raise JustFantasticError(f"tune {tune_id} not found in {path}")
    chosen = next((t for t in settings if '"' in t["abc"]), settings[0])
    mode = re.match(r"([A-G][b#]?)(\w+)", chosen["mode"] or "C")
    key = mode.group(1) + {"major": "", "minor": "m", "dorian": "dor", "mixolydian": "mix",
                           "lydian": "lyd", "phrygian": "phr", "locrian": "loc"}.get(mode.group(2), "")
    body = chosen["abc"].replace("\r\n", "\n").replace("! ", "\n")
    return f"X:1\nT:{chosen['name']}\nM:{chosen['meter']}\nL:1/8\nK:{key}\n{body}\n"


def entry_display(entry: Entry) -> tuple[str, str]:
    """(title, artist) for outputs: "Drunken Sailor" by "Traditional"."""
    folk = entry.corpus in ("nottingham", "thesession")
    artist = "Traditional" if folk and entry.composer.endswith("s") and entry.composer.split()[0].istitle() \
        and len(entry.composer.split()) <= 2 else entry.composer
    title = re.sub(r"^(.*), (The|A|An)$", r"\2 \1", entry.title)
    return title, artist


def _load_mutopia(folder: Path, entry: Entry) -> Song:
    """Download the piece's MIDI the first time (kept in <collections>/mutopia/files/)."""
    from music21 import converter

    from just_fantastic.fetch import DiskCache, HttpFetcher
    relpath = "files/" + entry.locator.split("/ftp/", 1)[1]
    local = DiskCache(folder, HttpFetcher()).get_file(entry.locator, relpath)
    try:
        score = converter.parse(str(local))
    except Exception as exc:  # music21 raises many kinds of parse errors
        raise JustFantasticError(f"could not read {entry.title} from {local}: {exc}") from exc
    return score_to_song(score, entry.title, entry.composer, from_midi=True, midi_path=local)


def load_entry(corpus_dir: str | Path, entry: Entry) -> Song:
    from music21 import converter

    folder = Path(corpus_dir).expanduser() / entry.corpus
    path = folder / entry.path
    if entry.corpus == "mutopia":
        return _load_mutopia(folder, entry)
    try:
        if entry.corpus == "nottingham":
            score = converter.parse(_nottingham_abc(path, entry.locator), format="abc")
        elif entry.corpus == "thesession":
            score = converter.parse(_thesession_abc(path, entry.locator), format="abc")
        else:
            score = converter.parse(str(path))
    except Exception as exc:  # music21 raises many kinds of parse errors
        raise JustFantasticError(f"could not read {entry.title} from {path}: {exc}") from exc
    if hasattr(score, "scores"):  # an ABC "opus" of several tunes: take the first
        score = score.scores[0] if score.scores else score
    title, artist = entry_display(entry)
    return score_to_song(score, title, artist)


def original_file(corpus_dir: str | Path, entry: Entry) -> tuple[str, bytes]:
    """(file name, contents) of the song's own file, for the copy kept in its
    library folder: the score file itself, the tune's ABC cut out of a book or
    tune list, or the Mutopia MIDI once downloaded."""
    folder = Path(corpus_dir).expanduser() / entry.corpus
    path = folder / entry.path
    if entry.corpus == "nottingham":
        return "original.abc", (_nottingham_abc(path, entry.locator).rstrip() + "\n").encode("utf-8")
    if entry.corpus == "thesession":
        return "original.abc", _thesession_abc(path, entry.locator).encode("utf-8")
    if entry.corpus == "mutopia":
        path = folder / ("files/" + entry.locator.split("/ftp/", 1)[1])
    return "original" + path.suffix.lower(), path.read_bytes()
