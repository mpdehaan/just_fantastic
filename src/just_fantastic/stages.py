# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Where the players sit: seating charts for an orchestra (violins together, or
first and second violins left and right), a string quartet, a rock band, a horn
section and a big band, as seen from the audience. Each seat says which parts
sit there; a part sounds from its seat (its pan follows the seat's left-right
place).

Sources: notes/arrangement/orchestra-seating-and-families.md (the string layouts and
the big band block are sourced there; the rows of the winds and the rock band stage
are common practice, drawn as plain diagrams; so is the band's concert formation, which
notes/arrangement/marching-band.md says was modelled on the orchestra's).
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Seat:
    label: str
    x: float  # 0 the audience's left, 1 the right
    y: float  # 0 the front of the stage, 1 the back
    match: tuple[str, ...]  # part names or instrument ids that sit here
    family: str
    w: float = 0.12  # the seat's drawn width (a section is wider than a player)


def _s(label, x, y, match, family, w=0.12):
    return Seat(label, x, y, tuple(match), family, w)


_WINDS_AND_BRASS = [
    _s("Piccolo", 0.28, 0.47, ["piccolo", "Piccolo"], "woodwinds", 0.07),
    _s("Flutes", 0.41, 0.47, ["flute", "Flute", "Flutes"], "woodwinds", 0.09),
    _s("Oboes", 0.53, 0.47, ["oboe", "Oboe", "Oboes"], "woodwinds", 0.09),
    _s("English horn", 0.69, 0.47, ["english-horn", "English horn"], "woodwinds", 0.08),
    _s("Clarinets", 0.39, 0.59, ["clarinet", "Clarinet", "Clarinets"], "woodwinds", 0.09),
    _s("Bassoons", 0.565, 0.59, ["bassoon", "Bassoon", "Bassoons"], "woodwinds", 0.09),
    _s("Horns", 0.22, 0.62, ["horn", "Horn", "Horns"], "brass", 0.12),
    _s("Trumpets", 0.42, 0.75, ["trumpet", "Trumpet", "Trumpets"], "brass", 0.1),
    _s("Trombones", 0.58, 0.75, ["trombone", "Trombone", "Trombones"], "brass", 0.1),
    _s("Tuba", 0.72, 0.75, ["tuba", "Tuba"], "brass", 0.07),
    _s("Timpani", 0.5, 0.9, ["timpani", "Timpani"], "percussion", 0.12),
    _s("Percussion", 0.72, 0.9, ["glockenspiel", "xylophone", "bells", "Percussion"], "percussion", 0.12),
    _s("Harp", 0.07, 0.42, ["harp", "Harp"], "strings", 0.07),
    _s("Celesta", 0.07, 0.56, ["celesta", "piano", "Celesta", "Piano"], "keyboards", 0.07),
]

LAYOUTS: dict[str, tuple[str, list[Seat]]] = {
    "orchestra": ("Orchestra, violins together", [
        _s("Violins I", 0.2, 0.12, ["violin1", "Violins I", "violin", "Violin", "strings", "Strings"], "strings", 0.2),
        _s("Violins II", 0.38, 0.27, ["violin2", "Violins II"], "strings", 0.15),
        _s("Violas", 0.62, 0.27, ["viola", "violas", "Violas", "Viola"], "strings", 0.15),
        _s("Cellos", 0.8, 0.12, ["cello", "cellos", "Cellos", "Cello", "pizz"], "strings", 0.2),
        _s("Basses", 0.9, 0.34, ["bass", "basses", "Basses", "Double bass"], "strings", 0.12),
        *_WINDS_AND_BRASS]),
    "orchestra-divided": ("Orchestra, violins left and right", [
        _s("Violins I", 0.18, 0.12, ["violin1", "Violins I", "violin", "Violin", "strings", "Strings"], "strings", 0.2),
        _s("Cellos", 0.4, 0.22, ["cello", "cellos", "Cellos", "Cello", "pizz"], "strings", 0.15),
        _s("Violas", 0.6, 0.22, ["viola", "violas", "Violas", "Viola"], "strings", 0.15),
        _s("Violins II", 0.82, 0.12, ["violin2", "Violins II"], "strings", 0.2),
        _s("Basses", 0.3, 0.36, ["bass", "basses", "Basses", "Double bass"], "strings", 0.12),
        *_WINDS_AND_BRASS]),
    "quartet": ("String quartet", [
        _s("Violin I", 0.2, 0.3, ["violin1", "Violin I", "Violins I", "violin", "Violin"], "strings", 0.14),
        _s("Violin II", 0.4, 0.45, ["violin2", "Violin II", "Violins II"], "strings", 0.14),
        _s("Viola", 0.6, 0.45, ["viola", "Viola", "Violas"], "strings", 0.14),
        _s("Cello", 0.8, 0.3, ["cello", "Cello", "Cellos"], "strings", 0.14),
    ]),
    "band": ("Band", [
        _s("Vocal", 0.5, 0.12, ["lead-vocal", "Vocal", "Melody", "soprano", "alto", "tenor"], "voices", 0.1),
        _s("Keys", 0.18, 0.38, ["piano", "electric-piano", "organ", "pad", "Keys", "Piano", "Organ", "Pad"],
           "keyboards", 0.14),
        _s("Bass", 0.34, 0.6, ["bass-guitar", "bass", "Bass"], "rhythm", 0.1),
        _s("Drums", 0.5, 0.75, ["Drums"], "drums", 0.16),
        _s("Guitar", 0.78, 0.4, ["guitar", "electric-guitar", "Guitar"], "rhythm", 0.12),
        _s("Guitar 2", 0.8, 0.66, ["Second guitar", "Guitar 2", "Riff"], "rhythm", 0.1),
        _s("Cello", 0.3, 0.2, ["cello", "Cello", "violin", "Violin"], "strings", 0.1),
    ]),
    "horns": ("Band with a horn section", [
        _s("Vocal", 0.5, 0.12, ["lead-vocal", "Vocal", "Melody"], "voices", 0.1),
        _s("Keys", 0.16, 0.52, ["piano", "electric-piano", "organ", "pad", "Keys", "Piano", "Organ"], "keyboards", 0.12),
        _s("Guitar", 0.26, 0.28, ["guitar", "electric-guitar", "Guitar"], "rhythm", 0.1),
        _s("Bass", 0.36, 0.7, ["bass-guitar", "bass", "Bass"], "rhythm", 0.1),
        _s("Drums", 0.55, 0.84, ["Drums"], "drums", 0.16),
        _s("Trumpet", 0.8, 0.32, ["trumpet", "Trumpet", "Horns"], "brass", 0.1),
        _s("Sax", 0.8, 0.5, ["alto-sax", "tenor-sax", "bari-sax", "soprano-sax", "Sax", "Tenor sax", "Alto sax"],
           "woodwinds", 0.1),
        _s("Trombone", 0.8, 0.68, ["trombone", "Trombone"], "brass", 0.1),
        _s("Bells", 0.14, 0.86, ["glockenspiel", "Bells"], "percussion", 0.1),
    ]),
    "marching-band": ("Band (concert formation)", [
        _s("Piccolo", 0.07, 0.14, ["piccolo", "Piccolo"], "woodwinds", 0.09),
        _s("Flutes", 0.2, 0.12, ["flute", "Flutes", "Flute"], "woodwinds", 0.11),
        _s("Clarinets", 0.38, 0.1, ["clarinet", "Clarinets", "Clarinet"], "woodwinds", 0.14),
        _s("Alto saxes", 0.6, 0.12, ["alto-sax", "Alto saxes"], "woodwinds", 0.13),
        _s("Horns", 0.82, 0.16, ["horn", "Horns"], "brass", 0.11),
        _s("Trumpets", 0.16, 0.46, ["trumpet", "Trumpets"], "brass", 0.14),
        _s("Trombones", 0.4, 0.48, ["Trombones"], "brass", 0.15),
        _s("Euphonium", 0.62, 0.48, ["Euphonium"], "brass", 0.14),
        _s("Tuba", 0.84, 0.48, ["tuba", "Tuba"], "brass", 0.1),
        _s("Bells", 0.2, 0.82, ["glockenspiel", "Bells"], "percussion", 0.1),
        _s("Drums", 0.52, 0.84, ["Drums"], "drums", 0.24),
    ]),
    "big-band": ("Big band", [
        _s("Piano", 0.1, 0.3, ["piano", "Piano"], "keyboards", 0.1),
        _s("Guitar", 0.12, 0.5, ["guitar", "electric-guitar", "Guitar"], "rhythm", 0.08),
        _s("Bass", 0.14, 0.68, ["bass", "bass-guitar", "Bass"], "strings", 0.08),
        _s("Drums", 0.16, 0.85, ["Drums"], "drums", 0.12),
        _s("Saxes", 0.58, 0.22, ["alto-sax", "tenor-sax", "bari-sax", "Saxes", "Alto sax", "Tenor sax", "Baritone sax"],
           "woodwinds", 0.5),
        _s("Trombones", 0.58, 0.5, ["trombone", "Trombones", "Trombone"], "brass", 0.42),
        _s("Trumpets", 0.58, 0.76, ["trumpet", "Trumpets", "Trumpet"], "brass", 0.42),
    ]),
}

# Where an instrument sounds when an arrangement has no stage: its usual place.
DEFAULT_PAN = {"violin1": -0.6, "violin": -0.6, "violin2": -0.3, "viola": 0.2, "cello": 0.45, "bass": 0.6,
               "harp": -0.7, "piccolo": -0.25, "flute": -0.15, "oboe": 0.05, "english-horn": 0.2, "clarinet": -0.15,
               "bassoon": 0.08, "horn": -0.4, "trumpet": 0.0, "trombone": 0.2, "tuba": 0.4, "timpani": 0.0}


def seat_for(layout: str, part_name: str, instrument_id: str) -> Seat | None:
    if layout not in LAYOUTS:
        return None
    seats = LAYOUTS[layout][1]
    for key in (part_name, part_name.split(",")[0], instrument_id):
        for s in seats:
            if key in s.match:
                return s
    return None


def pan_for(layout: str, part_name: str, inst) -> float:
    """Left (-1) to right (+1), from the part's seat (squeezed in a little: nobody sits
    at the very edge of the sound)."""
    s = seat_for(layout, part_name, inst.id)
    if s is not None:
        return round(max(-0.8, min(0.8, (s.x - 0.5) * 1.6)), 2)
    return DEFAULT_PAN.get(inst.id, 0.0)


def layout_json(layout: str) -> dict:
    from just_fantastic.ensemble import FAMILY_COLOR
    title, seats = LAYOUTS[layout]
    return {"id": layout, "title": title,
            "seats": [{"label": s.label, "x": s.x, "y": s.y, "w": s.w, "family": s.family,
                       "color": FAMILY_COLOR.get(s.family, "#6B6B6B"), "match": list(s.match)} for s in seats]}
