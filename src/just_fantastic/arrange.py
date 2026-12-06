# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Beginner-friendly rearrangements of a Song.

simplify_chords      every chord becomes its plain triad (matching its simple
                     name), voiced in whichever inversion is closest to the
                     previous chord so the hand barely moves
simplify_arrangement the accompaniment becomes a left hand playing just the
                     chord's root and fifth (see ``left_hand``)
"""

from __future__ import annotations

import copy

from just_fantastic.model import Chord, Song
from just_fantastic.transpose import shift_name

CENTER = 55  # aim chord voicings around G3
LOWEST, HIGHEST = 43, 74  # keep simplified voicings between G2 and D5

LEFT_HAND_ROOT_RANGE = (43, 54)  # left-hand roots between G2 and F#3


def _voicings(pcs: list[int]) -> list[list[int]]:
    """Every close-position voicing (root position and inversions) of a triad
    within the allowed range."""
    out = []
    for rotation in range(len(pcs)):
        order = pcs[rotation:] + pcs[:rotation]
        for base in range(LOWEST, HIGHEST):
            if base % 12 != order[0]:
                continue
            notes = [base]
            for pc in order[1:]:
                nxt = notes[-1] + 1
                while nxt % 12 != pc:
                    nxt += 1
                notes.append(nxt)
            if notes[-1] <= HIGHEST:
                out.append(notes)
    return out


def _movement(a: list[int], b: list[int]) -> int:
    return sum(abs(x - y) for x, y in zip(sorted(a), sorted(b)))


def simplify_chords(song: Song) -> Song:
    out = copy.deepcopy(song)
    out.simplified_chords = True
    previous: list[int] | None = None
    for c in out.chords:
        if len(c.triad_pcs) != 3:
            continue
        options = _voicings(c.triad_pcs)
        if previous is None:
            best = min(options, key=lambda v: (abs(sum(v) / 3 - CENTER), v[0]))
        else:
            best = min(options, key=lambda v: (_movement(v, previous), abs(sum(v) / 3 - CENTER)))
        name_by_pc = dict(zip(c.triad_pcs, c.triad_names))
        c.pitches = best
        c.note_names = [name_by_pc.get(p % 12, "") for p in best]
        c.name = c.simple_name or c.name
        c.roman = c.simple_roman or c.roman
        previous = best
    return out


def simplify_arrangement(song: Song) -> Song:
    out = copy.deepcopy(song)
    out.arrangement = "easy"
    return out


def left_hand(chord: Chord) -> tuple[list[int], list[str]]:
    """Root and fifth for the left hand, root between G2 and F#3."""
    if len(chord.triad_pcs) == 3:
        root_pc, fifth_pc = chord.triad_pcs[0], chord.triad_pcs[2]
        root_name, fifth_name = chord.triad_names[0], chord.triad_names[2]
    else:  # no triad info: fall back to the lowest note
        root_pc = min(chord.pitches) % 12
        fifth_pc = (root_pc + 7) % 12
        root_name, fifth_name = "", ""
    lo, hi = LEFT_HAND_ROOT_RANGE
    root = next(p for p in range(lo, hi + 1) if p % 12 == root_pc)
    fifth = root + (fifth_pc - root_pc) % 12
    return [root, fifth], [root_name, fifth_name or (shift_name(root_name, 4, 7) if root_name else "")]


def simplified(song):
    """The beginner version: plain voice-led triads and an easy left hand."""
    if not song.simplified_chords:
        song = simplify_chords(song)
    if song.arrangement != "easy":
        song = simplify_arrangement(song)
    return song
