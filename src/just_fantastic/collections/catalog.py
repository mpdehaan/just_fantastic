# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""What is in each downloaded collection: composer, title and key of every
song, read from file headers only (fast), cached as JSON beside the files.

An Entry's ``composer_key`` and ``title`` pick a song (``--composer reels``).
"""

from __future__ import annotations

import html
import json
import re
import unicodedata
import zipfile
from dataclasses import asdict, dataclass
from pathlib import Path

from just_fantastic import JustFantasticError
from just_fantastic.collections.sources import BY_NAME, DONE_MARKER

INDEX_FILE = ".index.json"
INDEX_VERSION = 5

_KEY_NAMES_BY_FIFTHS = {
    "major": ["Cb", "Gb", "Db", "Ab", "Eb", "Bb", "F", "C", "G", "D", "A", "E", "B", "F#", "C#"],
    "minor": ["Ab", "Eb", "Bb", "F", "C", "G", "D", "A", "E", "B", "F#", "C#", "G#", "D#", "A#"],
}


@dataclass
class Entry:
    corpus: str
    composer: str  # shown in the index, e.g. "Edvard Grieg" or "Jigs"
    title: str  # shown in the index, and the SONG= value
    key: str  # e.g. "G major", "E dorian", or "" if unknown
    path: str  # file, relative to the collection's folder
    locator: str = ""  # which tune inside the file (ABC X: number, Session tune id)
    composer_key: str = ""  # the COMPOSER= value, filled in by assign_composer_keys


def normalize(text: str) -> str:
    """For matching: lower case, accents and punctuation dropped, a trailing
    ', The' moved to the front. "Drunken Sailor, The" == "the drunken sailor"."""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"^(.*), (the|a|an)$", r"\2 \1", text.strip(), flags=re.I)
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _key_from_fifths(fifths: int, mode: str) -> str:
    mode = mode if mode in _KEY_NAMES_BY_FIFTHS else "major"
    if -7 <= fifths <= 7:
        return f"{_KEY_NAMES_BY_FIFTHS[mode][fifths + 7]} {mode}"
    return ""


def _musicxml_header(text: str) -> tuple[str, str, str]:
    """(title, composer, key) from MusicXML text."""
    def first(pattern: str) -> str:
        m = re.search(pattern, text, re.S)
        return html.unescape(re.sub(r"\s+", " ", m.group(1))).strip() if m else ""
    title = first(r"<work-title>(.*?)</work-title>") or first(r"<movement-title>(.*?)</movement-title>")
    composer = first(r'<creator type="composer">(.*?)</creator>')
    fifths = first(r"<fifths>(-?\d+)</fifths>")
    mode = first(r"<mode>(\w+)</mode>") or "major"
    key = _key_from_fifths(int(fifths), mode) if fifths else ""
    return title, composer, key


def _title_case(text: str) -> str:
    if text.isupper():
        text = text.title().replace("'S ", "'s ")
    return text


def _song_anthology(folder: Path) -> list[Entry]:
    out = []
    for path in sorted(folder.glob("*.xml")):
        title, composer, key = _musicxml_header(path.read_text(encoding="utf-8", errors="replace"))
        title = _title_case(title or path.stem.replace("_", "'"))
        out.append(Entry("song-anthology", composer or "Unknown", title, key, path.name))
    return out


def _openewld(folder: Path) -> list[Entry]:
    out = []
    for path in sorted(folder.glob("dataset/*/*/*.mxl")):
        authors = path.parent.parent.name.replace("[", "").replace("]", "")
        composer = ", ".join(a.replace("_", " ") for a in authors.split("-"))
        title = path.parent.name.replace("_", " ")
        key = ""
        try:
            with zipfile.ZipFile(path) as z:
                inner = next((n for n in z.namelist() if n.endswith((".xml", ".musicxml"))
                              and not n.startswith("META-INF")), None)
                if inner:
                    _, _, key = _musicxml_header(z.read(inner).decode("utf-8", errors="replace"))
        except zipfile.BadZipFile:
            continue
        out.append(Entry("openewld", composer, title, key, str(path.relative_to(folder))))
    return out


_ABC_MODES = {"": "major", "maj": "major", "major": "major", "m": "minor", "min": "minor", "minor": "minor",
              "dor": "dorian", "dorian": "dorian", "mix": "mixolydian", "mixolydian": "mixolydian",
              "lyd": "lydian", "phr": "phrygian", "loc": "locrian", "ion": "major", "aeo": "minor"}


def abc_key_name(field: str) -> str:
    """'G' -> 'G major', 'Ador' -> 'A dorian', 'Em' -> 'E minor'."""
    m = re.match(r"\s*([A-G][b#]?)\s*([A-Za-z]*)", field)
    if not m:
        return ""
    mode = _ABC_MODES.get(m.group(2).lower()[:3] if m.group(2).lower()[:3] in _ABC_MODES else m.group(2).lower(), "")
    return f"{m.group(1)} {mode}" if mode else m.group(1)


_BOOKS = {"ashover": "Ashover", "hpps": "Hornpipes", "jigs": "Jigs", "morris": "Morris", "playford": "Playford",
          "reelsa-c": "Reels", "reelsd-g": "Reels", "reelsh-l": "Reels", "reelsm-q": "Reels", "reelsr-t": "Reels",
          "reelsu-z": "Reels", "slip": "Slip jigs", "waltzes": "Waltzes", "xmas": "Christmas"}


def _nottingham(folder: Path) -> list[Entry]:
    out = []
    for path in sorted(folder.glob("ABC_cleaned/*.abc")):
        book = _BOOKS.get(path.stem, path.stem.title())
        for block in re.split(r"\n(?=X:)", path.read_text(encoding="utf-8", errors="replace")):
            x = re.search(r"^X:\s*(\d+)", block, re.M)
            t = re.search(r"^T:\s*(.+)$", block, re.M)
            k = re.search(r"^K:\s*(.+)$", block, re.M)
            if x and t:
                out.append(Entry("nottingham", book, t.group(1).strip(), abc_key_name(k.group(1)) if k else "",
                                 str(path.relative_to(folder)), locator=x.group(1)))
    return out


def _plural(word: str) -> str:
    return word + ("es" if word.endswith(("s", "z", "x", "ch")) else "s")


def _thesession(folder: Path) -> list[Entry]:
    tunes = json.loads((folder / "tunes.json").read_text(encoding="utf-8"))
    out, seen = [], set()
    for t in tunes:
        if t["tune_id"] in seen:
            continue
        seen.add(t["tune_id"])
        group = (t.get("composer") or "").strip() or _plural(t["type"]).capitalize()
        mode = re.match(r"([A-G][b#]?)(\w+)", t.get("mode") or "")
        key = f"{mode.group(1)} {mode.group(2)}" if mode else ""
        out.append(Entry("thesession", group, t["name"], key, "tunes.json", locator=t["tune_id"]))
    return out


# the composer of a single-composer collection, for files that don't name one
_KERN_COMPOSERS = {"joplin": "Scott Joplin", "chopin-mazurkas": "Frédéric Chopin", "haydn-piano-sonatas": "Joseph Haydn",
                   "mozart-piano-sonatas": "Wolfgang Amadeus Mozart", "beethoven-piano-sonatas": "Ludwig van Beethoven",
                   "bach-chorales": "Johann Sebastian Bach"}
_KERN_KEY = re.compile(r"^\*([A-Ga-g])([#-]*):", re.M)


def _kern(name: str, folder: Path) -> list[Entry]:
    out = []
    for path in sorted(folder.rglob("*.krn")):
        text = path.read_text(encoding="utf-8", errors="replace")

        def rec(tag: str) -> str:
            m = re.search(rf"^!!!{tag}(?:@@[A-Z]+)?:\s*(.+)$", text, re.M)
            return m.group(1).strip() if m else ""
        composer = rec("COM")
        if "," in composer:  # "Grieg, Edvard" -> "Edvard Grieg"
            last, first = [p.strip() for p in composer.split(",", 1)]
            composer = f"{first} {last}"
        title = rec("OTL") or path.stem
        movement = rec("OMV")
        if movement:
            title = f"{title}, mvt. {movement}" + (f" ({rec('OMD')})" if rec("OMD") else "")
        if name == "bach-chorales":
            title = f"{title} ({path.stem})"
        k = _KERN_KEY.search(text)
        key = ""
        if k:
            tonic = k.group(1).upper() + k.group(2).replace("-", "b")
            key = f"{tonic} {'major' if k.group(1).isupper() else 'minor'}"
        else:  # only a key signature, e.g. *k[b-e-]: assume major
            sig = re.search(r"^\*k\[([a-g#-]*)\]", text, re.M)
            if sig:
                accidentals = sig.group(1)
                fifths = accidentals.count("#") - accidentals.count("-")
                key = _key_from_fifths(fifths, "major")
        composer = composer or _KERN_COMPOSERS.get(name, "Unknown")
        out.append(Entry(name, composer, title, key, str(path.relative_to(folder))))
    return out


def _cells(row: str) -> list[str]:
    return [html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]


def _mutopia(folder: Path) -> list[Entry]:
    """Pieces in the composer listings fetched so far. Only pieces with a
    single MIDI file are listed (multi-movement works come zipped)."""
    out = []
    for listing in sorted((folder / "listings").glob("*.html")):
        page = listing.read_text(encoding="utf-8", errors="replace")
        for block in page.split('class="table-bordered result-table"')[1:]:
            rows = re.findall(r"<tr[^>]*>(.*?)</tr>", block, re.S)
            mid = re.search(r'href="(https://www\.mutopiaproject\.org/ftp/[^"]+?\.mid)"', block)
            if not mid or len(rows) < 3:
                continue
            preview = re.search(r"<img|<svg|<object|preview image", rows[0], re.I)
            first = [c for c in _cells(rows[1] if preview else rows[0]) if c]  # skip the preview-image row
            if not first:
                continue
            title = first[0]
            opus = next((c for c in first[2:3] if c and c != "\xa0"), "")
            if opus:
                title = f"{title} ({opus})"
            by = next((c for c in first if c.startswith("by ")), "")
            composer = re.sub(r"\s*\(.*\)$", "", by[3:]).strip() or listing.stem
            out.append(Entry("mutopia", composer, title, "", str(listing.relative_to(folder)), locator=mid.group(1)))
    return out


def _scan(name: str, folder: Path) -> list[Entry]:
    if name == "song-anthology":
        return _song_anthology(folder)
    if name == "openewld":
        return _openewld(folder)
    if name == "nottingham":
        return _nottingham(folder)
    if name == "thesession":
        return _thesession(folder)
    if name == "mutopia":
        return _mutopia(folder)
    return _kern(name, folder)


def assign_composer_keys(entries: list[Entry]) -> None:
    """COMPOSER= values: the shortest unambiguous ending of the composer's
    name, in lower case: "grieg", or "van_halen" / "gershwin_ira" style when
    one word would be shared by two composers."""
    composers = sorted({e.composer for e in entries})
    words = {c: normalize(c).split() or ["unknown"] for c in composers}
    keys: dict[str, str] = {}
    for n in range(1, 8):
        pending = [c for c in composers if c not in keys]
        if not pending:
            break
        candidates = {c: "_".join(words[c][-n:]) for c in pending}
        taken = list(keys.values())
        for c, k in candidates.items():
            others = [o for o in composers if o != c and "_".join(words[o][-n:]) == k]
            if (not others or n >= len(words[c])) and k not in taken:
                keys[c] = k
    for c in composers:
        keys.setdefault(c, "_".join(words[c]))
    for e in entries:
        e.composer_key = keys[e.composer]


def downloaded(corpus_dir: str | Path) -> list[str]:
    corpus_dir = Path(corpus_dir).expanduser()
    return [name for name in BY_NAME if (corpus_dir / name / DONE_MARKER).exists()]


def catalog(corpus_dir: str | Path, name: str) -> list[Entry]:
    """Every song in one downloaded collection (scanned once, then cached)."""
    corpus_dir = Path(corpus_dir).expanduser()
    if name not in BY_NAME:
        raise JustFantasticError(f"no collection called {name!r}; choose from: {', '.join(BY_NAME)}")
    folder = corpus_dir / name
    if not (folder / DONE_MARKER).exists():
        raise JustFantasticError(f"{name} is not downloaded yet: just_fantastic collections download {name}")
    index = folder / INDEX_FILE
    if index.exists():
        data = json.loads(index.read_text(encoding="utf-8"))
        newest = max((p.stat().st_mtime for p in folder.rglob("*.html")), default=0)
        if data.get("version") == INDEX_VERSION and index.stat().st_mtime >= newest:
            return [Entry(**e) for e in data["entries"]]
    entries = _scan(name, folder)
    assign_composer_keys(entries)
    index.write_text(json.dumps({"version": INDEX_VERSION, "entries": [asdict(e) for e in entries]}), encoding="utf-8")
    return entries


def find(corpus_dir: str | Path, name: str, title: str, composer: str | None = None) -> Entry:
    """The one song matching ``title`` (and ``composer``, if given). An exact
    title match wins over a partial one; otherwise it must be unambiguous."""
    entries = catalog(corpus_dir, name)
    if composer:
        c = normalize(composer)
        entries = [e for e in entries if c == e.composer_key or c in normalize(e.composer)]
        if not entries:
            raise JustFantasticError(f"no composer matching {composer!r} in {name}")
    want = normalize(title)
    exact = [e for e in entries if normalize(e.title) == want]
    matches = exact or [e for e in entries if want in normalize(e.title)]
    if not matches:
        raise JustFantasticError(f"no song matching {title!r} in {name}" + (f" by {composer}" if composer else ""))
    if len(matches) > 1:
        listed = "; ".join(f"{e.title} (COMPOSER={e.composer_key})" for e in matches[:8])
        raise JustFantasticError(f"{len(matches)} songs match {title!r} in {name}: {listed}"
                              + (" ..." if len(matches) > 8 else "") + ". Name the composer, or more of the title.")
    return matches[0]
