# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The Arrangement study sheet: arranging a tune for a band. The band and where
everyone stands, the jobs in a band, bass lines, chords and leaving room,
answers and countermelodies, a horn section, verse and chorus, and a workshop.
One page per topic, the same pages in the app and in arrangement.pdf.

    python -m just_fantastic.study arrangement --output output/study/arrangement.pdf

Every example is a public-domain tune from arrangement_tunes.py (When the Saints
Go Marching In; Jingle Bells for verse and chorus), arranged here; nothing is made up
and no record is copied. "From the research" lines state only findings a source
was checked for (notes/arrangement and its verify files). The parts model is
ensemble.py; where players stand is stages.py.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from just_fantastic import ensemble as en
from just_fantastic.arrangement_tunes import TUNES
from just_fantastic.drumming import MARGIN, PAGE_H, PAGE_W, _hex, _mix, _research_box, _wrap
from just_fantastic.ensemble import Arrangement, Change, Note, Part, chord_part, bass_line
from just_fantastic.outputs.palette import INK, MUTED
from just_fantastic.outputs.pdf import NumberedCanvas, draw_page_header, page_count_label

LABEL = "Arrangement"

CHAPTERS = [
    ("band", "The band", "Who plays what, and where they stand."),
    ("bass", "Bass", "The part that joins the drums to the chords."),
    ("chords", "Chords", "Ways to play the same chords, and keeping out of the tune's way."),
    ("lines", "Answers and countermelodies", "Second lines: in the tune's gaps, or against it."),
    ("horns", "Horn section", "Trumpet, sax and trombone: unison, harmony and stabs."),
    ("song", "Through a song", "Verse and chorus arranged differently."),
    ("full", "The full band", "When the Saints for a marching band: who plays what, clear or busy, chorus by chorus."),
    ("workshop", "Workshop", "Any of the tunes, any band: change the instruments and hear it."),
]
CHAPTER_COLORS = {"band": "#3E63DD", "bass": "#E5484D", "chords": "#30A46C", "lines": "#8E4EC6", "horns": "#F76B15",
                  "song": "#D6409F", "full": "#AD7F58", "workshop": "#12A594"}

# One color per part, in order (the roll, the legend and the stage use the same).
PART_COLORS = ["#E5484D", "#3E63DD", "#30A46C", "#F76B15", "#8E4EC6", "#12A594", "#D6409F", "#AD7F58", "#0090FF",
               "#6E56CF", "#E54666", "#29A383", "#FFC53D", "#5B5BD6", "#978365"]


# ================================================================ the tunes

_NOTE_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
_FLAT_NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]


def _transpose_symbol(sym: str, semitones: int) -> str:
    if not semitones:
        return sym
    head, slash, bass = sym.partition("/")

    def move(name: str) -> tuple[str, str]:
        n = 2 if len(name) > 1 and name[1] in "#b" else 1
        pc = (_NOTE_PC[name[0]] + {"#": 1, "b": -1}.get(name[1:n], 0) + semitones) % 12
        return _FLAT_NAMES[pc], name[n:]

    root, rest = move(head)
    return root + rest + (slash + move(bass)[0] if slash else "")


def melody(tid: str, semitones: int = 0, velocity: int = 92) -> list[Note]:
    return [Note(s, ln, p + semitones, velocity) for s, ln, p in TUNES[tid]["melody"]]


def chords_of(tid: str, semitones: int = 0) -> en.Chords:
    return [(s, ln, _transpose_symbol(c, semitones)) for s, ln, c in TUNES[tid]["chords"]]


def chord_at(cs: en.Chords, beat: float) -> str:
    for s, ln, c in cs:
        if s <= beat < s + ln:
            return c
    return cs[-1][2] if beat >= cs[-1][0] else cs[0][2]


def _tones(sym: str, lo: int, hi: int) -> list[int]:
    pcs = en.chord_tones(sym)
    return [p for p in range(lo, hi + 1) if p % 12 in pcs]


def answers(mel: list[Note], cs: en.Chords, min_len: float = 3, velocity: int = 96) -> list[Note]:
    """A short three-note answer in each long note of the tune (call and response):
    chord tones rising to a note other than the one held, under it when the held
    note is high, over it when low; it starts two beats into the held note."""
    out: list[Note] = []
    for n in mel:
        if n.length < min_len:
            continue
        sym = chord_at(cs, n.start + 2)
        if n.pitch >= 69:
            tones = [p for p in _tones(sym, n.pitch - 12, n.pitch - 1)][-3:]
        else:
            tones = [p for p in _tones(sym, n.pitch + 1, n.pitch + 12)][:3]
        if len(tones) < 3:
            continue
        t = n.start + 2
        out += [Note(t, 0.5, tones[0], velocity), Note(t + 0.5, 0.5, tones[1], velocity),
                Note(t + 1, 1, tones[2], velocity + 8)]
    return out


HARSH = {1, 6, 11}  # a semitone (or a major seventh, a minor ninth) and a tritone, from the tune


def clashes(p: int, mel: list[Note] | None, t0: float, t1: float) -> bool:
    """Whether ``p`` makes a harsh interval with any note of the tune sounding
    between ``t0`` and ``t1``."""
    return bool(mel) and any((m.pitch - p) % 12 in HARSH for m in mel if m.start < t1 and m.start + m.length > t0)


def under(line: list[Note], cs: en.Chords, below: int, velocity_drop: int = 6,
          mel: list[Note] | None = None) -> list[Note]:
    """The ``below``-th chord tone under each note of ``line`` (1: the next one
    down): a horn section's lower parts in close position. With ``mel``, a chord
    tone that would clash with the tune is skipped."""
    out = []
    for n in line:
        pcs = en.chord_tones(chord_at(cs, n.start))
        p, k = n.pitch - 1, 0
        while True:
            if p % 12 in pcs and not clashes(p, mel, n.start, n.start + n.length):
                k += 1
                if k == below:
                    break
            p -= 1
        out.append(Note(n.start, n.length, p, max(1, n.velocity - velocity_drop)))
    return out


def countermelody(cs: en.Chords, mel: list[Note], lo: int, hi: int, every: float = 2, start_near: int | None = None,
                  velocity: int = 78, tonic: int = 5, passing: bool = True) -> list[Note]:
    """A slow line of chord tones, one every ``every`` beats, moving against the tune
    (contrary motion): when the tune rises it steps down to the next chord tone, when
    the tune falls it steps up, and when the tune stays put it holds. A new chord
    starts on one of its notes; in between, the line may step through the major
    scale on ``tonic`` (unless ``passing`` is off: chord notes only). It stays between
    ``lo`` and ``hi``, turning round at the edges, and never makes a harsh interval
    with the tune when another note will do."""
    scale = {(tonic + i) % 12 for i in (0, 2, 4, 5, 7, 9, 11)}
    def level(t0: float, t1: float) -> float | None:
        ns = [n.pitch for n in mel if t0 <= n.start < t1]
        return sum(ns) / len(ns) if ns else None

    out: list[Note] = []
    last = start_near if start_near is not None else (lo + hi) // 2
    prev_level = None
    for s0, ln, sym in cs:
        t = s0
        while t < s0 + ln - 1e-6:
            length = min(every, s0 + ln - t)
            options = _tones(sym, lo, hi) if t == s0 or not passing else [p for p in range(lo, hi + 1) if p % 12 in scale]
            options = [p for p in options if not clashes(p, mel, t, t + length)] or options
            here = level(t, t + length)
            if prev_level is None or here is None or abs(here - prev_level) < 0.5:
                best = min(options, key=lambda p: abs(p - last))  # hold (or the nearest note of a new chord)
            else:
                want = -1 if here > prev_level else 1
                ahead = [p for p in options if (p - last) * want > 0]
                if not ahead:  # at the edge: turn round
                    ahead = [p for p in options if (p - last) * -want > 0] or options
                best = min(ahead, key=lambda p: abs(p - last))
            out.append(Note(t, length, best, velocity))
            last = best
            if here is not None:
                prev_level = here
            t += length
    return out


def riff(cs: en.Chords, mel: list[Note] | None = None, beats_per_bar: int = 4, velocity: int = 76) -> list[Note]:
    """The rock and roll rhythm-guitar figure, low on two strings, in eighths, every
    bar: root and fifth twice, root and sixth twice, and again. The sixth is left as
    the fifth on a minor chord or where it would rub against the tune. Swung, over a
    shuffle, it is the sound of early rock and roll."""
    out: list[Note] = []
    end = cs[-1][0] + cs[-1][1]
    bar = int(-(-cs[0][0] // beats_per_bar))
    while bar * beats_per_bar < end:
        for half in range(2):
            t = bar * beats_per_bar + half * 2
            sym = chord_at(cs, t)
            root, ints, _ = en.parse_chord(sym)
            r = en.nearest(root, 43)
            r += 12 if r < 40 else 0  # the guitar's low E is the floor
            minor = 3 in ints and 4 not in ints
            for k in range(4):
                at = t + k * 0.5
                top = r + 7
                if k >= 2 and not minor and not clashes(r + 9, mel, at, at + 0.5):
                    top = r + 9
                v = velocity - (10 if k % 2 else 0)
                out += [Note(at, 0.45, r, v), Note(at, 0.45, top, v - 4)]
        bar += 1
    return out


def horn_riff(cs: en.Chords, mel: list[Note], lo: int = 58, hi: int = 66, beats_per_bar: int = 4,
              velocity: int = 72) -> list[Note]:
    """A short horn riff in every bar, the top line of a three-horn section: two quick
    notes off the beat, then a held one ("da-da daah": the fifth of the chord on the
    "and" of 1, the sixth on 2, the fifth again on the "and" of 3, held; on a minor
    chord the fifth throughout). Each note sits in ``lo``-``hi``, under the voice; where
    it would rub against the tune, the nearest chord tone that doesn't."""
    out: list[Note] = []
    end = cs[-1][0] + cs[-1][1]
    bar = int(-(-cs[0][0] // beats_per_bar))
    prev = (lo + hi) // 2
    while bar * beats_per_bar < end:
        for at, ln, step, v in ((0.5, 0.45, 7, velocity), (1.0, 0.5, 9, velocity - 4), (2.5, 1.4, 7, velocity - 2)):
            t = bar * beats_per_bar + at
            if t >= end:
                break
            sym = chord_at(cs, t)
            root, ints, _ = en.parse_chord(sym)
            minor = 3 in ints and 4 not in ints
            want = (root + (7 if minor else step)) % 12
            pcs = en.chord_tones(sym) | {want}
            cands = [q for q in range(lo, hi + 1) if q % 12 in pcs]
            ok = [q for q in cands if not clashes(q, mel, t, t + ln)] or cands
            pick = min(ok, key=lambda q: (q % 12 != want, abs(q - prev)))
            out.append(Note(t, ln, pick, v))
            prev = pick
        bar += 1
    return out


def horn_parts(cs: en.Chords, mel: list[Note], lo: int = 58, hi: int = 64, velocity: int = 64,
               tonic: int = 5) -> tuple[list[Note], list[Note], list[Note]]:
    """A horn section's background under the tune, all the way through: a slow line
    in contrary motion for the trumpet (``lo``-``hi``, under the tune), and the next
    two chord notes under it for the sax and the trombone (close position)."""
    top = countermelody(cs, mel, lo, hi, every=2, start_near=(lo + hi) // 2, velocity=velocity, tonic=tonic,
                        passing=False)
    return top, under(top, cs, 1, velocity_drop=4, mel=mel), under(top, cs, 2, velocity_drop=4, mel=mel)


def _between(ns: list[Note], start: float, end: float) -> list[Note]:
    return [n for n in ns if start <= n.start < end]


# ================================================================ the arrangements

def declash(parts: list[Part], cs: en.Chords | None = None) -> list[Part]:
    """What a player does by ear: a chord note a semitone or tritone from the tune is
    left out (the rest of the chord still sounds), and a bass note off the chord's
    first beat that rubs moves to the nearest note of its chord that doesn't (or stays,
    if none is near). The melody,
    and parts meant to stand out (answers, countermelodies), are left alone."""
    mel = next((p.notes for p in parts if p.role == "melody"), None)
    if not mel:
        return parts
    out = []
    for p in parts:
        if p.role == "harmony":
            starts: dict[float, int] = {}
            for n in p.notes:  # a strum spreads a chord's notes over a few milliseconds
                starts[round(n.start, 1)] = starts.get(round(n.start, 1), 0) + 1
            keep = []
            for n in p.notes:
                k = round(n.start, 1)
                if clashes(n.pitch, mel, n.start, n.start + n.length) and starts[k] > 1:
                    starts[k] -= 1
                    continue
                keep.append(n)
            p = Part(p.name, p.instrument, keep, volume=p.volume, role=p.role)
        elif p.role == "bass":
            fixed = []
            for n in p.notes:
                if cs and n.start % 2 and clashes(n.pitch, mel, n.start, n.start + n.length):
                    tones = en.chord_tones(chord_at(cs, n.start))
                    cands = [q for q in range(n.pitch - 4, n.pitch + 5) if q % 12 in tones and q >= 28
                             and not clashes(q, mel, n.start, n.start + n.length)]
                    if cands:
                        n = Note(n.start, n.length, min(cands, key=lambda q: abs(q - n.pitch)), n.velocity)
                fixed.append(n)
            p = Part(p.name, p.instrument, fixed, volume=p.volume, role=p.role)
        out.append(p)
    return out


def thinned(notes: list[Note], mel: list[Note]) -> list[Note]:  # chord parts only: no chords needed
    """Chord notes for a Try this, thinned like the parts (declash)."""
    return declash([Part("Tune", "lead-vocal", mel, role="melody"), Part("x", "piano", notes, role="harmony")])[1].notes


def _arr(id_, name, parts, tune, **kw) -> Arrangement:
    parts = declash(parts, kw.get("chords"))
    t = TUNES[tune]
    kw.setdefault("bpm", t["bpm"])
    kw.setdefault("credit", t["credit"])
    kw.setdefault("layout", "band")
    a = Arrangement(id_, name, parts, **kw)
    en.register(a)
    return a


SAINTS_MEL = melody("saints")
SAINTS_CH = chords_of("saints")
DRUMS = "country-two-beat"  # a two-beat feel: the kick on 1 and 3, the snare on 2 and 4


def _vocal() -> Part:
    return Part("Vocal", "lead-vocal", SAINTS_MEL, role="melody")


def _band(id_, name, extra: list[Part] | None = None, guitar: bool = True, **kw) -> Arrangement:
    parts = [_vocal(),
             *([Part("Guitar", "guitar", chord_part(SAINTS_CH, "strum", top=64, count=4, velocity=58), role="harmony")]
               if guitar else []),
             Part("Keys", "electric-piano", chord_part(SAINTS_CH, "block", top=62, count=3, velocity=54), volume=92,
                  role="harmony"),
             Part("Bass", "bass-guitar", bass_line(SAINTS_CH, "root-fifth", low=29), role="bass")] + (extra or [])
    kw.setdefault("drums", DRUMS)
    kw.setdefault("chords", SAINTS_CH)
    return _arr(id_, name, parts, "saints", **kw)


BAND = _band(
    "band", "When the Saints, a four-piece band",
    summary="Voice, guitar, keys, bass and drums, each with its own job.",
    layers=[("Drums", ["Drums"]), ("+ Bass", ["Bass"]), ("+ Guitar", ["Guitar"]), ("+ Keys", ["Keys"]),
            ("+ Vocal", ["Vocal"])],
    tries=[Change("Piano for the guitar", "The same chords on a piano: the same job, a different color.",
                  instruments={"Guitar": "piano"}),
           Change("No bass", "Take the bass away: the drums and chords no longer join up, and the bottom is gone.",
                  mute=["Bass"]),
           Change("Organ for the keys", "An organ holds its chords: the band sounds fuller and older.",
                  instruments={"Keys": "organ"})])

_RIFF = horn_riff(SAINTS_CH, SAINTS_MEL)
JOBS = _band(
    "jobs", "When the Saints, four jobs and a riff",
    [Part("Trumpet", "trumpet", _RIFF, volume=86, role="riff"),
     Part("Tenor sax", "tenor-sax", under(_RIFF, SAINTS_CH, 1, mel=SAINTS_MEL), volume=86, role="riff"),
     Part("Trombone", "trombone", under(_RIFF, SAINTS_CH, 2, mel=SAINTS_MEL), volume=86, role="riff")],
    guitar=False, layout="horns",
    zoom={"parts": ["Trumpet", "Bass"], "drums": ["kick", "snare"], "against": "snare"},
    summary="Beat, bass, harmony, melody, and a horn riff in every bar.",
    layers=[("Beat", ["Drums"]), ("+ Bass", ["Bass"]), ("+ Riff", ["Trumpet", "Tenor sax", "Trombone"]),
            ("+ Harmony", ["Keys"]), ("+ Melody", ["Vocal"])],
    tries=[Change("Riff in octaves", "All three horns on the trumpet's line, the sax and trombone an octave down: "
                  "one big voice instead of a chord.",
                  notes={"Tenor sax": en.shifted(_RIFF, semitones=-12), "Trombone": en.shifted(_RIFF, semitones=-12)}),
           Change("Only beat, bass and riff", "The groove on its own: the parts that make people move.",
                  mute=["Keys", "Vocal"])])

# ---- bass lines

def _bass_example(id_, name, style, summary, drums=DRUMS, bass="bass-guitar", **kw) -> Arrangement:
    kw.setdefault("zoom", {"parts": ["Bass"], "drums": ["ride", "kick", "snare"] if drums == "jazz-ride" else ["kick", "snare"]})
    return _arr(id_, name, [_vocal(),
                            Part("Guitar", "guitar", chord_part(SAINTS_CH, "strum", top=64, count=4, velocity=54),
                                 role="harmony"),
                            Part("Bass", bass, bass_line(SAINTS_CH, style, low=29, **kw.pop("bass_kw", {})),
                                 role="bass")],
                "saints", drums=drums, chords=SAINTS_CH, summary=summary,
                layers=[("Drums", ["Drums"]), ("+ Bass", ["Bass"]), ("+ Guitar", ["Guitar"]), ("+ Vocal", ["Vocal"])],
                **kw)


BASS_ROOTS = _bass_example("bass-roots", "Roots, held", "roots", "The root of each chord, held while the chord lasts.")
BASS_PULSE = _bass_example("bass-pulse", "Roots on every beat", "pulse", "The root on each beat: the bass becomes a pulse.")
BASS_R5 = _bass_example("bass-root-fifth", "Root and fifth", "root-fifth",
                        "Root, then the fifth: a two-step that moves without changing the chord.")
BASS_EIGHTHS = _bass_example("bass-eighths", "Driving eighths", "eighths", "The root in eighth notes: rock's engine.",
                             drums="rock-eighths")
BASS_WALK = _arr("bass-walking", "Walking bass", [
    _vocal(),
    Part("Piano", "piano", chord_part(SAINTS_CH, "stabs", top=64, count=3, velocity=58), role="harmony"),
    Part("Bass", "bass", bass_line(SAINTS_CH, "walking", low=31), role="bass")],
    "saints", drums="jazz-ride", swing=62, chords=SAINTS_CH,
    zoom={"parts": ["Bass"], "drums": ["ride", "kick", "snare"], "against": "ride", "bar": 6, "bars": 2},
    summary="Four quarter notes a bar that walk toward the next chord: jazz and swing.",
    layers=[("Drums", ["Drums"]), ("+ Bass", ["Bass"]), ("+ Piano", ["Piano"]), ("+ Vocal", ["Vocal"])],
    tries=[Change("Roots instead", "The same tune with the bass holding roots: it stops swinging.",
                  notes={"Bass": bass_line(SAINTS_CH, "roots", low=31)})])

_KICK = [(0, 1.5), (2, 0.5), (2.5, 1.5)]  # the rock beat's kick: 1, 3 and the "and" of 3
BASS_LOCKED = _bass_example("bass-with-kick", "Bass with the kick", "rhythm",
                            "The bass plays where the kick drum plays: one sound, low and solid.",
                            drums="rock-eighths", bpm=116, bass_kw={"rhythm": _KICK},
                            zoom={"parts": ["Bass"], "drums": ["kick", "snare"], "bar": 2, "bars": 2})
BASS_AGAINST = _bass_example("bass-against-kick", "Bass against the kick", "rhythm",
                             "The bass plays between the kicks: busier, and the low end blurs.",
                             drums="rock-eighths", bpm=116,
                             bass_kw={"rhythm": [(1, 0.5), (1.5, 0.5), (3, 0.5), (3.5, 0.5)]},
                             zoom={"parts": ["Bass"], "drums": ["kick", "snare"], "bar": 2, "bars": 2})

# ---- chords

def _comp(id_, name, inst, style, summary, top=64, count=4, velocity=58, **kw) -> Arrangement:
    if style != "pad":
        kw.setdefault("zoom", {"parts": ["Chords", "Bass"], "drums": ["kick", "snare"], "against": "snare"})
    return _arr(id_, name, [_vocal(),
                            Part("Chords", inst, chord_part(SAINTS_CH, style, top=top, count=count, velocity=velocity),
                                 role="harmony"),
                            Part("Bass", "bass-guitar", bass_line(SAINTS_CH, "root-fifth", low=29), role="bass")],
                "saints", drums=kw.pop("drums", DRUMS), chords=SAINTS_CH, summary=summary,
                layers=[("Drums", ["Drums"]), ("+ Bass", ["Bass"]), ("+ Chords", ["Chords"]), ("+ Vocal", ["Vocal"])],
                **kw)


COMP_BLOCK = _comp("comp-block", "Held chords", "electric-piano", "block", "Each chord held for as long as it lasts.",
                   top=60, count=3)
COMP_STRUM = _comp("comp-strum", "Strummed", "guitar", "strum", "A strumming pattern in every bar: down, down-up, up, down.")
COMP_BEATS = _comp("comp-beats", "On every beat", "piano", "beats", "A chord on each beat: the stride of a marching band.",
                   top=62, count=3)
COMP_OFF = _comp("comp-offbeats", "On the off-beats", "electric-piano", "offbeats",
                 "Short chords between the beats, the bass on them: the oom-pah of a marching band.", top=62, count=3)
COMP_PAD = _comp("comp-pad", "A pad", "pad", "pad", "Soft, wide, held chords behind everything else.", top=67, count=4,
                 velocity=66)


def _room(id_, name, parts, summary, **kw) -> Arrangement:
    return _arr(id_, name, [_vocal(), *parts, Part("Bass", "bass-guitar", bass_line(SAINTS_CH, "root-fifth", low=29),
                                                    role="bass")],
                "saints", drums=DRUMS, chords=SAINTS_CH, summary=summary, **kw)


ROOM_CLASH = _room("room-clash", "Chords on top of the tune",
                   [Part("Chords", "electric-piano", chord_part(SAINTS_CH, "beats", top=72, count=3, velocity=66),
                         role="harmony")],
                   "The chords sit in the same notes as the tune: the tune gets lost.",
                   tries=[Change("Chords an octave down", "The same chords an octave lower: the tune comes back.",
                                 octaves={"Chords": -1}),
                          Change("Chords an octave up", "Above the tune instead: clear, and brighter.",
                                 octaves={"Chords": 1})])
ROOM_UNDER = _room("room-under", "Chords between bass and tune",
                   [Part("Chords", "electric-piano", chord_part(SAINTS_CH, "beats", top=62, count=3, velocity=66),
                         role="harmony")],
                   "The chords fill the space between the bass and the tune, and nothing collides.")
ROOM_TWO = _room("room-two-chord-parts", "Two chord instruments",
                 [Part("Guitar", "guitar", chord_part(SAINTS_CH, "strum", top=64, count=4, velocity=58), role="harmony"),
                  Part("Keys", "piano", chord_part(SAINTS_CH, "strum", top=64, count=4, velocity=58), role="harmony")],
                 "Guitar and piano strumming the same chords in the same place: thick and blurred.",
                 tries=[Change("Give each its own place", "Split the room between the bass and the tune: the piano "
                               "holds low chords once a bar, the guitar strums three strings just under the tune.",
                               notes={"Keys": thinned(chord_part(SAINTS_CH, "block", top=56, count=3, velocity=50), SAINTS_MEL),
                                      "Guitar": thinned(chord_part(SAINTS_CH, "strum", top=64, count=3, velocity=56),
                                                        SAINTS_MEL)}),
                        Change("One of them lays out", "Only the guitar: often the best fix.", mute=["Keys"])])

# ---- answers and countermelodies

SAINTS_ANSWERS = en.shifted(answers(SAINTS_MEL, SAINTS_CH, velocity=70), semitones=-12)
LINE_ANSWER = _arr("answers", "Answers in the gaps", [
    _vocal(),
    Part("Trombone", "trombone", SAINTS_ANSWERS, volume=90, role="answer"),
    Part("Guitar", "guitar", chord_part(SAINTS_CH, "strum", top=64, count=4, velocity=52), role="harmony"),
    Part("Bass", "bass-guitar", bass_line(SAINTS_CH, "root-fifth", low=29), role="bass")],
    "saints", drums=DRUMS, chords=SAINTS_CH, layout="horns",
    summary="Wherever the singer holds a long note, the trombone answers below.",
    layers=[("Band", ["Drums", "Bass", "Guitar"]), ("+ Vocal", ["Vocal"]), ("+ Trombone", ["Trombone"])],
    tries=[Change("Answers on a trumpet", "The same answers an octave up on a trumpet: bright, in the singer's range, "
                  "and they jump out.", instruments={"Trombone": "trumpet"}, octaves={"Trombone": 1}),
           Change("Answers on a clarinet", "Softer, and a color closer to the voice.",
                  instruments={"Trombone": "clarinet"}, octaves={"Trombone": 1}),
           Change("Answers on top of the tune", "Move the answers a beat and a half earlier, over the moving notes: "
                  "now the two lines fight.", notes={"Trombone": en.shifted(SAINTS_ANSWERS, beats=-1.5)})])

SAINTS_COUNTER = countermelody(SAINTS_CH, SAINTS_MEL, 48, 60, every=2, start_near=57)
LINE_COUNTER = _arr("countermelody", "A countermelody", [
    _vocal(),
    Part("Cello", "cello", SAINTS_COUNTER, role="countermelody"),
    Part("Guitar", "guitar", chord_part(SAINTS_CH, "strum", top=64, count=4, velocity=48), role="harmony"),
    Part("Bass", "bass-guitar", bass_line(SAINTS_CH, "roots", low=29), role="bass")],
    "saints", drums="", chords=SAINTS_CH, bpm=112,
    summary="A slow second tune under the first: it moves when the tune holds, and against it when it moves.",
    layers=[("Guitar", ["Guitar"]), ("+ Bass", ["Bass"]), ("+ Vocal", ["Vocal"]), ("+ Cello", ["Cello"])],
    tries=[Change("On a tenor sax", "The same line, warmer and closer.", instruments={"Cello": "tenor-sax"}),
           Change("An octave higher, on a violin", "Above the tune instead of below it.",
                  instruments={"Cello": "violin"}, octaves={"Cello": 1})])

# ---- horns

HORN_TOP, HORN_MID, HORN_LOW = horn_parts(SAINTS_CH, SAINTS_MEL)


def _horns(id_, name, trumpet, sax, trombone, summary, **kw) -> Arrangement:
    return _arr(id_, name, [_vocal(),
                            Part("Trumpet", "trumpet", trumpet, volume=86, role="horns"),
                            Part("Tenor sax", "tenor-sax", sax, volume=86, role="horns"),
                            Part("Trombone", "trombone", trombone, volume=86, role="horns"),
                            Part("Bass", "bass-guitar", bass_line(SAINTS_CH, "root-fifth", low=29), role="bass")],
                "saints", drums=DRUMS, chords=SAINTS_CH, layout="horns", summary=summary,
                layers=[("Band", ["Drums", "Bass", "Vocal"]), ("+ Trumpet", ["Trumpet"]),
                        ("+ Sax", ["Tenor sax"]), ("+ Trombone", ["Trombone"])], **kw)


HORNS_UNISON = _horns("horns-unison", "In octaves", HORN_TOP, en.shifted(HORN_TOP, semitones=-12),
                      en.shifted(HORN_TOP, semitones=-12),
                      "A slow line under the tune all the way through: trumpet on top, sax and trombone an octave "
                      "down.",
                      tries=[Change("Without the trumpet", "Only the lower octave: the same line, darker and softer.",
                                    mute=["Trumpet"]),
                             Change("Louder than the singer", "The horns pushed up: now they cover the tune. "
                                    "Backgrounds stay under the voice.",
                                    notes={"Trumpet": en.loudness(HORN_TOP, 110),
                                           "Tenor sax": en.loudness(en.shifted(HORN_TOP, semitones=-12), 110),
                                           "Trombone": en.loudness(en.shifted(HORN_TOP, semitones=-12), 110)})])
HORNS_HARMONY = _horns("horns-harmony", "In three parts", HORN_TOP, HORN_MID, HORN_LOW,
                       "The same line with the next two chord notes under it: a soft chord that moves with the song.",
                       tries=[Change("Drop 2", "The middle note dropped an octave, so it becomes the lowest: the "
                                     "trombone takes it and the sax takes the trombone's note. A wider, darker chord.",
                                     notes={"Trombone": en.shifted(HORN_MID, semitones=-12), "Tenor sax": HORN_LOW})])
_STABS = chord_part(SAINTS_CH, "stabs", top=65, count=3, velocity=74)
_STAB_TOP = [n for n in _STABS if n.pitch == max(m.pitch for m in _STABS if m.start == n.start)]
HORNS_STABS = _horns("horns-stabs", "Stabs", _STAB_TOP, under(_STAB_TOP, SAINTS_CH, 1, mel=SAINTS_MEL),
                     under(_STAB_TOP, SAINTS_CH, 2, mel=SAINTS_MEL),
                     "Short chords on beats 2 and 4 in every bar: the horns become part of the rhythm.",
                     zoom={"parts": ["Trumpet"], "drums": ["kick", "snare"], "against": "snare"})

# ---- through a song

JB_MEL = melody("jingle-bells", -2)
JB_CH = chords_of("jingle-bells", -2)
VERSE, CHORUS = (0, 32), (32, 64)
_JB_SECTIONS = [{"name": "Verse", "bar": 1, "bars": 8, "text": "Voice, bass and a strummed guitar: room for the words."},
                {"name": "Chorus", "bar": 9, "bars": 8,
                 "text": "Everything comes in: piano, bells doubling the tune high up, a busier bass, horns."}]
_JB_BELLS = en.shifted(_between(JB_MEL, *CHORUS), semitones=24)
_JB_CHORUS_CH = [c for c in JB_CH if c[0] >= CHORUS[0]]
_JB_VERSE_CH = [c for c in JB_CH if c[0] < CHORUS[0]]
_JB_HORNS = horn_parts(_JB_CHORUS_CH, _between(JB_MEL, *CHORUS), lo=58, hi=63, velocity=60)
SONG_JB = _arr("verse-chorus", "Jingle Bells, verse and chorus", [
    Part("Vocal", "lead-vocal", en.loudness(_between(JB_MEL, *VERSE), 84) + en.loudness(_between(JB_MEL, *CHORUS), 98),
         role="melody"),
    Part("Bells", "glockenspiel", en.loudness(_JB_BELLS, 62), role="doubling"),
    Part("Guitar", "guitar", chord_part(JB_CH, "strum", top=64, count=4, velocity=54), role="harmony"),
    Part("Piano", "piano", chord_part(_JB_CHORUS_CH, "offbeats", top=67, count=3, velocity=58), role="harmony"),
    Part("Trumpet", "trumpet", _JB_HORNS[0], volume=84, role="horns"),
    Part("Trombone", "trombone", _JB_HORNS[1], volume=84, role="horns"),
    Part("Bass", "bass-guitar", bass_line(_JB_VERSE_CH, "roots", low=29) + bass_line(_JB_CHORUS_CH, "pulse", low=29),
         role="bass")],
    "jingle-bells", drums=DRUMS, chords=JB_CH, sections=_JB_SECTIONS, bpm=126, layout="horns",
    summary="The verse is thin so the words come through; the chorus adds parts, register and loudness.",
    layers=[("Verse band", ["Drums", "Bass", "Guitar", "Vocal"]), ("+ Piano", ["Piano"]), ("+ Bells", ["Bells"]),
            ("+ Horns", ["Trumpet", "Trombone"])],
    tries=[Change("Everything all the way through", "The chorus parts in the verse too: the chorus no longer "
                  "arrives.", notes={"Piano": chord_part(JB_CH, "offbeats", top=67, count=3, velocity=58),
                                     "Bells": en.loudness(en.shifted(JB_MEL, semitones=24), 62)})])
SONG_JB.credit = TUNES["jingle-bells"]["credit"] + " (here in F)"

# ================================================================ the workshop

# ---- the full band: When the Saints for a marching band (notes/arrangement/marching-band.md)

from just_fantastic import drums as _dr  # noqa: E402

_dr.register(
    _dr.groove("march-snare", "March, snare only", """
steps=16 bpm=110-124
Acoustic Snare (38)   R/L | s.s. n.s. s.s. n.s.
""", bpm=120, summary="The snare alone: light eighths, a little stronger on 2 and 4."),
    _dr.groove("march-drum", "March, snare and bass drum", """
steps=16 bpm=110-124
Acoustic Snare (38)   R/L | s.s. n.s. s.s. n.s.
Bass Drum 1 (36)      XP  | n... .... n... ....
""", bpm=120, summary="The bass drum on 1 and 3 (the two beats of cut time) under the snare."),
    _dr.groove("march", "March", """
steps=16 bpm=110-124
Acoustic Snare (38)   R/L | s.s. n.s. s.s. n.s.
Bass Drum 1 (36)      XP  | n... .... n... ....
Crash Cymbal 1 (49)   XP  | s... .... s... ....
""", bpm=120, velocities={49: [38]}, summary="Snare, bass drum, and the cymbals playing the bass drum's part, lightly."),
    _dr.groove("march-busy", "March, everything on", """
steps=16 bpm=110-124
Acoustic Snare (38)   R/L | asnn asnn asnn asnn
Bass Drum 1 (36)      XP  | a... a... a... a...
Crash Cymbal 1 (49)   XP  | a... a... a... a...
""", bpm=120, summary="Snare sixteenths, bass drum and cymbals on every beat, all loud."),
    _dr.groove("march-stinger", "The stinger", """
steps=16 bpm=110-124
Bass Drum 1 (36)      XP  | a... .... .... ....
Crash Cymbal 1 (49)   XP  | a... .... .... ....
""", bpm=120, summary="One hit with the band's last chord."),
)

MARCH_BPM = 120


def offbeat_chords(cs: en.Chords, top: int, count: int = 3, velocity: int = 58) -> list[Note]:
    """The march's afterbeats: a short chord on 2 and 4 of every bar, close under ``top``."""
    return chord_part(cs, "stabs", top=top, count=count, velocity=velocity)


def running(cs: en.Chords, lo: int, hi: int, per_beat: int = 4, velocity: int = 84, tonic: int = 5) -> list[Note]:
    """A running figure, up and down the scale between ``lo`` and ``hi`` without a
    break: the ornament that, everywhere at once, buries a tune."""
    scale = {(tonic + st) % 12 for st in (0, 2, 4, 5, 7, 9, 11)}
    notes = [q for q in range(lo, hi + 1) if q % 12 in scale]
    out, k, d = [], 0, 1
    t, end = cs[0][0], cs[-1][0] + cs[-1][1]
    while t < end - 1e-9:
        out.append(Note(t, 1 / per_beat, notes[k], velocity - (0 if (t * per_beat) % per_beat == 0 else 10)))
        if not 0 <= k + d < len(notes):
            d = -d
        k += d
        t += 1 / per_beat
    return out


_FULL_CH = SAINTS_CH
_ANS = SAINTS_ANSWERS  # the trombone answers of "Answers in the gaps": the euphonium's line


def _full(id_, name, parts, summary, **kw) -> Arrangement:
    kw.setdefault("drums", "march")
    return _arr(id_, name, parts, "saints", bpm=MARCH_BPM, chords=kw.pop("chords", _FULL_CH), layout="marching-band",
                summary=summary, **kw)


BAND_CLEAR = _full("full-clear", "Clear", [
    Part("Trumpets", "trumpet", en.loudness(SAINTS_MEL, 96), role="melody"),
    Part("Clarinets", "clarinet", en.loudness(SAINTS_MEL, 84), volume=94, role="doubling"),
    Part("Flutes", "flute", en.loudness(en.shifted(SAINTS_MEL, semitones=12), 74), volume=90, role="doubling"),
    Part("Horns", "horn", offbeat_chords(_FULL_CH, 64, 3, 56), volume=84, role="harmony"),
    Part("Alto saxes", "alto-sax", offbeat_chords(_FULL_CH, 64, 3, 50), volume=80, role="harmony"),
    Part("Trombones", "trombone", chord_part(_FULL_CH, "block", top=60, count=2, velocity=52), volume=80,
         role="harmony"),
    Part("Euphonium", "trombone", en.loudness(_ANS, 74), volume=88, role="answer"),
    Part("Tuba", "tuba", bass_line(_FULL_CH, "root-fifth", low=29, velocity=84), role="bass")],
    "The tune in trumpets and clarinets with flutes an octave up; short soft off-beats; the tuba on 1 and 3; "
    "the euphonium answering only while the tune holds.",
    zoom={"parts": ["Tuba"], "drums": ["kick", "snare", "cymbal"]},
    layers=[("Trumpets", ["Trumpets"]), ("+ Clarinets", ["Clarinets"]), ("+ Flutes", ["Flutes"]),
            ("+ Tuba and drums", ["Tuba", "Drums"]), ("+ Off-beats", ["Horns", "Alto saxes"]),
            ("+ Trombones", ["Trombones"]), ("+ Euphonium", ["Euphonium"])],
    tries=[Change("Piccolo two octaves up, nothing between", "The piccolo on the tune two octaves above the trumpets "
                  "with the clarinets and flutes out: the two lines no longer blend.",
                  notes={"Flutes": en.loudness(en.shifted(SAINTS_MEL, semitones=24), 80)},
                  instruments={"Flutes": "piccolo"}, mute=["Clarinets"]),
           Change("Only tune, bass and drums", "What the off-beats, trombones and euphonium were adding.",
                  mute=["Horns", "Alto saxes", "Trombones", "Euphonium"])])

BAND_BUSY = _full("full-busy", "Busy", [
    Part("Horns", "horn", en.loudness(SAINTS_MEL, 80), volume=82, role="melody"),
    Part("Trombones", "trombone", en.loudness(en.shifted(SAINTS_MEL, semitones=-12), 80), volume=82, role="doubling"),
    Part("Clarinets", "clarinet", running(_FULL_CH, 65, 79, 4, 92), volume=100, role="obbligato"),
    Part("Flutes", "flute", running(_FULL_CH, 74, 89, 2, 96), volume=100, role="obbligato"),
    Part("Alto saxes", "alto-sax", chord_part(_FULL_CH, "arpeggio", top=72, count=3, velocity=96), volume=100,
         role="obbligato"),
    Part("Euphonium", "trombone", countermelody(_FULL_CH, SAINTS_MEL, 46, 62, every=0.5, velocity=100), volume=100,
         role="countermelody"),
    Part("Trumpets", "trumpet", en.loudness(horn_riff(_FULL_CH, SAINTS_MEL, 65, 74), 104), volume=100, role="riff"),
    Part("Tuba", "tuba", bass_line(_FULL_CH, "eighths", low=29, velocity=100), role="bass")],
    "Every section moving and loud: the tune is still there, in the horns and trombones in the middle, but it is "
    "hard to hear.", drums="march-busy", drum_volume=100,
    zoom={"parts": ["Horns", "Clarinets"], "drums": ["kick", "snare", "cymbal"]},
    tries=[Change("Find the tune", "The same busy band, with everything but the tune softer: there it is.",
                  mute=["Clarinets", "Flutes", "Alto saxes", "Euphonium", "Trumpets"])])


def _choruses(notes: list[Note], which: list[int], period: float = 64, last: int = 3) -> list[Note]:
    """``notes`` (one time through the tune) in the choruses ``which`` (0-3), a chorus
    every ``period`` beats; a note held over the next chorus's pickup is cut short,
    and the last chorus's final notes end two beats early, for the stinger."""
    out = []
    for k in which:
        for n in notes:
            start, length = n.start + k * period, n.length
            nxt = (k + 1) * period + 1  # the next pickup
            if k < last and start + length > nxt:
                length = nxt - start
            if k == last and start + length > (k + 1) * period - 2:
                length = (k + 1) * period - 2 - start
            if length > 0.05:
                out.append(Note(start, length, n.pitch, n.velocity))
    return out


_LCH = [(s + 64 * k, ln, sym) for k in range(4) for s, ln, sym in _FULL_CH]
_PIC = countermelody(_FULL_CH, SAINTS_MEL, 84, 96, every=1, velocity=96)
_EUPH = countermelody(_FULL_CH, SAINTS_MEL, 46, 60, every=1, velocity=92)
_END = 256  # the stinger: everyone on F, beat 1 after the rest


def _sting(pitch: int, velocity: int = 110) -> list[Note]:
    return [Note(_END, 0.6, pitch, velocity)]


BAND_LAYERED = _full("full-layered", "Chorus by chorus", [
    Part("Trumpets", "trumpet", _choruses(en.loudness(SAINTS_MEL, 94), [1, 2, 3]) + _sting(65), role="melody"),
    Part("Clarinets", "clarinet", _choruses(en.loudness(SAINTS_MEL, 86), [0, 1, 2, 3]) + _sting(77), volume=94,
         role="doubling"),
    Part("Flutes", "flute", _choruses(en.loudness(en.shifted(SAINTS_MEL, semitones=12), 74), [2, 3]) + _sting(77),
         volume=90, role="doubling"),
    Part("Piccolo", "piccolo", _choruses(_PIC, [3]) + _sting(89), volume=92, role="obbligato"),
    Part("Horns", "horn", _choruses(offbeat_chords(_FULL_CH, 64, 3, 56), [1, 2, 3]) + _sting(53), volume=84,
         role="harmony"),
    Part("Trombones", "trombone", _choruses(chord_part(_FULL_CH, "block", top=60, count=2, velocity=52), [2])
         + _choruses(en.loudness(en.shifted(SAINTS_MEL, semitones=-12), 86), [3]) + _sting(53), volume=82,
         role="harmony"),
    Part("Euphonium", "trombone", _choruses(en.loudness(_ANS, 74), [2]) + _choruses(_EUPH, [3]) + _sting(41),
         volume=90, role="countermelody"),
    Part("Bells", "glockenspiel", _choruses(en.loudness(en.shifted(SAINTS_MEL, semitones=24), 62), [3]), volume=80,
         role="doubling"),
    Part("Tuba", "tuba", _choruses(bass_line(_FULL_CH, "root-fifth", low=29, velocity=66), [0])
         + _choruses(bass_line(_FULL_CH, "root-fifth", low=29, velocity=84), [1, 2, 3]) + _sting(29), role="bass")],
    "Four times through, adding a layer each time: clarinets alone, then trumpets and off-beats, then the full "
    "band, then a last chorus with piccolo and euphonium countermelodies above and below, and a stinger.",
    chords=_LCH,
    drum_changes=[(0, 64, "march-snare"), (64, 128, "march-drum"), (128, _END, "march"), (_END, _END + 1, "march-stinger")],
    sections=[{"name": "Clarinets", "bar": 1, "bars": 16, "text": "The clarinets alone on the tune, tuba and snare: "
               "the brass rest the first time, as in a march."},
              {"name": "+ Trumpets", "bar": 17, "bars": 16, "text": "The trumpets take the tune; off-beats and the "
               "bass drum come in."},
              {"name": "Full band", "bar": 33, "bars": 16, "text": "Flutes an octave up, trombones, the euphonium's "
               "answers, cymbals."},
              {"name": "Last chorus", "bar": 49, "bars": 17, "text": "Trombones on the tune an octave down, a piccolo "
               "line above and a euphonium line below, louder than the tune; bells; the stinger."}],
    layers=[("Chorus 1", ["Clarinets", "Tuba", "Drums"]), ("+ Trumpets, horns", ["Trumpets", "Horns"]),
            ("+ Flutes, trombones, euphonium", ["Flutes", "Trombones", "Euphonium"]),
            ("+ Piccolo, bells", ["Piccolo", "Bells"])])


BANDS = {
    "rock": ("Rock band", "Electric guitar, bass guitar, organ, drums", "rock-eighths",
             [("Melody", "lead-vocal", "melody", 0), ("Guitar", "electric-guitar", "strum", 64),
              ("Organ", "organ", "pad", 67), ("Bass", "bass-guitar", "eighths", 29)]),
    "acoustic": ("Acoustic band", "Guitar, piano, bass, a light kit", "rock-laid-back",
                 [("Melody", "lead-vocal", "melody", 0), ("Guitar", "guitar", "strum", 64),
                  ("Piano", "piano", "arpeggio", 60), ("Bass", "bass-guitar", "root-fifth", 29)]),
    "horns": ("Band with horns", "Trumpet, tenor sax and trombone as the harmony, over bass and drums", "country-two-beat",
              [("Melody", "lead-vocal", "melody", 0), ("Trumpet", "trumpet", "horns-1", 0),
               ("Tenor sax", "tenor-sax", "horns-2", 0), ("Trombone", "trombone", "horns-3", 0),
               ("Bass", "bass-guitar", "root-fifth", 29)]),
    "jazz": ("Jazz combo", "Piano, double bass, ride cymbal, a tenor sax on the tune", "jazz-ride",
             [("Melody", "tenor-sax", "melody", 0), ("Piano", "piano", "stabs", 64), ("Bass", "bass", "walking", 31)]),
}


def workshop(tune: str, band: str) -> Arrangement:
    """A tune arranged for one of the workshop's bands, made on request (not
    registered): ``workshop:<tune>:<band>``."""
    if tune not in TUNES or band not in BANDS:
        raise KeyError(f"workshop:{tune}:{band}")
    semis = -2 if tune == "jingle-bells" else 0
    mel, cs = melody(tune, semis), chords_of(tune, semis)
    title, _, drums, roles = BANDS[band]
    horns = horn_parts(cs, mel, lo=58, hi=64 if tune == "saints" else 63)
    parts = []
    for name, inst, job, top in roles:
        if job == "melody":
            ns, role = mel, "melody"
        elif job.startswith("horns"):
            ns, role = horns[int(job.split("-")[1]) - 1], "horns"
        elif job in ("strum", "pad", "arpeggio", "beats", "stabs", "offbeats", "block"):
            ns, role = chord_part(cs, job, top=top, count=3 if job != "strum" else 4,
                                  velocity=58 if job != "pad" else 70), "harmony"
        else:
            ns, role = bass_line(cs, job, low=top), "bass"
        parts.append(Part(name, inst, ns, volume=86 if role == "horns" else 100, role=role))
    swing = 62 if band == "jazz" else 50
    t = TUNES[tune]
    parts = declash(parts, cs)
    return Arrangement(f"workshop:{tune}:{band}", f"{t['title']}, {title.lower()}", parts, bpm=t["bpm"],
                       drums=drums, swing=swing, chords=cs, credit=t["credit"], layout="horns" if band == "horns" else "band",
                       summary=f"{t['title']} for a {title.lower()}.")


def find(arr_id: str) -> Arrangement:
    if arr_id.startswith("workshop:"):
        _, tune, band = (arr_id.split(":") + ["", ""])[:3]
        return workshop(tune, band)
    if arr_id.startswith("orch:"):
        from just_fantastic import orchestration
        _, piece, ensemble = (arr_id.split(":") + ["", ""])[:3]
        return orchestration.workshop(piece, ensemble)
    return en.find(arr_id)


# ================================================================ the pages

@dataclass
class Example:
    label: str
    arrangement: str
    note: str = ""


@dataclass
class Page:
    id: str
    chapter: str
    title: str
    summary: str
    body: list[str] = field(default_factory=list)
    listen: list[str] = field(default_factory=list)
    research: list[str] = field(default_factory=list)
    kinds: list[tuple[str, str]] = field(default_factory=list)
    examples: list[Example] = field(default_factory=list)
    kind: str = "roll"  # roll, stage, workshop
    note: str = ""


_MOORE = ("Allan Moore describes four layers in a pop texture: an explicit beat, a functional bass, a melody, and a "
          "harmonic filler that fills the space in register between bass and melody; bass and beat together make "
          "the groove (Moore 2012, as quoted by Lavengood 2020).")
_LAVENGOOD = ("Megan Lavengood adds a fifth, the novelty layer: a part with its own job, which may even oppose the "
              "melody, and whose aim is precisely not to blend, such as a signature riff (Lavengood 2020).")

PAGES = [
    # ---------------------------------------------------------------- the band
    Page("the-band", "band", "The band", "Who plays what, and where they stand.",
         body=["A band is a handful of players, each covering a range of notes and a job. Here When the Saints "
               "Go Marching In is played by a small band: a singer, a guitar, keys, a bass guitar and drums.",
               "The stage below shows where each player usually stands, seen from the audience: the singer at the "
               "front, the drums at the back in the middle, the bass near the drums. Each part sounds from its place, "
               "left to right. Click a player to hear the instrument; use Build it up to add one at a time."],
         listen=["The bass and the kick drum sound almost like one instrument.",
                 "Guitar and keys play the same chords, but in different notes and rhythms.",
                 "Where each instrument sits, left to right, with headphones on."],
         kinds=[("Rhythm section", "The players who keep time and play the chords: drums, bass, guitar, keys."),
                ("Front line", "Whoever has the tune: a singer, or horns."),
                ("Part", "Everything one instrument plays in an arrangement.")],
         examples=[Example("When the Saints, a four-piece band", "band")], kind="stage",
         note="Rock stages vary; this is a common layout, not a rule."),
    Page("jobs", "band", "Four jobs and a riff", "Beat, bass, harmony and melody, and the part that stands out.",
         body=["Arranging starts with jobs, not instruments: something keeps the beat, something plays the bass, "
               "something fills in the harmony, and something carries the tune. Any instrument can do any job; a "
               "piano can be bass, harmony and melody at once.",
               "A fifth part often gives a song its identity: a riff or a sound that deliberately stands apart. "
               "Build it up adds the jobs one by one."],
         listen=["How much of the song is there with only beat and bass.",
                 "The harmony filling the space between the bass and the tune.",
                 "The riff: three horns, two quick notes off the beat and a held one, in every bar, under the voice."],
         research=[_MOORE, _LAVENGOOD],
         kinds=[("Beat", "The drums: where the time is."), ("Bass", "The lowest part: the chord's foundation."),
                ("Harmony", "Chords, between bass and tune."), ("Melody", "The tune."),
                ("Riff", "A short figure that repeats and stands out.")],
         examples=[Example("When the Saints, four jobs and a riff", "jobs")]),
    # ---------------------------------------------------------------- bass
    Page("bass-lines", "bass", "Bass lines", "Five ways to play the same chords on a bass.",
         body=["A bass line says which chord is playing (usually by starting each chord on its root) and keeps the "
               "rhythm moving. The same chords can carry very different bass lines.",
               "Each example is When the Saints with a different bass line; the last is a walking bass, four "
               "notes to the bar stepping toward the next chord."],
         listen=["Held roots leave space; roots on every beat push.",
                 "Root and fifth: the chord stays the same while the bass moves.",
                 "The walking bass's last note in each bar leans into the next chord."],
         kinds=[("Root", "The note a chord is named after."), ("Fifth", "Five notes up from the root."),
                ("Walking", "A note on every beat, moving by step toward the next chord.")],
         examples=[Example("Roots, held", "bass-roots"), Example("Roots on every beat", "bass-pulse"),
                   Example("Root and fifth", "bass-root-fifth"), Example("Driving eighths", "bass-eighths"),
                   Example("Walking bass (When the Saints)", "bass-walking")]),
    Page("bass-and-kick", "bass", "Bass and kick drum", "Playing with the kick drum, or against it.",
         body=["The bass guitar and the kick drum share the bottom of the sound. When the bass plays where the kick "
               "plays, the two lock into one low, solid sound. When the bass plays between the kicks, it gets busier "
               "and the bottom blurs; that can be a choice, but it is rarely an accident that works."],
         listen=["In the first example, kick and bass start together.",
                 "In the second, each low sound is either kick or bass, never both."],
         research=[_MOORE.split(";")[0] + "; bass and beat together make the groove (Moore 2012, as quoted by "
                   "Lavengood 2020)."],
         examples=[Example("Bass with the kick", "bass-with-kick"), Example("Bass against the kick", "bass-against-kick")]),
    # ---------------------------------------------------------------- chords
    Page("comping", "chords", "Playing the chords", "Held, strummed, on every beat, off the beat, or as a pad.",
         body=["Once the chords are known, the question is how to play them. Each example plays the same chords of "
               "When the Saints in a different way, and each way suggests a style. Playing chords behind a tune is "
               "called comping (from accompanying)."],
         listen=["How the rhythm of the chords changes the style more than the notes do.",
                 "The pad: hardly noticed until it stops."],
         kinds=[("Comping", "Playing chords behind a tune or a solo."), ("Pad", "Soft held chords, felt more than heard."),
                ("Oom-pah", "Bass on the beat, a short chord after it.")],
         examples=[Example("Held chords", "comp-block"), Example("Strummed", "comp-strum"),
                   Example("On the off-beats", "comp-offbeats"), Example("On every beat", "comp-beats"),
                   Example("A pad", "comp-pad")]),
    Page("leaving-room", "chords", "Leaving room", "Each part in its own range of notes.",
         body=["Parts that play in the same range of notes cover each other up. The chords belong between the bass "
               "and the tune; put them on top of the tune and the tune gets lost. Two chord instruments in the same "
               "range blur into one thick sound.",
               "The roll shows each part's notes by pitch: look for overlaps. Try this moves a part up or down an "
               "octave, or gives it another place."],
         listen=["In the first example, the tune is hard to follow.",
                 "Moved down an octave, the same chords stop competing.",
                 "Two strummed parts sound like one blurred one."],
         research=[_MOORE.split(";")[0] + " (Moore 2012, as quoted by Lavengood 2020)."],
         kinds=[("Register", "How high or low a part sits."), ("Range", "The notes an instrument can play.")],
         examples=[Example("Chords on top of the tune", "room-clash"), Example("Chords between bass and tune", "room-under"),
                   Example("Two chord instruments", "room-two-chord-parts")]),
    # ---------------------------------------------------------------- lines
    Page("answers", "lines", "Answers in the gaps", "Call and response: a second part speaks when the tune rests.",
         body=["Every tune has places where it holds a note or stops: the ends of lines. An answer is a short figure "
               "that fills those places and stops before the tune moves again. In When the Saints the singer holds "
               "\"in\" for a bar at a time, and a trombone answers, below the voice and softer than it.",
               "Try this puts the answers on a trumpet in the singer's range, where they jump out, and then moves them "
               "on top of the moving tune, to hear why they belong in the gaps."],
         listen=["The trombone only plays while the voice is holding.",
                 "On a trumpet, the answers compete with the voice; low and soft, they support it.",
                 "Moved earlier, the answers and the tune fight for attention."],
         research=["A horn line can answer a vocal hook with a short figure in the gap after it: call and response "
                   "(Stewart 2015).",
                   "When a phrase is answered higher, the answer goes to a higher instrument (Rimsky-Korsakov, "
                   "Principles of Orchestration, 1922)."],
         kinds=[("Call and response", "One part plays, another answers."), ("Fill", "A short figure in a gap.")],
         examples=[Example("When the Saints, with trombone answers", "answers")]),
    Page("countermelody", "lines", "A countermelody", "A second tune against the first.",
         body=["A countermelody is a second tune that goes with the first. It works when the two take turns: the "
               "countermelody moves when the tune holds, and holds when the tune moves, and it sits in a different "
               "range. Here a cello plays a slow line of chord notes under When the Saints, choosing at each step the "
               "nearest note of the next chord."],
         listen=["The cello moves on each new chord and the tune keeps going above it.",
                 "Moved above the tune on a violin, the line draws more attention."],
         kinds=[("Countermelody", "A second tune that fits with the first."),
                ("Voice leading", "Moving each part to the nearest note of the next chord.")],
         examples=[Example("When the Saints with a cello countermelody", "countermelody")]),
    # ---------------------------------------------------------------- horns
    Page("horns-unison", "horns", "Horns in octaves", "Trumpet, tenor sax and trombone on one line.",
         body=["A small horn section is often trumpet, tenor sax and trombone. The simplest way to use them is on one "
               "line: the trumpet on top, the sax and trombone the same notes an octave lower. Here they play a slow "
               "background line under When the Saints, all the way through, moving against the tune and staying "
               "under the voice and softer than it.",
               "Try this pushes the horns louder than the singer, to hear why backgrounds stay underneath."],
         listen=["Three instruments, but one line: it sounds like one big instrument.",
                 "The line rises when the tune falls, and falls when it rises.",
                 "Louder than the singer (Try this), the horns cover the tune."],
         research=["Trumpet over tenor sax is the standard pairing; the classic three-piece is trumpet, tenor sax and "
                   "trombone, with the trombone lowest (Stewart 2015).",
                   "Saxes and trombone commonly double a high trumpet line an octave down (Stewart 2015)."],
         kinds=[("Unison", "Everyone on the same notes."), ("Octaves", "The same notes, higher or lower.")],
         examples=[Example("In octaves", "horns-unison")]),
    Page("horns-harmony", "horns", "Horns in harmony, and stabs", "Three parts under the tune, and short chords.",
         body=["Harmony in a horn section keeps a line on top and puts the next chord notes underneath it: the "
               "three horns play a soft chord that moves with the song. Stabs are short chords on beats 2 and 4 of "
               "every bar that turn the horns into part of the rhythm.",
               "Try this opens the harmony out by dropping the middle part an octave."],
         listen=["In three parts, the background line from the last page is still on top.",
                 "Stabs on beats 2 and 4 line up with the snare."],
         research=["Harmony goes under the top line; thirds are the commonest pop horn harmony and sixths sound sweeter; "
                   "a close three-note voicing can be opened with \"drop 2\" (Stewart 2015).",
                   "Short accented hits drive the feel, and a unison phrase can end on a chordal stab (Stewart 2015)."],
         kinds=[("Voicing", "Which notes of a chord each instrument plays."),
                ("Stab", "A short, loud chord."), ("Drop 2", "The second voice from the top moved down an octave.")],
         examples=[Example("In three parts", "horns-harmony"), Example("Stabs", "horns-stabs")]),
    # ---------------------------------------------------------------- song
    Page("verse-chorus", "song", "Verse and chorus", "The chorus gets more: parts, range and loudness.",
         body=["A song's sections are told apart by the arrangement as much as by the tune. Here Jingle Bells (1857) "
               "has a thin verse, so the words come through, and a full chorus: a piano on the off-beats, bells "
               "doubling the tune two octaves up, a soft horn background and a busier bass.",
               "Build it up starts with the verse band and adds the chorus parts one at a time; Try this plays the "
               "chorus parts all the way through."],
         listen=["The moment the chorus arrives, without the tune changing much.",
                 "With every part in the verse too, the chorus has nowhere to go."],
         research=["Choruses tend to have a denser or more active instrumental texture, prominent background vocals, "
                   "or a higher melody (Open Music Theory, verse-chorus form)."],
         kinds=[("Verse", "Different words each time, the same tune."),
                ("Chorus", "The same words each time: the part people sing along to."),
                ("Doubling", "Another instrument playing the same tune, often in another octave.")],
         examples=[Example("Jingle Bells, verse and chorus", "verse-chorus")]),
    # ---------------------------------------------------------------- workshop
    # ---------------------------------------------------------------- the full band
    Page("marching-band", "full", "A marching band", "When the Saints for a full band: every section has a job.",
         body=["A marching band is a band grown large: woodwinds, brass and drums, many players to a part. The jobs "
               "are the ones from the start of this section. The trumpets lead the tune with the clarinets on the "
               "same notes and the flutes an octave above. Horns and alto saxes play short chords after the beat. "
               "The trombones hold chord notes, the euphonium answers in the tune's long notes, and the tuba plays "
               "the bass on 1 and 3. Snare, bass drum and cymbals keep the march going at 120 beats a minute.",
               "Build it up starts with one section and adds the others. The close-up shows the tuba with the bass "
               "drum and cymbals: the \"oom\" that the horns' \"pah\" answers."],
         listen=["The tune stays on top and clear however many sections join.",
                 "The off-beats: short and soft, felt more than heard.",
                 "The piccolo two octaves above the trumpets, with nothing between (Try this): two thin lines instead "
                 "of one full one."],
         research=["The cornet is the band's leading melody instrument; the solo and first clarinets take the tune "
                   "with it, in unison or in octaves (Laurendeau, The Practical Band Arranger, 1911).",
                   "The altos and horns play the accompaniment's after-beats; the bass plays the bass part; the "
                   "baritone and trombones play countermelodies and held notes (Laurendeau 1911).",
                   "The piccolo should not double the cornet's tune two octaves up unless clarinets fill the octave "
                   "between (Laurendeau 1911).",
                   "In traditional marches the cymbals play the bass drum's part, and the bass drum is played "
                   "lightly except for accents (Milford 2019); a quick march runs at 116-120 (Daughters 2020)."],
         kinds=[("After-beats", "Short chords between the bass notes: the \"pah\" of oom-pah."),
                ("Doubling", "Two sections on the same tune, in unison or in octaves.")],
         examples=[Example("When the Saints, full band", "full-clear")], kind="stage",
         note="General MIDI has no cornet, euphonium or sousaphone: a trumpet, a trombone and a tuba play their parts."),
    Page("clear-or-busy", "full", "Clear or busy", "The same band, the same tune: one version you can sing along "
         "to, one where the tune gets lost.",
         body=["A big band can bury its own tune. In the busy version every section moves all the time and plays "
               "loud: clarinets and flutes run up and down the scale, the saxes play broken chords, the trumpets "
               "play a riff, the euphonium moves on every half beat, and the tune is left to the horns and "
               "trombones in the middle of the sound. Every note of the tune is still there.",
               "The clear version keeps three things to follow: the tune on top in its own color, one answering "
               "line in the tune's long notes, and the oom-pah underneath. Try this on the busy version quiets "
               "everything but the tune."],
         listen=["In the busy version, try to sing along: where does the tune go?",
                 "In the clear version, how little the other sections do while the tune moves."],
         research=["Listeners counting the voices in Bach made about 10% mistakes with three voices and about "
                   "50% with four; different instrument colors partly make up for the density (Huron 1989, as "
                   "reported by Siedenburg and others 2021).",
                   "\"Allowing every instrument to play continually would deprive us of all means of offering or "
                   "obtaining variety\" (Laurendeau 1911)."],
         kinds=[("Texture", "How many parts move at once, and how thick the sound is."),
                ("Obbligato", "A decorative line above the tune.")],
         examples=[Example("Clear", "full-clear"), Example("Busy", "full-busy")]),
    Page("chorus-by-chorus", "full", "Chorus by chorus", "Four times through, a layer added each time, and a "
         "stinger to end.",
         body=["A march does not play everything at once. Here the tune goes round four times. The clarinets play "
               "it alone first, over the tuba and snare, with the brass resting. Then the trumpets take it, with "
               "the off-beats and bass drum. Then the full band plays. In the last chorus the trombones join the "
               "tune an octave down, and a piccolo line above and a euphonium line below play louder than the tune. "
               "The march ends with a stinger: one short chord on the beat after a rest.",
               "The tune stays clear in the last chorus, softer than the lines around it, because they sit above "
               "and below it in other colors and everyone knows the tune by then."],
         listen=["Each chorus: which section arrived?",
                 "The last chorus: the piccolo on top, the euphonium underneath, the tune between them."],
         research=["\"Try eliminating brass the first time\"; on a march's repeated trio, the tune is played softly "
                   "with the countermelody and obbligato loud (Daughters 2020)."],
         kinds=[("Grandioso", "A march's last, fullest time through."),
                ("Stinger", "The single short chord that ends a march.")],
         examples=[Example("Chorus by chorus", "full-layered")]),
    Page("workshop", "workshop", "Arrangement workshop", "Pick a tune and a band; change the instruments.",
         body=["Choose a tune and a band, and the workshop writes a starting arrangement. Change any "
               "part's instrument, move it up or down an octave, or mute it; solo a part to hear it alone. The roll "
               "warns when a part goes outside its instrument's range. Nothing is saved: print what you made."],
         kind="workshop"),
]
@dataclass
class Book:
    """A section built from these pages: Arrangement here, Orchestration in
    orchestration.py. ``path`` is its address and PDF name; ``prefix`` starts its
    workshop's arrangement ids."""
    key: str
    label: str
    heading: str
    intro: str
    chapters: list[tuple[str, str, str]]
    colors: dict[str, str]
    pages: list[Page]
    prefix: str
    choices: object = None  # () -> {"tunes", "bands"}: the workshop's pieces and ensembles
    demo: tuple[str, str, str] = ("", "", "")  # the contents page's example: arrangement id, its title, a heading


def _arrangement_choices() -> dict:
    return {"tunes": [{"id": k, "title": t["title"], "credit": t["credit"]} for k, t in TUNES.items()],
            "bands": [{"id": k, "title": b[0], "text": b[1]} for k, b in BANDS.items()]}


BOOKS: dict[str, Book] = {"arrangement": Book(
    "arrangement", LABEL, "Arranging for a band",
    "An arrangement decides who plays what: which instrument has the tune, what the others do, and how that changes "
    "through a song. These pages arrange two public-domain tunes, When the Saints Go Marching In and Jingle Bells, "
    "for a band you can hear, take apart and change.", CHAPTERS, CHAPTER_COLORS, PAGES, "workshop",
    _arrangement_choices, ("band", "When the Saints, a four-piece band", "A band: press play, then use Build it up"))}


def book(key: str) -> Book:
    if key == "orchestration":
        from just_fantastic import orchestration  # noqa: F401  (registers its book)
    return BOOKS[key]


def book_of(page_id: str) -> Book:
    from just_fantastic import orchestration  # noqa: F401
    for b in BOOKS.values():
        if any(p.id == page_id for p in b.pages):
            return b
    raise KeyError(page_id)


PAGE_BY_ID = {p.id: p for p in PAGES}


# ================================================================ for the browser

def contents(key: str = "arrangement") -> dict:
    b = book(key)
    out = []
    for ck, title, blurb in b.chapters:
        out.append({"key": ck, "title": title, "blurb": blurb,
                    "pages": [{"id": p.id, "title": p.title, "summary": p.summary, "page": i + 2}
                              for i, p in enumerate(b.pages) if p.chapter == ck]})
    return {"title": b.label, "heading": b.heading, "intro": b.intro, "chapters": out, "total": len(b.pages) + 1,
            "colors": b.colors, "pdf": b.key, "section": b.key,
            "demo": {"id": b.demo[0], "title": b.demo[1], "heading": b.demo[2]}}


def page_data(page_id: str, key: str | None = None) -> dict:
    """A page of ``key``'s section (Arrangement and Orchestration both have a
    "workshop"), or of whichever section has it."""
    b = book(key) if key else book_of(page_id)
    pages = b.pages
    p = next((q for q in pages if q.id == page_id), None)
    if p is None:
        raise KeyError(page_id)
    n = pages.index(p)
    chapter = next(c for c in b.chapters if c[0] == p.chapter)
    return {"id": p.id, "chapter": p.chapter, "chapterTitle": chapter[1], "color": b.colors[p.chapter],
            "title": p.title, "summary": p.summary, "body": p.body, "listen": p.listen, "research": p.research,
            "kinds": [{"name": a, "text": c} for a, c in p.kinds], "kind": p.kind, "note": p.note,
            "examples": [{"label": e.label, "arrangement": e.arrangement, "note": e.note} for e in p.examples],
            "page": n + 2, "total": len(pages) + 1, "label": b.label, "pdf": b.key, "section": b.key,
            "prev": pages[n - 1].id if n > 0 else None, "next": pages[n + 1].id if n + 1 < len(pages) else None,
            "prevTitle": pages[n - 1].title if n > 0 else None,
            "nextTitle": pages[n + 1].title if n + 1 < len(pages) else None}


def workshop_choices(key: str = "arrangement") -> dict:
    b = book(key)
    return {**b.choices(), "prefix": b.prefix,
            "instruments": [en.instrument_json(i) for i in en.INSTRUMENTS.values()]}


@dataclass
class Spec:
    """What's on screen: an arrangement, a Try this, and the workshop's changes."""
    id: str
    try_: int | None = None
    instruments: dict[str, str] = field(default_factory=dict)
    octaves: dict[str, int] = field(default_factory=dict)
    muted: list[str] = field(default_factory=list)
    bpm: float | None = None

    @classmethod
    def from_json(cls, data: dict) -> "Spec":
        t = data.get("try")
        inst = {str(k)[:40]: str(v) for k, v in (data.get("instruments") or {}).items()}
        for v in inst.values():
            if v not in en.INSTRUMENTS:
                raise ValueError(f"no instrument {v!r}")
        bpm = data.get("bpm")
        return cls(str(data.get("id", ""))[:80], int(t) if t is not None else None, inst,
                   {str(k)[:40]: max(-3, min(3, int(v))) for k, v in (data.get("octaves") or {}).items()},
                   [str(m)[:40] for m in (data.get("muted") or [])][:20],
                   max(30.0, min(300.0, float(bpm))) if bpm else None)


def resolve(spec: Spec) -> Arrangement:
    """The arrangement as the screen has it (the Try this applied, then the workshop's
    instruments and octaves); muting is left to events()."""
    a = find(spec.id)
    if spec.try_ is not None:
        if not 0 <= spec.try_ < len(a.tries):
            raise KeyError(f"no Try this {spec.try_}")
        a = en.apply_change(a, a.tries[spec.try_])
    if spec.instruments or spec.octaves:
        a = en.apply_change(a, Change("edit", "", instruments=spec.instruments, octaves=spec.octaves))
    return a


DRUM_ROWS = {"kick": ("Kick", (35, 36)), "snare": ("Snare", (37, 38, 40)), "hat": ("Hi-hat", (42, 44, 46)),
             "ride": ("Ride", (51, 53, 59)), "cymbal": ("Cymbals", (49, 57))}


def zoom_data(a: Arrangement) -> dict | None:
    """A close-up of a few bars on a step grid, a column per sixteenth (per triplet
    eighth when the arrangement swings or its groove is in triplets): the drum rows
    asked for and the parts asked for, so you can see where they line up. A chord or
    a two-string figure is one cell. ``together`` lists the steps where a part's note
    starts on ``against`` (the kick unless the arrangement says otherwise)."""
    z = a.zoom
    if not z:
        return None
    from just_fantastic import drums as dr
    g = dr.find(a.drums) if a.drums else None
    triplets = a.swing > 50 or (g is not None and g.steps % 3 == 0 and (g.steps // g.beats) % 2)
    per_beat = 3 if triplets else 4
    first, count = int(z.get("bar", 2)), int(z.get("bars", 2))
    t0, t1 = (first - 1) * a.beats_per_bar, (first - 1 + count) * a.beats_per_bar
    steps = count * a.beats_per_bar * per_beat
    against = z.get("against", "kick")
    rows = []
    marks: set[int] = set()
    if g is not None:
        loop = g.bars * g.beats
        for key in z.get("drums", []):
            name, notes = DRUM_ROWS[key]
            cells: dict[int, dict] = {}
            for h in g.hits:
                if h.note not in notes:
                    continue
                beat = h.step * g.beats / g.steps
                k = 0
                while k * loop + beat < t1:
                    t = k * loop + beat
                    if t >= t0:
                        step = round((t - t0) * per_beat)
                        cells[step] = {"step": step, "len": 1, "velocity": max(h.velocity, cells.get(step, {}).get("velocity", 0))}
                        if key == against:
                            marks.add(step)
                    k += 1
            if cells:
                rows.append({"name": name, "kind": "drum", "color": "#6B6B6B", "cells": sorted(cells.values(), key=lambda c: c["step"])})
    if against not in DRUM_ROWS:  # against another part: where the two start a note together
        for p in a.parts:
            if p.name == against:
                marks.update(round((n.start - t0) * per_beat) for n in p.notes if t0 <= n.start < t1)
    together: set[int] = set()
    lines: list[str] = []
    against_name = DRUM_ROWS[against][0].lower() if against in DRUM_ROWS else against.lower()
    for i, p in enumerate(a.parts):
        if p.name not in z.get("parts", []):
            continue
        by_step: dict[int, dict] = {}
        for j, n in enumerate(p.notes):
            if t0 <= n.start < t1:
                rel = en._swung(n.start, a.swing) - t0 if triplets else n.start - t0
                step = round(rel * per_beat)
                ln = max(1, round(min(n.length, t1 - n.start) * per_beat))
                if step in by_step:
                    c = by_step[step]
                    c["len"] = max(c["len"], ln)
                    c["pitch"] = ""
                    c["ids"].append(f"p{i}n{j}")
                    c["pitches"].append(n.pitch)
                else:
                    by_step[step] = {"step": step, "len": ln, "velocity": n.velocity, "pitch": en.pitch_name(n.pitch),
                                     "ids": [f"p{i}n{j}"], "pitches": [n.pitch]}
        cells = sorted(by_step.values(), key=lambda c: c["step"])
        for c in cells:
            c["pitches"] = sorted(set(c["pitches"]))
            c["names"] = [en.pitch_name(q) for q in c["pitches"]]
        on = [c for c in cells if c["step"] in marks]
        if marks and p.name == z["parts"][0]:
            together.update(c["step"] for c in on)
            what = "chords" if p.role == "harmony" else "hits" if p.role in ("beat", "horns") else "notes"
            who = what if p.name.lower() == what else f"{p.name.lower()} {what}"
            lines.append(f"{len(on)} of {len(cells)} {who} land on the {against_name}.")
        ps = [q for c in cells for q in c["pitches"]] or [60]
        rows.append({"name": p.name, "kind": "part", "color": PART_COLORS[i % len(PART_COLORS)], "cells": cells,
                     "lo": min(ps), "hi": max(ps)})
    counts = ["1", "trip", "let"] if triplets else ["1", "e", "&", "a"]
    return {"lead": a.lead, "unit": 0.5 if a.beat_unit == 8 else 1, "bar": first, "bars": count, "steps": steps, "perBeat": per_beat, "beatsPerBar": a.beats_per_bar,
            "start": t0, "rows": rows, "together": sorted(together), "summary": " ".join(lines), "against": against_name,
            "counted": z["parts"][0],
            "counting": [str(b % a.beats_per_bar + 1) if k == 0 else counts[k]
                         for b in range(count * a.beats_per_bar) for k in range(per_beat)]}


def arrangement_json(spec: Spec) -> dict:
    a = resolve(spec)
    data = en.to_json(a)
    data["zoom"] = zoom_data(a)
    for i, p in enumerate(data["parts"]):
        p["color"] = PART_COLORS[i % len(PART_COLORS)]
    data["chords"] = [list(c) for c in a.chords]
    data["problems"] = en.range_problems(a)
    data["strained"] = en.outside_comfort(a)
    if a.layout:
        from just_fantastic.stages import layout_json
        data["stage"] = layout_json(a.layout)
    return data


# ================================================================ the PDF

def draw_roll(c, a: Arrangement, x: float, top: float, width: float, height: float, title: str = "",
              muted: set[str] | None = None) -> float:
    """The parts on one pitch axis, each in its own color, with a legend on the
    left, bar lines and the chord symbols above; drums as a strip at the bottom.
    Returns the y below it."""
    muted = muted or set()
    parts = [p for p in a.parts if p.notes]
    if title:
        c.setFont("Helvetica-Bold", 9)
        c.setFillColor(INK)
        c.drawString(x, top - 2, title)
        c.setFont("Helvetica", 7.2)
        c.setFillColor(MUTED)
        c.drawRightString(x + width, top - 2, f"{a.bpm:g} bpm" + (f" · {a.credit}" if a.credit else ""))
        top -= 12
    legend_w = 92
    rx, rw = x + legend_w, width - legend_w
    drum_h = 10 if a.drums else 0
    chord_h = 10 if a.chords else 0
    roll_top = top - chord_h
    roll_h = height - chord_h - drum_h - 4
    pitches = [n.pitch for p in parts for n in p.notes] or [60]
    lo, hi = min(pitches) - 1, max(pitches) + 1
    span = max(12, hi - lo + 1)
    row = roll_h / span
    beats = a.beats
    bw = rw / beats
    c.setFillColor(_mix("#8B8D98", 0.06))
    c.rect(rx, roll_top - roll_h, rw, roll_h, stroke=0, fill=1)
    for p in range(lo, lo + span):  # the C lines
        if p % 12 == 0:
            y = roll_top - (lo + span - 1 - p) * row - row / 2
            c.setStrokeColor(_mix("#8B8D98", 0.35))
            c.setLineWidth(0.3)
            c.line(rx, y, rx + rw, y)
            c.setFont("Helvetica", 5.5)
            c.setFillColor(MUTED)
            c.drawRightString(rx - 2, y - 2, en.pitch_name(p))
    for b in range(0, int(beats) + 1, a.beats_per_bar):
        bx = rx + b * bw
        c.setStrokeColor(_mix("#8B8D98", 0.5))
        c.setLineWidth(0.5)
        c.line(bx, roll_top, bx, roll_top - roll_h - drum_h)
    if a.chords:
        c.setFont("Helvetica-Bold", 6)
        c.setFillColor(INK)
        last, last_x = None, -99.0
        for s, ln, sym in a.chords:
            cx = rx + s * bw + 1
            if sym != last and s * bw < rw - 8 and cx - last_x >= c.stringWidth(last or "", "Helvetica-Bold", 6) + 3:
                c.drawString(cx, roll_top + 2, sym)
                last_x = cx
            last = sym
    for i, p in enumerate(a.parts):
        col = PART_COLORS[i % len(PART_COLORS)]
        faded = p.name in muted
        for n in p.notes:
            y = roll_top - (lo + span - n.pitch) * row
            c.setFillColor(_mix(col, 0.25 if faded else 0.9))
            c.rect(rx + n.start * bw, y + row * 0.1, max(0.8, n.length * bw - 0.4), max(0.8, row * 0.8), stroke=0, fill=1)
    if a.drums:
        from just_fantastic import drums as dr
        g = dr.find(a.drums)
        loop = g.bars * g.beats
        c.setFillColor(_mix("#6B6B6B", 0.5))
        for k in range(int(-(-beats // loop))):
            for h in g.hits:
                t = k * loop + h.step * g.beats / g.steps
                if t < beats:
                    c.rect(rx + t * bw, roll_top - roll_h - drum_h + 1, max(0.6, bw / 4), drum_h - 3, stroke=0, fill=1)
    ly = top - chord_h - 4
    need = sum(17 if en.INSTRUMENTS[p.instrument].label() != p.name else 11 for p in a.parts)
    room = roll_h + drum_h - (12 if a.drums else 0)
    tight = need > room  # many parts on a short roll: names only, closer together
    step = min(11.0, room / max(1, len(a.parts))) if tight else 11.0
    for i, p in enumerate(a.parts):
        col = PART_COLORS[i % len(PART_COLORS)]
        c.setFillColor(_hex(col))
        c.roundRect(x, ly - 6, 7 if not tight else 6, 7 if not tight else 6, 1.5, stroke=0, fill=1)
        c.setFont("Helvetica-Bold", 7 if not tight else min(7, step - 0.8))
        c.setFillColor(INK)
        c.drawString(x + 10, ly - 5, p.name)
        c.setFont("Helvetica", 6)
        c.setFillColor(MUTED)
        inst = en.INSTRUMENTS[p.instrument]
        if inst.label() != p.name and not tight:
            c.drawString(x + 10, ly - 12, inst.label())
            ly -= 6
        ly -= step
    if a.drums:
        c.setFont("Helvetica-Bold", 7)
        c.setFillColor(INK)
        c.drawString(x + 10, roll_top - roll_h - drum_h + 2, "Drums")
    return roll_top - roll_h - drum_h - 4


def draw_zoom(c, a: Arrangement, x: float, top: float, width: float) -> float:
    """The close-up as on screen: a step grid of two bars, the drum rows and the
    parts that lock with them, the columns where a note lands on a kick shaded.
    Returns the y below it."""
    z = zoom_data(a)
    if not z:
        return top
    c.setFont("Helvetica-Bold", 8.5)
    c.setFillColor(INK)
    c.drawString(x, top - 2, f"Close up: bars {z['bar']}–{z['bar'] + z['bars'] - 1}")
    c.setFont("Helvetica", 7.6)
    c.setFillColor(MUTED)
    c.drawString(x + 112, top - 2, z["summary"])
    name_w, row_h = 70, 13
    gx, gw = x + name_w, width - name_w
    step_w = gw / z["steps"]
    y = top - 14
    c.setFont("Helvetica", 6.4)
    for s_, label in enumerate(z["counting"]):
        c.setFillColor(INK if s_ % z["perBeat"] == 0 else MUTED)
        c.drawCentredString(gx + (s_ + 0.5) * step_w, y - 6, label)
    y -= 10
    grid_top = y
    both = set(z["together"])
    for i, r in enumerate(z["rows"]):
        row_h = 13 if r["kind"] == "drum" else 13 + 3 * min(10, max(2, r["hi"] - r["lo"]))
        ry = y - row_h
        c.setFillColor(_hex("#F6F6F3" if i % 2 else "#FBFBF9"))
        c.rect(gx, ry, gw, row_h, stroke=0, fill=1)
        for s_ in both:
            c.setFillColor(_hex("#FCEBC8"))
            c.rect(gx + s_ * step_w, ry, step_w, row_h, stroke=0, fill=1)
        c.setFillColor(_hex(r["color"]))
        c.rect(x, ry + row_h / 2 - 3, 6, 6, stroke=0, fill=1)
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 7.4)
        c.drawString(x + 10, ry + row_h / 2 - 2.5, r["name"])
        for cell in r["cells"]:
            c.setFillColor(_hex(r["color"]))
            if r["kind"] == "drum":
                c.roundRect(gx + cell["step"] * step_w + 1, ry + 2, cell["len"] * step_w - 2, row_h - 4, 2, stroke=0, fill=1)
                continue
            span = max(1, r["hi"] - r["lo"])
            for q in cell["pitches"]:
                qy = ry + 2 + (q - r["lo"]) / span * (row_h - 9)
                c.setFillColor(_hex(r["color"]))
                c.roundRect(gx + cell["step"] * step_w + 1, qy, cell["len"] * step_w - 2, 5, 1.5, stroke=0, fill=1)
            if len(cell["pitches"]) == 1:
                c.setFillColor(INK)
                c.setFont("Helvetica", 5.6)
                q = cell["pitches"][0]
                c.drawString(gx + cell["step"] * step_w + 2, ry + 2 + (q - r["lo"]) / span * (row_h - 9) + 6,
                             cell["names"][0])
        y = ry - 1
    for s_ in range(z["steps"] + 1):
        bar = s_ % (z["perBeat"] * z["beatsPerBar"]) == 0
        beat = s_ % z["perBeat"] == 0
        c.setStrokeColor(_hex("#1A1A1A" if bar else "#C8C8C4" if beat else "#ECECEA"))
        c.setLineWidth(1.2 if bar else 0.5)
        c.line(gx + s_ * step_w, grid_top, gx + s_ * step_w, y + 1)
    return y - 4


def draw_stage(c, layout: str, a: Arrangement | None, x: float, top: float, width: float, height: float) -> None:
    from just_fantastic.stages import LAYOUTS, seat_for
    title, seats = LAYOUTS[layout]
    c.setFillColor(_mix("#AD7F58", 0.12))
    c.roundRect(x, top - height, width, height, 8, stroke=0, fill=1)
    c.setFont("Helvetica", 6.5)
    c.setFillColor(MUTED)
    c.drawCentredString(x + width / 2, top - height - 9, "the audience")
    used = {}
    if a:
        for i, p in enumerate(a.parts):
            s = seat_for(layout, p.name, p.instrument)
            if s:
                used[s.label] = PART_COLORS[i % len(PART_COLORS)]
        if a.drums:
            used["Drums"] = "#6B6B6B"
    for s in seats:
        sx = x + s.x * width
        sy = top - height + s.y * height * 0.86 + height * 0.08  # the front nearest the audience, as on screen
        w = s.w * width
        col = used.get(s.label)
        c.setFillColor(_mix(col, 0.85) if col else _mix("#8B8D98", 0.25))
        c.roundRect(sx - w / 2, sy - 8, w, 16, 5, stroke=0, fill=1)
        c.setFont("Helvetica-Bold", 6.5)
        c.setFillColor(_hex("#FFFFFF") if col else MUTED)
        c.drawCentredString(sx, sy - 2.4, s.label)


def page_pdf(c, p: Page, number: int, total: int, b: Book | None = None) -> None:
    """A page as in the app: words and listening on the left, In a word and From the
    research on the right, the first example's roll across the bottom."""
    b = b or BOOKS["arrangement"]
    y = draw_page_header(c, p.title, page_count_label(b.label, number, total))
    gap = 22
    col_w = (PAGE_W - 2 * MARGIN - gap) / 2
    right_x = MARGIN + col_w + gap
    color = b.colors[p.chapter]
    c.setFillColor(_hex(color))
    c.setFont("Helvetica-Bold", 7.5)
    c.drawString(MARGIN, y - 2, dict((k, t) for k, t, _ in b.chapters)[p.chapter].upper())
    c.setFont("Helvetica-Bold", 21)
    c.setFillColor(INK)
    c.drawString(MARGIN, y - 24, p.title)
    ty = _wrap(c, p.summary, MARGIN, y - 42, col_w, "Helvetica-Bold", 10.5, color=MUTED) - 3
    for para in p.body:
        ty = _wrap(c, para, MARGIN, ty, col_w, size=8.6) - 4
    if p.listen:
        c.setFont("Helvetica-Bold", 8.5)
        c.setFillColor(INK)
        c.drawString(MARGIN, ty - 3, "What to listen for")
        ty -= 15
        for item in p.listen:
            c.setFillColor(_hex("#E5484D"))
            c.circle(MARGIN + 3, ty + 3, 1.7, stroke=0, fill=1)
            ty = _wrap(c, item, MARGIN + 10, ty, col_w - 10, size=8.2) - 1
    ry = y - 2
    if p.kinds:
        c.setFont("Helvetica-Bold", 8.5)
        c.setFillColor(INK)
        c.drawString(right_x, ry - 6, "In a word")
        ry -= 19
        for name, text in p.kinds:
            c.setFont("Helvetica-Bold", 7.8)
            c.setFillColor(_hex(color))
            c.drawString(right_x, ry, name)
            ry = _wrap(c, text, right_x + 92, ry, col_w - 92, size=7.6, color=MUTED) - 3
        ry -= 6
    if p.research:
        ry = _research_box(c, "From the research", p.research, right_x, ry, col_w, size=7.4)
    if p.kind == "workshop":
        _wrap(c, "The workshop prints what you build from its own Print button.", MARGIN, min(ty, ry) - 14, 500,
              size=8.5, color=MUTED)
        return
    if not p.examples:
        return
    e = p.examples[0]
    a = find(e.arrangement)
    band = max(170.0, min(290.0, min(ty, ry) - MARGIN - 30))
    label = e.label + (f": {len(p.examples)} examples in the app" if len(p.examples) > 1 else "")
    roll_w = PAGE_W - 2 * MARGIN
    if p.kind == "stage" and a.layout:
        stage_w = 210
        if ry - 130 > MARGIN + band:
            draw_stage(c, a.layout, a, right_x, ry - 4, min(col_w, stage_w * 1.6), 112)
        else:  # no room above: the stage beside the roll
            stage_w = 250
            roll_w -= stage_w + 16
            draw_stage(c, a.layout, a, PAGE_W - MARGIN - stage_w, MARGIN + band - 16, stage_w, min(150.0, band - 40))
    if a.zoom:
        zoom_h = 26 + 14 * len(a.zoom.get("drums", [])) + 44 * len(a.zoom.get("parts", []))
        draw_roll(c, a, MARGIN, MARGIN + band, PAGE_W - 2 * MARGIN, band - 16 - zoom_h, title=label)
        draw_zoom(c, a, MARGIN + 92, MARGIN + zoom_h, PAGE_W - 2 * MARGIN - 92)
    else:
        draw_roll(c, a, MARGIN, MARGIN + band, roll_w, band - 10, title=label)
    if p.note:
        _wrap(c, p.note, MARGIN, MARGIN - 4, PAGE_W - 2 * MARGIN, "Helvetica-Oblique", 7, color=MUTED)


def contents_page(c, total: int, b: Book | None = None) -> None:
    b = b or BOOKS["arrangement"]
    data = contents(b.key)
    y = draw_page_header(c, data["title"], page_count_label(b.label, 1, total))
    c.setFont("Helvetica-Bold", 24)
    c.setFillColor(INK)
    c.drawString(MARGIN, y - 10, data["heading"])
    ty = _wrap(c, data["intro"], MARGIN, y - 32, 640, size=10, color=MUTED) - 12
    cols = len(b.chapters)
    gap = 10
    cw = (PAGE_W - 2 * MARGIN - gap * (cols - 1)) / cols
    for i, ch in enumerate(data["chapters"]):
        cx = MARGIN + i * (cw + gap)
        c.setFillColor(_hex(b.colors[ch["key"]]))
        c.roundRect(cx, ty - 4, cw, 4, 2, stroke=0, fill=1)
        py = _wrap(c, ch["title"], cx, ty - 20, cw, "Helvetica-Bold", 10.5) - 2
        py = _wrap(c, ch["blurb"], cx, py, cw, size=7.4, color=MUTED) - 6
        for pg in ch["pages"]:
            py = _wrap(c, pg["title"], cx, py, cw - 16, size=8.2) + 10.7
            c.setFont("Helvetica", 7.2)
            c.setFillColor(MUTED)
            c.drawRightString(cx + cw, py, str(pg["page"]))
            py -= 13


def write_book(path: Path, key: str) -> int:
    b = book(key)
    c = NumberedCanvas(str(path), pagesize=(PAGE_W, PAGE_H))
    c.setTitle(b.label)
    total = len(b.pages) + 1
    contents_page(c, total, b)
    for i, p in enumerate(b.pages):
        c.showPage()
        page_pdf(c, p, i + 2, total, b)
    c.save()
    return total


def write_arrangement(path: Path) -> int:
    return write_book(path, "arrangement")


def write_orchestration(path: Path) -> int:
    return write_book(path, "orchestration")


def write_spec_pdf(spec: Spec, path: Path, title: str = "") -> None:
    """What's on screen (an example or the workshop) as a one-page score roll."""
    a = resolve(spec)
    c = NumberedCanvas(str(path), pagesize=(PAGE_W, PAGE_H))
    c.setTitle(title or a.name)
    y = draw_page_header(c, title or a.name, LABEL)
    if a.layout:
        draw_stage(c, a.layout, a, PAGE_W - MARGIN - 260, y - 4, 260, 110)
    ty = _wrap(c, a.summary, MARGIN, y - 10, PAGE_W - 2 * MARGIN - 290, size=10, color=MUTED) - 6
    for line in [f"{p.name}: {en.INSTRUMENTS[p.instrument].name}" for p in a.parts]:
        ty = _wrap(c, line, MARGIN, ty, 400, size=8.5)
    problems = en.range_problems(a)
    if problems:
        ty = _wrap(c, "Out of range: " + "; ".join(problems), MARGIN, ty - 4, PAGE_W - 2 * MARGIN - 290, size=8,
                   color=_hex("#E5484D"))
    draw_roll(c, a, MARGIN, min(ty - 10, y - 130), PAGE_W - 2 * MARGIN, min(ty - 10, y - 130) - MARGIN - 10,
              title=a.name, muted=set(spec.muted))
    c.save()
