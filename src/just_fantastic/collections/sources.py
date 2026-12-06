# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The public-domain collections and their downloader.

Each collection comes as one archive or one file where possible (a Dataverse
dataset is its file list plus one request per file); only the files a reader
needs are kept, in <collections folder>/<name>/. A collection already
downloaded is never downloaded again, nothing is crawled, and no archive member
may land outside its folder. Mutopia has no single archive: one listing page is
fetched per composer asked for, and each piece's MIDI the first time it is added.
All requests go through just_fantastic.fetch.
"""

from __future__ import annotations

import io
import json
import os
import shutil
import tarfile
import time
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from just_fantastic import JustFantasticError
from just_fantastic import fetch as _fetch

PAUSE_SECONDS = 0.3
DONE_MARKER = ".complete"
OPT_IN = {"thesession"}  # 23,000 tunes: only when named


def default_dir() -> Path:
    """Where the collections are downloaded: $JUST_FANTASTIC_COLLECTIONS, or
    ~/.cache/just_fantastic/collections."""
    return Path(os.environ.get("JUST_FANTASTIC_COLLECTIONS") or "~/.cache/just_fantastic/collections").expanduser()


@dataclass(frozen=True)
class Collection:
    name: str  # folder under the collections folder, and the name people type
    title: str
    kind: str  # "tarball", "single" or "dataverse"
    url: str
    keep: tuple[str, ...]  # file endings kept
    megabytes: int  # rough download size, shown before asking
    license: str
    about: str
    group: str  # "lead sheets and folk tunes" or "classical scores"


GITHUB_TARBALL = "https://codeload.github.com/{repo}/tar.gz/{branch}"

COLLECTIONS: tuple[Collection, ...] = (
    Collection("song-anthology", "Public Domain Song Anthology", "dataverse",
               "https://dataverse.lib.virginia.edu doi:10.18130/V3/C4RD06", (".xml", ".musicxml", ".mxl"), 30,
               "CC0 (waived by David Berger and Chuck Israels)",
               "lead sheets of old popular songs: melody and chords", "lead sheets and folk tunes"),
    Collection("openewld", "OpenEWLD (open Wikifonia lead sheets)", "tarball",
               GITHUB_TARBALL.format(repo="00sapo/OpenEWLD", branch="master"),
               (".mxl", ".xml", ".musicxml", ".csv", ".json"), 10,
               "public-domain scores; MIT for the database",
               "lead sheets: melody and chords", "lead sheets and folk tunes"),
    Collection("nottingham", "Nottingham Music Database", "tarball",
               GITHUB_TARBALL.format(repo="jukedeck/nottingham-dataset", branch="master"), (".abc",), 5,
               "GPL-3.0 (cleaned by Jukedeck)",
               "about a thousand English and American folk tunes in ABC, with chords", "lead sheets and folk tunes"),
    Collection("thesession", "The Session", "single",
               "https://raw.githubusercontent.com/adactio/TheSession-data/main/json/tunes.json", (".json",), 30,
               "published openly by The Session for reuse; the tunes are traditional",
               "Irish and other session tunes in ABC, some with chords", "lead sheets and folk tunes"),
    Collection("joplin", "Scott Joplin (KernScores)", "tarball",
               GITHUB_TARBALL.format(repo="craigsapp/joplin", branch="main"), (".krn",), 1,
               "public-domain music; Humdrum encoding by Craig Stuart Sapp", "piano rags", "classical scores"),
    Collection("chopin-mazurkas", "Chopin mazurkas (KernScores)", "tarball",
               GITHUB_TARBALL.format(repo="craigsapp/chopin-mazurkas", branch="main"), (".krn",), 1,
               "public-domain music; Humdrum encoding by Craig Stuart Sapp", "piano mazurkas", "classical scores"),
    Collection("haydn-piano-sonatas", "Haydn piano sonatas (KernScores)", "tarball",
               GITHUB_TARBALL.format(repo="craigsapp/haydn-piano-sonatas", branch="master"), (".krn",), 1,
               "public-domain music; Humdrum encoding by Craig Stuart Sapp", "piano sonatas", "classical scores"),
    Collection("mozart-piano-sonatas", "Mozart piano sonatas (KernScores)", "tarball",
               GITHUB_TARBALL.format(repo="craigsapp/mozart-piano-sonatas", branch="main"), (".krn",), 2,
               "public-domain music; Humdrum encoding by Craig Stuart Sapp", "piano sonatas", "classical scores"),
    Collection("beethoven-piano-sonatas", "Beethoven piano sonatas (KernScores)", "tarball",
               GITHUB_TARBALL.format(repo="craigsapp/beethoven-piano-sonatas", branch="main"), (".krn",), 3,
               "public-domain music; Humdrum encoding by Craig Stuart Sapp", "piano sonatas", "classical scores"),
    Collection("bach-chorales", "Bach 370 chorales (KernScores)", "tarball",
               GITHUB_TARBALL.format(repo="craigsapp/bach-370-chorales", branch="main"), (".krn",), 2,
               "CC BY-NC-SA 4.0, edited by Craig Stuart Sapp", "four-part chorales", "classical scores"),
    Collection("mutopia", "The Mutopia Project", "mutopia",
               "https://www.mutopiaproject.org/cgibin/make-table.cgi?Composer={code}&preview=1", (".html",), 1,
               "public domain or Creative Commons, piece by piece (shown in the index)",
               "engraved public-domain scores; one listing per composer you choose, and each piece's MIDI "
               "downloaded the first time it is used", "classical scores"),
)
BY_NAME = {c.name: c for c in COLLECTIONS}

# Mutopia's composer codes, by the last name people will type (--composer grieg)
MUTOPIA_CODES = {
    "dowland": "DowlandJ", "gesualdo": "GesualdoC", "gibbons": "GibbonsO", "janequin": "JanequinC",
    "bach": "BachJS", "handel": "HandelGF", "corelli": "CorelliA", "couperin": "CouperinF",
    "buxtehude": "BuxtehudeD", "charpentier": "CharpentierMA", "froberger": "FrobergerJJ", "haydn": "HaydnFJ",
    "mozart": "MozartWA", "beethoven": "BeethovenLv", "clementi": "ClementiM", "diabelli": "DiabelliA",
    "chopin": "ChopinFF", "schubert": "SchubertF", "schumann": "SchumannR", "brahms": "BrahmsJ", "liszt": "LisztF",
    "grieg": "GriegE", "dvorak": "DvorakA", "faure": "FaureG", "franck": "FranckC", "elgar": "ElgarE",
    "bruckner": "BrucknerA", "mendelssohn": "Mendelssohn-BartholdyF", "tchaikovsky": "TchaikovskyPI", "debussy": "DebussyC",
    "satie": "SatieE", "bartok": "BartokB", "holst": "HolstGT", "joplin": "JoplinS", "foster": "FosterSC",
    "gottschalk": "GottschalkLM", "sousa": "SousaJP", "giuliani": "GiulianiM", "carulli": "CarulliF",
    "wagner": "WagnerR", "vivaldi": "VivaldiA", "purcell": "PurcellH", "scarlatti": "ScarlattiD",
}


def mutopia_code(name: str) -> str:
    """grieg -> GriegE; a Mutopia code like GriegE is used as is."""
    return MUTOPIA_CODES.get(name.strip().lower(), name.strip())


def _limit(collection: Collection) -> int:
    """Megabytes allowed for a download: generous, since repository archives carry extra files."""
    return max(collection.megabytes * 4, 150)


def _safe(name: str) -> PurePosixPath | None:
    """Where an archive member goes, without the archive's top folder, or
    None if it would land outside the collection's folder."""
    parts = PurePosixPath(name).parts[1:]
    if not parts or name.startswith("/") or ".." in parts or "\\" in name:
        return None
    return PurePosixPath(*parts)


def _kept(name: str, keep: tuple[str, ...]) -> bool:
    return name.lower().endswith(keep) and not PurePosixPath(name).name.startswith(".")


def is_downloaded(collection: Collection, root: Path, composers: list[str] = ()) -> bool:
    """Whether a collection (for Mutopia: every composer named) is here already."""
    if collection.kind == "mutopia":
        listings = root / "mutopia" / "listings"
        return bool(composers) and all((listings / f"{mutopia_code(c)}.html").exists() for c in composers)
    return (root / collection.name / DONE_MARKER).exists()


def file_count(collection: Collection, root: Path) -> int:
    folder = root / collection.name / ("listings" if collection.kind == "mutopia" else "")
    return sum(1 for p in folder.rglob("*") if p.is_file() and _kept(p.name, collection.keep)) if folder.exists() else 0


def fetch_mutopia(root: Path, composers: list[str], force: bool = False) -> int:
    """One Mutopia listing page per composer asked for, each fetched once
    (again with ``force``; the old page is replaced only by a good new one)."""
    collection = BY_NAME["mutopia"]
    folder = root / "mutopia" / "listings"
    folder.mkdir(parents=True, exist_ok=True)
    for name in composers:
        code = mutopia_code(name)
        target = folder / f"{code}.html"
        if target.exists() and not force:
            continue
        page = _fetch.download(collection.url.format(code=code), 5).decode("utf-8", errors="replace")
        if "result-table" not in page:
            raise JustFantasticError(f"Mutopia has no pieces listed for {name!r} (code {code}); "
                                     f"known names: {', '.join(sorted(MUTOPIA_CODES))}")
        target.write_text(page, encoding="utf-8")
        time.sleep(PAUSE_SECONDS)
    (root / "mutopia" / DONE_MARKER).write_text("listings downloaded\n")
    return file_count(collection, root)


def fetch(collection: Collection, root: Path, force: bool = False) -> int:
    """Download one collection into root/<name>/ unless it is already there
    (``force`` downloads it again). The download goes into a side folder that
    replaces the old copy only once it is complete, so a failed download leaves
    the old copy as it was. Returns how many files it holds."""
    if collection.kind == "mutopia":
        return file_count(collection, root)
    folder = root / collection.name
    if (folder / DONE_MARKER).exists() and not force:
        return file_count(collection, root)
    staging = root / f".{collection.name}.partial"
    shutil.rmtree(staging, ignore_errors=True)
    staging.mkdir(parents=True)
    try:
        _download_into(collection, staging)
        (staging / DONE_MARKER).write_text("downloaded\n")
    except BaseException:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    shutil.rmtree(folder, ignore_errors=True)
    staging.rename(folder)
    return file_count(collection, root)


def _download_into(collection: Collection, folder: Path) -> None:
    if collection.kind == "single":
        target = folder / PurePosixPath(collection.url.split("?")[0]).name
        target.write_bytes(_fetch.download(collection.url, _limit(collection)))
    elif collection.kind == "tarball":
        data = _fetch.download(collection.url, _limit(collection))
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
            for member in archive.getmembers():
                place = _safe(member.name)
                if place is None or not member.isfile() or not _kept(member.name, collection.keep):
                    continue
                target = folder / place
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.extractfile(member).read())
    elif collection.kind == "dataverse":
        server, doi = collection.url.split()
        listing = json.loads(_fetch.download(f"{server}/api/datasets/:persistentId/?persistentId={doi}", 5))
        files = [f["dataFile"] for f in listing["data"]["latestVersion"]["files"]
                 if _kept(f["dataFile"]["filename"], collection.keep)]
        for entry in files:
            target = folder / PurePosixPath(entry["filename"]).name
            target.write_bytes(_fetch.download(f"{server}/api/access/datafile/{entry['id']}", _limit(collection)))
            time.sleep(PAUSE_SECONDS)
