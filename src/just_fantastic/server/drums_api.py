# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Data for the Drumming and Drum Styles sections and the drum grid: their pages
(the same as drumming.pdf and the drum style PDFs), every groove (drums.GROOVES, the Drum Styles sheets' too), the
notes a grid plays (worked out here, so the grid in the browser and the tests
agree), and printing a grid."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from fastapi import APIRouter, Body, HTTPException
from fastapi.responses import FileResponse

from just_fantastic import drumming
from just_fantastic import drums as d

router = APIRouter(prefix="/api")

DEFAULT_CHORDS = ["C", "Am", "F", "G"]  # a bar each, when a groove has no chords of its own


@router.get("/drumming")
def contents() -> dict:
    return drumming.contents()


@router.get("/drumming/page/{page_id}")
def page(page_id: str) -> dict:
    if page_id not in drumming.PAGE_BY_ID:
        raise HTTPException(404, f"no drumming page {page_id}")
    return drumming.page_data(page_id)


@router.get("/drum-styles")
def styles() -> dict:
    """The Drum Styles overview: a card per style sheet."""
    from just_fantastic import drum_styles
    return drum_styles.overview()


@router.get("/drum-styles/{sheet_id}")
def style_sheet(sheet_id: str) -> dict:
    from just_fantastic import drum_styles
    try:
        return drum_styles.sheet_contents(sheet_id)
    except KeyError as exc:
        raise HTTPException(404, f"no drum style {sheet_id}") from exc


@router.get("/drum-styles/{sheet_id}/page/{page_id}")
def style_page(sheet_id: str, page_id: str) -> dict:
    from just_fantastic import drum_styles
    try:
        return drum_styles.page_data(sheet_id, page_id)
    except KeyError as exc:
        raise HTTPException(404, f"no drum style page {sheet_id}/{page_id}") from exc


@router.get("/drums/kits")
def kits() -> dict:
    return {"kits": [{"program": p, "name": n} for p, n in d.KITS],
            "pieces": [{"note": n, "name": v[0], "short": v[1], "family": v[2]} for n, v in sorted(d.PIECES.items())]}


@router.get("/drums/grooves")
def grooves() -> dict:
    """Every groove by name (the workshop's "load a groove")."""
    all_ = d.load_all()
    return {"grooves": [{"id": g.id, "name": g.name, "bars": g.bars, "steps": g.steps}
                        for g in all_.values() if g.name and g.bars <= 16]}


@router.get("/drums/groove/{groove_id}")
def get_groove(groove_id: str) -> dict:
    try:
        return d.to_json(d.find(groove_id))
    except KeyError as exc:
        raise HTTPException(404, f"no groove {groove_id}") from exc


def backing_events(g: d.Groove, bpm: float, style: str, loops: int) -> list[dict]:
    """Chords under a groove in the chosen accompaniment style: the groove's own chords,
    or a bar each of C, Am, F, G. Times follow the groove (a ritardando slows them too)."""
    from just_fantastic.server.songwriting_api import backing
    beats = g.beats * g.bars
    own = g.chords or [(float(b * g.beats), float(g.beats), DEFAULT_CHORDS[b % 4]) for b in range(g.bars)]
    chords = [[start + loop * beats, length, sym] for loop in range(loops) for start, length, sym in own]
    events = backing({"chords": chords, "bpm": bpm, "style": style})["events"]
    if g.tempo_ramp:  # move each chord note to where its beat falls as the tempo eases
        per_beat = g.steps / g.beats
        sec = 60.0 / bpm
        for e in events:
            beat = e["time"] / sec
            loop = min(loops - 1, int(beat // beats))
            k = int(beat * per_beat)
            start = d._time_at(g, k, bpm, loop, loops)
            frac = beat * per_beat - k
            step = d.step_seconds(g, bpm) * d._tempo_factor_inv(g, k, loop, loops)
            e["time"] = start + frac * step
    for e in events:
        e["id"] = None
        e["velocity"] = max(1, e["velocity"] - 14)  # under the drums
    return [e for e in events if e["time"] < d.seconds(g, bpm) * loops + 0.01]


@router.post("/drums/events")
def drum_events(body: dict = Body(...)) -> dict:
    """The notes a grid plays: ``groove`` (as /drums/groove gives it, edited or not),
    with ``bpm``, ``swing``, ``offsets`` (note -> ms), ``humanize`` (off, light,
    medium, heavy), ``muted`` (notes), ``loops``, and ``backing`` (an accompaniment
    style, or omitted for drums alone)."""
    try:
        g = d.from_json(body.get("groove") or {})
    except (ValueError, TypeError, KeyError) as exc:
        raise HTTPException(400, f"can't read that grid: {exc}") from exc
    bpm = max(30.0, min(320.0, float(body.get("bpm") or g.bpm)))
    swing = body.get("swing")
    offsets = {int(k): max(-80.0, min(80.0, float(v))) for k, v in (body.get("offsets") or {}).items()}
    humanize = body.get("humanize", "off")
    if humanize not in ("off", "light", "medium", "heavy"):
        raise HTTPException(400, f"humanize is off, light, medium or heavy, not {humanize}")
    loops = max(1, min(64, int(body.get("loops", 1))))
    muted = {int(n) for n in body.get("muted") or []}
    events = d.events(g, bpm=bpm, swing=None if swing is None else max(50.0, min(80.0, float(swing))),
                      offsets=offsets, humanize=humanize, loops=loops, muted=muted)
    style = body.get("backing")
    if style:
        try:
            events += backing_events(g, bpm, style, loops)
        except HTTPException:
            raise
        events.sort(key=lambda e: e["time"])
    return {"events": events, "seconds": round(d.seconds(g, bpm), 4)}


@router.get("/drums/problems/{groove_id}")
def problems(groove_id: str) -> dict:
    """What one drummer couldn't play in a groove (the tests use the same check)."""
    try:
        return {"problems": d.playability(d.find(groove_id))}
    except KeyError as exc:
        raise HTTPException(404, f"no groove {groove_id}") from exc


def add_print_route(app, cache_dir: Path) -> None:
    @app.get("/api/print/drum-grid")
    def print_grid(state: str, title: str = ""):
        """A grid as it is on screen, as a PDF (``state``: the grid's JSON)."""
        try:
            g = d.from_json(json.loads(state))
        except (ValueError, TypeError, KeyError) as exc:
            raise HTTPException(400, f"can't read that grid: {exc}") from exc
        out_dir = cache_dir / "drum-grids"
        out_dir.mkdir(parents=True, exist_ok=True)
        path = Path(tempfile.mkstemp(suffix=".pdf", dir=out_dir)[1])
        drumming.write_grid_pdf(g, path, title=title[:80])
        return FileResponse(path, media_type="application/pdf", filename="drum-grid.pdf",
                            content_disposition_type="inline")
