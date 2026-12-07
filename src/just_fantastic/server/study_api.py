# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Data for the study pages (computed by the same code that draws the PDFs),
and the study PDFs themselves for printing."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from just_fantastic.outputs import palette
from just_fantastic.theory import scale_steps, spell, tonic_pitch_class

router = APIRouter(prefix="/api")
_BLACK = (1, 3, 6, 8, 10)


def hexcolor(c) -> str:
    return "#{:02x}{:02x}{:02x}".format(round(c.red * 255), round(c.green * 255), round(c.blue * 255))


@router.get("/palette")
def get_palette() -> dict:
    """The PDF colors, so the screen matches the paper."""
    return {"degrees": {str(d): hexcolor(c) for d, c in palette.DEGREE_COLORS.items()},
            "lightTextOn": sorted(palette.LIGHT_TEXT_ON), "chromatic": hexcolor(palette.CHROMATIC),
            "ink": hexcolor(palette.INK), "muted": hexcolor(palette.MUTED)}


def scale_block(tonic: str, scale: str, label: str, note: str = "", compare_with: str | None = None) -> dict:
    """One labelled one-octave scale keyboard, as on scales.pdf: each note's
    pitch, spelling, degree number (b3, #4 when ``compare_with`` differs) and
    whether it differs."""
    steps = scale_steps(scale)
    base = scale_steps(compare_with) if compare_with else steps
    t = 60 + tonic_pitch_class(tonic)
    lo, hi = t, t + 11
    while lo % 12 in _BLACK:
        lo -= 1
    while hi % 12 in _BLACK:
        hi += 1
    keys, changed = [], []
    for d, st in enumerate(steps, start=1):
        shift = st - base[d - 1]
        number = ("b" * -shift if shift < 0 else "#" * shift) + str(d)
        name = spell(tonic, d - 1, st)
        keys.append({"pitch": t + st, "name": name, "degree": d, "number": number, "flag": bool(shift)})
        if shift:
            changed.append(f"{name} ({number})")
    differs = None
    if compare_with:
        differs = (f"differs from {tonic} major: " + ", ".join(changed)) if changed else f"the same notes as {tonic} major"
    return {"label": label, "note": note, "tonic": tonic, "scale": scale, "lo": lo, "hi": hi,
            "visible": [t, t + 11], "keys": keys, "differs": differs, "flagged": bool(changed)}


@router.get("/scales")
def get_scales() -> dict:
    """The pages of scales.pdf: the major, natural minor and harmonic minor
    scales in every key, then the seven modes on each note."""
    from just_fantastic.study import ENHARMONIC, MAJOR_KEYS, MINOR_KEYS, MODE_NOTES, MODES, simplest_tonic
    pages = [
        {"id": "major", "title": "Major Scales", "caption": "Every major scale, going up the keyboard from C. "
         "Colors and numbers are the scale degrees.",
         "blocks": [scale_block(t, "major", f"{t} major") for t in MAJOR_KEYS]},
        {"id": "minor", "title": "Minor Scales", "caption": "Every natural minor scale, going up the keyboard from C.",
         "blocks": [scale_block(t, "minor", f"{t} minor") for t in MINOR_KEYS]},
        {"id": "harmonic-minor", "title": "Harmonic Minor Scales",
         "caption": "Every harmonic minor scale: the natural minor with its 7th raised a half step.",
         "blocks": [scale_block(t, "harmonic minor", f"{t} harmonic minor") for t in MINOR_KEYS]},
    ]
    for tonic in MAJOR_KEYS:
        names = f"{tonic} / {ENHARMONIC[tonic]}" if tonic in ENHARMONIC else tonic
        blocks = []
        for mode in MODES:
            t = simplest_tonic(tonic, mode)
            blocks.append(scale_block(t, mode, f"{t} {mode}", MODE_NOTES[mode], compare_with="major"))
        pages.append({"id": f"modes-{tonic.lower().replace('#', 'sharp')}", "title": f"Modes in {names}",
                      "group": "Modes", "caption": f"The seven modes starting on {names}. Notes marked b or # "
                      "(red dots) differ from the major scale on the same note.", "blocks": blocks})
    for n, page in enumerate(pages, start=1):
        page["printPage"] = n  # its page in scales.pdf
    return {"title": "Scales", "pdf": "scales", "pages": pages}


# ---- printing: the study PDFs, made once and kept until the code changes

STUDY_PDFS = {"scales": "scales", "chords": "chords", "circle": "circle", "circle-poster": "circle-poster",
              "circle-chords": "circle-chords", "circle-progressions": "circle-progressions",
              "songwriting": "songwriting", "drumming": "drumming",
              "arrangement": "arrangement", "orchestration": "orchestration"}


def study_pdf(name: str, out_dir: Path) -> Path:
    """The study sheet ``name`` as a PDF (as `python -m just_fantastic.study` makes it)."""
    from just_fantastic import accompaniment, study
    sheets = dict(STUDY_PDFS)
    from just_fantastic import drum_styles
    sheets["drum-styles"] = "drum-styles"
    for sh in drum_styles.sheets():
        sheets[drum_styles.pdf_name(sh)] = drum_styles.pdf_name(sh)
    for sheet in accompaniment.available_sheets():
        key = ("accompaniment-" + sheet.replace("_", "-")).rstrip("-")
        sheets[key] = key
    if name not in sheets:
        raise HTTPException(404, f"no study sheet {name}")
    out = out_dir / f"{name}.pdf"
    if not out.is_file():
        out_dir.mkdir(parents=True, exist_ok=True)
        import os
        os.environ["WAV"] = "0"  # printing needs no audio examples
        study.main([sheets[name], "--output", str(out)])
    return out


def add_print_route(app, cache_dir: Path) -> None:
    @app.get("/api/print/study/{name}")
    def print_study(name: str):
        return FileResponse(study_pdf(name, cache_dir / "study"), media_type="application/pdf",
                            filename=f"{name}.pdf", content_disposition_type="inline")
