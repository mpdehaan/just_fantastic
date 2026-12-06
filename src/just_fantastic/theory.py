# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Small music-theory helpers: keys, scales, and scale-degree arithmetic."""

from __future__ import annotations

import re

from just_fantastic import JustFantasticError

# Semitone offsets of each scale degree (1..7) above the tonic.
SCALES: dict[str, list[int]] = {
    "major": [0, 2, 4, 5, 7, 9, 11],
    "ionian": [0, 2, 4, 5, 7, 9, 11],
    "dorian": [0, 2, 3, 5, 7, 9, 10],
    "phrygian": [0, 1, 3, 5, 7, 8, 10],
    "lydian": [0, 2, 4, 6, 7, 9, 11],
    "mixolydian": [0, 2, 4, 5, 7, 9, 10],
    "minor": [0, 2, 3, 5, 7, 8, 10],
    "aeolian": [0, 2, 3, 5, 7, 8, 10],
    "locrian": [0, 1, 3, 5, 6, 8, 10],
    "harmonicminor": [0, 2, 3, 5, 7, 8, 11],
    "phrygiandominant": [0, 1, 4, 5, 7, 8, 10],
}

_NOTE_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def scale_steps(name: str) -> list[int]:
    key = re.sub(r"[^a-z]", "", (name or "major").lower())
    if key not in SCALES:
        raise JustFantasticError(f"unsupported scale/mode: {name!r}")
    return SCALES[key]


def tonic_pitch_class(tonic: str) -> int:
    """'C' -> 0, 'Db' -> 1, 'F#' -> 6, 'Bb' -> 10."""
    m = re.fullmatch(r"\s*([A-Ga-g])([#b♯♭]*)\s*", tonic or "")
    if not m:
        raise JustFantasticError(f"unrecognized key tonic: {tonic!r}")
    pc = _NOTE_PC[m.group(1).upper()]
    for ch in m.group(2):
        pc += 1 if ch in "#♯" else -1
    return pc % 12


def degree_semitones(steps: list[int], degree: int) -> int:
    """Semitones above the tonic for a 1-based scale degree; degrees past 7
    (9, 11, 13, ...) continue into higher octaves, degrees below 1 go down."""
    idx = degree - 1
    return steps[idx % 7] + 12 * (idx // 7)


def parse_scale_degree(sd: str | int) -> tuple[int, int]:
    """'#2' -> (2, +1), 'b7' -> (7, -1), '5' -> (5, 0)."""
    m = re.fullmatch(r"\s*([#b]*)(\d+)\s*", str(sd))
    if not m:
        raise JustFantasticError(f"unrecognized scale degree: {sd!r}")
    accidental = m.group(1).count("#") - m.group(1).count("b")
    return int(m.group(2)), accidental


_LETTERS = "CDEFGAB"
_NUMERALS = ["I", "II", "III", "IV", "V", "VI", "VII"]


def spell(tonic: str, letter_offset: int, semitones_above_tonic: int) -> str:
    """Spell a note by letter name relative to the key, e.g. the 7th degree of
    Db major is 'C', the flat 7th of C major is 'Bb'."""
    letter = _LETTERS[(_LETTERS.index(tonic[0].upper()) + letter_offset) % 7]
    natural = tonic_pitch_class(letter)
    target = (tonic_pitch_class(tonic) + semitones_above_tonic) % 12
    diff = (target - natural + 6) % 12 - 6
    return letter + ("#" * diff if diff > 0 else "b" * -diff)


def triad_quality(third: int | None, fifth: int | None) -> str:
    if third is None:  # suspended: no third, so no major/minor quality
        return "dim" if fifth == 6 else ("aug" if fifth == 8 else "")
    return {(4, 7): "", (3, 7): "m", (3, 6): "dim", (4, 8): "aug"}.get((third % 12, (fifth or 7) % 12), "m" if third % 12 == 3 else "")


def symbol_quality(quality: str, chord_type: int, seventh: int | None) -> str:
    if chord_type < 7 or seventh is None:
        return quality
    ext = str(chord_type)
    seventh %= 12
    if quality == "m":
        return f"m{ext}" if seventh == 10 else f"m(maj{ext})"
    if quality == "dim":
        return f"m{ext}b5" if seventh == 10 else f"dim{ext}"
    if quality == "aug":
        return f"aug{ext}" if seventh == 10 else f"maj{ext}#5"
    return ext if seventh == 10 else f"maj{ext}"


def roman_numeral(degree: int, quality: str, chord_type: int, seventh: int | None, inversion: int) -> str:
    numeral = _NUMERALS[(degree - 1) % 7]
    if quality in ("m", "dim"):
        numeral = numeral.lower()
    if quality == "dim":
        numeral += "ø" if (seventh is not None and seventh % 12 == 10) else "°"
    elif quality == "aug":
        numeral += "+"
    if chord_type == 7:
        numeral += ["7", "65", "43", "42"][min(inversion, 3)]
    elif chord_type > 7:
        numeral += str(chord_type)
    elif inversion:
        numeral += ["", "6", "64"][min(inversion, 2)]
    return numeral
