# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Music for several instruments at once: the instruments (family, General MIDI
program, range, transposition, seat), parts written in a short text notation,
arrangements of parts (with Build it up and Try this, as the drum grid has), the
notes they play, and a check that every part stays inside its instrument's range.

It is to the Arrangement and Orchestration sections what drums.py is to the
drumming ones.

**Notes** are written as space-separated tokens, ``pitch:beats`` (``C4:1``, ``F#5:.5``,
``Bb3:2``), ``r:beats`` for a rest, and ``[C4 E4 G4]:2`` for notes sounding together;
the length may be left off to repeat the last one, and ``|`` marks bar lines (ignored).
Middle C is C4 (MIDI 60). Pitches are as they sound, never as written for a
transposing instrument.

**Ranges.** Each instrument has a full range (the notes it can play) and a best
range (where it sounds at its best: for the orchestra, Rimsky-Korsakov's "scope of
greatest expression" and "very frequent" notes). Sounding pitches, MIDI numbers.
Source: the range table in notes/arrangement/verify-arrangement.md (harp, keyboards,
guitar, bass guitar, the lead vocal and the full ranges of the four voices are our
judgment there). The tests hold every part inside its full range; notes outside the
best range are only flagged.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, replace

# ---------------------------------------------------------------- the instruments

FAMILIES = [("strings", "Strings", "#3E63DD"), ("woodwinds", "Woodwinds", "#30A46C"),
            ("brass", "Brass", "#F76B15"), ("percussion", "Percussion", "#8E4EC6"),
            ("keyboards", "Keyboards", "#12A594"), ("rhythm", "Guitar and bass", "#E5484D"),
            ("voices", "Voices", "#D6409F"), ("drums", "Drums", "#6B6B6B")]
FAMILY_COLOR = {key: color for key, _, color in FAMILIES}
FAMILY_NAME = {key: name for key, name, _ in FAMILIES}


@dataclass(frozen=True)
class Instrument:
    id: str
    name: str
    family: str
    program: int  # General MIDI program, 0-127
    low: int  # full range, sounding, MIDI
    high: int
    comfy: tuple[int, int]  # the comfortable range, sounding
    transpose: int = 0  # semitones from written to sounding (a B-flat clarinet: -2)
    short: str = ""
    note: str = ""  # e.g. "General MIDI has no bass clarinet: a clarinet played low"

    def label(self) -> str:
        return self.short or self.name


def _i(id, name, family, program, low, high, comfy, transpose=0, short="", note=""):
    return Instrument(id, name, family, program, low, high, comfy, transpose, short, note)


_SECTION = "A whole section, played by General MIDI's string-ensemble sound."

INSTRUMENTS: dict[str, Instrument] = {i.id: i for i in [
    # strings
    _i("violin", "Violin", "strings", 40, 55, 100, (55, 93)),
    # a whole section plays on General MIDI's string-ensemble sound (one violin sounds thin for twelve)
    _i("violin1", "Violins I", "strings", 48, 55, 100, (55, 93), short="Violins I", note=_SECTION),
    _i("violin2", "Violins II", "strings", 48, 55, 100, (55, 93), short="Violins II", note=_SECTION),
    _i("violas", "Violas", "strings", 48, 48, 84, (48, 81), note=_SECTION),
    _i("cellos", "Cellos", "strings", 48, 36, 76, (36, 69), note=_SECTION),
    _i("basses", "Double basses", "strings", 48, 28, 59, (28, 55), transpose=-12, short="Basses", note=_SECTION),
    _i("viola", "Viola", "strings", 41, 48, 84, (48, 81)),
    _i("cello", "Cello", "strings", 42, 36, 76, (36, 69)),
    _i("bass", "Double bass", "strings", 43, 28, 59, (28, 55), transpose=-12),
    _i("strings", "String section", "strings", 48, 28, 96, (36, 88), short="Strings"),
    _i("pizz", "Strings, plucked", "strings", 45, 28, 96, (36, 84), short="Pizzicato"),
    _i("harp", "Harp", "strings", 46, 23, 103, (36, 91)),
    # woodwinds
    _i("piccolo", "Piccolo", "woodwinds", 72, 74, 108, (79, 103), transpose=12),
    _i("flute", "Flute", "woodwinds", 73, 60, 96, (74, 91)),
    _i("oboe", "Oboe", "woodwinds", 68, 58, 89, (67, 86)),
    _i("english-horn", "English horn", "woodwinds", 69, 52, 82, (60, 79), transpose=-7),
    _i("clarinet", "Clarinet in B♭", "woodwinds", 71, 50, 89, (60, 82), transpose=-2, short="Clarinet"),
    _i("bassoon", "Bassoon", "woodwinds", 70, 34, 76, (48, 67)),
    _i("soprano-sax", "Soprano sax", "woodwinds", 64, 56, 87, (56, 87), transpose=-2),
    _i("alto-sax", "Alto sax", "woodwinds", 65, 49, 80, (49, 80), transpose=-9),
    _i("tenor-sax", "Tenor sax", "woodwinds", 66, 44, 75, (44, 75), transpose=-14),
    _i("bari-sax", "Baritone sax", "woodwinds", 67, 36, 68, (37, 68), transpose=-21),
    # brass
    _i("horn", "Horn in F", "brass", 60, 35, 77, (41, 72), transpose=-7, short="Horn"),
    _i("trumpet", "Trumpet in B♭", "brass", 56, 52, 82, (58, 81), transpose=-2, short="Trumpet"),
    _i("trombone", "Trombone", "brass", 57, 40, 70, (40, 70)),
    _i("bass-trombone", "Bass trombone", "brass", 57, 35, 70, (36, 65)),
    _i("tuba", "Tuba", "brass", 58, 26, 65, (29, 60)),
    # pitched percussion
    _i("timpani", "Timpani", "percussion", 47, 38, 57, (40, 56)),
    _i("glockenspiel", "Glockenspiel", "percussion", 9, 79, 108, (79, 108), transpose=24),
    _i("xylophone", "Xylophone", "percussion", 13, 65, 108, (65, 96), transpose=12),
    _i("bells", "Tubular bells", "percussion", 14, 60, 77, (60, 77)),
    # keyboards
    _i("piano", "Piano", "keyboards", 0, 21, 108, (36, 96)),
    _i("electric-piano", "Electric piano", "keyboards", 4, 28, 103, (40, 88)),
    _i("organ", "Organ", "keyboards", 16, 36, 96, (36, 88)),
    _i("celesta", "Celesta", "keyboards", 8, 60, 108, (60, 96), transpose=12),
    _i("pad", "Synth pad", "keyboards", 89, 36, 96, (48, 84), short="Pad"),
    # guitar and bass
    _i("guitar", "Guitar", "rhythm", 25, 40, 88, (40, 76), transpose=-12),
    _i("electric-guitar", "Electric guitar", "rhythm", 27, 40, 88, (40, 76), transpose=-12),
    _i("bass-guitar", "Bass guitar", "rhythm", 33, 28, 67, (28, 55), transpose=-12, short="Bass"),
    # voices
    _i("soprano", "Soprano", "voices", 52, 59, 81, (62, 78)),
    _i("alto", "Alto", "voices", 52, 52, 76, (55, 73)),
    _i("tenor", "Tenor", "voices", 52, 48, 69, (51, 66)),
    _i("bass-voice", "Bass", "voices", 52, 37, 63, (40, 60), short="Bass voice"),
    _i("lead-vocal", "Lead vocal", "voices", 53, 48, 79, (52, 74), short="Vocal",
       note="Sung by a General MIDI voice; the words aren't sung."),
]}


def instrument(id_: str) -> Instrument:
    return INSTRUMENTS[id_]


# ---------------------------------------------------------------- pitches and chords

_NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
_PITCH = re.compile(r"^([A-G])(#|b|♯|♭)?(-?\d)$")
NAMES_SHARP = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]


def pitch(name: str) -> int:
    """``C4`` -> 60, ``F#3`` -> 54, ``Bb2`` -> 46."""
    m = _PITCH.match(name)
    if not m:
        raise ValueError(f"not a pitch: {name!r}")
    accidental = {"#": 1, "♯": 1, "b": -1, "♭": -1}.get(m[2] or "", 0)
    return 12 * (int(m[3]) + 1) + _NAMES[m[1]] + accidental


def pitch_name(p: int) -> str:
    return f"{NAMES_SHARP[p % 12]}{p // 12 - 1}"


CHORD_QUALITIES = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10), "m7": (0, 3, 7, 10), "maj7": (0, 4, 7, 11),
                   "dim": (0, 3, 6), "aug": (0, 4, 8), "sus4": (0, 5, 7), "sus2": (0, 2, 7), "6": (0, 4, 7, 9),
                   "m6": (0, 3, 7, 9), "dim7": (0, 3, 6, 9), "m7b5": (0, 3, 6, 10)}
_CHORD = re.compile(r"^([A-G])(#|b)?(maj7|m7b5|dim7|sus4|sus2|m7|m6|dim|aug|m|7|6)?(?:/([A-G])(#|b)?)?$")


def parse_chord(symbol: str) -> tuple[int, tuple[int, ...], int]:
    """A chord symbol as (root pitch class, intervals above the root, bass pitch class)."""
    m = _CHORD.match(symbol.strip())
    if not m:
        raise ValueError(f"not a chord symbol: {symbol!r}")
    root = (_NAMES[m[1]] + {"#": 1, "b": -1}.get(m[2] or "", 0)) % 12
    bass = (_NAMES[m[4]] + {"#": 1, "b": -1}.get(m[5] or "", 0)) % 12 if m[4] else root
    return root, CHORD_QUALITIES[m[3] or ""], bass


def chord_tones(symbol: str) -> set[int]:
    root, ints, bass = parse_chord(symbol)
    return {(root + i) % 12 for i in ints} | {bass}


def nearest(pc: int, near: int) -> int:
    """The pitch with pitch class ``pc`` closest to ``near``."""
    base = near - ((near - pc) % 12)
    return base if near - base <= 6 else base + 12


def voicing(symbol: str, top: int, count: int = 3, spread: bool = False) -> list[int]:
    """The chord's tones stacked down from the highest one at or below ``top`` (close
    position); with ``spread``, the second voice from the top drops an octave (open)."""
    root, ints, _ = parse_chord(symbol)
    pcs = {(root + i) % 12 for i in ints}
    out: list[int] = []
    p = top
    while len(out) < count:
        used = {q % 12 for q in out}
        if p % 12 in pcs and (p % 12 not in used or used == pcs):  # every tone once before any doubles
            out.append(p)
        p -= 1
    if spread and len(out) >= 3:
        out[1] -= 12
    return sorted(out)


# ---------------------------------------------------------------- notes

@dataclass
class Note:
    start: float  # beats from the start
    length: float  # beats
    pitch: int
    velocity: int = 80


_TOKEN = re.compile(r"^(\[[^\]]+\]|[^:\s]+)(?::([\d.]+))?$")


def notes(text: str, start: float = 0.0, velocity: int = 80) -> list[Note]:
    """Notes in the short notation (see the module's docstring)."""
    out: list[Note] = []
    at, length = start, 1.0
    for tok in re.findall(r"\[[^\]]*\](?::[\d.]+)?|[^\s|]+", text):
        m = _TOKEN.match(tok)
        if not m:
            raise ValueError(f"can't read {tok!r}")
        what, beats = m[1], m[2]
        if beats:
            length = float(beats)
        if what.startswith("["):
            for name in what[1:-1].split():
                out.append(Note(at, length, pitch(name), velocity))
        elif what not in ("r", "-"):
            out.append(Note(at, length, pitch(what), velocity))
        at += length
    return out


def shifted(ns: list[Note], beats: float = 0.0, semitones: int = 0) -> list[Note]:
    return [replace(n, start=n.start + beats, pitch=n.pitch + semitones) for n in ns]


def loudness(ns: list[Note], velocity: int) -> list[Note]:
    return [replace(n, velocity=velocity) for n in ns]


# ---------------------------------------------------------------- parts from chords

Chords = list[tuple[float, float, str]]  # (start beat, length, symbol)


def chords(text: str, beats_per_bar: float = 4) -> Chords:
    """``"C G | Am F"``: each bar split evenly between its chords; ``C:2`` gives a
    length in beats; ``%`` repeats the last chord."""
    out: Chords = []
    at = 0.0
    last = ""
    for bar in text.split("|"):
        toks = bar.split()
        if not toks:
            continue
        even = beats_per_bar / len([t for t in toks if ":" not in t] or [1])
        for tok in toks:
            sym, _, beats = tok.partition(":")
            sym = last if sym == "%" else sym
            length = float(beats) if beats else even
            out.append((at, length, sym))
            last = sym
            at += length
    return out


def bar_pieces(start: float, length: float, beats_per_bar: float = 4) -> list[tuple[float, float]]:
    """A chord's time cut at the bar lines: a chord four bars long is four pieces,
    so a part restrikes it every bar instead of holding one note for four bars."""
    out, t, end = [], start, start + length
    while t < end - 1e-9:
        nxt = min(end, (t // beats_per_bar + 1) * beats_per_bar)
        out.append((t, nxt - t))
        t = nxt
    return out


def bass_line(cs: Chords, style: str = "roots", low: int = 33, beats_per_bar: float = 4, velocity: int = 88,
              rhythm: list[tuple[float, float]] | None = None) -> list[Note]:
    """A bass part, played in every bar the chord lasts: ``roots`` (the root, a bar
    at a time), ``pulse`` (the root on every beat), ``root-fifth`` (root, then fifth,
    on 1 and 3), ``walking`` (four quarters: root, third, fifth, then a step into the
    next bar's root), ``eighths`` (the root in eighth notes), ``rhythm`` (the root on
    the (beat in the bar, length) of ``rhythm``, every bar)."""
    out: list[Note] = []
    for i, (start, length, sym) in enumerate(cs):
        root, ints, bass = parse_chord(sym)
        r = nearest(bass, low + 5)
        fifth = r + 7 if r + 7 <= low + 19 else r - 5
        pieces = bar_pieces(start, length, beats_per_bar)
        if style == "roots":
            out += [Note(t, ln, r, velocity) for t, ln in pieces]
        elif style == "pulse":
            out += [Note(start + b, 1, r, velocity) for b in range(int(length))]
        elif style == "rhythm":
            for bar in range(int(start // beats_per_bar), int(-(-(start + length) // beats_per_bar))):
                for at, ln in rhythm or []:
                    t = bar * beats_per_bar + at
                    if start <= t < start + length:
                        out.append(Note(t, ln, r, velocity))
        elif style == "eighths":
            out += [Note(start + b / 2, 0.5, r, velocity - (0 if b % 2 == 0 else 10)) for b in range(int(length * 2))]
        elif style == "root-fifth":
            for t, ln in pieces:
                if ln >= 4:
                    out += [Note(t, 2, r, velocity), Note(t + 2, ln - 2, fifth, velocity - 8)]
                else:
                    out.append(Note(t, ln, r, velocity))
        elif style == "walking":
            nxt_bass = parse_chord(cs[(i + 1) % len(cs)][2])[2]
            if out:  # stay near where the line is, inside the bass's range
                r = nearest(bass, out[-1].pitch)
                if not low <= r <= low + 17:
                    r = nearest(bass, low + 5)
            third = r + ints[1]
            for k, (t, ln) in enumerate(pieces):
                beats = int(ln)
                if k < len(pieces) - 1:  # the chord goes on: 1, 2, 3, 5, falling back to the root
                    line = [r, r + 2, third, r + 7][:beats]
                else:  # into the next chord: a half step into its root, from whichever side is nearer
                    target = nearest(nxt_bass, r + 4)
                    if not low <= target <= low + 17:
                        target = nearest(nxt_bass, low + 5)
                    up = [r, third, r + 7] if target > r else [r, third - 12, r - 5]  # head toward it
                    before = up[: max(0, beats - 1)]
                    prev = before[-1] if before else r
                    approach = target + 1 if target < prev else target - 1
                    line = (before + [approach]) if beats > 1 else [r]
                out += [Note(t + b, 1, p, velocity - (6 if b % 2 else 0)) for b, p in enumerate(line)]
        else:
            raise ValueError(style)
    return out


def chord_part(cs: Chords, style: str = "block", top: int = 72, count: int = 3, velocity: int = 70,
               spread: bool = False) -> list[Note]:
    """A chord part: ``block`` (held), ``beats`` (on every beat), ``offbeats`` (the
    \"&\"s: a skank), ``stabs`` (short on 2 and 4), ``arpeggio`` (eighths up and
    down), ``strum`` (a down-up pattern), ``pad`` (held, soft, voiced wide)."""
    out: list[Note] = []
    for start, length, sym in cs:
        v = voicing(sym, top, count, spread or style == "pad")
        if style in ("block", "pad"):
            vel = velocity - (15 if style == "pad" else 0)
            out += [Note(t, ln, p, vel) for t, ln in bar_pieces(start, length) for p in v]
        elif style == "beats":
            out += [Note(start + b, 0.9, p, velocity) for b in range(int(length)) for p in v]
        elif style == "offbeats":
            out += [Note(start + b + 0.5, 0.4, p, velocity) for b in range(int(length)) for p in v]
        elif style == "stabs":
            out += [Note(start + b, 0.3, p, velocity + 10) for b in range(1, int(length), 2) for p in v]
        elif style == "arpeggio":
            order = v + v[-2:0:-1]
            out += [Note(start + k / 2, 0.5, order[k % len(order)], velocity) for k in range(int(length * 2))]
        elif style == "strum":
            pattern = [(0, 1, 0), (1, 0.5, 0), (1.5, 0.5, 1), (2.5, 0.5, 1), (3, 1, 0)]  # down, down-up, up, down
            for bar in range(0, int(-(-length // 4))):  # every bar the chord lasts
                for at, ln, up in pattern:
                    if bar * 4 + at < length:
                        for k, p in enumerate(v if not up else v[::-1]):
                            out.append(Note(start + bar * 4 + at + k * 0.015, ln, p, velocity - (10 if up else 0)))
        else:
            raise ValueError(style)
    return out


# ---------------------------------------------------------------- arrangements

@dataclass
class Part:
    name: str  # what it does: "Melody", "Bass", "Violins I"
    instrument: str  # an INSTRUMENTS id
    notes: list[Note]
    volume: int = 100  # channel volume, 0-127
    role: str = ""  # beat, bass, harmony, melody, riff, ... (the Arrangement section's jobs)


@dataclass
class Change:
    """A Try this: parts given another instrument, moved by octaves, muted, or given
    new notes."""
    name: str
    text: str
    instruments: dict[str, str] = field(default_factory=dict)  # part name -> instrument id
    octaves: dict[str, int] = field(default_factory=dict)  # part name -> octaves (+1 up)
    mute: list[str] = field(default_factory=list)
    notes: dict[str, list[Note]] = field(default_factory=dict)  # part name -> new notes
    add: list[Part] = field(default_factory=list)


@dataclass
class Arrangement:
    id: str
    name: str
    parts: list[Part]
    bpm: float = 100
    beats_per_bar: int = 4
    beat_unit: int = 4  # 4: the beat is a quarter note; 8: an eighth (6/8)
    swing: float = 50.0  # percent, on eighth notes
    drums: str = ""  # a groove id (drums.GROOVES), looped under the parts
    drum_changes: list[tuple[float, float, str]] = field(default_factory=list)  # (from beat, to beat, groove): the
    #   drums change through the song (a chorus with snare only, then the whole section); ``drums`` is the main one
    drum_volume: int = 100
    summary: str = ""
    layers: list[tuple[str, list[str]]] = field(default_factory=list)  # Build it up: (label, part names)
    tries: list[Change] = field(default_factory=list)
    sections: list[dict] = field(default_factory=list)  # [{"name", "bar", "bars", "text"}]
    chords: Chords = field(default_factory=list)  # shown above the roll
    credit: str = ""  # "Shaker tune, 1848", "Beethoven, 1824"
    shows_range: bool = False  # made to show notes outside the comfortable range
    layout: str = ""  # the stage map: "orchestra", "orchestra-divided", "quartet", "band", "horns", "big-band"
    lead: float = 0.0  # beats of silence to skip at the start: a pickup that begins late in its bar
    zoom: dict = field(default_factory=dict)  # a close-up: {"parts": [...], "drums": ["kick", ...], "bar": 2, "bars": 2}

    @property
    def beats(self) -> float:
        end = max((n.start + n.length for p in self.parts for n in p.notes), default=0.0) - 0.1  # a strum's overhang
        bar = float(self.beats_per_bar)
        return max(bar, -(-end // bar) * bar)

    @property
    def bars(self) -> int:
        return int(self.beats // self.beats_per_bar)

    def part(self, name: str) -> Part:
        for p in self.parts:
            if p.name == name:
                return p
        raise KeyError(name)


ARRANGEMENTS: dict[str, Arrangement] = {}


def register(*arrangements: Arrangement) -> None:
    for a in arrangements:
        if a.id in ARRANGEMENTS and ARRANGEMENTS[a.id] is not a:
            raise ValueError(f"two arrangements called {a.id}")
        if len(a.parts) > 15:
            raise ValueError(f"{a.id}: more than 15 parts (General MIDI has 15 channels besides the drums)")
        names = [p.name for p in a.parts]
        if len(set(names)) != len(names):
            raise ValueError(f"{a.id}: two parts with the same name")
        ARRANGEMENTS[a.id] = a


def load_all() -> dict[str, Arrangement]:
    """Every arrangement: the modules named ``ens_*.py`` and the sections register theirs."""
    import importlib
    import pkgutil

    import just_fantastic
    for mod in pkgutil.iter_modules(just_fantastic.__path__):
        if mod.name.startswith("ens_") or mod.name in ("arranging", "orchestration"):
            importlib.import_module(f"just_fantastic.{mod.name}")
    return ARRANGEMENTS


def find(arr_id: str) -> Arrangement:
    load_all()
    if arr_id not in ARRANGEMENTS:
        raise KeyError(arr_id)
    return ARRANGEMENTS[arr_id]


def apply_change(a: Arrangement, c: Change) -> Arrangement:
    parts = []
    for p in a.parts:
        if p.name in c.mute:
            continue
        q = replace(p, instrument=c.instruments.get(p.name, p.instrument), notes=list(c.notes.get(p.name, p.notes)))
        if c.octaves.get(p.name):
            q.notes = shifted(q.notes, semitones=12 * c.octaves[p.name])
        parts.append(q)
    return replace(a, parts=parts + list(c.add))


# ---------------------------------------------------------------- the range check

def range_problems(a: Arrangement) -> list[str]:
    """Notes an instrument can't play, as plain sentences (empty when every note is
    playable)."""
    out = []
    for p in a.parts:
        inst = INSTRUMENTS[p.instrument]
        bad = sorted({n.pitch for n in p.notes if not inst.low <= n.pitch <= inst.high})
        if bad:
            out.append(f"{p.name} ({inst.name}): {', '.join(pitch_name(b) for b in bad)} out of range "
                       f"({pitch_name(inst.low)}–{pitch_name(inst.high)})")
    return out


def outside_comfort(a: Arrangement) -> list[str]:
    """Notes outside an instrument's comfortable range (playable, but strained or weak)."""
    out = []
    for p in a.parts:
        inst = INSTRUMENTS[p.instrument]
        lo, hi = inst.comfy
        bad = sorted({n.pitch for n in p.notes if not lo <= n.pitch <= hi})
        if bad:
            out.append(f"{p.name} ({inst.name}): {', '.join(pitch_name(b) for b in bad)}")
    return out


# ---------------------------------------------------------------- the notes played

def _swung(beat: float, swing: float) -> float:
    """Where a beat position lands when eighths are swung (50 = straight)."""
    if swing <= 50:
        return beat
    whole, frac = divmod(beat, 1.0)
    if abs(frac - 0.5) < 1e-6:
        return whole + swing / 100
    if 0 < frac < 0.5:
        return whole + frac * (swing / 100) / 0.5
    if frac > 0.5:
        return whole + swing / 100 + (frac - 0.5) * (1 - swing / 100) / 0.5
    return beat


def events(a: Arrangement, bpm: float | None = None, muted: set[str] | None = None, loops: int = 1,
           with_drums: bool = True) -> dict:
    """The arrangement as timed notes: ``tracks`` (one per part: its program and pan,
    channel order) and ``events`` (time and duration in seconds, ``track`` the part's
    index, ``id`` the note it lights: ``p<part>n<note>``). The drums, if any, come from
    drums.events with ``part`` "drums"."""
    from just_fantastic import drums as dr
    from just_fantastic.stages import pan_for

    bpm = float(bpm or a.bpm)
    spb = 60.0 / bpm * (4 / a.beat_unit if a.beat_unit == 8 else 1)
    muted = muted or set()
    total = a.beats - a.lead
    tracks = []
    out = []
    for i, p in enumerate(a.parts):
        inst = INSTRUMENTS[p.instrument]
        tracks.append({"name": p.name, "instrument": inst.id, "program": inst.program, "volume": p.volume,
                       "pan": pan_for(a.layout, p.name, inst)})
        if p.name in muted:
            continue
        for loop in range(loops):
            for j, n in enumerate(p.notes):
                t = (_swung(n.start, a.swing) - a.lead + loop * total) * spb
                out.append({"time": round(t, 4), "duration": round(max(0.05, n.length * spb * 0.96), 4),
                            "pitch": n.pitch, "velocity": n.velocity, "track": i, "id": f"p{i}n{j}"})
    if a.drums and with_drums and "Drums" not in muted:
        spans = a.drum_changes or [(0.0, float(total), a.drums)]
        for loop in range(loops):
            for t0, t1, gid in spans:
                g = dr.find(gid)
                g_beats = g.bars * g.beats
                rounds = max(1, int(-(-(t1 - t0) // g_beats)))
                for e in dr.events(g, bpm=bpm, loops=rounds, ids=False):
                    if e["time"] >= (t1 - t0) * spb - 1e-6:
                        continue
                    e["time"] = round(e["time"] + (t0 + loop * total) * spb, 4)
                    e["velocity"] = max(1, round(e["velocity"] * a.drum_volume / 100))
                    out.append(e)
    out.sort(key=lambda e: e["time"])
    return {"tracks": tracks, "events": out, "seconds": round(total * loops * spb, 3)}


# ---------------------------------------------------------------- for the browser

def instrument_json(inst: Instrument) -> dict:
    return {"id": inst.id, "name": inst.name, "short": inst.label(), "family": inst.family,
            "familyName": FAMILY_NAME[inst.family], "color": FAMILY_COLOR[inst.family], "program": inst.program,
            "low": inst.low, "high": inst.high, "comfy": list(inst.comfy), "transpose": inst.transpose,
            "note": inst.note}


def to_json(a: Arrangement) -> dict:
    from just_fantastic.stages import pan_for

    def part_json(i: int, p: Part) -> dict:
        inst = INSTRUMENTS[p.instrument]
        return {"index": i, "name": p.name, "role": p.role, "volume": p.volume, "instrument": instrument_json(inst),
                "pan": pan_for(a.layout, p.name, inst),
                "notes": [[n.start, n.length, n.pitch, n.velocity] for n in p.notes]}

    return {
        "id": a.id, "name": a.name, "summary": a.summary, "credit": a.credit, "bpm": a.bpm,
        "beatsPerBar": a.beats_per_bar, "beatUnit": a.beat_unit, "lead": a.lead, "swing": a.swing, "beats": a.beats, "bars": a.bars,
        "drums": a.drums, "drumVolume": a.drum_volume, "layout": a.layout, "showsRange": a.shows_range,
        "parts": [part_json(i, p) for i, p in enumerate(a.parts)],
        "layers": [{"label": label, "parts": names} for label, names in a.layers],
        "tries": [{"name": c.name, "text": c.text, "instruments": c.instruments, "octaves": c.octaves, "mute": c.mute,
                   "notes": {k: [[n.start, n.length, n.pitch, n.velocity] for n in v] for k, v in c.notes.items()},
                   "add": [part_json(len(a.parts) + k, p) for k, p in enumerate(c.add)]} for c in a.tries],
        "sections": a.sections, "chords": [list(c) for c in a.chords],
    }


def from_json(data: dict) -> Arrangement:
    """An arrangement as the browser sends it back (instruments swapped, octaves moved,
    parts muted): only known instruments, sane sizes."""
    parts = []
    for p in data.get("parts", [])[:15]:
        inst = (p.get("instrument") or {}).get("id") if isinstance(p.get("instrument"), dict) else p.get("instrument")
        if inst not in INSTRUMENTS:
            raise ValueError(f"no instrument {inst!r}")
        ns = [Note(float(s), max(0.05, float(ln)), max(0, min(127, int(pt))), max(1, min(127, int(v))))
              for s, ln, pt, v in (p.get("notes") or [])[:4000]]
        parts.append(Part(str(p.get("name", "Part"))[:40], inst, ns, volume=max(0, min(127, int(p.get("volume", 100))))))
    names = [p.name for p in parts]
    if len(set(names)) != len(names):
        raise ValueError("two parts with the same name")
    drums = str(data.get("drums") or "")
    return Arrangement(id=str(data.get("id", "edited"))[:60], name=str(data.get("name", ""))[:80], parts=parts,
                       bpm=max(30.0, min(300.0, float(data.get("bpm", 100)))),
                       beats_per_bar=max(1, min(12, int(data.get("beatsPerBar", 4)))),
                       beat_unit=8 if int(data.get("beatUnit", 4)) == 8 else 4,
                       swing=max(50.0, min(75.0, float(data.get("swing", 50)))), drums=drums,
                       drum_volume=max(0, min(127, int(data.get("drumVolume", 100)))),
                       layout=str(data.get("layout", ""))[:20])
