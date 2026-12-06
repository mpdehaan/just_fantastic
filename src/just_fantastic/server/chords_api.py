# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Data for the Chords section: the pages of chords.pdf (study.chords_page),
three per key going up from C: the major key, the natural minor, the harmonic
minor, each with its scale and the seven chords built on it."""

from __future__ import annotations

from fastapi import APIRouter

from just_fantastic.outputs.chord_chart import _keyboard_range
from just_fantastic.server.study_api import scale_block

router = APIRouter(prefix="/api")


@router.get("/chords")
def get_chords() -> dict:
    from just_fantastic.study import CHORD_PAGES, MAJOR_KEYS, MINOR_KEYS, scale_chords
    pages = []
    for major, minor in zip(MAJOR_KEYS, MINOR_KEYS):
        for scale, heading, scale_name, caption in CHORD_PAGES:
            tonic = major if scale == "major" else minor
            chords = scale_chords(tonic, scale)
            lo, hi = _keyboard_range(chords)
            pages.append({
                "id": f"{tonic.lower().replace('#', 'sharp')}-{scale.replace(' ', '-')}",
                "key": major, "tonic": tonic, "scale": scale, "title": f"{tonic} {heading}", "caption": caption,
                "scaleBlock": scale_block(tonic, scale, f"{tonic} {scale_name} scale"),
                "lo": lo, "hi": hi,
                "chords": [{"name": e.label, "roman": e.roman_label, "notes": e.note_names, "pitches": e.pitches,
                            "degree": i + 1} for i, e in enumerate(chords)],
            })
    for n, page in enumerate(pages, start=1):
        page["printPage"] = n  # its page in chords.pdf
    return {"title": "Chords", "pdf": "chords", "pages": pages}
