# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The music of the Songwriting section's hook labs: each lab's operations, as
small functions on short melodies, so the app and the printed pages agree.

A melody here is a list of notes, each a dict:

- ``s``: the scale step counted from the tonic (0 is degree 1, 1 is degree 2,
  7 is degree 1 an octave up, -1 is degree 7 below the tonic);
- ``a``: an alteration in semitones (-1 makes degree 3 into b3), default 0;
- ``t`` and ``d``: start and length in beats;
- optional ``sk`` (a skeleton note, in the skeleton lab) and ``syl`` (a syllable).

A *row* is one line of a hook: ``{"label", "op", "notes", "chords", "length"}``,
where ``chords`` is a list of ``[beat, roman]`` (I, ii, IV, V, vi ...).

Every operation returns a new row and leaves its input alone. Which operations
the labs offer, and how they are described, follows the research notes behind
the section (motive and sentence: Schoenberg 1967, Caplin 1998; decoration of a
structural line: Everett 2004, Nobile 2011; expectation: Temperley 2008;
stock figures: van der Merwe 1989, Biamonte 2010, Titon 1994; setting words:
Pattison, the Halle and Lerdahl model as Halle restated it in 1999 and Hayes
reports it, Tan, Lustig and Temperley 2019).
"""

from __future__ import annotations

import copy
import math
import re

MAJOR = [0, 2, 4, 5, 7, 9, 11]
NAMES_FLAT = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
NAMES_SHARP = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
FLAT_KEYS = {1, 3, 5, 8, 10}  # Db Eb F Ab Bb major
KEY_NAMES = ["C", "Db", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]

# roman numeral -> (semitones above the tonic, chord intervals, diatonic degree 0-6)
ROMAN = {
    "I": (0, (0, 4, 7), 0), "ii": (2, (0, 3, 7), 1), "iii": (4, (0, 3, 7), 2), "IV": (5, (0, 4, 7), 3),
    "V": (7, (0, 4, 7), 4), "vi": (9, (0, 3, 7), 5), "vii°": (11, (0, 3, 6), 6),
    "I7": (0, (0, 4, 7, 10), 0), "IV7": (5, (0, 4, 7, 10), 3), "V7": (7, (0, 4, 7, 10), 4),
}
DIATONIC = ["I", "ii", "iii", "IV", "V", "vi", "vii°"]
SUFFIX = {(0, 4, 7): "", (0, 3, 7): "m", (0, 3, 6): "dim", (0, 4, 7, 10): "7"}


def base_pitch(tonic: int) -> int:
    """The tonic's MIDI pitch for the labs: C4 up to B4."""
    return 60 + tonic % 12


def pitch(note: dict, tonic: int = 0) -> int:
    s = note["s"]
    return base_pitch(tonic) + MAJOR[s % 7] + 12 * (s // 7) + note.get("a", 0)


def degree(note: dict) -> int:
    return note["s"] % 7 + 1


def chord_symbol(roman: str, tonic: int = 0) -> str:
    semis, ints, _ = ROMAN[roman]
    names = NAMES_FLAT if tonic % 12 in FLAT_KEYS or tonic % 12 == 0 else NAMES_SHARP
    return names[(tonic + semis) % 12] + SUFFIX[ints]


def chord_pitches(roman: str, tonic: int = 0) -> list[int]:
    """A low voicing for the backing: the root in C3..B3."""
    semis, ints, _ = ROMAN[roman]
    root = 48 + (tonic + semis) % 12
    return [root + i for i in ints]


def chord_steps(roman: str) -> set[int]:
    """The scale steps (0-6) of a diatonic chord's root, third and fifth."""
    _, _, d = ROMAN[roman]
    return {d % 7, (d + 2) % 7, (d + 4) % 7}


def chord_at(row: dict, beat: float) -> str:
    current = row["chords"][0][1] if row["chords"] else "I"
    for b, roman in row["chords"]:
        if b <= beat + 1e-9:
            current = roman
    return current


def _row(label: str, op: str, notes: list[dict], chords: list, length: float) -> dict:
    notes = sorted((n for n in notes if n["d"] > 1e-6), key=lambda n: n["t"])
    merged: list[list] = []
    for b, r in sorted(([float(b), r] for b, r in chords), key=lambda c: c[0]):
        if merged and merged[-1][1] == r:
            continue  # the same chord again is no change
        if merged and abs(merged[-1][0] - b) < 1e-9:
            merged[-1][1] = r
            continue
        merged.append([b, r])
    return {"label": label, "op": op, "notes": notes, "chords": merged, "length": length}


def with_pitches(row: dict, tonic: int = 0) -> dict:
    """The row, each note with its MIDI pitch and degree, each chord with its symbol."""
    out = copy.deepcopy(row)
    for n in out["notes"]:
        n["pitch"] = pitch(n, tonic)
        n["degree"] = degree(n)
    out["chordNames"] = [[b, chord_symbol(r, tonic) if r in ROMAN else r] for b, r in out["chords"]]
    return out


# ---------------------------------------------------------------- motif and operations

def cell(steps: list[int], lengths: list[float] | None = None, chords=(("I", 0),), length: float | None = None,
         label: str = "Basic idea") -> dict:
    lengths = lengths or [1.0] * len(steps)
    notes, t = [], 0.0
    for s, d in zip(steps, lengths):
        notes.append({"s": s, "t": t, "d": d})
        t += d
    return _row(label, "idea", notes, [[b, r] for r, b in chords], length or max(4.0, math.ceil(t)))


def op_repeat(row: dict) -> dict:
    return _row("Repeat", "repeat", copy.deepcopy(row["notes"]), row["chords"], row["length"])


def _move_chord(roman: str, k: int) -> str:
    base = roman.rstrip("7")
    if base not in DIATONIC:
        return roman
    return DIATONIC[(DIATONIC.index(base) + k) % 7]


def op_sequence(row: dict, k: int = 1) -> dict:
    """Everything a step higher (k=1) or lower (k=-1), the chords too (a strict sequence)."""
    notes = [{**n, "s": n["s"] + k} for n in row["notes"]]
    chords = [[b, _move_chord(r, k)] for b, r in row["chords"]]
    return _row("Sequence up a step" if k > 0 else "Sequence down a step", "sequence-up" if k > 0 else "sequence-down",
                notes, chords, row["length"])


def op_answer(row: dict) -> dict:
    """Statement and response: the same idea over V, the melody moved by the
    smallest shift (none, a step down, a step up) that puts most notes on V's tones."""
    v = chord_steps("V")
    best = None
    for k in (-1, 0, 1):  # ties go to a step down, the usual answer
        fits = sum(1 for n in row["notes"] if (n["s"] + k) % 7 in v)
        if best is None or fits > best[0]:
            best = (fits, k)
    k = best[1]
    notes = [{**n, "s": n["s"] + k, "a": 0} for n in row["notes"]]
    return _row("Answer over V", "answer", notes, [[0, "V"]], row["length"])


def op_fragment(row: dict, part: str = "head") -> dict:
    """Half of the idea (its head or tail), said twice in the same time."""
    half = row["length"] / 2
    if part == "head":
        piece = [n for n in row["notes"] if n["t"] < half - 1e-9]
        piece = [{**n, "d": min(n["d"], half - n["t"])} for n in piece]
    else:
        piece = [{**n, "t": n["t"] - half} for n in row["notes"] if n["t"] >= half - 1e-9]
    notes = [*copy.deepcopy(piece), *[{**n, "t": n["t"] + half} for n in piece]]
    return _row("Fragment (head)" if part == "head" else "Fragment (tail)", f"fragment-{part}", notes,
                row["chords"], row["length"])


def op_liquidate(row: dict) -> dict:
    """Take away what is most distinctive: first the biggest leap, then the last
    note, until only one repeated note is left."""
    notes = copy.deepcopy(row["notes"])
    leaps = [(abs(notes[i]["s"] - notes[i - 1]["s"]), i) for i in range(1, len(notes))]
    leaps = [x for x in leaps if x[0] > 1]
    if leaps and len(notes) > 2:
        _, i = max(leaps)
        notes[i - 1]["d"] += notes[i]["d"]
        del notes[i]
    elif len(notes) > 2:
        notes[-2]["d"] += notes[-1]["d"]
        notes.pop()
    elif len(notes) == 2 and notes[1]["s"] != notes[0]["s"]:
        notes[1] = {**notes[1], "s": notes[0]["s"], "a": notes[0].get("a", 0)}
    return _row("Liquidate", "liquidate", notes, row["chords"], row["length"])


def op_change_ending(row: dict, closed: bool = True) -> dict:
    """The same idea with a new last note: on 1 (closed) or on 2 or 5 (open)."""
    notes = copy.deepcopy(row["notes"])
    if not notes:
        return _row("Change the ending", "ending", notes, row["chords"], row["length"])
    last = notes[-1]["s"]
    targets = [0] if closed else [1, 4]
    best = min(((abs(s - last), s) for s in range(last - 7, last + 8) if s % 7 in targets))
    notes[-1] = {**notes[-1], "s": best[1], "a": 0}
    if closed and len(notes) > 1 and abs(notes[-2]["s"] - best[1]) > 2:
        notes[-2] = {**notes[-2], "s": best[1] + 1, "a": 0}  # arrive by step: 2-1
    chords = copy.deepcopy(row["chords"])
    if closed:
        chords = [c for c in chords if c[0] < notes[-1]["t"] - 1e-9] + [[notes[-1]["t"], "I"]]
    else:
        chords = [c for c in chords if c[0] < notes[-1]["t"] - 1e-9] + [[notes[-1]["t"], "V"]]
    return _row("Closed ending (on 1)" if closed else "Open ending (on 2 or 5)", "ending-closed" if closed else "ending-open",
                notes, chords, row["length"])


def op_decorate(row: dict) -> dict:
    """Fill each leap of a third with the passing note between (the first note gives up half its time)."""
    out = []
    notes = row["notes"]
    for i, n in enumerate(notes):
        nxt = notes[i + 1] if i + 1 < len(notes) else None
        if nxt and abs(nxt["s"] - n["s"]) == 2 and n["d"] >= 0.5 and not n.get("a") and not nxt.get("a"):
            half = n["d"] / 2
            out.append({**n, "d": half})
            out.append({"s": (n["s"] + nxt["s"]) // 2, "t": n["t"] + half, "d": half})
        else:
            out.append(dict(n))
    return _row("Decorate (passing notes)", "decorate", out, row["chords"], row["length"])


def op_displace(row: dict) -> dict:
    """The idea starts half a beat later; the last note gives up the time."""
    notes = [{**n, "t": n["t"] + 0.5} for n in row["notes"]]
    if notes:
        end = notes[-1]["t"] + notes[-1]["d"]
        if end > row["length"]:
            notes[-1]["d"] = max(0.5, notes[-1]["d"] - (end - row["length"]))
    return _row("Displace (half a beat later)", "displace", notes, row["chords"], row["length"])


def op_change_rhythm(row: dict) -> dict:
    """Same notes, new rhythm: the first even pair becomes long-short (dotted)."""
    notes = copy.deepcopy(row["notes"])
    for i in range(len(notes) - 1):
        a, b = notes[i], notes[i + 1]
        if abs(a["d"] - b["d"]) < 1e-9 and abs(a["t"] + a["d"] - b["t"]) < 1e-9 and a["d"] >= 0.5:
            pair = a["d"] + b["d"]
            a["d"] = pair * 0.75
            b["t"] = a["t"] + a["d"]
            b["d"] = pair * 0.25
            break
    return _row("Change the rhythm (long-short)", "rhythm", notes, row["chords"], row["length"])


REHARMONIZE = {"I": "vi", "vi": "IV", "IV": "ii", "ii": "IV", "V": "iii", "iii": "V", "I7": "vi", "V7": "iii", "IV7": "ii"}


def op_reharmonize(row: dict) -> dict:
    """The same notes over new chords (I becomes vi, IV becomes ii, V becomes iii ...)."""
    chords = [[b, REHARMONIZE.get(r, r)] for b, r in row["chords"]]
    return _row("New chords under it", "reharmonize", copy.deepcopy(row["notes"]), chords, row["length"])


MOTIF_OPS = {
    "repeat": op_repeat,
    "sequence-up": lambda r: op_sequence(r, 1),
    "sequence-down": lambda r: op_sequence(r, -1),
    "answer": op_answer,
    "fragment-head": lambda r: op_fragment(r, "head"),
    "fragment-tail": lambda r: op_fragment(r, "tail"),
    "liquidate": op_liquidate,
    "ending-open": lambda r: op_change_ending(r, False),
    "ending-closed": lambda r: op_change_ending(r, True),
    "decorate": op_decorate,
    "displace": op_displace,
    "rhythm": op_change_rhythm,
    "reharmonize": op_reharmonize,
}


def motif_recipe(idea: dict, name: str) -> list[dict]:
    """Rows built from the idea by a whole plan: the sentence (idea, answer,
    break it up, close), the period (idea open, idea closed) or a a a b."""
    idea = {**copy.deepcopy(idea), "label": "Basic idea", "op": "idea"}
    if name == "sentence":
        answer = op_answer(idea)
        frag = op_fragment(idea, "tail")
        down = {**op_sequence(frag, -1), "label": "Fragment, a step lower", "chords": [[0.0, "ii"]]}
        rest = op_liquidate(idea)  # the leap taken away: only steps are left
        steps = sorted({n["s"] for n in rest["notes"]}, reverse=True)
        close = cell(steps, [1.0] * (len(steps) - 1) + [2.0], chords=(("V", 0), ("I", len(steps) - 1)),
                     label="Liquidate and close")
        close["op"] = "liquidate-close"
        return [idea, answer, frag, down, close]
    if name == "period":
        opened = {**op_change_ending(idea, False), "label": "Idea, open ending"}
        closed = {**op_change_ending(idea, True), "label": "Idea again, closed ending"}
        return [idea, opened, op_repeat(idea), closed]
    if name == "aaab":
        b = {**op_change_ending(idea, True), "label": "...and a new ending (b)"}
        return [idea, {**op_repeat(idea), "label": "a again"}, {**op_repeat(idea), "label": "a a third time"}, b]
    raise ValueError(f"no recipe {name!r}")


# ---------------------------------------------------------------- skeleton, then decoration

SKELETONS = {  # name -> (label, [(beat, step)], chords)
    "3-2-1": ("3–2–1: the classic close", [(0, 2), (2, 2), (4, 2), (6, 2), (8, 1), (10, 1), (12, 0)],
              [[0, "I"], [4, "vi"], [8, "V"], [12, "I"]]),
    "5-4-3-2-1": ("5–4–3–2–1: the longer close", [(0, 4), (2, 4), (4, 3), (6, 3), (8, 2), (10, 1), (12, 0)],
                  [[0, "I"], [4, "IV"], [8, "I"], [10, "V"], [12, "I"]]),
    "3-4-3": ("3–4–3: close by coming back", [(0, 2), (2, 2), (4, 3), (6, 3), (8, 2), (12, 2)],
              [[0, "I"], [4, "IV"], [8, "I"], [12, "I"]]),
    "5-6-7-1": ("5–6–7–1: arrive from below", [(0, 4), (2, 4), (4, 5), (6, 5), (8, 6), (12, 7)],
                [[0, "I"], [4, "IV"], [8, "V"], [12, "I"]]),
    "stop-on-2": ("…3–2: stop on 2, a question", [(0, 2), (2, 2), (4, 2), (6, 0), (8, 1), (12, 1)],
                  [[0, "I"], [4, "vi"], [8, "ii"], [12, "V"]]),
}


def skeleton(name: str) -> dict:
    label, points, chords = SKELETONS[name]
    notes = []
    for i, (b, s) in enumerate(points):
        end = points[i + 1][0] if i + 1 < len(points) else 16
        notes.append({"s": s, "t": float(b), "d": float(end - b), "sk": True, "home": float(b)})
    return _row(label, "skeleton", notes, chords, 16.0)


def _first(notes: list[dict], test) -> int | None:
    for i in range(len(notes)):
        if test(i):
            return i
    return None


def _done(row: dict, label: str, op: str, notes: list[dict] | None, why: str = "") -> dict:
    out = _row(label, op, notes if notes is not None else copy.deepcopy(row["notes"]), row["chords"], row["length"])
    if notes is None:
        out["nothing"] = why or "There is nowhere left to add this."
    return out


def deco_repeat(row: dict) -> dict:
    notes = copy.deepcopy(row["notes"])
    i = _first(notes, lambda i: notes[i]["d"] >= 2 and notes[i]["t"] % 1 == 0)
    if i is None:
        return _done(row, "Repetition", "repetition", None)
    n = notes[i]
    half = n["d"] / 2
    notes[i] = {**n, "d": half}
    notes.insert(i + 1, {"s": n["s"], "a": n.get("a", 0), "t": n["t"] + half, "d": half})
    return _done(row, "Repetition", "repetition", notes)


def deco_passing(row: dict) -> dict:
    notes = copy.deepcopy(row["notes"])
    def ok(i):
        if i + 1 >= len(notes):
            return False
        gap = abs(notes[i + 1]["s"] - notes[i]["s"])
        return gap in (2, 3) and notes[i]["d"] >= (1 if gap == 2 else 1.5)
    i = _first(notes, ok)
    if i is None:
        return _done(row, "Passing note", "passing", None, "No two notes a third or a fourth apart have room between them.")
    a, b = notes[i], notes[i + 1]
    way = 1 if b["s"] > a["s"] else -1
    gap = abs(b["s"] - a["s"])
    fill = [a["s"] + way * k for k in range(1, gap)]
    start = b["t"] - 0.5 * len(fill)
    a["d"] = start - a["t"]
    new = [{"s": s, "t": start + 0.5 * k, "d": 0.5} for k, s in enumerate(fill)]
    notes[i + 1:i + 1] = new
    return _done(row, "Passing note", "passing", notes)


def _neighbor(row: dict, k: int) -> dict:
    notes = copy.deepcopy(row["notes"])
    i = _first(notes, lambda i: notes[i]["d"] >= 2)
    name = "Upper neighbor" if k > 0 else "Lower neighbor"
    if i is None:
        return _done(row, name, "upper" if k > 0 else "lower", None, "No note is long enough to step away from and back.")
    n = notes[i]
    q = n["d"] / 4
    notes[i] = {**n, "d": q * 2}
    notes[i + 1:i + 1] = [{"s": n["s"] + k, "t": n["t"] + 2 * q, "d": q},
                          {"s": n["s"], "a": n.get("a", 0), "t": n["t"] + 3 * q, "d": q}]
    return _done(row, name, "upper" if k > 0 else "lower", notes)


def deco_arpeggio(row: dict) -> dict:
    notes = copy.deepcopy(row["notes"])
    i = _first(notes, lambda i: notes[i]["d"] >= 2)
    if i is None:
        return _done(row, "Arpeggiation", "arpeggio", None, "No note is long enough to add a chord note to.")
    n = notes[i]
    tones = chord_steps(chord_at(row, n["t"]))
    up = next(s for s in range(n["s"] + 1, n["s"] + 8) if s % 7 in tones)
    half = n["d"] / 2
    notes[i] = {**n, "d": half}
    notes.insert(i + 1, {"s": up, "t": n["t"] + half, "d": half})
    return _done(row, "Arpeggiation", "arpeggio", notes)


def deco_anticipation(row: dict) -> dict:
    notes = copy.deepcopy(row["notes"])
    def ok(i):
        if i == 0 or not notes[i].get("sk") or notes[i].get("early"):
            return False
        prev = notes[i - 1]
        return abs(prev["t"] + prev["d"] - notes[i]["t"]) < 1e-9 and prev["d"] >= 1 and prev["s"] != notes[i]["s"]
    i = _first(notes, ok)
    if i is None:
        return _done(row, "Anticipation", "anticipation", None, "No skeleton note can arrive early.")
    notes[i - 1]["d"] -= 0.5
    notes[i] = {**notes[i], "t": notes[i]["t"] - 0.5, "d": notes[i]["d"] + 0.5, "early": True}
    return _done(row, "Anticipation", "anticipation", notes)


def deco_appoggiatura(row: dict) -> dict:
    notes = copy.deepcopy(row["notes"])
    i = _first(notes, lambda i: notes[i].get("sk") and notes[i]["d"] >= 2 and notes[i]["t"] % 2 == 0)
    if i is None:
        return _done(row, "Appoggiatura", "appoggiatura", None, "No long skeleton note is left to lean into.")
    n = notes[i]
    lean = min(1.0, n["d"] / 2)
    notes[i] = {**n, "t": n["t"] + lean, "d": n["d"] - lean}
    notes.insert(i, {"s": n["s"] + 1, "t": n["t"], "d": lean})
    return _done(row, "Appoggiatura", "appoggiatura", notes)


DECORATIONS = {
    "repetition": deco_repeat, "passing": deco_passing, "upper": lambda r: _neighbor(r, 1),
    "lower": lambda r: _neighbor(r, -1), "arpeggio": deco_arpeggio, "anticipation": deco_anticipation,
    "appoggiatura": deco_appoggiatura,
}


def skeleton_only(row: dict) -> dict:
    """Back to the skeleton: decoration taken away, each skeleton note on its beat again."""
    sk = [dict(n) for n in row["notes"] if n.get("sk")]
    for n in sk:
        n.pop("early", None)
        n["t"] = n.get("home", n["t"])
    out = []
    for i, n in enumerate(sk):
        end = sk[i + 1]["t"] if i + 1 < len(sk) else row["length"]
        out.append({**n, "d": end - n["t"]})
    return _row("Skeleton", "skeleton", out, row["chords"], row["length"])


# ---------------------------------------------------------------- expectation (Temperley 2008)

# Proportions of notes on each degree in the Essen folk-song collection (Temperley 2008, Fig. 4),
# from the tonic up by semitones.
KEY_PROFILE = {
    "major": [0.184, 0.001, 0.155, 0.003, 0.191, 0.109, 0.005, 0.214, 0.001, 0.078, 0.004, 0.055],
    "minor": [0.192, 0.005, 0.149, 0.179, 0.002, 0.144, 0.002, 0.201, 0.038, 0.012, 0.053, 0.022],
}
RANGE_VARIANCE = 29.0
PROXIMITY_VARIANCE = 7.2


def expectation(tune: list[int], tonic: int = 0, mode: str = "major", lo: int = 60, hi: int = 76) -> list[dict]:
    """How expected each possible next pitch is, by Temperley's (2008) model with
    the key given and the central pitch fixed at the middle of the range: range
    times proximity times key, normalised. Each candidate: pitch, prob, shade
    (0-1, against the most expected), bits (surprise) and the three factors."""
    c = round((lo + hi) / 2)
    profile = KEY_PROFILE[mode]
    out = []
    for p in range(lo, hi + 1):
        r = math.exp(-((p - c) ** 2) / (2 * RANGE_VARIANCE))
        near = math.exp(-((p - tune[-1]) ** 2) / (2 * PROXIMITY_VARIANCE)) if tune else 1.0
        k = profile[(p - tonic) % 12]
        out.append({"pitch": p, "R": r, "P": near, "K": k, "raw": r * near * k})
    total = sum(x["raw"] for x in out)
    top = max(x["raw"] for x in out)
    for x in out:
        x["prob"] = x["raw"] / total
        x["shade"] = x["raw"] / top
        x["bits"] = -math.log2(x["prob"]) if x["prob"] > 0 else 99.0
    return out


def tune_bits(tune: list[int], tonic: int = 0, mode: str = "major", lo: int = 60, hi: int = 76) -> list[float]:
    """The surprise of each note of a tune, in bits, given the notes before it."""
    out = []
    for i, p in enumerate(tune):
        cands = {x["pitch"]: x for x in expectation(tune[:i], tonic, mode, lo, hi)}
        out.append(cands[p]["bits"] if p in cands else 99.0)
    return out


def leap_hint(tune: list[int]) -> str:
    """Schellenberg's pitch reversal as a hint: after a leap of a fifth or more,
    listeners expect a turn back."""
    if len(tune) >= 2 and abs(tune[-1] - tune[-2]) >= 7:
        way = "down" if tune[-1] > tune[-2] else "up"
        return f"You just leapt. Listeners expect a turn back {way}, often by step: filling the gap."
    return ""


def break_one(tune: list[int], kind: str, tonic: int = 0, mode: str = "major", lo: int = 60, hi: int = 76) -> dict:
    """Change the tune's last note so that it breaks one expectation, and keep the others.

    ``kind`` is 'near' (leap instead of step, staying in the key), 'key' (a near
    note outside the key) or 'range' (out past where the tune has been living)."""
    if len(tune) < 2:
        raise ValueError("write at least two notes first")
    before, last = tune[:-1], tune[-1]
    cands = expectation(before, tonic, mode, lo, hi)
    prev = before[-1]
    profile = KEY_PROFILE[mode]
    in_key = [x for x in cands if profile[(x["pitch"] - tonic) % 12] > 0.05]
    if kind == "near":
        pool = [x for x in in_key if abs(x["pitch"] - prev) >= 7]
        why = "a leap where a step was expected"
    elif kind == "key":
        pool = [x for x in cands if profile[(x["pitch"] - tonic) % 12] < 0.01 and abs(x["pitch"] - prev) <= 2]
        why = "a near note from outside the key"
    elif kind == "range":
        top, bottom = max(tune), min(tune)
        pool = [x for x in in_key if x["pitch"] > top + 2 or x["pitch"] < bottom - 2]
        why = "a note past where the tune has been living"
    else:
        raise ValueError(f"no such kind {kind!r}")
    if not pool:
        raise ValueError("there is no such note in the lab's range")
    pick = max(pool, key=lambda x: x["prob"])  # the gentlest note that still breaks it
    new = [*before, pick["pitch"]]
    return {"tune": new, "why": why, "was": tune_bits(tune, tonic, mode, lo, hi)[-1],
            "now": tune_bits(new, tonic, mode, lo, hi)[-1], "replaced": last, "pitch": pick["pitch"]}


# ---------------------------------------------------------------- stock figures

# Each figure: semitones above the tonic (C4 = 0) and suggested rhythm (start, length) in beats,
# its last note's character, what it suits, its source, and whether the source names it
# ("named") or it is built from the source's principles ("common").
FIGURES = [
    {"id": "dropping-third", "name": "Dropping third", "notes": [(3, 0, 1.5), (0, 1.5, 4.5)],
     "suits": "I, at a line's end; also IV", "source": "van der Merwe 1989", "status": "named"},
    {"id": "axe-fall-upper", "name": "Axe-fall, upper", "notes": [(5, 0, 0.5), (3, 0.5, 0.5), (0, 1, 3)],
     "suits": "I or IV", "source": "Biamonte 2010", "status": "named"},
    {"id": "axe-fall-lower", "name": "Axe-fall, lower", "notes": [(0, 0, 0.5), (-2, 0.5, 0.5), (-5, 1, 3)],
     "suits": "I7, or V", "source": "Biamonte 2010", "status": "named"},
    {"id": "tonic-turn", "name": "Tonic turn", "notes": [(0, 0, 0.5), (3, 0.5, 0.5), (0, 1, 0.5), (-2, 1.5, 0.5), (0, 2, 2)],
     "suits": "I", "source": "Biamonte 2010", "status": "named"},
    {"id": "dominant-turn", "name": "Dominant turn", "notes": [(7, 0, 0.5), (10, 0.5, 0.5), (7, 1, 0.5), (5, 1.5, 0.5), (7, 2, 2)],
     "suits": "I or V", "source": "Biamonte 2010", "status": "named"},
    {"id": "rocking-third", "name": "Rocking third", "notes": [(0, 0, 1), (3, 1, 1), (0, 2, 1), (3, 3, 1)],
     "suits": "I or IV", "source": "Titon 1994", "status": "common"},
    {"id": "major-rise", "name": "Major rise", "notes": [(0, 0, 0.5), (4, 0.5, 0.5), (7, 1, 3)],
     "suits": "I, to open", "source": "Titon 1994", "status": "common"},
    {"id": "hanging-third", "name": "Hanging third", "notes": [(-3, 0, 0.5), (0, 0.5, 3.5)],
     "suits": "I or IV", "source": "van der Merwe 1989", "status": "named"},
    {"id": "ladder-fall", "name": "Ladder fall", "notes": [(7, 0, 1), (3, 1, 1), (0, 2, 2)],
     "suits": "I or IV", "source": "van der Merwe 1989 (the ladder of thirds)", "status": "common"},
    {"id": "long-ladder-fall", "name": "Long ladder fall", "notes": [(10, 0, 0.5), (7, 0.5, 0.5), (3, 1, 0.5), (0, 1.5, 2.5)],
     "suits": "I7, at a line's end", "source": "van der Merwe 1989 (the ladder of thirds)", "status": "common"},
    {"id": "pentatonic-fall-5", "name": "Pentatonic fall to 5", "notes": [(0, 0, 0.5), (-3, 0.5, 0.5), (-5, 1, 3)],
     "suits": "I or IV", "source": "Temperley 2007 (pentatonic steps)", "status": "common"},
    {"id": "pentatonic-fall-6", "name": "Pentatonic fall to 6", "notes": [(4, 0, 0.5), (2, 0.5, 0.5), (0, 1, 0.5), (-3, 1.5, 0.5), (0, 2, 2)],
     "suits": "I or IV", "source": "Temperley 2007 (pentatonic steps)", "status": "common"},
]
FIGURE_BY_ID = {f["id"]: f for f in FIGURES}
BLUES = ["I", "I", "I", "I", "IV", "IV", "I", "I", "V", "IV", "I", "I"]
BLUES_START = ["tonic-turn", "dropping-third", "tonic-turn", "hanging-third", "dominant-turn", "axe-fall-upper"]


def blues_chords(turnaround: bool = False) -> list[list]:
    bars = [*BLUES[:11], "V" if turnaround else "I"]
    return [[4 * i, "I7" if r == "I" else ("IV7" if r == "IV" else "V7")] for i, r in enumerate(bars)]


def blues_melody(slots: list[str | None], flat_three_over_iv: bool = True, tonic: int = 0) -> list[dict]:
    """The twelve bars as six two-bar slots (call, answer, call, answer ...), each
    holding a figure or nothing. Over the IV chord a major 3rd turns flat (b3, the
    seventh of IV7), unless ``flat_three_over_iv`` is off."""
    out = []
    for k, fid in enumerate(slots[:6]):
        if not fid:
            continue
        fig = FIGURE_BY_ID[fid]
        for semis, t, d in fig["notes"]:
            start = 8 * k + t
            bar = int(start // 4)
            if flat_three_over_iv and BLUES[bar] == "IV" and semis % 12 == 4:
                semis -= 1
            out.append({"pitch": base_pitch(tonic) + semis, "t": start, "d": d, "slot": k, "figure": fid})
    return out


# ---------------------------------------------------------------- words first

FUNCTION_WORDS = set("""a an the and but or nor so yet for of in on at to from by with as into onto upon
over under than then if when while that which who whom whose what this these those my your his her its our
their me him us them i you he she it we they am is are was were be been being do does did have has had will
would shall should can could may might must not no just""".split())
_VOWELS = "aeiouy"


def syllables(text: str) -> list[dict]:
    """Split a line into syllables with a first guess at their stress: meaning words
    stressed on their first syllable, small grammar words unstressed (the student
    corrects it). Hyphens typed by the student split syllables exactly."""
    out = []
    for word in re.findall(r"[A-Za-z'’-]+", text):
        plain = word.lower().replace("’", "'")
        parts = [p for p in plain.split("-") if p] if "-" in plain else _split_word(plain)
        shown = [p for p in word.split("-") if p] if "-" in word else _respell(word, parts)
        function = plain.replace("-", "") in FUNCTION_WORDS
        for i, part in enumerate(shown):
            out.append({"text": part, "stress": (not function) and i == 0, "word": word.replace("-", "")})
    return out


def _respell(word: str, parts: list[str]) -> list[str]:
    out, i = [], 0
    for p in parts:
        out.append(word[i:i + len(p)])
        i += len(p)
    return out


def _split_word(w: str) -> list[str]:
    groups = [m.span() for m in re.finditer(r"[aeiouy]+", w)]
    if w.endswith("e") and len(groups) > 1 and groups[-1] == (len(w) - 1, len(w)) and not w.endswith("le"):
        groups = groups[:-1]  # a silent final e
    if len(groups) <= 1:
        return [w]
    cuts = []
    for (a1, b1), (a2, _) in zip(groups, groups[1:]):
        between = a2 - b1
        cuts.append(b1 + (between // 2 if between > 1 else 0) if between != 1 else b1)
    parts, start = [], 0
    for c in cuts:
        parts.append(w[start:c])
        start = c
    parts.append(w[start:])
    return [p for p in parts if p]


def _strength(slot: int) -> int:
    s = slot % 16
    return {0: 4, 8: 3, 4: 2, 12: 2}.get(s, 1 if s % 2 == 0 else 0)


def set_words(sylls: list[dict], pace: str = "auto", sixteenths: bool = False, push: int | None = None,
              goal: int = 1, approach: str = "down", bpm: int = 96) -> dict:
    """Place a line's syllables on a 16-slot-per-bar grid (one or two bars of 4/4):
    stresses on the strong beats, the unstressed ones filling in just before the
    next stress, unstressed syllables before the first stress as a pickup (after
    the Halle and Lerdahl procedure as Halle restated it in 1999, reported by
    Hayes); then an optional push (a
    stress arriving early, as in Tan, Lustig and Temperley 2019); then the notes:
    the last stress lands on the goal degree, approached by step or by leap.

    Returns ``{"notes": [...], "messages": [...], "pace": U, "pushable": [...]}``;
    each note has ``syl``, ``stress``, ``slot`` (16ths from beat 1 of bar 1; a
    pickup is negative), ``t`` and ``d`` in beats and ``s`` (scale step)."""
    msgs = []
    idx = [i for i, x in enumerate(sylls) if x["stress"]]
    if not idx:
        return {"notes": [], "messages": ["Tap at least one syllable to mark it stressed."], "pace": 8, "pushable": []}
    n = len(idx)
    gaps = [idx[i + 1] - idx[i] - 1 for i in range(n - 1)]
    pickup = idx[0]
    tail = len(sylls) - 1 - idx[-1]
    U = 8 if (pace == "slow" or (pace == "auto" and n <= 4)) else 4
    if U == 4 and any(k > 3 for k in gaps):
        U = 8
        msgs.append("Too many syllables between two stresses for a stress on every beat: a stress every two beats instead.")
    if U == 4 and not sixteenths and any(k > 1 for k in gaps):
        sixteenths = True
        msgs.append("Two syllables between stresses need sixteenth notes at this pace.")
    if U == 8 and not sixteenths and any(k > 3 for k in gaps):
        sixteenths = True
        msgs.append("That many syllables between stresses need sixteenth notes.")
    if (n - 1) * U > 31:
        msgs.append("That line is longer than two bars: try a shorter title, or fewer stresses.")
    slots: list[int] = [0] * len(sylls)
    for j, i in enumerate(idx):
        slots[i] = j * U

    def candidates(a: int, k: int, last: bool) -> list[int]:
        for g in (U // 2, U // 4, U // 8):
            if g < 1 or (not sixteenths and g < 2):
                continue
            inside = [a + g * m for m in range(1, U // g)]
            if len(inside) >= k:
                return inside[-k:] if last else inside[:k]
        inside = list(range(a + 1, a + U))
        msgs.append("Crowded: those syllables are squeezed in.")
        return inside[-k:] if last else inside[:k]

    for j, k in enumerate(gaps):
        if k:
            for m, slot in enumerate(candidates(slots[idx[j]], k, True)):
                slots[idx[j] + 1 + m] = slot
    if tail:
        for m, slot in enumerate(candidates(slots[idx[-1]], tail, False)):
            slots[idx[-1] + 1 + m] = slot
    if pickup:
        step = 2 if pickup <= 3 or not sixteenths else 1
        if pickup > 3 and not sixteenths:
            sixteenths, step = True, 1
            msgs.append("A long pickup needs sixteenth notes.")
        for m in range(pickup):
            slots[m] = -step * (pickup - m)
    # which stresses could be pushed an eighth (or a sixteenth when slow)
    size = 2 if bpm >= 85 or not sixteenths else 1
    if bpm > 120:
        size = 2

    def free(slot: int, me: int) -> bool:
        return all(s != slot for i, s in enumerate(slots) if i != me) and (me == 0 or slots[me - 1] < slot)

    def room(i: int) -> bool:
        """Make room for a push into stress i: the unstressed run before it moves
        to the first places of its gap instead of the last (Lavender Sky)."""
        j = idx.index(i)
        k = gaps[j - 1]
        if not k:
            return False
        saved = list(slots)
        for m, slot in enumerate(candidates(slots[idx[j - 1]], k, False)):
            slots[idx[j - 1] + 1 + m] = slot
        if free(slots[i] - size, i):
            return True
        slots[:] = saved
        return False

    pushable = [i for j, i in enumerate(idx) if j > 0 and free(slots[i] - size, i)]
    if push is not None and push not in pushable and push in idx[1:] and room(push):
        pushable.append(push)
    if push is not None:
        if push in pushable:
            slots[push] -= size
        else:
            msgs.append("That syllable can't be pushed: another syllable is in the way.")
    end = max(slots) + 4
    end = max(end, ((max(slots) // 8) + 1) * 8)
    notes = []
    for i, x in enumerate(sylls):
        nxt = slots[i + 1] if i + 1 < len(sylls) else end
        notes.append({"syl": x["text"], "stress": x["stress"], "slot": slots[i], "t": slots[i] / 4, "d": (nxt - slots[i]) / 4})
    # the notes: the goal on the last stress, approached by step or leap; a reciting note before
    g = idx[-1]
    goal_s = goal - 1
    approach_len = min(3, g)
    steps: list[int] = [0] * len(sylls)
    steps[g] = goal_s
    for m in range(1, approach_len + 1):
        if approach == "down":
            steps[g - m] = goal_s + m
        elif approach == "up":
            steps[g - m] = goal_s - m
        else:  # leap up into the goal from a stable note a third to a fifth below
            below = next(s for s in range(goal_s - 2, goal_s - 6, -1) if s % 7 in (0, 2, 4))
            steps[g - m] = below
    first = g - approach_len
    if first > 0:
        ref = steps[first]
        away = 1 if approach == "down" else -1
        recite = next(s for s in range(ref, ref + 8 * away, away) if s % 7 in (0, 2, 4))
        for m in range(first):
            steps[m] = recite
    for m in range(g + 1, len(sylls)):
        steps[m] = goal_s
    for nt, s in zip(notes, steps):
        nt["s"] = s
    return {"notes": notes, "messages": msgs, "pace": U, "pushable": pushable, "sixteenths": sixteenths, "push": size}


# ---------------------------------------------------------------- the chorus workshop

def readouts(sections: dict[str, list[dict]], order: list[str], bpm: float = 100.0) -> list[str]:
    """Plain measurements, never a verdict: where each section sits, how busy it
    is, and how often the chorus's first line comes back."""
    out = []
    sec = 60.0 / bpm

    def mean(notes):
        return sum(n["pitch"] for n in notes) / len(notes) if notes else None

    def length(notes):
        return max((n["t"] + n["d"] for n in notes), default=0.0)

    verse, chorus = sections.get("verse", []), sections.get("chorus", [])
    mv, mc = mean(verse), mean(chorus)
    if mv is not None and mc is not None:
        diff = round((mc - mv) * 2) / 2
        if abs(diff) < 0.5:
            out.append("The chorus sits at about the same height as the verse.")
        else:
            out.append(f"The chorus sits {abs(diff):g} semitone{'s' if abs(diff) != 1 else ''} "
                       f"{'above' if diff > 0 else 'below'} the verse, on average.")
    for name in ("verse", "chorus"):
        notes = sections.get(name, [])
        if notes:
            nps = len(notes) / (max(length(notes), 1) * sec)
            lo, hi = min(n["pitch"] for n in notes), max(n["pitch"] for n in notes)
            out.append(f"{name.title()}: {len(notes)} notes, {nps:.2f} notes a second, a range of {hi - lo} semitones.")
    if chorus:
        line = sorted((round(n["t"], 3), n["pitch"]) for n in chorus if n["t"] < 8)
        if line:
            count = 0
            for name in order:
                notes = sections.get(name, [])
                for start in range(0, int(max(length(notes), 1)), 8):
                    window = sorted((round(n["t"] - start, 3), n["pitch"]) for n in notes if start <= n["t"] < start + 8)
                    if window == line:
                        count += 1
            out.append(f"The chorus's first line is heard {count} time{'s' if count != 1 else ''} in this order.")
    return out
