# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The song library's API: the folder tree, categories, importing, renaming,
a song's notes for the screen, and its PDFs for printing."""

from __future__ import annotations

import tempfile
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel

from just_fantastic import JustFantasticError
from just_fantastic.server.library import Library

router = APIRouter(prefix="/api/library")


def lib(request: Request) -> Library:
    return request.app.state.library


class NewCategory(BaseModel):
    parent: str = ""
    name: str


class Rename(BaseModel):
    path: str
    name: str


class ImportUrl(BaseModel):
    category: str = ""
    url: str
    title: str = ""
    artist: str = ""


def _fail(exc: Exception):
    raise HTTPException(400, str(exc)) from exc


@router.get("")
def tree(request: Request) -> dict:
    return lib(request).tree()


@router.post("/category")
def add_category(body: NewCategory, request: Request) -> dict:
    try:
        return {"path": lib(request).add_category(body.parent, body.name)}
    except JustFantasticError as exc:
        _fail(exc)


@router.post("/rename")
def rename(body: Rename, request: Request) -> dict:
    try:
        return {"path": lib(request).rename(body.path, body.name)}
    except JustFantasticError as exc:
        _fail(exc)


class Favorite(BaseModel):
    path: str
    favorite: bool


@router.post("/favorite")
def favorite(body: Favorite, request: Request) -> dict:
    """Mark a song as a favorite, or not."""
    try:
        lib(request).set_favorite(body.path, body.favorite)
        return {"path": body.path, "favorite": body.favorite}
    except JustFantasticError as exc:
        _fail(exc)


@router.get("/search")
def search(request: Request, q: str = "", favorites: bool = False) -> dict:
    """Songs matching every word of ``q``; ``favorites`` keeps only favorites."""
    return lib(request).search(q, favorites_only=favorites)


class Move(BaseModel):
    path: str
    to: str = ""


@router.post("/move")
def move(body: Move, request: Request) -> dict:
    """Move a song or category into another category ("" is the top level)."""
    try:
        return {"path": lib(request).move(body.path, body.to)}
    except JustFantasticError as exc:
        _fail(exc)


class DeletePath(BaseModel):
    path: str


@router.get("/contents")
def contents(path: str, request: Request) -> dict:
    """What deleting this song or category would remove (for the confirmation)."""
    try:
        return lib(request).contents(path)
    except JustFantasticError as exc:
        _fail(exc)


@router.post("/delete")
def delete(body: DeletePath, request: Request) -> dict:
    """Delete a song, or a category with everything in it; returns where it was."""
    try:
        return {"parent": lib(request).delete(body.path)}
    except JustFantasticError as exc:
        _fail(exc)


@router.get("/item")
def item(path: str, request: Request) -> dict:
    """A category with its contents, or a song's summary, with the trail of categories to it."""
    try:
        return lib(request).item(path)
    except JustFantasticError as exc:
        _fail(exc)


@router.get("/plugins")
def plugins() -> list[dict]:
    """The installed plugins that can bring a song in from a URL, and the
    questions each would ask first (none yet)."""
    from just_fantastic.plugins import is_builtin, plugins as all_plugins
    return [{"name": p.name, "builtIn": is_builtin(p), "questions": p.questions()} for p in all_plugins()]


@router.post("/import/file")
async def import_file(request: Request, category: str = Form(""), file: UploadFile = File(...),
                      title: str = Form(""), artist: str = Form("")) -> dict:
    """A MIDI (or score) file from your computer."""
    from just_fantastic.importer import SCORE_SUFFIXES, load_score_file
    name = Path(file.filename or "song.mid").name
    if Path(name).suffix.lower() not in SCORE_SUFFIXES:
        raise HTTPException(400, f"{name} isn't a MIDI or score file ({', '.join(SCORE_SUFFIXES)})")
    with tempfile.TemporaryDirectory() as tmp:
        local = Path(tmp) / name
        local.write_bytes(await file.read())
        try:
            song = load_score_file(local, name=name, title=title or None, artist=artist or None)
            path = lib(request).add_song(category, song, original=local, source=name)
        except JustFantasticError as exc:
            _fail(exc)
    return {"path": path}


@router.post("/import/url")
def import_url(body: ImportUrl, request: Request) -> dict:
    """A song from a URL, through whichever plugin reads it (built in: one MIDI or score file)."""
    from just_fantastic.fetch import DiskCache, HttpFetcher
    from just_fantastic.plugins import find_plugin, is_builtin
    try:
        plugin = find_plugin(body.url.strip())
        song = plugin.load(body.url.strip(), DiskCache(request.app.state.download_cache, HttpFetcher()), part=None)
        if body.title:
            song.title = body.title
        if body.artist:
            song.artist = body.artist
        original = Path(song.source_midi) if song.source_midi and Path(song.source_midi).is_file() else None
        return {"path": lib(request).add_song(body.category, song, original=original, source=body.url.strip(),
                                              plugin=None if is_builtin(plugin) else plugin.name)}
    except JustFantasticError as exc:
        _fail(exc)


class CheckUrls(BaseModel):
    urls: list[str]


class ImportUrls(BaseModel):
    category: str = ""
    urls: list[str]
    title: str = ""
    artist: str = ""


@router.post("/import/check")
def check_urls(body: CheckUrls) -> list[dict]:
    """Which addresses an installed plugin can read (no plugin is named)."""
    from just_fantastic.server.imports import readable
    return [{"url": u, "readable": readable(u)} for u in body.urls]


@router.post("/import/urls")
def import_urls(body: ImportUrls, request: Request) -> dict:
    """Start importing addresses in the background; returns the job to watch."""
    try:
        return {"job": request.app.state.imports.start(body.category, body.urls, body.title, body.artist)}
    except JustFantasticError as exc:
        _fail(exc)


@router.get("/import/jobs")
def import_jobs(request: Request) -> list[dict]:
    """The imports running now and the last few finished, newest first."""
    return request.app.state.imports.views()


@router.get("/import/jobs/{job}")
def import_job(job: str, request: Request) -> dict:
    try:
        return request.app.state.imports.view(job)
    except JustFantasticError as exc:
        raise HTTPException(404, str(exc)) from exc


@router.post("/import/jobs/{job}/cancel")
def cancel_import(job: str, request: Request) -> dict:
    """Stop an import: addresses not started yet are skipped."""
    try:
        request.app.state.imports.cancel(job)
        return request.app.state.imports.view(job)
    except JustFantasticError as exc:
        raise HTTPException(404, str(exc)) from exc


@router.get("/song")
def song(path: str, request: Request) -> dict:
    try:
        return lib(request).song_data(path)
    except JustFantasticError as exc:
        _fail(exc)


PRINTABLE = {"learn": "--output-learn", "learn_simple": "--output-learn-simple", "chords": "--output-chord-chart",
             "key": "--output-key-guide", "roll": "--output-piano-roll"}


@router.get("/print")
def print_song(path: str, kind: str, request: Request):
    """One of a song's PDFs (made the first time it's asked for, kept in the song's print/ folder)."""
    import argparse

    from just_fantastic.build import OUTPUTS, add_output_arguments, build_song
    if kind not in PRINTABLE:
        raise HTTPException(404, f"no printout {kind}")
    library = lib(request)
    try:
        folder = library.resolve(path)
        song = library.load_song(path)
    except JustFantasticError as exc:
        _fail(exc)
    out = folder / "print"
    suffix = next(o.suffix for o in OUTPUTS if o.flag == PRINTABLE[kind])
    existing = list(out.rglob(f"*{suffix}")) if out.is_dir() else []
    if not existing:
        parser = argparse.ArgumentParser()
        add_output_arguments(parser)
        args = parser.parse_args([PRINTABLE[kind], "--output-directory", str(out), "--no-artist-folder"])
        selected = [o for o in OUTPUTS if o.flag == PRINTABLE[kind]]
        existing = [p for p in build_song(song, args, selected) if p.name.endswith(suffix)]
    if not existing:
        raise HTTPException(500, "the PDF could not be made")
    return FileResponse(existing[0], media_type="application/pdf", filename=existing[0].name,
                        content_disposition_type="inline")


# ---- what the song page draws

BARS_PER_ROW = 4
MIN_LANES = 8


def row_view(song, row_bars: list[float], bar_number: int, lo: int, hi: int) -> dict:
    """One row of the piano roll: its bars, its letter lanes ``lo``..``hi`` in the
    row's key (scale view), and where it starts and ends."""
    from just_fantastic.outputs.piano_roll import _LETTERS, _scale_note
    start = row_bars[0]
    end = start + sum(song.beats_per_bar(b) for b in row_bars)
    k = song.key_at(start)
    lanes = []
    for lane in range(lo, hi + 1):
        degree, _ = _scale_note(k.tonic, k.scale, _LETTERS[lane % 7])
        lanes.append({"lane": lane, "letter": _LETTERS[lane % 7], "degree": degree})
    return {"start": start, "end": end, "bars": [{"start": b, "beats": song.beats_per_bar(b)} for b in row_bars],
            "barNumber": bar_number, "lo": lo, "hi": hi, "lanes": lanes, "key": {"tonic": k.tonic, "scale": k.scale}}


def beat_seconds(song):
    """A function from a beat of ``song`` to seconds, following its tempo changes."""
    tempos = sorted(song.tempos, key=lambda t: t.beat) or []

    def seconds(beat: float) -> float:
        t, last_beat, bpm = 0.0, 0.0, tempos[0].bpm if tempos else 120.0
        for change in tempos[1:]:
            if change.beat >= beat:
                break
            t += (change.beat - last_beat) * 60 / bpm
            last_beat, bpm = change.beat, change.bpm
        return t + (beat - last_beat) * 60 / bpm
    return seconds


def song_view(song) -> dict:
    """Everything the song page draws, worked out as the learn PDF does: rows of
    four bars, each with its letter lanes (scale view), the melody's notes with
    their lane, letter and scale degree, the chords with their names and roman
    numerals, sections, counting, and every note's time in seconds for playback."""
    from just_fantastic.outputs.palette import degree_of
    from just_fantastic.outputs.piano_roll import _diatonic_index, _flat_key, _spelled

    tempos = sorted(song.tempos, key=lambda t: t.beat) or []
    seconds = beat_seconds(song)

    melody = []
    for i, n in enumerate(sorted(song.melody, key=lambda n: (n.start, n.pitch))):
        k = song.key_at(n.start)
        name = _spelled(n, _flat_key(k.tonic))
        t = seconds(n.start)
        melody.append({"id": f"m{i}", "start": n.start, "duration": n.duration, "pitch": n.pitch, "name": name,
                       "lane": _diatonic_index(name, n.pitch), "degree": degree_of(n.pitch % 12, k.tonic, k.scale),
                       "t": t, "dur": seconds(n.start + n.duration) - t, "velocity": n.velocity})
    chords, unique = [], {}
    for i, c in enumerate(sorted(song.chords, key=lambda c: c.start)):
        k = song.key_at(c.start)
        degree = degree_of(c.triad_pcs[0], k.tonic, k.scale) if c.triad_pcs else None
        t = seconds(c.start)
        entry = {"id": f"c{i}", "start": c.start, "duration": c.duration, "name": c.name, "label": c.label,
                 "roman": c.roman_label, "pitches": list(c.pitches), "names": list(c.note_names), "degree": degree,
                 "t": t, "dur": seconds(c.start + c.duration) - t, "velocity": c.velocity}
        chords.append(entry)
        unique.setdefault(c.name or c.label, {k2: entry[k2] for k2 in ("name", "label", "roman", "pitches", "names",
                                                                      "degree")})
    bars = song.bar_starts()
    rows, prev = [], (35, 42)
    for r in range(0, len(bars), BARS_PER_ROW):
        row_bars = bars[r:r + BARS_PER_ROW]
        start = row_bars[0]
        end = start + sum(song.beats_per_bar(b) for b in row_bars)
        lanes = [m["lane"] for m in melody if m["start"] < end and m["start"] + m["duration"] > start]
        if lanes:
            lo, hi = min(lanes) - 1, max(lanes) + 1
            while hi - lo + 1 < MIN_LANES:
                if (hi - lo) % 2:
                    lo -= 1
                else:
                    hi += 1
            prev = (lo, hi)
        rows.append(row_view(song, row_bars, r + 1, *prev))
    bpms = sorted({round(t.bpm) for t in song.tempos})
    tempo = f"{bpms[0]} BPM" if len(bpms) == 1 else (f"{bpms[0]}–{bpms[-1]} BPM" if bpms else "")
    main = song.main_key()
    return {"title": song.display_title, "artist": song.artist, "tempo": tempo,
            "estimated": song.chords_estimated, "key": {"tonic": main.tonic, "scale": main.scale},
            "keys": [{"beat": k.beat, "tonic": k.tonic, "scale": k.scale} for k in song.keys],
            "sections": [{"beat": s.beat, "name": s.name} for s in song.sections],
            "tempos": [{"beat": t.beat, "bpm": t.bpm} for t in tempos] or [{"beat": 0, "bpm": 120.0}],
            "rows": rows, "melody": melody, "chords": chords, "uniqueChords": list(unique.values()),
            "length": seconds(song.end)}


@router.get("/song/accompany")
def song_accompany(path: str, style: str, request: Request, simple: bool = False, printed: bool = False) -> dict:
    """The song's chords played in an accompaniment style (``style`` is
    "<sheet>:<slug>", or "block" for block chords on every beat), as timed notes
    for the chords part, each with the id of the chord it belongs to (as the song
    page numbers them), so the chord blocks light up. ``printed`` gives them for
    the song as the Sections view prints it (repeats condensed)."""
    from just_fantastic import accompaniment as acc
    try:
        song = lib(request).load_song(path)
    except JustFantasticError as exc:
        _fail(exc)
    if printed:
        from just_fantastic.server.learn_api import printed_song
        song = printed_song(song, simple)
    elif simple:
        from just_fantastic.arrange import simplified
        song = simplified(song)
    try:
        chosen = None if style == "block" else acc.find_style(style)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    seconds = beat_seconds(song)
    events = []
    for start, length, pitch, velocity, i in acc.accompany_song(song, chosen):
        t = seconds(start)
        events.append({"time": t, "duration": max(0.03, seconds(start + length) - t), "pitch": pitch,
                       "velocity": velocity, "id": f"c{i}", "part": "chords"})
    return {"style": style, "events": events}


@router.get("/song/view")
def song_view_route(path: str, request: Request, simple: bool = False) -> dict:
    """The song page's whole-song roll; ``simple`` gives the simplified version
    (plain voice-led triads, an easy left hand)."""
    try:
        library = lib(request)
        song = library.load_song(path)
        if simple:
            from just_fantastic.arrange import simplified
            song = simplified(song)
        return {**song_view(song), "summary": library._public(library.song_summary(library.resolve(path))),
                "trail": library.trail(path)}
    except JustFantasticError as exc:
        _fail(exc)


@router.get("/print/index")
def print_index(path: str, request: Request):
    """A category's contents as a printable list (subcategories, then songs)."""
    library = lib(request)
    try:
        node = library.item(path)
    except JustFantasticError as exc:
        _fail(exc)
    if node["kind"] != "category":
        raise HTTPException(400, "only a category has an index")
    out = Path(tempfile.mkdtemp(prefix="just_fantastic_")) / "library_index.pdf"
    write_index_pdf(node, out)
    return FileResponse(out, media_type="application/pdf", filename=f"{node['name']}.pdf",
                        content_disposition_type="inline")


def write_index_pdf(node: dict, out: Path) -> None:
    """The category page as a PDF: the PDFs' header, then each subcategory and song."""
    from reportlab.lib.pagesizes import letter

    from just_fantastic.outputs.palette import INK, MUTED
    from just_fantastic.outputs.pdf import HEADER_MARGIN, NumberedCanvas, draw_page_header

    w, h = letter
    m = HEADER_MARGIN
    c = NumberedCanvas(str(out), pagesize=letter)
    c.setTitle(node["name"])

    def header() -> float:
        return draw_page_header(c, node["name"], "Song Library") - 18

    y = header()

    def need(space: float) -> None:
        nonlocal y
        if y - space < m:
            c.showPage()
            y = header()

    def duration(seconds: int) -> str:
        return f"{seconds // 60}:{seconds % 60:02d}"

    def walk(cat: dict, depth: int) -> None:
        nonlocal y
        for song in cat["songs"]:
            need(16)
            c.setFillColor(INK)
            c.setFont("Helvetica-Bold", 10.5)
            c.drawString(m + depth * 16, y, song["title"])
            c.setFont("Helvetica", 9)
            c.setFillColor(MUTED)
            detail = "   ·   ".join(x for x in (song["artist"], song["key"],
                                               f"{song['bpm']} BPM" if song["bpm"] else "",
                                               duration(song["seconds"])) if x)
            c.drawRightString(w - m, y, detail)
            y -= 16
        for sub in cat["categories"]:
            need(30)
            y -= 6
            c.setFillColor(INK)
            c.setFont("Helvetica-Bold", 12.5)
            c.drawString(m + depth * 16, y, sub["name"])
            c.setFont("Helvetica", 9)
            c.setFillColor(MUTED)
            c.drawRightString(w - m, y, f"{sub['songCount']} song{'s' if sub['songCount'] != 1 else ''}")
            y -= 18
            walk(sub, depth + 1)

    if not node["songs"] and not node["categories"]:
        c.setFont("Helvetica", 10)
        c.setFillColor(MUTED)
        c.drawString(m, y, "(empty)")
    walk(node, 0)
    c.save()
