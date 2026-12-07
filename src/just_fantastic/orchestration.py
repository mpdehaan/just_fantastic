# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later
"""Orchestration: the pages that teach writing for an orchestra, built on the same
parts model, score roll, stage and close-up as Arrangement (arranging.py).

Every piece is public domain and named: Beethoven's Ode to Joy, a Bach chorale,
Mozart's piano sonata K. 545 and string quartet K. 458, Eine kleine Nachtmusik,
Grieg's Morning Mood and In the Hall of the Mountain King, the Largo of Dvořák's
New World Symphony and Saint-Saëns's The Swan. Notes are sounding pitch, from
notes/arrangement/excerpts.md (checked against public-domain scores, see
verify-orchestration.md) and the score library's own public-domain scores (the
chorale, K. 545, K. 458). Where the parts around a tune were not read in a score,
the page says they are simplified, or written here.

A whole string section plays on General MIDI's string-ensemble sound (decision
107 A); a solo string (The Swan's cello, the quartet) on the solo sound.
"""

from __future__ import annotations

from dataclasses import replace

from just_fantastic import ensemble as en
from just_fantastic.arranging import BOOKS, Book, Change, Example, Page, clashes
from just_fantastic.ensemble import Arrangement, Note, Part

LABEL = "Orchestration"

CHAPTERS = [
    ("orchestra", "The orchestra", "Four families, and where they sit."),
    ("instruments", "The instruments", "What each family sounds like, low, middle and high."),
    ("blocks", "Building blocks", "Spacing a chord, doubling a tune, and textures."),
    ("crescendo", "Getting louder", "Adding instruments, not just playing harder."),
    ("arranging", "Arranging for orchestra", "From voices, piano and quartet to orchestra."),
    ("ensembles", "One tune, several ensembles", "Ode to Joy for strings, winds, brass and everyone."),
    ("workshop", "Workshop", "A piece and an ensemble: give each part to an instrument and hear it."),
]
CHAPTER_COLORS = {"orchestra": "#3E63DD", "instruments": "#30A46C", "blocks": "#8E4EC6", "crescendo": "#E5484D",
                  "arranging": "#F76B15", "ensembles": "#D6409F", "workshop": "#12A594"}

SIMPLIFIED = "simplified"


def N(text: str, start: float = 0.0, velocity: int = 80, semis: int = 0) -> list[Note]:
    return en.shifted(en.notes(text, start, velocity), 0, semis)


def up(ns: list[Note], semis: int) -> list[Note]:
    return en.shifted(ns, 0, semis)


def later(ns: list[Note], beats: float) -> list[Note]:
    return en.shifted(ns, beats, 0)


def eighths(ns: list[Note]) -> list[Note]:
    """Notes written in quarter-note beats, counted in eighths (for 6/8)."""
    return [replace(n, start=n.start * 2, length=n.length * 2) for n in ns]


def soft(ns: list[Note], velocity: int) -> list[Note]:
    return en.loudness(ns, velocity)


def between(ns: list[Note], t0: float, t1: float) -> list[Note]:
    return [n for n in ns if t0 <= n.start < t1]


def chord_at(cs: en.Chords, beat: float) -> str:
    for s0, ln, sym in cs:
        if s0 <= beat < s0 + ln:
            return sym
    return cs[-1][2]


def inner(cs: en.Chords, mel: list[Note], ceiling: int, count: int = 2, velocity: int = 56) -> list[list[Note]]:
    """``count`` held parts under the tune: in each bar of each chord, chord notes
    below the lowest tune note sounding then (and below ``ceiling``), each part kept
    near its last note, none a harsh interval from the tune. Highest part first."""
    parts: list[list[Note]] = [[] for _ in range(count)]
    last: list[int | None] = [None] * count
    for s0, ln, sym in cs:
        pcs = en.chord_tones(sym)
        for t, l in en.bar_pieces(s0, ln):
            over = [m.pitch for m in mel if m.start < t + l and m.start + m.length > t]
            top = min([ceiling] + [p - 1 for p in over])
            options = [p for p in range(top - 14, top + 1) if p % 12 in pcs and not clashes(p, mel, t, t + l)]
            options.sort(reverse=True)
            chosen: list[int] = []
            for k in range(count):
                free = [p for p in options if p not in chosen and all(abs(p - c) >= 3 for c in chosen)
                        and all(p < c for c in chosen)]
                if not free:
                    break
                near = last[k] if last[k] is not None else free[0]
                best = min(free[:4], key=lambda p: abs(p - near))
                chosen.append(best)
            for k, p in enumerate(chosen):
                parts[k].append(Note(t, l, p, velocity))
                last[k] = p
    return parts


def running(cs: en.Chords, mel: list[Note], lo: int, hi: int, velocity: int = 60, step: float = 0.5) -> list[Note]:
    """Running eighths on chord notes, rising to ``hi`` and falling to ``lo``, never
    rubbing against the tune."""
    out: list[Note] = []
    end = cs[-1][0] + cs[-1][1]
    t, p, way = cs[0][0], lo, 1
    while t < end - 1e-6:
        pcs = en.chord_tones(chord_at(cs, t))
        options = [q for q in range(lo, hi + 1) if q % 12 in pcs and not clashes(q, mel, t, t + step)]
        ahead = [q for q in options if (q - p) * way > 0]
        if not ahead:
            way = -way
            ahead = [q for q in options if (q - p) * way > 0] or options
        p = min(ahead, key=lambda q: abs(q - p))
        out.append(Note(t, step, p, velocity))
        t += step
    return out


def roots(cs: en.Chords, low: int, velocity: int = 70, every: float | None = None, fifth: bool = False) -> list[Note]:
    """A bass: each chord's root at or above ``low``, once a bar (or every ``every``
    beats), with the fifth on the off-beat halves when ``fifth``."""
    out = []
    for s0, ln, sym in cs:
        root, _, _ = en.parse_chord(sym)
        r = en.nearest(root, low + 6)
        r = r + 12 if r < low else r
        pieces = en.bar_pieces(s0, ln)
        if every:
            pieces = [(s0 + k * every, every) for k in range(int(round(ln / every)))]
        for k, (t, l) in enumerate(pieces):
            p = r + 7 - 12 if fifth and k % 2 and r + 7 - 12 >= low else r
            out.append(Note(t, l, p, velocity))
    return out


def offbeats(cs: en.Chords, top: int, count: int = 3, velocity: int = 62, mel: list[Note] | None = None) -> list[Note]:
    """Short chords on the off-beats (the 'and' of every beat)."""
    out = []
    end = cs[-1][0] + cs[-1][1]
    t = cs[0][0] + 0.5
    while t < end:
        for p in en.voicing(chord_at(cs, t), top, count):
            if not clashes(p, mel, t, t + 0.3):
                out.append(Note(t, 0.3, p, velocity))
        t += 1
    return out


def _arr(id_: str, name: str, parts: list[Part], credit: str, **kw) -> Arrangement:
    kw.setdefault("layout", "orchestra")
    a = Arrangement(id_, name, parts, credit=credit, **kw)
    en.register(a)
    return a


# ================================================================ the pieces

# ---- Beethoven, Symphony No. 9, finale: the theme (bars 92-99), as the cellos first play it
ODE_CREDIT = "Beethoven, Symphony No. 9 (first edition 1826)"
ODE_BPM = 160  # Allegro assai, half note = 80; counted here in quarters
ODE_TEXT = ("F#3:2 G3:1 A3:1 | A3:1 G3:1 F#3:1 E3:1 | D3:2 E3:1 F#3:1 | F#3:1.5 E3:.5 E3:2 | "
            "F#3:2 G3:1 A3:1 | A3:1 G3:1 F#3:1 E3:1 | D3:2 E3:1 F#3:1 | E3:1.5 D3:.5 D3:2")
ODE = N(ODE_TEXT, velocity=80)  # D3 to A3: the cellos' octave
ODE_CHORDS = en.chords("D | D:2 A:2 | D | A | D | D:2 A:2 | D | A:2 D:2")  # ours: the first statement has none


def ode_voices(semis: int = 24, velocity: int = 80) -> dict[str, list[Note]]:
    """Ode to Joy in four parts, the tune ``semis`` above the cellos' octave: the
    tune, two held parts under it and the roots (ours, plain)."""
    s = soft(up(ODE, semis), velocity)
    cs = ODE_CHORDS
    a, t = inner(cs, s, ceiling=s[0].pitch - 2, count=2, velocity=velocity - 22)
    b = roots(cs, low=38 + (semis - 24 if semis < 24 else 0), velocity=velocity - 12)
    return {"S": s, "A": a, "T": t, "B": b}


# ---- Bach, the Passion chorale from the St Matthew Passion (BWV 244), its first two phrases
CHORALE_CREDIT = "Bach, St Matthew Passion, BWV 244 (1727): a chorale"
CHORALE = {
    "S": "r:3 E4:1 A4:1 G4:1 F4:1 E4:1 D4:2 E4:1 B4:1 C5:1 B4:.5 C5:.25 D5:.25 C5:1 B4:.5 A4:.5 A4:3 C5:1 B4:.5 A4:.5 "
         "G4:1 A4:1 B4:1 C5:2 C5:1 G4:1 A4:1 G4:1 F4:.5 E4:.5 F4:1 E4:3",
    "A": "r:3 C4:1 C4:.5 D4:.5 E4:1 A3:.5 B3:.5 C4:1 C4:1 B3:1 C4:1 E4:1 E4:1 F4:1 E4:1 D4:.5 C4:.5 C4:3 E4:1 F#4:1 "
         "E4:1 F4:1 F4:1 G4:1 F4:1 E4:1 E4:1 E4:.5 D4:.5 C#4:.5 D4:.5 E4:1.5 D4:.5 D4:1 C#4:2",
    "T": "r:3 A3:1 A3:.5 B3:.5 C4:1 D4:1 G3:1 A3:1 G3:1 G3:1 B3:1 A3:1 A3:1 A3:1 G#3:1 E3:3 A3:.5 G3:.5 F#3:1 B3:1 "
         "C4:1 D4:1 C4:.5 Bb3:1 Ab3:.5 G3:1 C4:.5 Bb3:.5 A3:1 Bb3:1 A3:1 A3:1 A3:3",
    "B": "r:3 A3:.5 G3:.5 F3:1 E3:1 D3:1 C3:1 F#2:1 G2:1 C3:1 G#2:1 A2:1 D3:1 E3:1 E2:1 A2:3 A3:1 D#3:1 E3:1 Eb3:1 "
         "D3:1 E3:1 F3:1 C3:1 C3:1 F3:1 E3:.5 D3:.5 C#3:1 D3:1 A2:3",
}
CHORALE_BPM = 66


def chorale_voices(velocity: int = 74) -> dict[str, list[Note]]:
    return {k: N(v, velocity=velocity) for k, v in CHORALE.items()}


# ---- Mozart, Piano Sonata in C, K. 545, first movement, bars 1-4
K545_CREDIT = "Mozart, Piano Sonata in C, K. 545 (1788)"
K545_BPM = 132  # Allegro; no metronome mark (ours)
K545_RIGHT = "C5:2 E5:1 G5:1 | B4:1.5 C5:.25 D5:.25 C5:1 r:1 | A5:2 G5:1 C6:1 | G5:1 F5:.5 E5:.25 F5:.25 E5:1 r:1"
K545_LEFT = ("C4:.5 G4:.5 E4:.5 G4:.5 C4:.5 G4:.5 E4:.5 G4:.5 | D4:.5 G4:.5 F4:.5 G4:.5 C4:.5 G4:.5 E4:.5 G4:.5 | "
             "C4:.5 A4:.5 F4:.5 A4:.5 C4:.5 G4:.5 E4:.5 G4:.5 | B3:.5 G4:.5 D4:.5 G4:.5 C4:.5 G4:.5 E4:.5 G4:.5")
K545_CHORDS = en.chords("C | G7:2 C:2 | F:2 C:2 | G:2 C:2")  # read from the left hand


def k545_voices(velocity: int = 78) -> dict[str, list[Note]]:
    """The tune, the left hand's broken chords (F), and the same left hand as held
    parts: its top notes (A), its middle notes (T) and its lowest notes (B)."""
    left = N(K545_LEFT, velocity=velocity - 18)
    held: dict[str, list[Note]] = {"A": [], "T": [], "B": []}
    for k in range(0, len(left), 4):  # each group of four eighths: low, top, middle, top
        g = left[k:k + 4]
        t = g[0].start
        held["B"].append(Note(t, 2, g[0].pitch - 12, velocity - 10))
        held["A"].append(Note(t, 2, g[1].pitch, velocity - 22))
        held["T"].append(Note(t, 2, g[2].pitch, velocity - 22))
    return {"S": N(K545_RIGHT, velocity=velocity), "F": left, **held}


# ---- Mozart, Eine kleine Nachtmusik, K. 525, first movement, bars 1-8 (all parts read)
EKN_CREDIT = "Mozart, Eine kleine Nachtmusik, K. 525 (1787)"
EKN_BPM = 132  # Allegro; no metronome mark (ours)
EKN = {
    "Violins I": "[D4 B4 G5]:1 r:.5 D5:.5 G5:1 r:.5 D5:.5 | G5:.5 D5:.5 G5:.5 B5:.5 D6:1 r:1 | "
                 "C6:1 r:.5 A5:.5 C6:1 r:.5 A5:.5 | C6:.5 A5:.5 F#5:.5 A5:.5 D5:1 r:1 | "
                 "[D4 B4 G5]:.5 r:.5 G5:1.5 B5:.5 A5:.5 G5:.5 | G5:.5 F#5:.5 F#5:1.5 A5:.5 C6:.5 F#5:.5 | "
                 "A5:.5 G5:.5 G5:1.5 B5:.5 A5:.5 G5:.5 | G5:.5 F#5:.5 F#5:1.5 A5:.5 C6:.5 F#5:.5",
    "Violins II": "[D4 B4 G5]:1 r:.5 D5:.5 G5:1 r:.5 D5:.5 | G5:.5 D5:.5 G5:.5 B5:.5 D6:1 r:1 | "
                  "C6:1 r:.5 A5:.5 C6:1 r:.5 A5:.5 | C6:.5 A5:.5 F#5:.5 A5:.5 D5:1 r:1 | "
                  + " | ".join(" ".join([f"[{a} D4]:.25"] * 16) for a in ("B3", "C4", "B3", "C4")),
    "Violas": "G4:1 r:.5 D4:.5 G4:1 r:.5 D4:.5 | G4:.5 D4:.5 G4:.5 B4:.5 D5:1 r:1 | "
              "C5:1 r:.5 A4:.5 C5:1 r:.5 A4:.5 | C5:.5 A4:.5 F#4:.5 A4:.5 D4:1 r:1 | "
              "G4:.5 G4:.5 G4:.5 G4:.5 G4:.5 G4:.5 G4:.5 G4:.5 | A4:.5 A4:.5 A4:.5 A4:.5 A4:.5 C5:.5 F#4:.5 A4:.5 | "
              "G4:.5 G4:.5 G4:.5 G4:.5 G4:.5 G4:.5 G4:.5 G4:.5 | A4:.5 A4:.5 A4:.5 A4:.5 A4:.5 C5:.5 F#4:.5 A4:.5",
    "Cellos": "G3:1 r:.5 D3:.5 G3:1 r:.5 D3:.5 | G3:.5 D3:.5 G3:.5 B3:.5 D4:1 r:1 | "
              "C4:1 r:.5 A3:.5 C4:1 r:.5 A3:.5 | C4:.5 A3:.5 F#3:.5 A3:.5 D3:1 r:1 | "
              + " | ".join(["G3:.5 " * 8] * 4),
}
EKN_CHORDS = en.chords("G | G | D7 | D7 | G | D7 | G | D7")  # read from the four parts


def ekn_parts(solo: bool = False) -> list[Part]:
    """The four string parts, with the basses an octave under the cellos (a string
    orchestra), or four solo players (``solo``)."""
    if solo:
        ids = {"Violins I": ("Violin I", "violin"), "Violins II": ("Violin II", "violin"),
               "Violas": ("Viola", "viola"), "Cellos": ("Cello", "cello")}
        return [Part(ids[k][0], ids[k][1], N(v, velocity=84), role="melody" if k == "Violins I" else "")
                for k, v in EKN.items()]
    ids = {"Violins I": "violin1", "Violins II": "violin2", "Violas": "violas", "Cellos": "cellos"}
    parts = [Part(k, ids[k], N(v, velocity=88), role="melody" if k == "Violins I" else "") for k, v in EKN.items()]
    parts.append(Part("Basses", "basses", up(N(EKN["Cellos"], velocity=84), -12), role="bass"))
    return parts


# ---- Dvořák, Symphony No. 9, Largo, bars 7-14: the English horn over muted strings (all read)
LARGO_CREDIT = "Dvořák, Symphony No. 9, From the New World (1894)"
LARGO_BPM = 52
LARGO_TUNE = ("F4:.75 Ab4:.25 Ab4:1 F4:.75 Eb4:.25 Db4:1 | Eb4:.75 F4:.25 Ab4:.75 F4:.25 Eb4:2 | "
              "F4:.75 Ab4:.25 Ab4:1 F4:.75 Eb4:.25 Db4:1 | Eb4:.5 F4:.5 Eb4:.75 Db4:.25 Db4:2 | "
              "Bb4:.75 Db5:.25 Db5:1 C5:.5 Ab4:.5 Bb4:1 | Bb4:.5 Db5:.5 C5:.5 Ab4:.5 Bb4:2 | "
              "Bb4:.75 Db5:.25 Db5:1 C5:.5 Ab4:.5 Bb4:1 | Bb4:.5 Db5:.5 C5:.5 Ab4:.5 Bb4:2")
LARGO_STRINGS = {
    "Violins I": ("violin1", "F4:2 Db4:2 | C4:4 | Db4:4 | Db4:1 Ab3:3 | Db4:16"),
    "Violins II": ("violin2", "Db4:2 Ab3:2 | Ab3:4 | Ab3:2 A3:2 | Bb3:1 C4:1 Db4:2 | "
                              "Bb3:2 Ab3:1 Bb3:1 | Bb3:1 Ab3:1 Bb3:2 | Bb3:2 Ab3:1 Bb3:1 | Bb3:1 Ab3:1 Bb3:2"),
    "Violas, upper": ("violas", "[F3 Ab3]:2 F3:2 | [Eb3 Gb3]:4 | F3:4 | Gb3:2 F3:2 | Db3:16"),
    "Violas, lower": ("violas", "Db3:4 | r:4 | Db3:2 F3:2 | Gb3:2 Db3:2"),
    "Cellos, upper": ("cellos", "Ab2:4 | Ab2:4 | Ab2:2 Db3:2 | Db3:1 Ab2:1 Ab2:2 | Gb2:16"),
    "Cellos, lower": ("cellos", "Db2:4 | Db2:4 | Db2:2 F2:2 | Gb2:1 Ab2:1 Db2:2"),
    "Basses": ("basses", "Db2:1 r:3"),
}
LARGO_CLARINETS = "r:16 " + " ".join(["Gb3:.5 Bb3:.5 Bb3:1 Ab3:.5 F3:.5 Gb3:1 Gb3:.5 Bb3:.5 Ab3:.5 F3:.5 Gb3:2"] * 2)
LARGO_CHORDS = en.chords("Db | Ab7 | Db | Gb:1 Ab7:1 Db:2 | Gb | Gb | Gb | Gb")


def largo_parts() -> list[Part]:
    parts = [Part("English horn", "english-horn", N(LARGO_TUNE, velocity=78), role="melody")]
    for name, (inst, text) in LARGO_STRINGS.items():
        parts.append(Part(name, inst, N(text, velocity=46), volume=88, role="harmony"))
    parts.append(Part("Clarinets", "clarinet", N(LARGO_CLARINETS, velocity=58), role="line"))
    return parts


# ---- Saint-Saëns, The Carnival of the Animals, The Swan, bars 1-8
SWAN_CREDIT = "Saint-Saëns, The Carnival of the Animals (published 1922)"
SWAN_BPM = 72  # Andantino grazioso; no metronome mark (ours)
SWAN_TUNE = ("r:6 | G4:1 F#4:1 B3:1 E4:1 D4:1 G3:1 | A3:2.5 B3:.5 C4:2 r:1 | "
             "E3:2 F#3:.5 G3:.5 A3:.5 B3:.5 C4:.5 D4:.5 E4:.5 F#4:.5 | B4:3.5 r:2.5 | "
             "G4:1 F#4:1 B3:1 E4:1 D4:1 G3:1 | A#3:2.5 B3:.5 C#4:3 | "
             "F#3:1.5 G#3:.5 A#3:.5 B3:.5 C#4:.5 D4:.5 E4:.5 F#4:.5 G#4:.5 A#4:.5")
# each half bar (three beats): the rippling figure's four notes, the broken chord's three, the rolled chord
SWAN_HALVES = [
    ("B3 D4 B4 G4", "G2 D3 G3", "G2 D3 B3 D4"), ("B3 D4 B4 G4", "G2 D3 G3", "B3 D4 G4 B4"),  # bar 1: read
    ("B3 D4 B4 G4", "G2 D3 G3", "G2 D3 B3 D4"), ("B3 D4 B4 G4", "G2 D3 G3", "B3 D4 G4 B4"),  # bar 2: read
    ("C4 E4 C5 A4", "G2 E3 A3", "G2 E3 C4 E4"), ("C4 E4 C5 A4", "G2 E3 A3", "C4 E4 A4 C5"),  # bar 3: read
    ("C4 E4 C5 A4", "G2 E3 A3", "G2 E3 C4 E4"), ("C4 F#4 C5 A4", "D2 A2 D3", "C4 F#4 A4 C5"),
    ("B3 D4 B4 G4", "G2 D3 G3", "G2 D3 B3 D4"), ("B3 D4 B4 G4", "G2 D3 G3", "B3 D4 G4 B4"),
    ("B3 D4 B4 G4", "G2 D3 G3", "G2 D3 B3 D4"), ("B3 D4 B4 G4", "G2 D3 G3", "B3 D4 G4 B4"),
    ("A#3 C#4 A#4 G4", "G2 E3 A#3", "G2 E3 A#3 C#4"), ("A#3 C#4 A#4 F#4", "F#2 C#3 F#3", "A#3 C#4 F#4 A#4"),
    ("A#3 C#4 A#4 F#4", "F#2 C#3 E3", "F#2 C#3 A#3 E4"), ("A#3 C#4 A#4 E4", "F#2 C#3 E3", "A#3 C#4 E4 A#4"),
]


def swan_parts() -> list[Part]:
    ripple, broken, rolled = [], [], []
    for k, (fig, lh, chord) in enumerate(SWAN_HALVES):
        t = k * 3.0
        f = [en.pitch(x) for x in fig.split()]
        ripple += [Note(t + i * 0.25, 0.25, f[i % 4], 40) for i in range(12)]
        b = [en.pitch(x) for x in lh.split()]
        broken += [Note(t + i * 0.5, 0.5, b[[0, 1, 2, 1, 0, 1][i]], 44) for i in range(6)]
        rolled += [Note(t + i * 0.06, 1 - i * 0.06, en.pitch(x), 40) for i, x in enumerate(chord.split())]
    return [Part("Cello", "cello", N(SWAN_TUNE, velocity=86), role="melody"),
            Part("Piano 1", "piano", sorted(ripple + broken, key=lambda n: n.start), volume=84, role="harmony"),
            Part("Piano 2", "piano", rolled, volume=80, role="harmony")]


# ---- Grieg, Peer Gynt, Morning Mood, bars 1-8 (6/8: counted in eighths)
MORNING_CREDIT = "Grieg, Peer Gynt Suite No. 1 (1888)"
MORNING_BPM = 90  # dotted quarter = 60
MORNING_CALL = ("B5:.5 G#5:.5 F#5:.5 E5:.5 F#5:.5 G#5:.5 | B5:.5 G#5:.5 F#5:.5 E5:.5 F#5:.25 G#5:.25 F#5:.25 G#5:.25 | "
                "B5:.5 G#5:.5 B5:.5 C#6:.5 G#5:.5 C#6:.5 | B5:.5 G#5:.5 F#5:.5 E5:1 r:.5")
MORNING_ANSWER = ("B4:.5 G#4:.5 F#4:.5 E4:.5 F#4:.5 G#4:.5 | B4:.5 G#4:.5 F#4:.5 E4:.5 F#4:.25 G#4:.25 F#4:.25 G#4:.25 | "
                  "B4:.5 G#4:.5 B4:.5 C#5:.5 G#4:.5 C#5:.5 | D#5:.5 B#4:.5 A#4:.5 G#4:1 r:.5")


def morning_parts(call: str = "flute", answer: str = "oboe") -> list[Part]:
    """The tune and its answer an octave lower, over held string chords (which
    instruments hold them is not read in a score: simplified)."""
    callers = eighths(N(MORNING_CALL, velocity=74))
    answers = eighths(N(MORNING_ANSWER, start=12, velocity=74))
    # held chords: whole bars for two bars, then two dotted quarters (6 eighths a bar)
    lengths = [6, 6, 3, 3, 3, 3, 6, 6, 3, 3, 3, 3]
    chords = ["E"] * 10 + ["G#", "G#"]
    voices = {"E": ("E2", "B2", "G#3", "B3"), "G#": ("G#2", "D#3", "B#3", "D#4")}
    held: list[list[Note]] = [[], [], [], []]
    t = 0.0
    for ln, sym in zip(lengths, chords):
        for k, p in enumerate(voices[sym]):
            held[k].append(Note(t, ln, en.pitch(p), 42))
        t += ln
    return [Part("Tune", call, callers, role="melody"), Part("Answer", answer, answers, role="melody"),
            Part("Violins II", "violin2", held[3], volume=82, role="harmony"),
            Part("Violas", "violas", held[2], volume=82, role="harmony"),
            Part("Cellos", "cellos", held[1], volume=82, role="harmony"),
            Part("Basses", "basses", held[0], volume=82, role="bass")]


# ---- Grieg, In the Hall of the Mountain King: the theme (from Grieg's piano arrangement)
KING_CREDIT = "Grieg, Peer Gynt Suite No. 1 (1888)"
KING_BPM = 138
KING_THEME = ("B1:.5 C#2:.5 D2:.5 E2:.5 F#2:.5 D2:.5 F#2:1 | E#2:.5 C#2:.5 E#2:1 E2:.5 C2:.5 E2:1 | "
              "B1:.5 C#2:.5 D2:.5 E2:.5 F#2:.5 D2:.5 F#2:.5 B2:.5 | A2:.5 F#2:.5 D2:.5 F#2:.5 A2:2 | "
              "B2:.5 C#3:.5 D3:.5 E3:.5 F#3:.5 D3:.5 F#3:1 | E#3:.5 C#3:.5 E#3:1 E3:.5 C3:.5 E3:1 | "
              "B2:.5 C#3:.5 D3:.5 E3:.5 F#3:.5 D3:.5 F#3:.5 B3:.5 | A3:.5 F#3:.5 D3:.5 F#3:.5 A3:2")
KING_FLAT = KING_THEME.split(" | ")[:4] * 2  # all eight bars in the first octave
KING_CHORDS = en.chords("Bm | Bm | Bm | D | Bm | Bm | Bm | D")


def king_theme(flat: bool = False, start: float = 0.0, velocity: int = 60) -> list[Note]:
    return N(" | ".join(KING_FLAT) if flat else KING_THEME, start=start, velocity=velocity)


def tonic_dominant(start: float, bars: int, low: int, velocity: int) -> list[Note]:
    """Quarters on B and F# (D and A in the D-major bars): the bassoons under the
    plucked tune."""
    out = []
    for bar in range(bars):
        root = "D" if bar % 4 == 3 else "B"
        r = en.nearest(en.parse_chord(root)[0], low + 5)
        for k in range(4):
            out.append(Note(start + bar * 4 + k, 0.6, r if k % 2 == 0 else r + 7, velocity))
    return out


# ================================================================ the arrangements

# ---- the orchestra
def _ode_full(id_: str, velocity: int = 96) -> Arrangement:
    """Ode to Joy for the whole orchestra, after the fourth statement: the tune on top
    in flutes and first violins, oboes and trumpets an octave under, clarinets and
    bassoons in harmony, horns holding, timpani on the strong beats, strings in short
    off-beat chords over a bass on the beat (the harmony parts written here)."""
    v = ode_voices(24, velocity)
    tune, cs = v["S"], ODE_CHORDS
    low_tune = up(tune, -12)
    parts = [
        Part("Flutes", "flute", tune, role="melody"),
        Part("Oboes", "oboe", soft(v["A"], velocity - 10), role="harmony"),
        Part("Clarinets", "clarinet", soft(v["T"], velocity - 14), role="harmony"),
        Part("Bassoons", "bassoon", soft(up(v["B"], 12), velocity - 14), role="bass"),
        Part("Horns", "horn", soft(up(v["T"], -12), velocity - 20), volume=86, role="harmony"),
        Part("Trumpets", "trumpet", soft(low_tune, velocity - 10), volume=86, role="melody"),
        Part("Timpani", "timpani", [Note(t, 1, 50 if chord_at(cs, t) == "D" else 45, velocity - 16)
                                    for t in range(0, 32, 2)], role="beat"),
        Part("Violins I", "violin1", tune, role="melody"),
        Part("Violins II", "violin2", offbeats(cs, 67, 2, velocity - 26, tune), role="harmony"),
        Part("Violas", "violas", offbeats(cs, 62, 1, velocity - 26, tune), role="harmony"),
        Part("Cellos", "cellos", roots(cs, 38, velocity - 10, every=1, fifth=True), role="bass"),
        Part("Basses", "basses", roots(cs, 28, velocity - 14, every=2), role="bass"),
    ]
    return _arr(id_, "Ode to Joy, the whole orchestra", parts, ODE_CREDIT, bpm=ODE_BPM, chords=cs,
                layers=[("Strings", ["Violins I", "Violins II", "Violas", "Cellos", "Basses"]),
                        ("Woodwinds", ["Flutes", "Oboes", "Clarinets", "Bassoons"]),
                        ("Brass", ["Horns", "Trumpets"]), ("Timpani", ["Timpani"])])


ODE_FULL = _ode_full("orch-ode-full")
EKN_STRINGS = _arr("orch-ekn", "Eine kleine Nachtmusik, string orchestra", ekn_parts(), EKN_CREDIT, bpm=EKN_BPM,
                   chords=EKN_CHORDS,
                   sections=[{"name": "Together", "bar": 1, "bars": 4, "text": "Every part on the same notes, in octaves."},
                             {"name": "Tune and accompaniment", "bar": 5, "bars": 4,
                              "text": "First violins alone on the tune; the rest accompany."}],
                   layers=[("Cellos and basses", ["Cellos", "Basses"]), ("Violas", ["Violas"]),
                           ("Second violins", ["Violins II"]), ("First violins", ["Violins I"])])
EKN_DIVIDED = _arr("orch-ekn-divided", "Eine kleine Nachtmusik, violins left and right", ekn_parts(), EKN_CREDIT,
                   bpm=EKN_BPM, chords=EKN_CHORDS, layout="orchestra-divided",
                   layers=EKN_STRINGS.layers)

# ---- the instruments
SWAN = _arr("orch-swan", "The Swan: cello and two pianos", swan_parts(), SWAN_CREDIT, bpm=SWAN_BPM, beats_per_bar=6,
            layout="", shows_range=True,
            tries=[Change("On a violin, an octave up", "The same tune an octave higher on a violin: brighter and "
                          "lighter, and no longer in the cello's singing middle.",
                          instruments={"Cello": "violin"}, octaves={"Cello": 1}),
                   Change("On a viola", "The viola, between the two: darker than the violin, thinner than the cello.",
                          instruments={"Cello": "viola"}),
                   Change("On a horn", "The same notes on a horn: round and warm, but a wind player has to breathe.",
                          instruments={"Cello": "horn"})])
LARGO = _arr("orch-largo", "Largo: English horn and muted strings", largo_parts(), LARGO_CREDIT, bpm=LARGO_BPM,
             chords=LARGO_CHORDS,
             layers=[("Strings", [n for n in LARGO_STRINGS]), ("English horn", ["English horn"]),
                     ("Clarinets", ["Clarinets"])],
             tries=[Change("On an oboe", "Its cousin, the oboe: brighter and more pointed.",
                           instruments={"English horn": "oboe"}),
                    Change("On a flute", "The flute is weak this low: listen to the tune fade into the strings.",
                           instruments={"English horn": "flute"}),
                    Change("On a clarinet", "Smooth and hollow; the warmth is different.",
                           instruments={"English horn": "clarinet"})],
             shows_range=True)
MORNING = _arr("orch-morning", "Morning Mood: flute, then oboe", morning_parts(), MORNING_CREDIT, bpm=MORNING_BPM,
               beats_per_bar=6, beat_unit=8,
               tries=[Change("Swap them", "The oboe starts high and the flute answers low, the wrong way round: "
                             "the flute's bottom octave is weak and the answer fades.",
                             instruments={"Tune": "oboe", "Answer": "flute"}),
                      Change("Both on the flute", "One colour for both phrases: the answer no longer sounds like a "
                             "second voice.", instruments={"Answer": "flute"}),
                      Change("Clarinet answers", "Another answer in the oboe's octave, smoother and rounder.",
                             instruments={"Answer": "clarinet"})],
               shows_range=True)


def _king_low(id_: str) -> Arrangement:
    """Bar 1 and the first statement: two stopped horns, then the tune plucked by
    cellos and basses, the bassoons on the beat."""
    horns = [Note(0, 4, 54, 40), Note(0, 4, 66, 40)]
    theme = king_theme(start=4, velocity=58)
    parts = [Part("Horns", "horn", horns, volume=80, role="harmony"),
             Part("Cellos", "pizz", up(theme, 12), role="melody"),
             Part("Basses", "pizz", theme, role="melody"),
             Part("Bassoons", "bassoon", tonic_dominant(4, 8, 47, 46), volume=86, role="bass")]
    return _arr(id_, "Mountain King: the bottom of the orchestra", parts, KING_CREDIT, bpm=KING_BPM, shows_range=True,
                chords=[(t + 4, l, s) for t, l, s in KING_CHORDS],
                tries=[Change("Bowed, not plucked", "The same notes bowed: smooth and heavier, the creeping steps gone.",
                              instruments={"Cellos": "cellos", "Basses": "basses"}),
                       Change("On a tuba", "The basses' notes on a tuba, the cellos silent: the same register, "
                              "a brass colour, and much heavier.", instruments={"Basses": "tuba"}, mute=["Cellos"])])


KING_LOW = _king_low("orch-king-low")

# a tune in one instrument's three registers: the clarinet
CLARINET_REGISTERS = {}
for key, semis, label in (("low", 0, "low"), ("middle", 12, "middle"), ("high", 24, "high")):
    CLARINET_REGISTERS[key] = _arr(f"orch-clarinet-{key}", f"Ode to Joy, clarinet, {label}",
                                   [Part("Clarinet", "clarinet", up(ODE, semis), role="melody")], ODE_CREDIT,
                                   bpm=ODE_BPM, chords=ODE_CHORDS, shows_range=True)

# ---- the building blocks
SPACING_CHORDS = ["C", "F", "G7", "C"]
_WIDE_PLAYERS = [("Basses", "basses"), ("Cellos", "cellos"), ("Violas", "violas"), ("Violins II", "violin2"),
                 ("Violins I", "violin1")]
SPACINGS = {
    "wide": ("Wide at the bottom, close at the top", _WIDE_PLAYERS, [
        ("C2", "C3", "G3", "C4", "E4"), ("F2", "C3", "A3", "C4", "F4"),
        ("G2", "D3", "B3", "D4", "F4"), ("C2", "C3", "G3", "C4", "E4")]),
    "muddy": ("Close at the bottom: muddy", [
        ("Basses", "basses"), ("Cellos, lower", "cellos"), ("Cellos, upper", "cellos"), ("Violas, lower", "violas"),
        ("Violas, upper", "violas")], [
        ("C2", "E2", "G2", "C3", "E3"), ("F2", "A2", "C3", "F3", "A3"),
        ("G2", "B2", "D3", "F3", "G3"), ("C2", "E2", "G2", "C3", "E3")]),
    "empty": ("An empty middle", [
        ("Basses", "basses"), ("Cellos", "cellos"), ("Violins II", "violin2"), ("Violins I, lower", "violin1"),
        ("Violins I, upper", "violin1")], [
        ("C2", "C3", "C5", "E5", "G5"), ("F2", "C3", "C5", "F5", "A5"),
        ("G2", "G3", "B4", "F5", "G5"), ("C2", "C3", "C5", "E5", "G5")]),
}
SPACING = {}
for key, (label, players, chords) in SPACINGS.items():
    parts = [Part(name, inst, [Note(i * 4, 4, en.pitch(ch[k]), 70) for i, ch in enumerate(chords)],
                  role="bass" if k == 0 else "harmony") for k, (name, inst) in enumerate(players)]
    SPACING[key] = _arr(f"orch-spacing-{key}", label, parts, "Made up here: C, F, G7, C",
                        bpm=60, chords=en.chords(" | ".join(SPACING_CHORDS)))


def _doubling(key: str, label: str, top: tuple[str, str, int], second: tuple[str, str, int] | None) -> Arrangement:
    """Ode to Joy's tune on one instrument, or two (unison or octaves), over the same
    quiet strings."""
    v = ode_voices(24, 78)
    name, inst, semis = top
    parts = [Part(name, inst, up(ODE, semis + 0), role="melody")]
    if second:
        n2, i2, s2 = second
        parts.append(Part(n2, i2, up(ODE, s2), role="melody"))
    parts += [Part("Violas", "violas", soft(up(v["T"], -12), 44), volume=80, role="harmony"),
              Part("Cellos", "cellos", soft(v["B"], 50), volume=80, role="bass")]
    return _arr(f"orch-doubling-{key}", label, parts, ODE_CREDIT, bpm=ODE_BPM, chords=ODE_CHORDS, shows_range=True)


DOUBLING = {
    "violins": _doubling("violins", "First violins alone", ("Violins I", "violin1", 24), None),
    "unison": _doubling("unison", "Violins and flute in unison", ("Violins I", "violin1", 24), ("Flute", "flute", 24)),
    "octaves": _doubling("octaves", "Flute over clarinet, an octave apart", ("Flute", "flute", 24),
                         ("Clarinet", "clarinet", 12)),
    "reversed": _doubling("reversed", "Clarinet over flute: the wrong way round", ("Clarinet", "clarinet", 24),
                          ("Flute", "flute", 12)),
}

ODE_ALONE = _arr("orch-ode-alone", "Ode to Joy: cellos and basses alone",
                 [Part("Cellos", "cellos", soft(ODE, 64), role="melody"),
                  Part("Basses", "basses", soft(up(ODE, -12), 60), role="melody")], ODE_CREDIT, bpm=ODE_BPM)


def _chorale(id_: str, label: str, groups: list[str], volume: int = 100) -> Arrangement:
    """The chorale's four voices for strings, brass, woodwinds or all of them."""
    v = chorale_voices()
    table = {
        "strings": [("Violins I", "violin1", "S", 0), ("Violins II", "violin2", "A", 0), ("Violas", "violas", "T", 0),
                    ("Cellos", "cellos", "B", 0), ("Basses", "basses", "B", -12)],
        "brass": [("Trumpets", "trumpet", "S", 0), ("Horns", "horn", "A", 0), ("Trombones", "trombone", "T", 0),
                  ("Tuba", "tuba", "B", 0)],
        "winds": [("Flutes", "flute", "S", 12), ("Oboes", "oboe", "A", 12), ("Clarinets", "clarinet", "T", 12),
                  ("Bassoons", "bassoon", "B", 12)],
    }
    parts = []
    for g in groups:
        for name, inst, voice, semis in table[g]:
            vel = 74 if g == "strings" else 66 if len(groups) > 1 else 74
            parts.append(Part(name, inst, soft(up(v[voice], semis), vel), volume=volume,
                              role="melody" if voice == "S" else "bass" if voice == "B" else "harmony"))
    layers = [(g.capitalize() if g != "winds" else "Woodwinds", [n for n, *_ in table[g]]) for g in groups]
    return _arr(id_, label, parts, CHORALE_CREDIT, bpm=CHORALE_BPM, lead=3, layers=layers if len(groups) > 1 else [],
                shows_range="winds" in groups)


CHORALE_STRINGS = _chorale("orch-chorale-strings", "The chorale on strings", ["strings"])
CHORALE_BRASS = _chorale("orch-chorale-brass", "The chorale on brass", ["brass"])
CHORALE_WINDS = _chorale("orch-chorale-winds", "The chorale on woodwinds, an octave up", ["winds"])
CHORALE_ALL = _chorale("orch-chorale-all", "The chorale, everyone", ["strings", "winds", "brass"])

# ---- getting louder: the first eight bars of each of the Ode's four statements
def _ode_statements() -> Arrangement:
    cs8 = ODE_CHORDS
    parts: dict[str, list[Note]] = {k: [] for k in (
        "Cellos", "Basses", "Violas", "Bassoons", "Violins I", "Violins II", "Flutes", "Oboes", "Clarinets",
        "Horns", "Trumpets", "Timpani")}

    def at(k: int, ns: list[Note]) -> list[Note]:
        return later(ns, k * 32)

    # 1: cellos and basses alone, quietly
    parts["Cellos"] += soft(ODE, 52)
    parts["Basses"] += soft(up(ODE, -12), 48)
    # 2: violas and cellos an octave higher, a bassoon line above (written here), the basses on their own bass line
    t2 = soft(up(ODE, 12), 58)
    parts["Violas"] += at(1, t2)
    parts["Cellos"] += at(1, t2)
    from just_fantastic.arranging import countermelody
    parts["Bassoons"] += at(1, countermelody(cs8, t2, 69, 76, every=2, velocity=56, tonic=2, passing=False))
    parts["Basses"] += at(1, roots(cs8, 28, 46))
    # 3: first violins on the tune, second violins in running eighths (written here), the rest accompanying
    t3 = soft(up(ODE, 24), 66)
    parts["Violins I"] += at(2, t3)
    parts["Violins II"] += at(2, running(cs8, t3, 62, 74, velocity=52))
    a3, b3 = inner(cs8, up(ODE, 12), 64, 2, 48)
    parts["Violas"] += at(2, a3)
    parts["Cellos"] += at(2, roots(cs8, 38, 54, every=2))
    parts["Basses"] += at(2, roots(cs8, 28, 50, every=2))
    # 4: everyone, loud (the harmony parts written here)
    full = ODE_FULL
    for p in full.parts:
        parts[p.name] += at(3, p.notes)
    names = list(parts)
    insts = {p.name: p.instrument for p in full.parts}
    roles = {p.name: p.role for p in full.parts}
    out = [Part(n, insts[n], sorted(parts[n], key=lambda x: x.start), role=roles[n]) for n in names]
    texts = ["Cellos and basses alone, quietly: the whole orchestra waits.",
             "Violas join the cellos an octave higher; a bassoon plays a line above; the basses leave the tune.",
             "First violins take the tune; second violins run in eighths; the rest accompany.",
             "Everyone, loud: the tune on top in the woodwinds, brass and timpani join, strings in short chords."]
    return _arr("orch-ode-statements", "Ode to Joy: four statements", out, ODE_CREDIT, bpm=ODE_BPM,
                chords=[(t + k * 32, l, s) for k in range(4) for t, l, s in cs8],
                sections=[{"name": f"Statement {k + 1}", "bar": k * 8 + 1, "bars": 8, "text": texts[k]}
                          for k in range(4)],
                shows_range=True,
                tries=[Change("Only louder", "The first statement four times, each louder: the same cellos and "
                              "basses, harder. Compare it with adding instruments.",
                              notes={"Cellos": [replace(n, start=n.start + k * 32, velocity=v) for k, v in
                                                enumerate((52, 70, 88, 110)) for n in ODE],
                                     "Basses": [replace(n, start=n.start + k * 32, pitch=n.pitch - 12, velocity=v)
                                                for k, v in enumerate((48, 66, 84, 106)) for n in ODE]},
                              mute=[n for n in names if n not in ("Cellos", "Basses")])])


ODE_STATEMENTS = _ode_statements()


def _king_build() -> Arrangement:
    """The Mountain King tune four times, growing: plucked low strings and bassoons;
    the bassoons take the tune; violins with oboe and clarinet over off-beats; then
    everyone (simplified: the middle entries were not read in a score)."""
    P: dict[str, list[Note]] = {k: [] for k in (
        "Horns", "Bassoons", "Cellos, plucked", "Basses, plucked", "Oboe", "Clarinet", "Violins I", "Violins II",
        "Violas", "Cellos", "Basses", "Trumpets", "Timpani")}
    P["Horns"] += [Note(0, 4, 54, 40), Note(0, 4, 66, 40)]
    s = [4 + 32 * k for k in range(4)]
    th = king_theme(start=s[0], velocity=56)
    P["Cellos, plucked"] += up(th, 12)
    P["Basses, plucked"] += th
    P["Bassoons"] += tonic_dominant(s[0], 8, 47, 44)
    # 2: the bassoons take the tune in octaves; the plucked strings keep the beat
    th2 = king_theme(flat=True, start=s[1], velocity=66)
    P["Bassoons"] += up(th2, 12) + up(th2, 24)
    P["Cellos, plucked"] += tonic_dominant(s[1], 8, 47, 58)
    P["Basses, plucked"] += tonic_dominant(s[1], 8, 35, 56)
    # 3: the tune in both violins an octave apart with oboe and clarinet; off-beats under them
    th3 = king_theme(flat=True, start=s[2], velocity=76)
    P["Violins I"] += up(th3, 36)
    P["Violins II"] += up(th3, 24)
    P["Oboe"] += up(th3, 36)
    P["Clarinet"] += up(th3, 24)
    cs3 = [(t + s[2], l, x) for t, l, x in KING_CHORDS]
    P["Violas"] += offbeats(cs3, 62, 2, 62)
    P["Cellos, plucked"] += [Note(n.start, 0.4, n.pitch, 62) for n in roots(cs3, 47, every=1)]
    P["Basses, plucked"] += [Note(n.start + 0.5, 0.4, n.pitch, 60) for n in roots(cs3, 35, every=1)]
    # 4: everyone: the strings' tune in octaves in repeated sixteenths, cellos and basses falling B-A-G-F#,
    #    woodwind off-beats, brass on the ends of phrases, timpani on the beat
    th4 = king_theme(flat=True, start=s[3], velocity=104)
    trem = [Note(n.start + h * n.length / 2, n.length / 2, n.pitch, n.velocity) for n in th4 for h in (0, 1)]
    P["Violins I"] += up(trem, 48)
    P["Violins II"] += up(trem, 36)
    P["Violas"] += up(trem, 24)
    fall = ["B3", "A3", "G3", "F#3"] * 2
    for bar in range(8):
        for k, p in enumerate(fall):
            P["Cellos"].append(Note(s[3] + bar * 4 + k * 0.5, 0.5, en.pitch(p), 104))
            P["Basses"].append(Note(s[3] + bar * 4 + k * 0.5, 0.5, en.pitch(p) - 24, 100))
    cs4 = [(t + s[3], l, x) for t, l, x in KING_CHORDS]
    P["Oboe"] += offbeats(cs4, 79, 1, 88)
    P["Clarinet"] += offbeats(cs4, 74, 1, 88)
    for bar in (3, 7):  # the ends of the phrases: trumpets, and horns an octave under
        ends = [n for n in th4 if s[3] + bar * 4 <= n.start < s[3] + bar * 4 + 4]
        P["Trumpets"] += [Note(n.start, n.length, n.pitch + 24, 96) for n in ends]
        P["Horns"] += [Note(n.start, n.length, n.pitch + 12, 90) for n in ends]
    P["Timpani"] += [Note(s[3] + b, 0.5, 47 if (b // 4) % 4 != 3 else 50, 96) for b in range(0, 32, 2)]
    # the last chord: everyone on B, the basses having dropped out just before
    end = s[3] + 32
    for name, p in (("Violins I", 83), ("Violins II", 71), ("Violas", 62), ("Cellos", 47), ("Oboe", 83),
                    ("Clarinet", 74), ("Horns", 59), ("Trumpets", 71), ("Bassoons", 47), ("Timpani", 47)):
        P[name].append(Note(end, 2, p, 112))
    inst = {"Horns": "horn", "Bassoons": "bassoon", "Cellos, plucked": "pizz", "Basses, plucked": "pizz",
            "Oboe": "oboe", "Clarinet": "clarinet", "Violins I": "violin1", "Violins II": "violin2",
            "Violas": "violas", "Cellos": "cellos", "Basses": "basses", "Trumpets": "trumpet", "Timpani": "timpani"}
    role = {"Timpani": "beat", "Basses": "bass", "Cellos": "bass", "Horns": "harmony"}
    parts = [Part(n, inst[n], sorted(ns, key=lambda x: x.start), role=role.get(n, "melody")) for n, ns in P.items()]
    texts = ["Cellos and basses pluck the tune, very quietly; the bassoons mark the beat.",
             "The bassoons take the tune in octaves; the plucked strings keep the beat.",
             "Both violins an octave apart, doubled by oboe and clarinet, over short off-beats.",
             "Everyone: the strings' tune in fast repeated notes, cellos and basses falling, brass and timpani."]
    return _arr("orch-king-build", "Mountain King: the build", parts, KING_CREDIT, bpm=KING_BPM, shows_range=True,
                chords=[(t + s[k], l, x) for k in range(4) for t, l, x in KING_CHORDS],
                sections=[{"name": f"Time {k + 1}", "bar": 2 + 8 * k, "bars": 8, "text": texts[k]} for k in range(4)],
                tries=[Change("Without the brass and timpani", "The same build with the heaviest instruments left out: "
                              "it grows, but never arrives.", mute=["Trumpets", "Horns", "Timpani"])])


KING_BUILD = _king_build()

# ---- arranging for orchestra
K545_PIANO = _arr("orch-k545-piano", "K. 545 as Mozart wrote it", [
    Part("Right hand", "piano", N(K545_RIGHT, velocity=80), role="melody"),
    Part("Left hand", "piano", N(K545_LEFT, velocity=60), volume=90, role="harmony")], K545_CREDIT, bpm=K545_BPM,
    chords=K545_CHORDS, layout="")


def _k545_strings(id_: str, label: str, winds: bool = False) -> Arrangement:
    v = k545_voices()
    parts = [Part("Violins I", "violin1", v["S"], role="melody"),
             Part("Violins II", "violin2", soft(v["A"], 52), volume=86, role="harmony"),
             Part("Violas", "violas", soft(v["F"], 54), volume=90, role="line"),
             Part("Cellos", "cellos", soft(v["B"], 62), role="bass")]
    if winds:
        parts.insert(1, Part("Oboe", "oboe", soft(v["S"], 64), volume=84, role="melody"))
        horns = []
        for t0, ln, sym in K545_CHORDS:  # root and fifth, held through each chord
            r = en.nearest(en.parse_chord(sym)[0], 47)
            horns += [Note(t0, ln, r, 40), Note(t0, ln, r + 7, 40)]
        parts.append(Part("Horns", "horn", horns, volume=74, role="harmony"))
    tries = [] if winds else [
        Change("No moving part", "The violas hold too: every part still, and the music stops moving.",
               notes={"Violas": soft(v["T"], 54)}),
        Change("The broken chords in the cellos", "Mozart's left-hand figure an octave down in the cellos: "
               "low and thick, a blur under the tune.", notes={"Cellos": soft(up(v["F"], -12), 60)}, mute=["Violas"])]
    return _arr(id_, label, parts, K545_CREDIT, bpm=K545_BPM, chords=K545_CHORDS, tries=tries,
                zoom={"parts": ["Violas", "Violins II", "Cellos"], "against": "Cellos", "bar": 1, "bars": 2})


K545_STRINGS = _k545_strings("orch-k545-strings", "K. 545 for strings")
K545_WINDS = _k545_strings("orch-k545-winds", "K. 545 for strings, oboe and horns", winds=True)


def _quartet() -> Arrangement:
    """Mozart's 'Hunt' quartet, K. 458, the opening (6/8, counted in eighths)."""
    text = {
        "Violin I": "r:2.5 F5:.5 F5:.5 D5:.5 D5:.5 D5:.5 Bb4:.5 Bb4:.5 Bb4:1 D5:.5 C5:1 D5:.5 Eb5:.75 D5:.25 C5:.5 "
                    "G4:.5 Bb4:.5 A4:.5 Bb4:1 D5:.5 C5:1 F5:.5 F5:.25 G5:.25 F5:.5 D5:.5 D5:.25 Eb5:.25 D5:.5 Bb4:.5 "
                    "Bb4:1 D5:.5 C5:1 D5:.5 Eb5:.75 D5:.25 C5:.5 G4:.5 Bb4:.5 A4:.5 Bb4:1 D5:.5 Bb4:1",
        "Violin II": "r:2.5 D5:.5 D5:.5 Bb4:.5 Bb4:.5 Bb4:.5 F4:.5 F4:.5 F4:1 Bb4:.5 A4:1 Bb4:.5 C5:1 r:.5 C4:1.5 "
                     "F4:1 Bb4:.5 A4:1 D5:.5 D5:.25 Eb5:.25 D5:.5 Bb4:.5 Bb4:.25 C5:.25 Bb4:.5 F4:.5 F4:1 Bb4:.5 "
                     "A4:1 Bb4:.5 C5:1 r:.5 C4:1.5 Bb3:.5 Bb3:.25 A3:.25 Bb3:.25 A3:.25 Bb3:1 F4:.5",
        "Viola": "r:3 Bb4:1 F4:.5 F4:.5 D4:.5 D4:.5 D4:1 F4:.5 F4:1.5 G4:.75 F4:.25 Eb4:.5 Eb4:1 C4:.5 Bb3:.5 D4:.5 "
                 "F4:.5 F4:1.5 Bb4:1 F4:.5 F4:.25 G4:.25 F4:.5 D4:.5 D4:1 F4:.5 F4:1.5 G4:.75 F4:.25 Eb4:.5 Eb4:1.5 "
                 "D4:1 F4:.5 D4:1 D4:.5",
        "Cello": "r:3 Bb3:1 r:.5 Bb2:1 r:.5 D3:1 Bb2:.5 F3:1 D3:.5 C3:1 r:.5 Eb3:.5 C3:.5 F3:.5 D3:1 Bb2:.5 F3:1.5 "
                 "Bb3:1 r:.5 Bb2:1 r:.5 D3:1 Bb2:.5 F3:1 D3:.5 C3:1.5 Eb3:.5 C3:.5 F3:.5 Bb2:.5 Bb2:.5 Bb2:.5 Bb2:1.5",
    }
    inst = {"Violin I": "violin", "Violin II": "violin", "Viola": "viola", "Cello": "cello"}
    parts = [Part(k, inst[k], eighths(N(v, velocity=80)), role="melody" if k == "Violin I" else "")
             for k, v in text.items()]
    return _arr("orch-quartet", "The Hunt quartet, the opening", parts, "Mozart, String Quartet in B♭, K. 458 (1784)",
                bpm=150, beats_per_bar=6, beat_unit=8, lead=5, layout="quartet",
                layers=[("Cello", ["Cello"]), ("Viola", ["Viola"]), ("Second violin", ["Violin II"]),
                        ("First violin", ["Violin I"])],
                tries=[Change("Without the first violin", "The other three alone: a complete accompaniment, waiting "
                              "for a tune.", mute=["Violin I"]),
                       Change("Cello on a bassoon", "Swap one string for a wind: the bass line turns reedy and "
                              "stands apart.", instruments={"Cello": "bassoon"})])


QUARTET = _quartet()

# ---- one tune, several ensembles
# each part: its name, instrument, the voice it plays and where its notes should centre (MIDI). The
# whole piece moves by octaves to put its tune near the first tune part's register; a part still more
# than a sixth from its own register moves by octaves to sit nearest it, then into the instrument's reach.
ENSEMBLES = {
    "strings": ("Strings", "Violins, violas, cellos and basses: the orchestra's core, and the most even blend.",
                [("Violins I", "violin1", "S", 72), ("Violins II", "violin2", "A", 66), ("Violas", "violas", "T", 60),
                 ("Cellos", "cellos", "B", 48), ("Basses", "basses", "B", 36)]),
    "winds": ("Wind quintet", "Flute, oboe, clarinet, horn and bassoon: five different colours that blend less.",
              [("Flute", "flute", "S", 79), ("Oboe", "oboe", "A", 72), ("Clarinet", "clarinet", "T", 66),
               ("Horn", "horn", "T", 56), ("Bassoon", "bassoon", "B", 52)]),
    "brass": ("Brass quintet", "Two trumpets, horn, trombone and tuba: bright on top, broad underneath.",
              [("Trumpet 1", "trumpet", "S", 72), ("Trumpet 2", "trumpet", "A", 66), ("Horn", "horn", "T", 60),
               ("Trombone", "trombone", "T", 52), ("Tuba", "tuba", "B", 40)]),
    "orchestra": ("Full orchestra", "Every family: the tune doubled on top, the harmony shared out.",
                  [("Violins I", "violin1", "S", 72), ("Flute", "flute", "S", 79), ("Oboe", "oboe", "A", 72),
                   ("Clarinet", "clarinet", "T", 66), ("Bassoon", "bassoon", "B", 52), ("Horn", "horn", "T", 56),
                   ("Trumpet", "trumpet", "S", 70), ("Trombone", "trombone", "B", 50),
                   ("Violins II", "violin2", "A", 66), ("Violas", "violas", "T", 60), ("Cellos", "cellos", "B", 48),
                   ("Basses", "basses", "B", 36)]),
    "piano": ("Piano", "The piece on one piano: both hands.",
              [("Right hand", "piano", "S", 72), ("Left hand", "piano", "F|A+T+B", 62)]),
}
def _voice(voices: dict[str, list[Note]], spec: str) -> tuple[str, list[Note]]:
    """``"F|T"``: the figure if the piece has one, else the tenor; ``"A+T+B"``: the
    three together. Returns the voice used (the last named) and its notes."""
    for choice in spec.split("|"):
        keys = choice.split("+")
        if all(k in voices for k in keys):
            return keys[-1], sorted([n for k in keys for n in voices[k]], key=lambda n: n.start)
    return "", []


def _middle(ns: list[Note]) -> float:
    ps = sorted(n.pitch for n in ns)
    return ps[len(ps) // 2]


def _reachable(inst_id: str, ns: list[Note], k: int) -> bool:
    inst = en.INSTRUMENTS[inst_id]
    return all(inst.low <= n.pitch + 12 * k <= inst.high for n in ns)


def _octaves(diff: float) -> int:
    return 0 if abs(diff) <= 8 else round(diff / 12)  # within a sixth: leave it


def _ensemble_parts(voices: dict[str, list[Note]], ensemble: str) -> list[Part]:
    """The piece's voices for the ensemble: the whole piece moved by octaves to put
    its tune near the ensemble's tune register, a part far from its own register
    moved again, and each into its instrument's reach."""
    spec = ENSEMBLES[ensemble][2]
    tune_target = next(t for _, _, v, t in spec if v == "S")
    whole = _octaves(tune_target - _middle(voices["S"]))
    parts = []
    top: float | None = None  # the middle of the first tune part, as placed
    for name, inst, which, target in spec:
        voice, ns = _voice(voices, which)
        if not ns:
            continue
        want = whole + _octaves(target - (_middle(ns) + 12 * whole))
        k = next((want + d for d in (0, -1, 1, -2, 2) if _reachable(inst, ns, want + d)), 0)
        if voice == "S" and top is None:
            top = _middle(ns) + 12 * k
        while voice != "S" and top is not None and _middle(ns) + 12 * k > top and _reachable(inst, ns, k - 1):
            k -= 1  # a harmony part never sits above the tune
        parts.append(Part(name, inst, up(ns, 12 * k),
                          role="melody" if voice == "S" else "bass" if voice == "B" else "harmony"))
    return parts


ODE_ENSEMBLES = {}
for key, (title, _, _) in ENSEMBLES.items():
    if key == "piano":
        continue
    v = ode_voices(24, 82)
    ODE_ENSEMBLES[key] = _arr(f"orch-ode-{key}", f"Ode to Joy, {title.lower()}", _ensemble_parts(v, key), ODE_CREDIT,
                              bpm=ODE_BPM, chords=ODE_CHORDS)

# ================================================================ the workshop

PIECES = {
    "chorale": ("A Bach chorale", CHORALE_CREDIT, CHORALE_BPM, 3.0),
    "ode": ("Ode to Joy", ODE_CREDIT, ODE_BPM, 0.0),
    "k545": ("Mozart, K. 545", K545_CREDIT, K545_BPM, 0.0),
}


def _piece_voices(piece: str) -> dict[str, list[Note]]:
    if piece == "chorale":
        return chorale_voices()
    if piece == "ode":
        return ode_voices(24, 82)
    return k545_voices()


def workshop(piece: str, ensemble: str) -> Arrangement:
    """A piece for one of the ensembles, made on request: ``orch:<piece>:<ensemble>``.
    A part its instrument can't reach moves by octaves until it can."""
    if piece not in PIECES or ensemble not in ENSEMBLES:
        raise KeyError(f"orch:{piece}:{ensemble}")
    title, credit, bpm, lead = PIECES[piece]
    parts = _ensemble_parts(_piece_voices(piece), ensemble)
    layout = "orchestra" if ensemble != "piano" else ""
    return Arrangement(f"orch:{piece}:{ensemble}", f"{title}, {ENSEMBLES[ensemble][0].lower()}", parts, bpm=bpm,
                       lead=lead, credit=credit, layout=layout,
                       chords=ODE_CHORDS if piece == "ode" else K545_CHORDS if piece == "k545" else [],
                       summary=f"{title} for {ENSEMBLES[ensemble][0].lower()}.")


def choices() -> dict:
    return {"tunes": [{"id": k, "title": t[0], "credit": t[1]} for k, t in PIECES.items()],
            "bands": [{"id": k, "title": e[0], "text": e[1]} for k, e in ENSEMBLES.items()]}


# ================================================================ the pages

_RK = "Rimsky-Korsakov, Principles of Orchestration (English edition 1922)"
_OMT = "Open Music Theory, 2nd edition, ch. 10"

PAGES = [
    # ---------------------------------------------------------------- the orchestra
    Page("the-orchestra", "orchestra", "The orchestra", "Four families, and where they sit.",
         ["An orchestra is four families: strings, woodwinds, brass and percussion, with harp and keyboards as "
          "extras. The strings sit at the front, the woodwinds behind them in the middle, the brass behind those, "
          "and the percussion at the back.",
          "The strings play almost all the time; the louder families come and go. Click a player on the stage to "
          "hear their part alone."],
         ["The strings carrying the music, and the winds and brass adding colour and weight.",
          "Where each family sits: every part sounds from its seat, left to right."],
         ["Open Music Theory orders the families from lightest to heaviest as strings, winds, brass and "
          "percussion: “the strings generally play the most, the percussion the least” (" + _OMT + ").",
          "A medium string section in Rimsky-Korsakov's table: 12 first violins, 10 second violins, 8 violas, "
          "6 cellos and 4 to 6 double basses (" + _RK + ")."],
         [("Strings", "Violins I and II, violas, cellos and double basses: the orchestra's core."),
          ("Woodwinds", "Flutes, oboes, clarinets and bassoons, with piccolo and English horn."),
          ("Brass", "Horns, trumpets, trombones and tuba."),
          ("Percussion", "Timpani, then drums, cymbals and tuned instruments."),
          ("Section", "Every player of one part: a dozen first violins play one line.")],
         [Example("The whole orchestra", ODE_FULL.id, "Ode to Joy, with every family (the harmony parts are "
                  "written here, after Beethoven's fourth statement)."),
          Example("Strings alone", EKN_STRINGS.id, "Eine kleine Nachtmusik, the opening, as Mozart wrote it.")],
         kind="stage",
         note="General MIDI has one violin sound, so a whole section plays on its string-ensemble sound; solo "
              "strings use the solo sounds."),
    Page("seating", "orchestra", "Where the strings sit", "Violins together, or left and right.",
         ["Today most orchestras seat the strings high to low, left to right: first violins, second violins, "
          "violas, cellos, with the basses behind the cellos. The older layout puts the second violins on the "
          "right, facing the firsts, so the two parts can answer each other across the stage.",
          "Play the same music in both layouts. With the violins left and right, listen for the second violins' "
          "repeated notes moving across to the other side."],
         ["Bars 1 to 4: every part together, in octaves.",
          "Bars 5 to 8: the tune in the first violins; the second violins' fast repeated notes under it."],
         ["The high-to-low layout is credited to Leopold Stokowski in the 1920s; the older divided layout was "
          "usual in the 18th and 19th centuries, and composers wrote for it (an American orchestra's own account, 2017).",
          "Second violins “generally sit nearer to the violas than the first” (" + _RK + ")."],
         [("Violins together", "First and second violins side by side on the left."),
          ("Violins left and right", "Firsts on the left, seconds on the right, facing them."),
          ("Desk", "Two string players sharing a music stand.")],
         [Example("Violins together", EKN_STRINGS.id, "The common modern layout."),
          Example("Violins left and right", EKN_DIVIDED.id, "The older layout: listen for the second violins on "
                  "the right.")],
         kind="stage"),
    # ---------------------------------------------------------------- the instruments
    Page("strings", "instruments", "Strings", "The cello's singing middle, and its neighbours.",
         ["The strings can play almost anything, at any speed, for as long as needed. Each has a part of its range "
          "where it sounds its best: for the cello, the middle, where The Swan's tune lies.",
          "Try this moves the tune to a violin, a viola and a horn. The notes stay the same; the colour changes."],
         ["The cello's tone in the middle of its range: warm, like a voice.",
          "The piano's rippling figure in the same octave, kept apart by its different sound and shorter notes."],
         ["Saint-Saëns scored The Swan for cello and two pianos: one plays rippling sixteenths, the other rolled "
          "chords (Durand study score, 1922)."],
         [("Violin", "The highest string: from G below middle C up."),
          ("Viola", "A fifth lower than the violin: darker, quieter."),
          ("Cello", "An octave below the viola: from the C two octaves below middle C."),
          ("Double bass", "Sounds an octave lower than written; it mostly doubles the cellos."),
          ("Plucked", "Pizzicato: the string plucked with a finger, short and dry.")],
         [Example("The Swan", SWAN.id, "The cello's first eight bars over the two pianos (the piano parts after bar "
                  "3 follow Saint-Saëns's pattern on chords read from the tune: " + SIMPLIFIED + ").")],
         note="The cello and the pianos are solo players here, so they use General MIDI's solo sounds."),
    Page("woodwinds", "instruments", "Woodwinds", "Four colours: flute, oboe, clarinet, bassoon, and their cousins.",
         ["Woodwinds are more different from each other than the strings are. The flute is pure and airy, the "
          "oboe reedy and pointed, the clarinet smooth, the bassoon dry and low. The English horn is a lower, "
          "darker oboe.",
          "In Morning Mood the flute plays the tune and the oboe answers an octave lower. In the Largo the "
          "English horn sings over very soft strings."],
         ["The answer in a lower instrument when the phrase comes back lower.",
          "How quiet the strings are under the English horn: soft, long notes, all below the tune."],
         ["In Morning Mood the flute plays bars 1 to 4 from B, the oboe answers in bars 5 to 8 an octave lower "
          "(Eda 2019, from the full score).",
          "If a phrase is answered higher, give the answer to a higher instrument, and lower to a lower one: an oboe "
          "answered by a clarinet in its upper range sounds wrong (" + _RK + ").",
          "In the Largo, the muted strings play very softly, mostly in long notes below the English horn "
          "(Dvořák, Simrock, 1894)."],
         [("Flute", "Bright and airy at the top, weak at the bottom."),
          ("Oboe", "A reedy, pointed sound that carries."),
          ("English horn", "A lower oboe; written a fifth higher than it sounds."),
          ("Clarinet", "Smooth; written a tone higher than it sounds (in B♭)."),
          ("Bassoon", "The bass of the woodwinds.")],
         [Example("Morning Mood", MORNING.id, "Flute, then oboe (the held chords under them: " + SIMPLIFIED + ")."),
          Example("Largo", LARGO.id, "The English horn over muted strings, then the clarinets joining, "
                  "bars 7 to 14 as Dvořák wrote them.")],
         note="The roll shows every instrument at the pitch it sounds, not the pitch its player reads."),
    Page("bottom", "instruments", "The bottom of the orchestra", "Cellos, basses and bassoons, plucked and played.",
         ["In the Hall of the Mountain King starts at the bottom: two horns hold a quiet note, then cellos and "
          "basses pluck the tune while the bassoons mark the beat underneath.",
          "Low instruments need room. Plucked notes are short, so a low tune stays clear; held low notes close "
          "together turn to mud (see Spacing)."],
         ["The cellos and basses an octave apart, plucking the same tune.",
          "The bassoons' steady beat on the home note and the fifth."],
         ["Grieg's score: horns hold the opening note stopped and very soft; then cellos and basses play the tune "
          "pizzicato, with the bassoons on the beat (a score with orchestral cues, read for this page).",
          "Double basses rarely play alone; they mostly play “in unison or in octaves with the "
          "violoncellos” (" + _RK + ")."],
         [("Pizzicato", "Plucked."), ("Arco", "Bowed: the usual way."),
          ("Stopped horn", "The player's hand closes the bell: a quiet, buzzing note."),
          ("Bassoon", "Low reed, dry and clear; it marks the beat here.")],
         [Example("Mountain King, the start", KING_LOW.id, "Bar 1 and the first eight bars of the tune, the tune in "
                  "the octaves of Grieg's own piano arrangement.")]),
    Page("registers", "instruments", "Low, middle and high", "One instrument, three sounds.",
         ["Every instrument changes colour as it climbs. The clarinet shows it most: dark and hollow at the "
          "bottom, smooth in the middle, bright and clear higher up.",
          "Play the same tune in the clarinet's three registers. The roll also shades each instrument's best range: "
          "a note outside it still plays, but less well."],
         ["The low clarinet's dark, woody sound.", "The bright top, which cuts through an orchestra."],
         ["The clarinet's registers are usually given as written E3 to B♭4 (low), B4 to C6 (middle) and above "
          "C6 (high); it sounds a tone lower than written."],
         [("Register", "A part of an instrument's range with its own colour."),
          ("Written pitch", "What the player reads; for the clarinet a tone above what sounds."),
          ("Sounding pitch", "What you hear: the roll shows this.")],
         [Example("Low", CLARINET_REGISTERS["low"].id, "The tune in the clarinet's lowest octave."),
          Example("Middle", CLARINET_REGISTERS["middle"].id, "An octave higher."),
          Example("High", CLARINET_REGISTERS["high"].id, "Two octaves higher.")]),
    # ---------------------------------------------------------------- building blocks
    Page("spacing", "blocks", "Spacing a chord", "Wide at the bottom, close at the top.",
         ["The same four chords, spaced three ways on the strings. Wide intervals belong at the bottom and close "
          "ones at the top, as in the natural series of overtones. Thirds close together low down are muddy; a "
          "hole in the middle sounds thin.",
          "The notes are the same chords each time; only where they sit has changed."],
         ["The clear, full sound of the first spacing.", "The low growl of the second.",
          "The gap in the third: two separate groups instead of one chord."],
         ["Rimsky-Korsakov models chord spacing on the natural series: wide low, closer higher, with the bass "
          "rarely more than an octave below the next part up (" + _RK + ").",
          "“Nothing is worse than writing chords, the upper and lower parts of which are separated by wide, "
          "empty intervals, especially in forte passages” (" + _RK + ")."],
         [("Spacing", "How far apart a chord's notes are."),
          ("Close position", "The notes as near together as they go."),
          ("Open position", "Spread out, with room between.")],
         [Example(v[0], SPACING[k].id, "") for k, v in SPACINGS.items()]),
    Page("doubling", "blocks", "Doubling a tune", "Two instruments on one line: a new colour.",
         ["Two instruments on the same notes (unison) make a new colour; an octave apart they make the tune "
          "stronger and wider. Some pairs sound natural: the higher instrument on top.",
          "The last example puts the clarinet above the flute: the flute is weak down there, and the pair sounds "
          "upside down."],
         ["The violins with the flute: the tune brighter, but still one voice.",
          "The reversed pair: the lower octave nearly disappears."],
         ["Unison pairs that work: violins with flute, oboe or clarinet; violas with oboe, English horn, clarinet or "
          "bassoon; cellos with clarinet or bassoon (" + _RK + ").",
          "In octaves the natural order is the higher instrument above (flute over clarinet); reversing it "
          "(clarinet above flute) sounds unnatural (" + _RK + ")."],
         [("Unison", "Two instruments on the same notes."),
          ("Octaves", "The same tune an octave apart."),
          ("Colour", "What an instrument or a mix sounds like, apart from its notes.")],
         [Example(DOUBLING[k].name, DOUBLING[k].id, "") for k in DOUBLING],
         note="Ode to Joy; the strings under the tune are written here."),
    Page("textures", "blocks", "Textures", "One line, a tune with accompaniment, all parts together.",
         ["Texture is how the parts relate. One line alone; all parts moving together in the same rhythm; one tune "
          "over an accompaniment; or a passage where everyone plays the same notes in octaves.",
          "Eine kleine Nachtmusik changes texture after four bars: from all parts in octaves to a tune over "
          "repeated notes."],
         ["The change at bar 5 of Eine kleine Nachtmusik.",
          "The chorale's four parts moving together, like voices."],
         ["For a tune with accompaniment, put the tune in its instrument's best range and make the accompaniment "
          "differ in colour, register or rhythm (" + _OMT + ")."],
         [("One line", "A single tune, nothing else."),
          ("Chordal", "All parts in the same rhythm."),
          ("Tune and accompaniment", "One part leads; the rest support it."),
          ("In octaves", "Everyone on the same notes, a powerful sound.")],
         [Example("Eine kleine Nachtmusik", EKN_STRINGS.id, "Bars 1 to 4 in octaves, bars 5 to 8 a tune over "
                  "accompaniment."),
          Example("One line", ODE_ALONE.id, "Ode to Joy as Beethoven first gives it: cellos and basses alone."),
          Example("All together", CHORALE_STRINGS.id, "A Bach chorale on strings: four parts, one rhythm.")]),
    # ---------------------------------------------------------------- getting louder
    Page("ode-statements", "crescendo", "Adding instruments", "Ode to Joy, four times, growing.",
         ["Beethoven introduces Ode to Joy quietly in the cellos and basses alone, then adds instruments each time "
          "round, until the whole orchestra plays it. Here are the first eight bars of each of his four statements.",
          "Try this plays the first statement four times, simply louder: compare it with adding instruments."],
         ["Each new statement: who joins.", "The fourth: the tune now on top, in the woodwinds."],
         ["Beethoven's first statements: cellos and basses alone; violas and cellos with a bassoon line; first "
          "violins with running second violins; the full orchestra, loud (first edition 1826, checked against an "
          "early study score).",
          "Long orchestral crescendos come from adding instruments in the order strings, woodwind, brass (" + _RK +
          ")."],
         [("Statement", "One time through the tune."), ("Crescendo", "Getting louder."),
          ("Tutti", "Everyone playing.")],
         [Example("Four statements", ODE_STATEMENTS.id, "The bassoon line, the second violins' eighths and the "
                  "harmony of the fourth are written here; who plays when is Beethoven's.")]),
    Page("mountain-king", "crescendo", "The great build", "In the Hall of the Mountain King, from a whisper.",
         ["The Mountain King's tune comes round again and again, and each time more instruments join: plucked low "
          "strings, then bassoons, then violins and woodwinds, then everyone.",
          "In the real piece it also gets faster; here it stays at one speed so you can hear the instruments being "
          "added."],
         ["Who has the tune each time.", "The last time: the heavy instruments, and the falling bass."],
         ["Open Music Theory shows three crescendo tools in this piece: add instruments from lightest to heaviest, "
          "widen the range, and move from long notes to fast repeated ones (" + _OMT + ").",
          "At the climax the violins and violas play the tune in octaves in fast repeated notes, while the cellos "
          "and basses fall B, A, G, F sharp, twice a bar (Engeset 2011, from the score)."],
         [("Build", "A passage that grows."), ("Tremolo", "Fast repeated notes on one pitch."),
          ("Pizzicato", "Plucked.")],
         [Example("The build", KING_BUILD.id, "The first and last times through follow the score; the middle two are "
                  + SIMPLIFIED + ".")]),
    # ---------------------------------------------------------------- arranging for orchestra
    Page("chorale", "arranging", "From voices to orchestra", "A Bach chorale on strings, brass, woodwinds, everyone.",
         ["A chorale is four voices: soprano, alto, tenor and bass. The usual first step is one voice per section: "
          "violins, violas, cellos, with the basses an octave below. The same four parts suit the brass, or the "
          "woodwinds an octave higher, where they sound their best.",
          "Everyone together is the strings, woodwinds and brass at once: the same notes, thicker and louder."],
         ["How the same notes change colour with each family.", "The basses an octave under the cellos."],
         ["Most orchestral harmony is four real parts; more apparent parts are doublings of those four (" + _RK +
          ").",
          "Double basses mostly play “in unison or in octaves with the violoncellos” (" + _RK + ")."],
         [("Chorale", "A hymn tune in four parts."), ("Voice", "One of the four lines."),
          ("Doubling", "A second instrument on the same line.")],
         [Example("Strings", CHORALE_STRINGS.id, ""), Example("Brass", CHORALE_BRASS.id, ""),
          Example("Woodwinds", CHORALE_WINDS.id, ""), Example("Everyone", CHORALE_ALL.id, "")],
         note="The first two phrases of the chorale from Bach's St Matthew Passion; the instruments are ours."),
    Page("piano", "arranging", "From piano to orchestra", "Mozart's broken chords, shared out.",
         ["The opening of Mozart's sonata K. 545: a tune over a broken-chord left hand. A piano's broken chord "
          "blurs into a held chord with the pedal; strings need it written out.",
          "Here the first violins take the tune, the second violins hold the chord's top note, the violas keep "
          "Mozart's moving figure in its own register, and the cellos play its lowest notes."],
         ["The violas' figure: the same rhythm and register as Mozart's left hand.",
          "What happens with Try this when nobody moves, or when the figure goes too low."],
         ["Open Music Theory on turning piano music into orchestra: rewrite piano habits such as the sustain pedal "
          "and large broken chords, keeping at least the register and rhythm (" + _OMT + ").",
          "Forsyth warns against “wild, crooked, pianistic passages” for the viola (Forsyth, "
          "Orchestration, 1914)."],
         [("Broken chord", "A chord played one note at a time."),
          ("Held chord", "The same notes sustained."),
          ("Pedal", "The piano's sustain pedal: notes ring on.")],
         [Example("As Mozart wrote it", K545_PIANO.id, "On the piano."),
          Example("For strings", K545_STRINGS.id, "One way to share it out (ours)."),
          Example("With oboe and horns", K545_WINDS.id, "The oboe doubles the tune; the horns hold each chord's root "
                  "and fifth.")]),
    Page("quartet", "arranging", "A string quartet", "Four players, four independent lines.",
         ["A string quartet is two violins, a viola and a cello, one player each. Every part matters, and each is "
          "heard on its own.",
          "Build it up adds the players one at a time, from the bottom."],
         ["The two violins moving together, a third or sixth apart.", "The cello's bass, light and bouncing."],
         ["A single violin is preferable to two in unison; a unison sounds satisfactory from about four players up "
          "(Forsyth, Orchestration, 1914, quoting Stanford)."],
         [("Quartet", "Four solo players."), ("Part", "One player's line.")],
         [Example("The Hunt, the opening", QUARTET.id, "Mozart's quartet K. 458, as he wrote it.")],
         note="Four solo players: General MIDI's solo violin, viola and cello sounds."),
    # ---------------------------------------------------------------- ensembles
    Page("one-tune", "ensembles", "One tune, several ensembles", "Ode to Joy four ways.",
         ["The same four parts for strings, a wind quintet, a brass quintet and the full orchestra. Switch between "
          "them while it plays: it carries on from the same place.",
          "Strings blend most evenly; the wind quintet's five colours stay separate; the brass is bright on top and "
          "broad underneath."],
         ["Which ensemble blends, and which lets each part be heard.",
          "Where the tune sits in each: always on top, in the brightest instrument."],
         ["For most orchestrators the default is to blend; for a different colour on each note, space the parts "
          "more widely (" + _OMT + ")."],
         [(t, d) for k, (t, d, _) in ENSEMBLES.items() if k != "piano"],
         [Example(ENSEMBLES[k][0], ODE_ENSEMBLES[k].id, "") for k in ODE_ENSEMBLES],
         note="The harmony under the tune is written here."),
    # ---------------------------------------------------------------- workshop
    Page("workshop", "workshop", "Workshop", "A piece, an ensemble: give each part to an instrument.",
         ["Pick a piece and an ensemble. Each voice of the piece goes to one instrument, moved an octave only where "
          "the instrument can't reach it; change its instrument, move it an octave, mute it or solo it, then print "
          "what you built.",
          "The roll shades each instrument's best range: a part outside it is the first thing to fix."],
         [], [], [], [], kind="workshop"),
]

BOOKS["orchestration"] = Book(
    "orchestration", LABEL, "Writing for orchestra",
    "Orchestration decides which instruments play which notes. These pages use public-domain music, Beethoven, Bach, "
    "Mozart, Grieg, Dvořák and Saint-Saëns, to show the families, where they sit, how to space and double, how an "
    "orchestra grows louder, and how to turn voices or a piano piece into orchestral parts.",
    CHAPTERS, CHAPTER_COLORS, PAGES, "orch", choices,
    (ODE_FULL.id, "Ode to Joy, the whole orchestra", "An orchestra: press play, then use Build it up"))
