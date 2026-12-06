# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Source-independent song model.

Plugins turn a web page into a ``Song``; output writers (MIDI today, sheet
music later) turn a ``Song`` into a file. All times are in quarter-note beats
counted from 0.
"""

from __future__ import annotations

import re

from dataclasses import dataclass, field


@dataclass
class Note:
    start: float  # beats from the start of the song
    duration: float  # beats
    pitch: int  # MIDI note number
    velocity: int = 90
    name: str = ""  # spelling in the key, e.g. "Eb" vs "D#"; "" lets outputs guess


@dataclass
class Chord:
    start: float
    duration: float
    pitches: list[int]
    velocity: int = 70
    note_names: list[str] = field(default_factory=list)  # spellings, aligned with pitches
    name: str = ""  # chord symbol, e.g. "F/C"
    roman: str = ""  # roman numeral in the current key, e.g. "IV64"
    key: str = ""  # e.g. "C major"
    simple_name: str = ""  # beginner-friendly name: "Am9" -> "Am", "F/C" -> "F"
    simple_roman: str = ""  # "vi9" -> "vi", "IV64" -> "IV"
    root: str = ""  # spelled root note, e.g. "Bb"
    triad_pcs: list[int] = field(default_factory=list)  # pitch classes of root, third, fifth
    triad_names: list[str] = field(default_factory=list)  # their spellings

    @property
    def label(self) -> str:
        """The name shown to readers: always the simple form when we have one."""
        return self.simple_name or self.name

    @property
    def roman_label(self) -> str:
        return self.simple_roman or self.roman


@dataclass
class TempoChange:
    beat: float
    bpm: float


@dataclass
class TimeSignature:
    beat: float
    numerator: int
    denominator: int


@dataclass
class KeyChange:
    beat: float
    tonic: str  # e.g. "C", "Db", "F#"
    scale: str  # e.g. "major", "minor", "dorian"


@dataclass
class SectionMarker:
    beat: float
    name: str  # e.g. "Intro", "Chorus"


@dataclass
class RepeatMark:
    start: float  # beat where the repeated bars begin
    end: float  # beat where they end
    times: int  # how many times they are played


@dataclass
class Song:
    title: str = ""
    artist: str = ""
    part: str = "all"
    tempos: list[TempoChange] = field(default_factory=list)
    time_signatures: list[TimeSignature] = field(default_factory=list)
    keys: list[KeyChange] = field(default_factory=list)
    chords: list[Chord] = field(default_factory=list)
    melody: list[Note] = field(default_factory=list)
    sections: list[SectionMarker] = field(default_factory=list)
    transposed_to: str = ""  # e.g. "C" when this is a transposed copy
    arrangement: str = "full"  # "full" or "easy" (left hand plays root + fifth)
    simplified_chords: bool = False  # chords reduced to triads with smooth voice leading
    repeats: list[RepeatMark] = field(default_factory=list)  # set on condensed (print) copies
    chords_estimated: bool = False  # chords worked out from the notes (the source had none)
    easy_key: bool = False  # moved to the easiest key (--easy-key); outputs go in an easy_key__ folder
    melody_program: int | None = None  # General MIDI program of the melody in a MIDI source (None: piano)
    source_midi: str = ""  # the cached MIDI file the song was read from, copied out as <song>_orig.mid

    @property
    def display_title(self) -> str:
        """The title as printed on PDFs: anything in parentheses or brackets is
        left off, so long titles fit ("Mega Man 2 Intro (Opening Theme)" ->
        "Mega Man 2 Intro"). File names still use the full title."""
        short = re.sub(r"\s*[\(\[][^\)\]]*[\)\]]", "", self.title)
        return re.sub(r"\s{2,}", " ", short).strip(" ,-") or self.title

    def beats_per_bar(self, beat: float) -> float:
        """Length of the bar at ``beat`` in quarter-note beats: 4 for 4/4,
        3 for 3/4 and for 6/8, 2.5 for 5/8."""
        current = 4.0
        for ts in self.time_signatures:
            if ts.beat <= beat + 1e-9:
                current = ts.numerator * 4 / ts.denominator
        return current

    def bar_starts(self) -> list[float]:
        starts, beat, end = [], 0.0, self.end
        while beat < end - 1e-6:
            starts.append(beat)
            beat += self.beats_per_bar(beat)
        return starts or [0.0]

    @property
    def end(self) -> float:
        ends = [n.start + n.duration for n in self.melody] + [c.start + c.duration for c in self.chords]
        return max(ends, default=0.0)

    def key_at(self, beat: float) -> KeyChange:
        current = self.keys[0] if self.keys else KeyChange(0, "C", "major")
        for k in self.keys:
            if k.beat <= beat:
                current = k
        return current

    def main_key(self) -> KeyChange:
        """The key the song spends the most time in."""
        if not self.keys:
            return KeyChange(0, "C", "major")
        totals: dict[tuple[str, str], float] = {}
        for i, k in enumerate(self.keys):
            stop = self.keys[i + 1].beat if i + 1 < len(self.keys) else max(self.end, k.beat)
            totals[(k.tonic, k.scale)] = totals.get((k.tonic, k.scale), 0) + (stop - k.beat)
        tonic, scale = max(totals, key=totals.get)
        return KeyChange(0, tonic, scale)


def drop_superseded_events(song: Song) -> Song:
    """When several keys, tempos, meters or section names start on the same
    beat (an empty section followed by a real one), keep only the last: it is
    the one that has music. Changes the song in place and returns it."""
    for name in ("keys", "tempos", "time_signatures", "sections"):
        events = getattr(song, name)
        kept: list = []
        for e in events:
            if kept and abs(kept[-1].beat - e.beat) < 1e-6:
                kept[-1] = e
            else:
                kept.append(e)
        setattr(song, name, kept)
    return song


# ---- saving a Song next to its outputs, so songbooks can be made later
# without reading any source again

def song_to_dict(song: Song) -> dict:
    from dataclasses import asdict
    return asdict(song)


def song_from_dict(data: dict) -> Song:
    kinds = {"tempos": TempoChange, "time_signatures": TimeSignature, "keys": KeyChange, "chords": Chord,
             "melody": Note, "sections": SectionMarker, "repeats": RepeatMark}
    fields = dict(data)
    for name, kind in kinds.items():
        fields[name] = [kind(**item) for item in data.get(name, [])]
    known = Song.__dataclass_fields__
    return Song(**{k: v for k, v in fields.items() if k in known})
