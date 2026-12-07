# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drums on a grid: the General MIDI kit, grooves written as grids, the notes a
groove plays, and a check that a drummer could play it.

A **groove** is a grid: a row per kit piece (a General MIDI drum note), a column
per step (16 to a 4/4 bar for sixteenths, 12 for triplets, 24 for sixteenth
triplets), and a hit wherever the piece sounds. Each hit has a loudness (ghost,
soft, normal, accent, or a MIDI velocity), the limb that plays it, and optional
extras: a roll inside the step (``repeat`` 2, 3 or 4), a flam, or a choke.

Grooves are written in the grid notation of the research notes, so a groove can be
copied from a note into code unchanged::

    steps=16 bpm=100-140
    Closed Hi-Hat (42)    RH | a.n. a.n. a.n. a.n.
    Acoustic Snare (38)   LH | .... a... .... a...
    Bass Drum 1 (36)      RF | n... .... n.n. ....

Cells: ``.`` rest, ``g`` ghost, ``s`` soft, ``n`` normal, ``a`` accent; ``f`` and
``F`` a flam (normal, accent); ``x`` a choked accent (cymbals). A pattern longer
than one bar is several bars (``|`` may mark the bar lines). Limbs: ``RH LH RF LF``; ``R/L`` (or ``L/R``) hands
alternating hit by hit; ``RF/LF`` feet alternating; ``XP`` an extra player (a
tambourine overdub); ``--`` a machine (nobody plays it). Two lines for the same
piece become one row on screen, each hit keeping its own limb.

Grooves are registered by id (``register``); the Drumming pages (drumming.py) and
the Drum Styles sheets add theirs. ``events`` turns a groove into timed notes for
the browser's synth; ``playability`` lists anything one drummer couldn't play.
"""

from __future__ import annotations

import math
import random
import re
from dataclasses import dataclass, field, replace

# ---------------------------------------------------------------- the kit

# General MIDI Level 1 percussion, channel 10: note -> (name, short name, family)
PIECES: dict[int, tuple[str, str, str]] = {
    33: ("Metronome Click", "Click", "other"),
    34: ("Metronome Bell", "Bell", "other"),
    35: ("Acoustic Bass Drum", "Kick 2", "kick"),
    36: ("Bass Drum 1", "Kick", "kick"),
    37: ("Side Stick", "Side stick", "snare"),
    38: ("Acoustic Snare", "Snare", "snare"),
    39: ("Hand Clap", "Clap", "perc"),
    40: ("Electric Snare", "Snare 2", "snare"),
    41: ("Low Floor Tom", "Floor tom", "tom"),
    42: ("Closed Hi-Hat", "Hi-hat", "hat"),
    43: ("High Floor Tom", "Floor tom 2", "tom"),
    44: ("Pedal Hi-Hat", "Hat pedal", "hat"),
    45: ("Low Tom", "Low tom", "tom"),
    46: ("Open Hi-Hat", "Open hat", "hat"),
    47: ("Low-Mid Tom", "Mid tom", "tom"),
    48: ("Hi-Mid Tom", "High-mid tom", "tom"),
    49: ("Crash Cymbal 1", "Crash", "cymbal"),
    50: ("High Tom", "High tom", "tom"),
    51: ("Ride Cymbal 1", "Ride", "cymbal"),
    52: ("Chinese Cymbal", "China", "cymbal"),
    53: ("Ride Bell", "Ride bell", "cymbal"),
    54: ("Tambourine", "Tambourine", "perc"),
    55: ("Splash Cymbal", "Splash", "cymbal"),
    56: ("Cowbell", "Cowbell", "perc"),
    57: ("Crash Cymbal 2", "Crash 2", "cymbal"),
    58: ("Vibraslap", "Vibraslap", "perc"),
    59: ("Ride Cymbal 2", "Ride 2", "cymbal"),
    60: ("Hi Bongo", "High bongo", "perc"),
    61: ("Low Bongo", "Low bongo", "perc"),
    62: ("Mute Hi Conga", "Muted conga", "perc"),
    63: ("Open Hi Conga", "High conga", "perc"),
    64: ("Low Conga", "Low conga", "perc"),
    65: ("High Timbale", "High timbale", "perc"),
    66: ("Low Timbale", "Low timbale", "perc"),
    67: ("High Agogo", "High agogo", "perc"),
    68: ("Low Agogo", "Low agogo", "perc"),
    69: ("Cabasa", "Cabasa", "perc"),
    70: ("Maracas", "Maracas", "perc"),
    71: ("Short Whistle", "Whistle", "perc"),
    72: ("Long Whistle", "Long whistle", "perc"),
    73: ("Short Guiro", "Güiro", "perc"),
    74: ("Long Guiro", "Long güiro", "perc"),
    75: ("Claves", "Claves", "perc"),
    76: ("Hi Wood Block", "High block", "perc"),
    77: ("Low Wood Block", "Low block", "perc"),
    78: ("Mute Cuica", "Muted cuica", "perc"),
    79: ("Open Cuica", "Cuica", "perc"),
    80: ("Mute Triangle", "Muted triangle", "perc"),
    81: ("Open Triangle", "Triangle", "perc"),
}

# The kit page's groups, in the order a drummer meets them.
FAMILIES = [("kick", "Bass drums"), ("snare", "Snares"), ("hat", "Hi-hat"), ("tom", "Toms"),
            ("cymbal", "Cymbals"), ("perc", "Percussion"), ("other", "Click")]

# Top-to-bottom order of rows on a grid: cymbals and hats at the top, kick at the bottom.
ROW_ORDER = [49, 57, 55, 52, 51, 59, 53, 46, 42, 54, 56, 39, 75, 37, 50, 48, 47, 45, 43, 41, 38, 40, 44, 35, 36]

# The drum kits (GS programs on the drum channel; the bundled SoundFont has them all).
# The Dance, Orchestral and Sound Effects kits are left out: they change what the notes mean.
KITS = [(0, "Standard"), (8, "Room"), (16, "Power"), (24, "Electronic"), (25, "808/909"), (32, "Jazz"),
        (40, "Brush")]
KIT_BY_NAME = {name.lower(): program for program, name in KITS}

# Loudness levels as MIDI velocities (a working convention from the research notes:
# ghost 15-45, normal 70-100, accent 101-127).
LEVELS = {"g": 30, "s": 58, "n": 85, "a": 112}
LIMBS = ("RH", "LH", "RF", "LF", "XP", "--")
LIMB_NAMES = {"RH": "right hand", "LH": "left hand", "RF": "right foot", "LF": "left foot",
              "XP": "another player", "--": "a machine"}

# How long each family rings (seconds) when nothing cuts it short.
RING = {"kick": 0.6, "snare": 0.7, "hat": 0.35, "tom": 1.0, "cymbal": 3.2, "perc": 0.8, "other": 0.2}
OPEN_HAT_RING = 1.2  # an open hat rings until the next closed hat (the SoundFont cuts it)


def piece_name(note: int) -> str:
    return PIECES.get(note, (f"Drum {note}", f"Drum {note}", "perc"))[0]


def short_name(note: int) -> str:
    return PIECES.get(note, (f"Drum {note}", f"Drum {note}", "perc"))[1]


def family(note: int) -> str:
    return PIECES.get(note, ("", "", "perc"))[2]


# ---------------------------------------------------------------- grooves

@dataclass
class Hit:
    """One hit: ``step`` counts from 0 at the start of the groove (bars run on)."""
    note: int
    step: int
    velocity: int
    limb: str
    repeat: int = 1  # a roll inside the step: 2, 3 or 4 even hits
    flam: bool = False  # a soft grace note just before
    choke: bool = False  # cut off at the end of its step (a cymbal grabbed by the hand)

    def level(self) -> str:
        """The nearest named loudness."""
        if self.velocity <= 45:
            return "g"
        if self.velocity < 70:
            return "s"
        if self.velocity <= 100:
            return "n"
        return "a"


@dataclass
class TryThis:
    """A small change that teaches something: ``rows`` replaces whole rows (piece
    note -> pattern, in the grid notation; an empty pattern removes the row), and the
    other fields change the groove's settings."""
    name: str
    text: str
    rows: dict[int, tuple[str, str]] = field(default_factory=dict)  # note -> (limb, pattern)
    swing: float | None = None
    offsets: dict[int, float] = field(default_factory=dict)
    bpm: float | None = None


@dataclass
class Groove:
    id: str
    name: str
    steps: int  # steps per bar
    beats: int  # beats per bar
    bars: int
    hits: list[Hit]
    bpm: float  # a good tempo to start at
    tempo: tuple[float, float]  # the range it is played at
    swing: float = 50.0  # percent; 50 is straight (only on 8- and 16-step bars)
    swing_unit: int = 16  # 16: the second sixteenth of each pair; 8: the second eighth
    kit: int = 0
    offsets: dict[int, float] = field(default_factory=dict)  # note -> ms, + late, - early
    summary: str = ""
    layers: list[tuple[str, list[int]]] = field(default_factory=list)  # Build it up: (label, notes); note -1 = ghosts
    tries: list[TryThis] = field(default_factory=list)
    simplified: bool = False  # "simplified: check with a teacher or a recording"
    tempo_ramp: tuple[int, float] | None = None  # (bars from the end, final tempo factor): a ritardando
    fade: tuple[int, float] | None = None  # (bars from the end, final loudness factor)
    sections: list[dict] = field(default_factory=list)  # a song: [{"name", "kind", "bar", "bars", "text"}]
    chords: list[tuple[float, float, str]] = field(default_factory=list)  # backing: (beat, length, symbol)

    @property
    def length_steps(self) -> int:
        return self.steps * self.bars

    def notes(self) -> list[int]:
        """The pieces it uses, top row first."""
        used = {h.note for h in self.hits}
        return sorted(used, key=lambda n: (ROW_ORDER.index(n) if n in ROW_ORDER else -1, n))


def _cells(pattern: str) -> str:
    """A row's cells, without the spaces between beats or the ``|`` between bars."""
    return "".join(ch for ch in pattern if not ch.isspace() and ch != "|")


def _resolve_limbs(limb: str, count: int) -> list[str]:
    if limb in ("R/L", "L/R"):
        first, second = ("RH", "LH") if limb == "R/L" else ("LH", "RH")
        return [first if i % 2 == 0 else second for i in range(count)]
    if limb in ("RF/LF", "LF/RF"):
        first, second = ("RF", "LF") if limb == "RF/LF" else ("LF", "RF")
        return [first if i % 2 == 0 else second for i in range(count)]
    if limb not in LIMBS:
        raise ValueError(f"unknown limb {limb!r}")
    return [limb] * count


def pattern_hits(note: int, limb: str, pattern: str, start: int = 0) -> list[Hit]:
    """The hits of one row written in the grid notation."""
    cells = _cells(pattern)
    out = []
    marks = [(i, c) for i, c in enumerate(cells) if c != "."]
    limbs = _resolve_limbs(limb, len(marks))
    for (i, c), lb in zip(marks, limbs):
        if c in "gsna":
            out.append(Hit(note, start + i, LEVELS[c], lb))
        elif c in "fF":
            out.append(Hit(note, start + i, LEVELS["n" if c == "f" else "a"], lb, flam=True))
        elif c == "x":
            out.append(Hit(note, start + i, LEVELS["a"], lb, choke=True))
        else:
            raise ValueError(f"unknown cell {c!r} in {pattern!r}")
    return out


_HEADER = re.compile(r"(\w+)=([\w.\-]+)")
_ROW = re.compile(r"^\s*(?P<name>[^|]*?)\((?P<note>\d+)\)\s*(?P<limb>R/L|L/R|RF/LF|LF/RF|RH|LH|RF|LF|XP|--)?\s*\|(?P<cells>.*)$")
_REPEAT = re.compile(r"^\s*repeat:\s*(?P<items>.*)$")


def parse_grid(text: str) -> dict:
    """Read a grid in the notes' notation: ``{"steps", "beats", "bars", "tempo", "hits"}``."""
    steps, beats, tempo = 16, 4, None
    hits: list[Hit] = []
    longest = 0
    repeats: list[tuple[int, int, int]] = []
    for line in text.strip().splitlines():
        if not line.strip():
            continue
        m = _ROW.match(line)
        if m:
            note = int(m["note"])
            limb = m["limb"] or ("RF" if family(note) == "kick" else "RH")
            cells = _cells(m["cells"])
            longest = max(longest, len(cells))
            hits += pattern_hits(note, limb, cells)
            continue
        r = _REPEAT.match(line)
        if r:
            for item in r["items"].split(","):
                note_s, step_s, times = item.split()
                repeats.append((int(note_s), int(step_s) - 1, int(times.lstrip("x×"))))
            continue
        for key, value in _HEADER.findall(line):
            if key == "steps":
                steps = int(value)
            elif key == "beats":
                beats = int(value)
            elif key == "bpm":
                lo, _, hi = value.partition("-")
                tempo = (float(lo), float(hi or lo))
    for note, step, times in repeats:
        for h in hits:
            if h.note == note and h.step == step:
                h.repeat = times
    bars = max(1, math.ceil(longest / steps)) if longest else 1
    return {"steps": steps, "beats": beats, "bars": bars, "tempo": tempo, "hits": hits}


def groove(id: str, name: str, grid: str, bpm: float | None = None, **kw) -> Groove:
    """A groove from a grid in the notes' notation (``kw``: any other Groove field;
    ``kit`` may be a kit's name)."""
    g = parse_grid(grid)
    tempo = kw.pop("tempo", None) or g["tempo"] or (90.0, 120.0)
    kit = kw.pop("kit", 0)
    if isinstance(kit, str):
        kit = KIT_BY_NAME[kit.lower()]
    velocities = kw.pop("velocities", None)
    out = Groove(id=id, name=name, steps=g["steps"], beats=g["beats"], bars=kw.pop("bars", g["bars"]), hits=g["hits"],
                 bpm=bpm or round((tempo[0] + tempo[1]) / 2), tempo=tempo, kit=kit, **kw)
    if velocities:
        set_velocities(out, velocities)
    return out


def set_velocities(g: Groove, velocities: dict[int, list[int]]) -> None:
    """Give a row's hits exact velocities, in order (repeating the list)."""
    for note, values in velocities.items():
        row = sorted((h for h in g.hits if h.note == note), key=lambda h: h.step)
        for i, h in enumerate(row):
            h.velocity = values[i % len(values)]


def with_rows(g: Groove, rows: dict[int, tuple[str, str]], **changes) -> Groove:
    """A copy with some rows replaced (``rows``: note -> (limb, pattern); an empty
    pattern removes the row)."""
    keep = [replace(h) for h in g.hits if h.note not in rows]
    for note, (limb, pattern) in rows.items():
        if _cells(pattern):
            keep += pattern_hits(note, limb, pattern)
    return replace(g, hits=keep, **changes)


def apply_try(g: Groove, t: TryThis) -> Groove:
    out = with_rows(g, t.rows) if t.rows else replace(g, hits=[replace(h) for h in g.hits])
    if t.swing is not None:
        out.swing = t.swing
    if t.bpm is not None:
        out.bpm = t.bpm
    if t.offsets:
        out.offsets = {**g.offsets, **t.offsets}
    return out


def join(id: str, name: str, parts: list[Groove], **kw) -> Groove:
    """Grooves played one after another as one longer groove (all on the same grid)."""
    first = parts[0]
    hits, at = [], 0
    for p in parts:
        if p.steps != first.steps or p.beats != first.beats:
            raise ValueError(f"can't join {p.id} ({p.steps} steps) to {first.id} ({first.steps} steps)")
        hits += [replace(h, step=h.step + at) for h in p.hits]
        at += p.length_steps
    fields = dict(bpm=first.bpm, tempo=first.tempo, swing=first.swing, swing_unit=first.swing_unit, kit=first.kit,
                  offsets=dict(first.offsets))
    fields.update(kw)
    return Groove(id=id, name=name, steps=first.steps, beats=first.beats, bars=at // first.steps, hits=hits, **fields)


# ---------------------------------------------------------------- the registry

GROOVES: dict[str, Groove] = {}


def register(*grooves: Groove) -> None:
    for g in grooves:
        if g.id in GROOVES and GROOVES[g.id] is not g:
            raise ValueError(f"two grooves called {g.id}")
        GROOVES[g.id] = g


def load_all() -> dict[str, Groove]:
    """Every groove: the Drumming pages' and every Drum Styles sheet's (modules named
    ``drum_*.py`` beside this one register theirs when imported)."""
    import importlib
    import pkgutil

    import just_fantastic
    for mod in pkgutil.iter_modules(just_fantastic.__path__):
        if mod.name.startswith("drum_") or mod.name == "drumming":
            importlib.import_module(f"just_fantastic.{mod.name}")
    return GROOVES


def find(groove_id: str) -> Groove:
    load_all()
    if groove_id not in GROOVES:
        raise KeyError(groove_id)
    return GROOVES[groove_id]


# ---------------------------------------------------------------- timing

def step_seconds(g: Groove, bpm: float) -> float:
    """How long one step lasts: a beat divided by the steps in a beat."""
    return 60.0 / bpm / (g.steps / g.beats)


def swing_delay(g: Groove, step_in_bar: int, bpm: float, swing: float) -> float:
    """Seconds a step is played late by swing: the second sixteenth (or eighth) of each
    pair moves later; 50% is straight, 66.7% a full triplet. Triplet grids (12 or 24
    steps to a 4/4 bar) are swung by the grid itself and take no swing setting."""
    per_beat = g.steps / g.beats
    if swing <= 50 or per_beat not in (2, 4):
        return 0.0
    unit = g.swing_unit
    pair = 2 if (unit == 16 and per_beat == 4) or (unit == 8 and per_beat == 2) else 4
    half = pair // 2
    if step_in_bar % pair != half:
        return 0.0
    length = step_seconds(g, bpm) * half  # one swung unit
    return (swing - 50.0) / 50.0 * length


def _humanize_amounts(amount: str) -> tuple[float, int]:
    return {"off": (0.0, 0), "light": (0.003, 4), "medium": (0.006, 8), "heavy": (0.010, 12)}[amount]


def events(g: Groove, bpm: float | None = None, swing: float | None = None, offsets: dict[int, float] | None = None,
           humanize: str = "off", loops: int = 1, muted: set[int] | None = None, seed: int = 7,
           ids: bool = True) -> list[dict]:
    """The groove as timed notes for the synth (part "drums"): ``time`` and
    ``duration`` in seconds (how long the drawn cell lights), ``ring`` how long the
    sound is let ring, ``id`` the cell it lights (``r<note>s<step>``). Swing first,
    then each row's offset (ms), then humanize (small random drift; off by default).
    A flam is a soft grace note 25 ms before; a repeat splits the step evenly; a
    choke cuts the sound at the end of its step."""
    bpm = float(bpm or g.bpm)
    swing = g.swing if swing is None else swing
    offs = {**g.offsets, **(offsets or {})}
    muted = muted or set()
    jitter_t, jitter_v = _humanize_amounts(humanize)
    rng = random.Random(seed)
    step = step_seconds(g, bpm)
    total = g.length_steps
    out = []
    for loop in range(loops):
        for h in sorted(g.hits, key=lambda h: (h.step, h.note)):
            if h.note in muted:
                continue
            k = loop * total + h.step
            bar_from_end = g.bars - h.step // g.steps  # 1 in the last bar
            t = _time_at(g, k, bpm, loop, loops) + swing_delay(g, h.step % g.steps, bpm, swing) + offs.get(h.note, 0.0) / 1000
            vel = h.velocity
            if g.fade and loop == loops - 1 and bar_from_end <= g.fade[0]:
                done = (g.fade[0] - bar_from_end + (h.step % g.steps) / g.steps) / g.fade[0]
                vel = round(vel * (1 - (1 - g.fade[1]) * done))
            if jitter_t:
                t += max(-jitter_t, min(jitter_t, rng.gauss(0, jitter_t / 2)))
                vel += round(max(-jitter_v, min(jitter_v, rng.gauss(0, jitter_v / 2))))
            vel = max(1, min(127, vel))
            fam = family(h.note)
            ring = OPEN_HAT_RING if h.note == 46 else RING.get(fam, 0.6)
            local = step * (_tempo_factor_inv(g, k, loop, loops))
            if h.choke:
                ring = local * 0.9
            each = local / h.repeat
            hid = f"r{h.note}s{h.step}" if ids else None
            if h.flam:
                out.append(_ev(t - 0.025, min(local, 0.12), ring, h.note, max(1, round(vel * 0.45)), hid))
            for i in range(h.repeat):
                out.append(_ev(t + i * each, min(local, 0.16) if h.repeat == 1 else each * 0.9,
                               min(ring, each * 1.5) if h.repeat > 1 and fam != "cymbal" else ring, h.note, vel, hid))
    out.sort(key=lambda e: e["time"])
    shift = -min((e["time"] for e in out), default=0.0)
    if shift > 0:  # a pushed first hit can't sound before the start
        for e in out:
            e["time"] += shift
    return out


def _tempo_factor_inv(g: Groove, k: int, loop: int, loops: int) -> float:
    """How much longer a step lasts at step ``k`` under a ritardando (1 = no change)."""
    if not g.tempo_ramp or loop != loops - 1:
        return 1.0
    bars_back, final = g.tempo_ramp
    start = (g.bars - bars_back) * g.steps
    local = k - loop * g.length_steps
    if local < start:
        return 1.0
    frac = (local - start) / (bars_back * g.steps)
    return 1.0 / (1.0 - (1.0 - final) * frac)


def _time_at(g: Groove, k: int, bpm: float, loop: int, loops: int) -> float:
    """Seconds from the start to step ``k`` (counting across loops), slowing in a ritardando."""
    step = step_seconds(g, bpm)
    if not g.tempo_ramp or loop != loops - 1:
        return k * step
    base = loop * g.length_steps
    t = base * step
    for j in range(base, k):
        t += step * _tempo_factor_inv(g, j, loop, loops)
    return t


def _ev(time: float, duration: float, ring: float, note: int, velocity: int, hid: str | None) -> dict:
    e = {"time": round(time, 4), "duration": round(max(0.04, duration), 4), "ring": round(ring, 4), "pitch": note,
         "velocity": velocity, "part": "drums"}
    if hid:
        e["id"] = hid
    return e


def seconds(g: Groove, bpm: float | None = None) -> float:
    """How long one time through the groove lasts."""
    bpm = float(bpm or g.bpm)
    return _time_at(g, g.length_steps, bpm, 0, 1)


# ---------------------------------------------------------------- playability

def playability(g: Groove) -> list[str]:
    """Anything one drummer with two hands and two feet couldn't play, as plain
    sentences (empty when it's all playable). Extra players (XP) and machines (--)
    are left out. There is no speed limit of our own: grooves follow their sources'
    tempos."""
    problems = []
    by_step: dict[int, list[Hit]] = {}
    for h in g.hits:
        by_step.setdefault(h.step, []).append(h)
    count = "1e&a" if g.steps // g.beats == 4 else None
    for step, hits in sorted(by_step.items()):
        where = _where(g, step, count)
        limbs: dict[str, list[int]] = {}
        for h in hits:
            if h.limb in ("XP", "--"):
                continue
            limbs.setdefault(h.limb, []).append(h.note)
        for limb, notes in limbs.items():
            if len(set(notes)) > 1:
                names = " and ".join(short_name(n) for n in sorted(set(notes)))
                problems.append(f"{where}: the {LIMB_NAMES[limb]} plays {names} at once")
        notes = {h.note for h in hits if h.limb not in ("XP", "--")}
        if 46 in notes and 44 in notes:
            problems.append(f"{where}: the hi-hat can't be open and closed by the foot at once")
    return problems


def _where(g: Groove, step: int, count: str | None) -> str:
    bar, s = divmod(step, g.steps)
    per_beat = g.steps // g.beats
    beat, sub = divmod(s, per_beat)
    if count:
        label = str(beat + 1) if sub == 0 else count[sub]
    else:
        label = str(beat + 1) if sub == 0 else f"{beat + 1}+{sub}/{per_beat}"
    return f"bar {bar + 1}, {label}" + ("" if count or sub == 0 else "")


# ---------------------------------------------------------------- for the browser

def counting(steps: int, beats: int) -> list[str]:
    """The counting row under a bar: "1 e & a" for sixteenths, "1 & a" for triplets."""
    per = steps // beats
    names = {4: ["", "e", "&", "a"], 2: ["", "&"], 3: ["", "&", "a"], 6: ["", "e", "&", "a", "&", "a"], 1: [""]}
    sub = names.get(per, [""] * per)
    return [str(b + 1) if i == 0 else sub[i] for b in range(beats) for i in range(per)]


def row_limb(g: Groove, note: int) -> str:
    """The label shown at a row's start: its one limb, or "RH/LH" when the hands share it."""
    limbs = sorted({h.limb for h in g.hits if h.note == note}, key=LIMBS.index)
    return "/".join(limbs) if limbs else ("RF" if family(note) == "kick" else "RH")


def to_json(g: Groove, extra_notes: list[int] | None = None) -> dict:
    """A groove for the grid: its rows (top first), hits, settings, layers and Try this."""
    notes = g.notes()
    for n in extra_notes or []:
        if n not in notes:
            notes.append(n)
    notes = sorted(notes, key=lambda n: (ROW_ORDER.index(n) if n in ROW_ORDER else -1, n))
    return {
        "id": g.id, "name": g.name, "summary": g.summary, "steps": g.steps, "beats": g.beats, "bars": g.bars,
        "bpm": g.bpm, "tempo": list(g.tempo), "swing": g.swing, "swingUnit": g.swing_unit, "kit": g.kit,
        "kitName": dict(KITS).get(g.kit, "Standard"), "simplified": g.simplified,
        "offsets": {str(k): v for k, v in g.offsets.items()},
        "rows": [{"note": n, "name": piece_name(n), "short": short_name(n), "limb": row_limb(g, n)} for n in notes],
        "hits": [{"note": h.note, "step": h.step, "velocity": h.velocity, "limb": h.limb, "repeat": h.repeat,
                  "flam": h.flam, "choke": h.choke} for h in sorted(g.hits, key=lambda h: (h.step, h.note))],
        "counting": counting(g.steps, g.beats),
        "layers": [{"label": label, "notes": notes_} for label, notes_ in g.layers],
        "tries": [{"name": t.name, "text": t.text,
                   "rows": [{"note": n, "hits": [vars(h) for h in pattern_hits(n, limb, pat)]} for n, (limb, pat) in t.rows.items()],
                   "swing": t.swing, "bpm": t.bpm, "offsets": {str(k): v for k, v in t.offsets.items()}} for t in g.tries],
        "sections": g.sections, "chords": [list(c) for c in g.chords],
        "tempoRamp": list(g.tempo_ramp) if g.tempo_ramp else None, "fade": list(g.fade) if g.fade else None,
        "seconds": round(seconds(g), 3),
    }


def from_json(data: dict) -> Groove:
    """A groove as the grid sends it back (edited in the browser)."""
    hits = []
    for h in data.get("hits", []):
        note = int(h["note"])
        if note not in PIECES:
            continue
        limb = h.get("limb") if h.get("limb") in LIMBS else ("RF" if family(note) == "kick" else "RH")
        hits.append(Hit(note, int(h["step"]), max(1, min(127, int(h.get("velocity", 85)))), limb,
                        repeat=max(1, min(4, int(h.get("repeat", 1)))), flam=bool(h.get("flam")),
                        choke=bool(h.get("choke"))))
    steps = int(data.get("steps", 16))
    beats = int(data.get("beats", 4))
    if steps not in (8, 9, 12, 16, 24) or beats not in (2, 3, 4) or steps % beats:
        raise ValueError(f"a bar of {steps} steps in {beats} beats isn't one the grid draws")
    bars = max(1, min(64, int(data.get("bars", 1))))
    tempo = data.get("tempo") or [40, 300]
    ramp = data.get("tempoRamp")
    fade = data.get("fade")
    return Groove(id=str(data.get("id", "edited"))[:60], name=str(data.get("name", ""))[:80], steps=steps, beats=beats,
                  bars=bars, hits=[h for h in hits if 0 <= h.step < steps * bars],
                  bpm=max(30.0, min(320.0, float(data.get("bpm", 100)))), tempo=(float(tempo[0]), float(tempo[1])),
                  swing=max(50.0, min(80.0, float(data.get("swing", 50)))),
                  swing_unit=8 if int(data.get("swingUnit", 16)) == 8 else 16,
                  kit=int(data.get("kit", 0)),
                  offsets={int(k): max(-80.0, min(80.0, float(v))) for k, v in (data.get("offsets") or {}).items()},
                  tempo_ramp=(int(ramp[0]), float(ramp[1])) if ramp else None,
                  fade=(int(fade[0]), float(fade[1])) if fade else None)
