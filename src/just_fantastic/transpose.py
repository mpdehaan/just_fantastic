# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Transpose a Song while keeping correct note spellings (Db -> C, not C#)."""

from __future__ import annotations

import copy
import re

from just_fantastic.model import Song
from just_fantastic.theory import tonic_pitch_class

_LETTERS = "CDEFGAB"
_CHORD_NAME = re.compile(r"^([A-G][#b]*)(.*?)(?:/([A-G][#b]*))?$")


def shift_name(name: str, letter_steps: int, semitones: int) -> str:
    """Move a note name by a number of letters and semitones: ('Db', -1, -1) -> 'C'."""
    if not name:
        return name
    letter = _LETTERS[(_LETTERS.index(name[0].upper()) + letter_steps) % 7]
    target = (tonic_pitch_class(name) + semitones) % 12
    diff = (target - tonic_pitch_class(letter) + 6) % 12 - 6
    return letter + ("#" * diff if diff > 0 else "b" * -diff)


def shift_chord_name(name: str, letter_steps: int, semitones: int) -> str:
    """'Gb' -> 'F', 'F/C' -> 'E/B', 'Bbm7' -> 'Am7' (for a half step down)."""
    m = _CHORD_NAME.match(name or "")
    if not m:
        return name
    root, rest, bass = m.groups()
    out = shift_name(root, letter_steps, semitones) + rest
    if bass:
        out += "/" + shift_name(bass, letter_steps, semitones)
    return out


def interval_to(tonic: str, target: str = "C") -> tuple[int, int]:
    """Smallest move (letters, semitones) taking ``tonic`` to ``target``."""
    semis = (tonic_pitch_class(target) - tonic_pitch_class(tonic) + 6) % 12 - 6  # -6..5
    up = (_LETTERS.index(target[0]) - _LETTERS.index(tonic[0].upper())) % 7
    letters = up if semis > 0 else (up - 7 if up else 0)
    if semis == 0:
        letters = 0 if tonic[0].upper() == target[0] else (up if up <= 3 else up - 7)
    return letters, semis


def transpose_to(song: Song, target: str = "C") -> Song:
    """A copy of ``song`` moved so its main key's tonic becomes ``target``.
    The whole song moves by the same interval, so key changes are kept."""
    letters, semis = interval_to(song.main_key().tonic, target)
    out = copy.deepcopy(song)
    out.transposed_to = target
    for n in out.melody:
        n.pitch += semis
        n.name = shift_name(n.name, letters, semis)
    for c in out.chords:
        c.pitches = [p + semis for p in c.pitches]
        c.note_names = [shift_name(x, letters, semis) for x in c.note_names]
        c.name = shift_chord_name(c.name, letters, semis)
        c.simple_name = shift_chord_name(c.simple_name, letters, semis)
        c.root = shift_name(c.root, letters, semis)
        c.triad_pcs = [(pc + semis) % 12 for pc in c.triad_pcs]
        c.triad_names = [shift_name(x, letters, semis) for x in c.triad_names]
        if c.key:
            tonic, _, scale = c.key.partition(" ")
            c.key = f"{shift_name(tonic, letters, semis)} {scale}".strip()
    for k in out.keys:
        k.tonic = shift_name(k.tonic, letters, semis)
    return out


# Keys we would write a song in, one spelling per pitch class.
COMMON_TONICS = ["C", "G", "F", "D", "Bb", "A", "Eb", "E", "Ab", "B", "Db", "F#"]
_BLACK = {1, 3, 6, 8, 10}


def easiest_key(song: Song) -> str:
    """The tonic that puts the fewest melody and chord notes on black keys
    (ties go to the more common key, so C wins over Gb)."""
    tonic = song.main_key().tonic
    pitches = [n.pitch for n in song.melody] + [p for c in song.chords for p in c.pitches]

    def black_keys(target: str) -> int:
        _, semis = interval_to(tonic, target)
        return sum(1 for p in pitches if (p + semis) % 12 in _BLACK)

    return min(COMMON_TONICS, key=lambda t: (black_keys(t), COMMON_TONICS.index(t)))
