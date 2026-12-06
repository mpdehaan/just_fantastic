# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Data for the Circle of 5ths pages, computed with the same helpers that draw
circle.pdf, circle_poster.pdf, circle_chords.pdf and circle_progressions.pdf."""

from __future__ import annotations

from fastapi import APIRouter

from just_fantastic import circle_of_fifths as cf
from just_fantastic.server.study_api import hexcolor, scale_block
from just_fantastic.study import scale_chords
from just_fantastic.theory import spell, tonic_pitch_class

router = APIRouter(prefix="/api")

# where each of a key's chords sits in its page's grid: (scale degree index, row, column), as key_page draws them
KEY_LAYOUT = [(3, 0, 0), (0, 0, 1), (4, 0, 2), (6, 0, 3), (1, 1, 0), (5, 1, 1), (2, 1, 2)]


def _wedges() -> list[dict]:
    out = []
    for i, (major, minor, n) in enumerate(cf.CIRCLE):
        out.append({
            "i": i, "major": major, "minor": minor, "sharps": n,
            "majorName": f"{major}/{cf.OTHER_NAME[major]}" if i == cf.BOTTOM else major,
            "minorName": f"{minor}m/{cf.OTHER_NAME[minor]}m" if i == cf.BOTTOM else f"{minor}m",
            "signature": cf.signature(n), "short": cf.short_signature(n) or "0",
            "outer": hexcolor(cf.key_color(n, 1.0)), "inner": hexcolor(cf.key_color(n, 0.6)),
            "majorChord": cf._chord_notes(major, False)[0], "minorChord": cf._chord_notes(minor, True)[0],
        })
    return out


def _chord_cell(entry, degree: int, row: int, col: int) -> dict:
    return {"name": entry.label, "roman": entry.roman_label or entry.roman, "pitches": entry.pitches,
            "names": entry.note_names, "degree": degree + 1, "row": row, "col": col}


def _key_page(i: int) -> dict:
    """What key_page draws for circle position ``i``."""
    from just_fantastic.outputs.chord_chart import _keyboard_range
    major, minor, n = cf.CIRCLE[i]
    left, right = cf.CIRCLE[(i - 1) % 12][0], cf.CIRCLE[(i + 1) % 12][0]
    chords = scale_chords(major, "major")
    lo, hi = _keyboard_range(chords)
    return {
        "i": i, "key": major,
        "title": f"{major} Major" + (f" / {cf.OTHER_NAME[major]} Major" if i == cf.BOTTOM else ""),
        "caption": f"{cf.signature(n).capitalize()}. Relative minor: {minor}m. "
                   "Its six main chords sit together on the circle (highlighted).",
        "block": [[p, ring] for p, ring in sorted(cf._block(i))],
        "scale": scale_block(major, "major", f"{major} major scale"),
        "next": [f"Next clockwise: {right} major, which adds {cf._new_note(major, right)}.",
                 f"Next counter-clockwise: {left} major, which adds {cf._new_note(major, left)}."],
        "chords": [_chord_cell(chords[d], d, row, col) for d, row, col in KEY_LAYOUT],
        "lo": lo, "hi": hi, "printPage": i + 2,
    }


def _wheel() -> dict:
    """circle_chords.pdf: the twelve major chords, then the twelve minor chords."""
    major, minor = [], []
    for i, (root, rel, n) in enumerate(cf.CIRCLE):
        pitches, names = cf._chord_notes(root, False)
        major.append({"i": i, "name": f"{root}/{cf.OTHER_NAME[root]}" if i == cf.BOTTOM else root,
                      "pitches": pitches, "names": names, "color": hexcolor(cf.key_color(n, 1.0)),
                      "note": cf.short_signature(n)})
        pitches, names = cf._chord_notes(rel, True)
        minor.append({"i": i, "name": f"{rel}m/{cf.OTHER_NAME[rel]}m" if i == cf.BOTTOM else f"{rel}m",
                      "pitches": pitches, "names": names, "color": hexcolor(cf.key_color(n, 1.0)),
                      "note": f"relative of {root}"})
    return {"major": {"title": "Major Chords on the Circle", "ring": 0, "chords": major, "printPage": 1},
            "minor": {"title": "Minor Chords on the Circle", "ring": 1, "chords": minor, "printPage": 2}}


def _progression(prog, key: str) -> dict:
    """What progression_page draws: the chords, their places on the circle, and
    each chord voiced as close as possible to the one before (stay or move)."""
    from just_fantastic.arrange import _movement, _voicings
    name, romans, steps, about = prog
    chords = [cf._progression_chord(key, s) for s in steps]
    previous, out = None, []
    for (cname, pcs, minor), roman in zip(chords, romans):
        options = _voicings(pcs)
        if previous is None:  # start in root position, near middle C
            v = min((o for o in options if o[0] % 12 == pcs[0]), key=lambda o: abs(sum(o) / 3 - 62))
        else:
            v = min(options, key=lambda o: (_movement(o, previous), abs(sum(o) / 3 - 62)))
        root = cname.rstrip("m")
        names = []
        for p in v:  # spell each note from the chord's own letters
            for letter_step, semis in ((0, 0), (2, 3), (2, 4), (4, 7)):
                if (p - (60 + tonic_pitch_class(root))) % 12 == semis:
                    names.append(spell(root, letter_step, semis))
                    break
        stay = set(previous or []) & set(v)
        pos, ring = cf._circle_position(pcs[0], minor)
        out.append({"name": cname, "roman": roman, "pitches": v, "names": names, "position": [pos, ring],
                    "stay": [p for p in v if previous is None or p in stay]})
        previous = v
    lo = 12 * (min(min(c["pitches"]) for c in out) // 12)
    hi = max(lo + 23, 12 * (max(max(c["pitches"]) for c in out) // 12) + 11)
    return {"chords": out, "lo": lo, "hi": hi}


def _progressions() -> list[dict]:
    out = []
    for n, prog in enumerate(cf.PROGRESSIONS):
        name, romans, _, about = prog
        out.append({"id": "-".join(r.lower() for r in romans), "name": name, "romans": romans, "about": about,
                    "keys": {key: {**_progression(prog, key), "printPage": n * len(cf.PROGRESSION_KEYS) + k + 1}
                             for k, key in enumerate(cf.PROGRESSION_KEYS)}})
    return out


@router.get("/circle")
def get_circle() -> dict:
    from just_fantastic.outputs.chord_changes import MOVE, STAY
    return {
        "wedges": _wedges(),
        "bottom": cf.BOTTOM,
        "legend": [{"color": hexcolor(cf.key_color(3)), "text": "sharp keys"},
                   {"color": hexcolor(cf.key_color(-3)), "text": "flat keys"},
                   {"color": hexcolor(cf.key_color(0)), "text": "no sharps or flats"}],
        "keys": [_key_page(i) for i in range(12)],
        "poster": [{"i": i, "signature": cf.signature(n) if n else "",
                    "scale": scale_block(major, "major", f"{major} major")}
                   for i, (major, _, n) in enumerate(cf.CIRCLE)],
        "wheel": _wheel(),
        "progressionKeys": cf.PROGRESSION_KEYS,
        "progressions": _progressions(),
        "stay": hexcolor(STAY), "move": hexcolor(MOVE),
    }
