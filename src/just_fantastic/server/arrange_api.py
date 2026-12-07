# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Data for the Arrangement section and the score roll: its pages (the same as
arrangement.pdf), each arrangement as the screen shows it (a Try this applied, the
workshop's instruments and octaves), the notes it plays (worked out here, so the
roll and the tests agree), and printing what's on screen.

What's on screen travels as a small spec: ``{"id", "try", "instruments", "octaves",
"muted", "bpm"}`` (arranging.Spec)."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from fastapi import APIRouter, Body, HTTPException
from fastapi.responses import FileResponse

from just_fantastic import arranging as ar
from just_fantastic import ensemble as en

router = APIRouter(prefix="/api")


def _spec(data: dict) -> ar.Spec:
    try:
        spec = ar.Spec.from_json(data or {})
        ar.resolve(spec)
    except KeyError as exc:
        raise HTTPException(404, f"no arrangement {exc}") from exc
    except (ValueError, TypeError) as exc:
        raise HTTPException(400, f"can't read that: {exc}") from exc
    return spec


@router.get("/arrangement")
def contents() -> dict:
    return ar.contents("arrangement")


@router.get("/orchestration")
def orchestration_contents() -> dict:
    return ar.contents("orchestration")


def _page(section: str, page_id: str) -> dict:
    try:
        data = ar.page_data(page_id, section)
    except KeyError as exc:
        raise HTTPException(404, f"no {section} page {page_id}") from exc
    if data["section"] != section:
        raise HTTPException(404, f"no {section} page {page_id}")
    return data


@router.get("/arrangement/page/{page_id}")
def page(page_id: str) -> dict:
    return _page("arrangement", page_id)


@router.get("/orchestration/page/{page_id}")
def orchestration_page(page_id: str) -> dict:
    return _page("orchestration", page_id)


@router.get("/arrangement/workshop")
def workshop() -> dict:
    """The workshop's tunes, bands and instruments."""
    return ar.workshop_choices("arrangement")


@router.get("/orchestration/workshop")
def orchestration_workshop() -> dict:
    """The orchestration workshop's pieces, ensembles and instruments."""
    return ar.workshop_choices("orchestration")


@router.post("/ensemble/arrangement")
def arrangement(body: dict = Body(...)) -> dict:
    """An arrangement as the screen shows it, with its parts' colors, the stage, and
    any notes out of range (``problems``) or outside the best range (``strained``)."""
    return ar.arrangement_json(_spec(body))


@router.post("/ensemble/events")
def events(body: dict = Body(...)) -> dict:
    """The notes an arrangement plays (the spec, plus ``loops``): ``tracks`` (program,
    pan and volume per part) and ``events``."""
    spec = _spec(body)
    loops = max(1, min(16, int(body.get("loops", 1))))
    return en.events(ar.resolve(spec), bpm=spec.bpm, muted=set(spec.muted), loops=loops)


def add_print_route(app, cache_dir: Path) -> None:
    @app.get("/api/print/ensemble")
    def print_ensemble(spec: str, title: str = ""):
        """What's on screen (an example or the workshop) as a PDF (``spec``: JSON)."""
        try:
            s = _spec(json.loads(spec))
        except json.JSONDecodeError as exc:
            raise HTTPException(400, f"can't read that: {exc}") from exc
        out_dir = cache_dir / "ensembles"
        out_dir.mkdir(parents=True, exist_ok=True)
        path = Path(tempfile.mkstemp(suffix=".pdf", dir=out_dir)[1])
        ar.write_spec_pdf(s, path, title=title[:80])
        return FileResponse(path, media_type="application/pdf", filename="arrangement.pdf",
                            content_disposition_type="inline")
