# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Data for the Songwriting section: its pages (the same as songwriting.pdf),
the examples to play, and the hook labs' operations (songwriting_labs), so the
music of every lab is worked out in one place."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from fastapi import APIRouter, Body, HTTPException
from fastapi.responses import FileResponse

from just_fantastic import songwriting as sw
from just_fantastic import songwriting_labs as labs

router = APIRouter(prefix="/api/songwriting")


@router.get("")
def contents() -> dict:
    return sw.contents()


@router.get("/page/{page_id}")
def page(page_id: str) -> dict:
    if page_id not in sw.PAGE_BY_ID:
        raise HTTPException(404, f"no songwriting page {page_id}")
    return sw.page_data(page_id)


@router.get("/demo/{demo_id}")
def demo(demo_id: str) -> dict:
    try:
        return sw.demo_data(demo_id)
    except KeyError as exc:
        raise HTTPException(404, f"no example {demo_id}") from exc


@router.get("/demo/{demo_id}/events")
def demo_events(demo_id: str, style: str = "written") -> dict:
    try:
        return sw.demo_events(demo_id, style)
    except KeyError as exc:
        raise HTTPException(404, f"no example {demo_id}") from exc
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@router.post("/backing")
def backing(body: dict = Body(...)) -> dict:
    """Chords to play under a lab's melody: ``chords`` as [start beat, length, symbol],
    ``bpm``, and ``style`` (written: held; block; or an accompaniment style)."""
    from just_fantastic import accompaniment as acc
    from just_fantastic.model import Chord, Song
    sec = 60.0 / float(body.get("bpm", 96))
    style = body.get("style", "written")
    chords = []
    for start, length, symbol in body.get("chords", []):
        pitches, triad = sw.chord_notes(symbol)
        chords.append(Chord(start=float(start), duration=float(length), pitches=pitches, triad_pcs=triad, name=symbol))
    events = []
    if style == "written":
        for i, ch in enumerate(chords):
            for p in ch.pitches:
                events.append({"time": ch.start * sec, "duration": ch.duration * sec * 0.98, "pitch": p, "velocity": 58,
                               "id": f"c{i}", "part": "chords"})
    else:
        try:
            style_obj = None if style == "block" else acc.find_style(style)
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        for t, length, p, vel, i in acc.accompany_song(Song(chords=chords), style_obj):
            events.append({"time": t * sec, "duration": length * sec, "pitch": p, "velocity": vel - 4,
                           "id": f"c{i}", "part": "chords"})
    return {"events": events}


# ---------------------------------------------------------------- motif and operations

def _row_in(body: dict) -> dict:
    row = body.get("row")
    if not row or "notes" not in row:
        raise HTTPException(400, "no row given")
    return {"label": row.get("label", ""), "op": row.get("op", ""), "length": float(row.get("length", 4)),
            "chords": [[float(b), r] for b, r in row.get("chords", [[0, "I"]])],
            "notes": [{k: v for k, v in n.items() if k in ("s", "a", "t", "d", "sk", "home", "early", "syl")}
                      for n in row["notes"]]}


@router.get("/motif/start")
def motif_start(tonic: int = 0) -> dict:
    return {"row": labs.with_pitches(sw.MOTIF_START, tonic), "ops": list(labs.MOTIF_OPS)}


@router.post("/motif")
def motif(body: dict = Body(...)) -> dict:
    op = body.get("op")
    if op not in labs.MOTIF_OPS:
        raise HTTPException(400, f"no operation {op}")
    return {"row": labs.with_pitches(labs.MOTIF_OPS[op](_row_in(body)), int(body.get("tonic", 0)))}


@router.post("/motif/recipe")
def motif_recipe(body: dict = Body(...)) -> dict:
    try:
        rows = labs.motif_recipe(_row_in(body), body.get("name", ""))
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return {"rows": [labs.with_pitches(r, int(body.get("tonic", 0))) for r in rows]}


@router.post("/pitches")
def pitches(body: dict = Body(...)) -> dict:
    """A row the student edited, with its pitches worked out."""
    return {"row": labs.with_pitches(_row_in(body), int(body.get("tonic", 0)))}


# ---------------------------------------------------------------- skeleton, then decoration

@router.get("/skeleton")
def skeletons(tonic: int = 0) -> dict:
    return {"skeletons": [{"id": k, "label": v[0]} for k, v in labs.SKELETONS.items()],
            "decorations": list(labs.DECORATIONS), "start": sw.SKELETON_START,
            "row": labs.with_pitches(labs.skeleton(sw.SKELETON_START), tonic)}


@router.get("/skeleton/{name}")
def skeleton(name: str, tonic: int = 0) -> dict:
    if name not in labs.SKELETONS:
        raise HTTPException(404, f"no skeleton {name}")
    return {"row": labs.with_pitches(labs.skeleton(name), tonic)}


@router.post("/skeleton/decorate")
def decorate(body: dict = Body(...)) -> dict:
    op = body.get("op")
    if op not in labs.DECORATIONS:
        raise HTTPException(400, f"no decoration {op}")
    return {"row": labs.with_pitches(labs.DECORATIONS[op](_row_in(body)), int(body.get("tonic", 0)))}


@router.post("/skeleton/strip")
def strip(body: dict = Body(...)) -> dict:
    return {"row": labs.with_pitches(labs.skeleton_only(_row_in(body)), int(body.get("tonic", 0)))}


# ---------------------------------------------------------------- expectation

def _tune(body: dict) -> tuple[list[int], int, str, int, int]:
    tonic = int(body.get("tonic", 0)) % 12
    lo = int(body.get("lo", 60 + tonic))
    hi = int(body.get("hi", lo + 16))
    return [int(p) for p in body.get("tune", [])], tonic, body.get("mode", "major"), lo, hi


@router.post("/expectation")
def expectation(body: dict = Body(...)) -> dict:
    tune, tonic, mode, lo, hi = _tune(body)
    cands = labs.expectation(tune, tonic, mode, lo, hi)
    return {"candidates": [{k: round(v, 5) if isinstance(v, float) else v for k, v in x.items()} for x in cands],
            "bits": [round(b, 2) for b in labs.tune_bits(tune, tonic, mode, lo, hi)], "hint": labs.leap_hint(tune),
            "lo": lo, "hi": hi}


@router.post("/expectation/break")
def expectation_break(body: dict = Body(...)) -> dict:
    tune, tonic, mode, lo, hi = _tune(body)
    try:
        return labs.break_one(tune, body.get("kind", "near"), tonic, mode, lo, hi)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


# ---------------------------------------------------------------- stock figures

@router.get("/figures")
def figures(tonic: int = 0) -> dict:
    return {"figures": labs.FIGURES, "start": labs.BLUES_START, "bars": labs.BLUES}


@router.post("/figures/melody")
def figures_melody(body: dict = Body(...)) -> dict:
    tonic = int(body.get("tonic", 0))
    slots = (list(body.get("slots", [])) + [None] * 6)[:6]
    for s in slots:
        if s and s not in labs.FIGURE_BY_ID:
            raise HTTPException(400, f"no figure {s}")
    chords = labs.blues_chords(bool(body.get("turnaround", False)))
    return {"notes": labs.blues_melody(slots, bool(body.get("flatThree", True)), tonic),
            "chords": [[b, labs.chord_symbol(r, tonic)] for b, r in chords]}


# ---------------------------------------------------------------- words first

@router.post("/words/syllables")
def words_syllables(body: dict = Body(...)) -> dict:
    return {"syllables": labs.syllables(str(body.get("text", ""))[:80])}


@router.post("/words/set")
def words_set(body: dict = Body(...)) -> dict:
    sylls = [{"text": str(s.get("text", "")), "stress": bool(s.get("stress"))} for s in body.get("syllables", [])][:24]
    push = body.get("push")
    r = labs.set_words(sylls, body.get("pace", "auto"), bool(body.get("sixteenths", False)),
                       int(push) if push is not None else None, int(body.get("goal", 1)), body.get("approach", "down"),
                       int(body.get("bpm", 96)))
    tonic = int(body.get("tonic", 0))
    for n in r["notes"]:
        n["pitch"] = labs.pitch(n, tonic)
        n["degree"] = labs.degree(n)
    return r


# ---------------------------------------------------------------- the chorus workshop

WORKSHOP_ROMANS = sw.WORKSHOP_ROMANS
workshop_start = sw.workshop_start


@router.get("/workshop")
def workshop(tonic: int = 0) -> dict:
    return {"sections": workshop_start(), "order": ["verse", "chorus", "verse", "chorus"], "romans": WORKSHOP_ROMANS,
            "bpm": 132, "names": {r: labs.chord_symbol(r, tonic) for r in WORKSHOP_ROMANS}}


@router.post("/workshop/readouts")
def workshop_readouts(body: dict = Body(...)) -> dict:
    tonic = int(body.get("tonic", 0))
    sections = {}
    for name, sec in body.get("sections", {}).items():
        sections[name] = [{"pitch": labs.pitch(n, tonic), "t": float(n["t"]), "d": float(n["d"])} for n in sec.get("notes", [])]
    return {"readouts": labs.readouts(sections, list(body.get("order", [])), float(body.get("bpm", 132)))}


# ---------------------------------------------------------------- printing what a lab built

def add_print_route(app, cache_dir: Path) -> None:
    @app.get("/api/print/songwriting-lab")
    def print_lab(state: str):
        """The lab's page with the rows the student built (``state``: JSON of
        {page, rows: [{label, notes: [{pitch, t, d, syl?}], chordNames, length}]})."""
        try:
            data = json.loads(state)
            page_id = data["page"]
            rows = data["rows"][:16]
        except (ValueError, KeyError, TypeError) as exc:
            raise HTTPException(400, "unreadable lab") from exc
        if page_id not in sw.PAGE_BY_ID:
            raise HTTPException(404, f"no songwriting page {page_id}")
        out = Path(tempfile.mkdtemp(dir=cache_dir if cache_dir.is_dir() else None)) / f"{page_id}.pdf"
        sw.write_lab_pdf(page_id, rows, out)
        return FileResponse(out, media_type="application/pdf", filename=f"{page_id}.pdf", content_disposition_type="inline")
