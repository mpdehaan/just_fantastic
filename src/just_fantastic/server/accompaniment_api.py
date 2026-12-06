# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Data for the Accompaniment section: every accompaniment sheet (the same
Sheets and Styles that draw accompaniment*.pdf), so the app can draw each page
like the PDF and play it."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from just_fantastic import accompaniment as acc

router = APIRouter(prefix="/api/accompaniment")

# The organ sheet's page about the instrument (as accompaniment_organ.instrument_page prints it).
def sheet_key(name: str) -> str:
    """The sheet's address in the app: 'basics' for accompaniment.pdf, else 'blues-and-boogie'."""
    return name.replace("_", "-") if name else "basics"


def pdf_name(name: str) -> str:
    """Its study PDF, as /api/print/study/<pdf> serves it."""
    return ("accompaniment-" + name.replace("_", "-")).rstrip("-")


def tab_name(name: str, sheet: acc.Sheet) -> str:
    return "Basics" if not name else sheet.label


def style_data(style: acc.Style, page: int) -> dict:
    return {
        "name": style.name, "slug": acc.slug(style).replace("_", "-"), "summary": style.summary,
        "description": style.description, "hear": style.hear, "tips": style.tips, "onOrgan": style.on_organ,
        "hits": [{"hand": h.hand, "start": h.start, "length": h.length, "pitches": list(h.pitches)} for h in style.hits],
        "chordMarks": [[b, name] for b, name in style.chord_marks()], "beats": style.beats, "split": style.split,
        "swing": style.swing, "meter": style.meter, "bpm": style.bpm, "length": style.length,
        "say": [[b, w] for b, w in style.say], "swell": [[b, v] for b, v in style.swell],
        "swellLabel": style.swell_label, "spell": {str(k): v for k, v in style.spell.items()},
        "hands": style.hands(), "lanes": [[hand, p] for hand, p in acc.lanes_of(style)], "page": page,
    }


def _find(key: str) -> tuple[str, acc.Sheet]:
    for name in acc.available_sheets():
        if sheet_key(name) == key:
            return name, acc.load_sheet(name)
    raise HTTPException(404, f"no accompaniment sheet {key}")


@router.get("")
def sheets() -> dict:
    """Every accompaniment sheet, in order, for the tabs."""
    out = []
    for name in acc.available_sheets():
        sheet = acc.load_sheet(name)
        out.append({"key": sheet_key(name), "tab": tab_name(name, sheet), "title": sheet.title,
                    "styles": len(sheet.styles)})
    return {"sheets": out}


def _chord_text(text: str, chord: dict) -> str:
    """A sheet's words about its C major chord, said about the chosen chord."""
    import re
    if chord["symbol"] == "C":
        return text
    tones = chord["tones"]
    text = text.replace("(C E G)", f"({tones['1']} {tones['3']} {tones['5']})")
    text = re.sub(r"\bC major\b", chord["name"], text)
    return re.sub(r"\bon C\b", f"on {chord['symbol']}", text)


@router.get("/styles")
def all_styles() -> dict:
    """Every style of every sheet, grouped by sheet, for the song page's
    accompaniment picker ("<sheet>:<slug>" is what /api/library/song/accompany takes)."""
    out = []
    for name in acc.available_sheets():
        sheet = acc.load_sheet(name)
        key = sheet_key(name)
        out.append({"key": key, "tab": tab_name(name, sheet), "styles": [
            {"id": f"{key}:{acc.slug(s).replace('_', '-')}", "name": s.name, "summary": s.summary}
            for s in sheet.styles]})
    return {"sheets": out}


@router.get("/{key}")
def sheet(key: str, chord: str = "C") -> dict:
    """One sheet: its contents page and every style, each with its page in the PDF.
    ``chord`` (C, Dm, Bb, F#m ...: the 12 roots, major or minor) moves every style
    to that chord (accompaniment.fit_to_chord); the PDFs stay in C."""
    try:
        pc, quality = acc.parse_chord_name(chord)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    name, sheet = _find(key)
    first = 2 + len(sheet.extra_pages)
    total = first - 1 + len(sheet.styles)
    info = acc.chord_display(pc, quality)
    styles = []
    for i, s in enumerate(sheet.styles):
        fitted = acc.fit_to_chord(s, pc, quality)
        styles.append({**style_data(fitted, first + i), "home": acc.home_quality(s)})
    data = {"key": key, "tab": tab_name(name, sheet), "title": sheet.title, "label": sheet.label,
            "heading": _chord_text(sheet.heading, info), "intro": _chord_text(sheet.intro, info), "pdf": pdf_name(name),
            "total": total, "chord": info, "styles": styles, "instrument": None}
    if name == "organ":
        from just_fantastic import accompaniment_organ as organ
        data["instrument"] = {
            "page": 2, "title": "The Organ", "heading": "How the organ is different",
            "sections": [{"title": t, "text": x} for t, x in organ.ORGAN_LEFT],
            "drawbarsText": organ.ORGAN_DRAWBARS, "speakerText": organ.ORGAN_SPEAKER,
            "feet": organ.DRAWBAR_FEET, "drawbarColors": organ.DRAWBAR_COLORS,
            "registrations": [{"setting": s, "text": t} for s, t in organ.REGISTRATIONS],
        }
    return data
