# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Find bars that repeat back to back, and print them once with "play N×".

``find_repeats`` looks for a group of 1-8 bars played two or more times in a
row (identical melody, chords, key and meter). ``condense`` returns a copy of
the song with each repeated group kept once and a RepeatMark recording how
many times to play it. Printed outputs use the condensed copy; MIDI and audio
keep every bar.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass

from just_fantastic.model import RepeatMark, Song

MAX_GROUP_BARS = 8
_EPS = 1e-6


@dataclass
class Repeat:
    first_bar: int  # index into song.bar_starts()
    bars: int  # bars in the repeated group
    times: int


def _bar_signature(song: Song, start: float, end: float) -> tuple:
    def rel(x: float) -> float:
        return round(x - start, 4)

    melody = tuple(sorted(
        (rel(max(n.start, start)), round(min(n.start + n.duration, end) - max(n.start, start), 4), n.pitch,
         n.start < start - _EPS)
        for n in song.melody if n.start < end - _EPS and n.start + n.duration > start + _EPS))
    chords = tuple(sorted(
        (rel(max(c.start, start)), round(min(c.start + c.duration, end) - max(c.start, start), 4),
         c.name, c.roman, c.start < start - _EPS)
        for c in song.chords if c.start < end - _EPS and c.start + c.duration > start + _EPS))
    k = song.key_at(start)
    return melody, chords, (k.tonic, k.scale), song.beats_per_bar(start)


def find_repeats(song: Song) -> list[Repeat]:
    bars = song.bar_starts()
    ends = bars[1:] + [song.end]
    sigs = [_bar_signature(song, s, e) for s, e in zip(bars, ends)]
    blocked = set()  # bar indices where a group may begin but not continue through
    for marker in [s.beat for s in song.sections] + [t.beat for t in song.tempos[1:]]:
        for i, b in enumerate(bars):
            if abs(b - marker) < _EPS:
                blocked.add(i)

    repeats: list[Repeat] = []
    i, n = 0, len(bars)
    while i < n:
        best: Repeat | None = None
        for k in range(1, MAX_GROUP_BARS + 1):
            group = sigs[i:i + k]
            if len(group) < k or not any(g[0] or g[1] for g in group):
                continue
            times = 1
            while sigs[i + times * k:i + (times + 1) * k] == group:
                times += 1
            if times < 2:
                continue
            # no section or tempo change may start inside the repeated stretch
            if any(j in blocked for j in range(i + 1, i + k * times)):
                continue
            if best is None or k * times > best.bars * best.times:
                best = Repeat(i, k, times)
        if best:
            repeats.append(best)
            i += best.bars * best.times
        else:
            i += 1
    return repeats


def condense(song: Song) -> Song:
    """A copy of ``song`` with back-to-back repeats written once."""
    bars = song.bar_starts()
    found = find_repeats(song)
    if not found:
        return copy.deepcopy(song)

    # (start, end) spans of the original timeline that are dropped
    cuts: list[tuple[float, float]] = []
    marks: list[tuple[float, float, int]] = []  # original-time (start, end of first copy, times)
    for r in found:
        first_start = bars[r.first_bar]
        first_end = bars[r.first_bar + r.bars] if r.first_bar + r.bars < len(bars) else song.end
        last = r.first_bar + r.bars * r.times
        all_end = bars[last] if last < len(bars) else song.end
        cuts.append((first_end, all_end))
        marks.append((first_start, first_end, r.times))

    def removed_before(beat: float) -> float:
        return sum(min(e, beat) - s for s, e in cuts if s < beat)

    def keep(beat: float) -> bool:
        return not any(s - _EPS <= beat < e - _EPS for s, e in cuts)

    def clip_end(start: float, end: float) -> float:
        for s, e in cuts:
            if start < s - _EPS < end - _EPS:
                return s
        return end

    out = copy.deepcopy(song)
    out.melody = []
    for n in song.melody:
        if keep(n.start):
            m = copy.copy(n)
            m.duration = clip_end(n.start, n.start + n.duration) - n.start
            m.start = n.start - removed_before(n.start)
            out.melody.append(m)
    out.chords = []
    for c in song.chords:
        if keep(c.start):
            d = copy.copy(c)
            d.duration = clip_end(c.start, c.start + c.duration) - c.start
            d.start = c.start - removed_before(c.start)
            out.chords.append(d)
    for attr in ("tempos", "time_signatures", "keys", "sections"):
        events = []
        for e in getattr(song, attr):
            if keep(e.beat):
                e2 = copy.copy(e)
                e2.beat = e.beat - removed_before(e.beat)
                events.append(e2)
        setattr(out, attr, events)
    out.repeats = [RepeatMark(s - removed_before(s), e - removed_before(e), t) for s, e, t in marks]
    return out
