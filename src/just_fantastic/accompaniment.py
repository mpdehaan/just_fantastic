# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The accompaniment study sheet: one C major chord played in eight
accompaniment styles (block chords, arpeggio, Alberti bass, boom-chick,
stride, walking bass, ostinato, shell voicings), drawn with the same
keyboards, scale-degree colors and piano-roll lanes as the song PDFs.

    python -m just_fantastic.study accompaniment --output output/study/accompaniment.pdf

Next to the PDF, accompaniment_examples/ holds each style as a MIDI file
and (with FluidSynth, unless WAV=0) a WAV: the two bars four times, then a
held C chord.

Page 1 lists the styles with a small picture of each pattern; then a
landscape page per style: what it is, where you hear it and how to practice
it, a keyboard with the keys it uses (left hand and right hand marked), and
two bars of the pattern as a piano roll with the counting under it.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path

import mido

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.utils import simpleSplit

from just_fantastic.outputs.chord_chart import ChartEntry, _draw_keyboard, draw_chord_cell
from just_fantastic.outputs.palette import CHROMATIC, DEGREE_COLORS, INK, LIGHT_TEXT_ON, MUTED, degree_of, tint
from just_fantastic.outputs.pdf import HEADER_MARGIN, NumberedCanvas, draw_page_header, page_count_label

PAGE_W, PAGE_H = landscape(letter)
MARGIN = HEADER_MARGIN
BEATS_PER_BAR = 4
BARS = 2

GRID = colors.HexColor("#e4e4e4")
BAR_LINE = colors.HexColor("#9a9a9a")
HAND_BAND = {"R": colors.HexColor("#f6f8fc"), "L": colors.HexColor("#fbf6f1"), "P": colors.HexColor("#f5f3fb")}
HAND_INK = {"R": colors.HexColor("#3d63dd"), "L": colors.HexColor("#c2620a"), "P": colors.HexColor("#6e56cf")}
HAND_NAME = {"R": "right hand", "L": "left hand", "P": "pedals"}
HANDS = ("R", "L", "P")  # top to bottom on the roll: right hand, left hand, the organ's pedals
SWELL = colors.HexColor("#30A46C")

_NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
_BLACK = (1, 3, 6, 8, 10)

# MIDI note numbers (C4 = middle C)
G1, C2, D2, E2, G2, A2, C3, E3, G3, B3, C4, E4, G4, C5, E5 = 31, 36, 38, 40, 43, 45, 48, 52, 55, 59, 60, 64, 67, 72, 76


def note_name(p: int, octave: bool = False, spell: dict[int, str] | None = None) -> str:
    """'Eb', or 'Eb3' with the octave; ``spell`` renames pitch classes, {8: "G#"}."""
    return (spell or {}).get(p % 12, _NAMES[p % 12]) + (str(p // 12 - 1) if octave else "")


@dataclass
class Hit:
    """Notes struck together by one hand: ``start`` and ``length`` in beats
    from the start of bar 1."""
    hand: str  # "R", "L" or "P" (the organ's pedals, played with the feet)
    start: float
    length: float
    pitches: tuple[int, ...]


@dataclass
class Style:
    name: str
    summary: str  # one line, bold, under the name
    description: str
    hear: str  # where you hear it
    tips: list[str]
    hits: list[Hit]
    chord: str = "C"  # the chord symbol over each bar
    bpm: int = 90  # the tempo of the audio example
    say: list[tuple[float, str]] = field(default_factory=list)  # words to say along, at beats
    chords: list[tuple[float, str]] | None = None  # chord symbols at beats, when they change inside a bar
    swell: list[tuple[float, float]] = field(default_factory=list)  # (beat, 0..1) volume pedal, joined by lines
    program: int = 0  # General MIDI sound of the audio example (0 piano, 16 drawbar organ, 19 church organ)
    beats: int = BEATS_PER_BAR  # beats in a bar: 4, or 3 for a waltz; 12/8 is 4 beats split in 3
    split: int = 2  # each beat counted in 2 ("1 &"), 3 ("1 & a", triplets and 12/8) or 4 ("1 e & a")
    swing: bool = False  # eighths played long-short (drawn straight, played swung)
    on_organ: str = ""  # how the style changes when played on an organ
    swell_label: str = "swell pedal"  # what the swell line stands for ("filter" on a synth)
    swell_control: int = 11  # the MIDI controller it plays: 11 expression (volume), 74 brightness
    spell: dict[int, str] = field(default_factory=dict)  # pitch class -> name, e.g. {8: "G#"} instead of Ab

    def chord_marks(self) -> list[tuple[float, str]]:
        return self.chords or [(bar * self.beats, self.chord) for bar in range(BARS)]

    @property
    def length(self) -> int:
        """Beats in the two bars."""
        return self.beats * BARS

    @property
    def meter(self) -> str:
        """'4/4', '3/4', or '12/8' for four beats each split in three."""
        return f"{self.beats * 3}/8" if self.split == 3 and not self.swing else f"{self.beats}/4"

    def hands(self) -> list[str]:
        return [hand for hand in HANDS if any(h.hand == hand for h in self.hits)]


def each_bar(hand: str, pattern: list[tuple[float, float, tuple[int, ...]]], beats: int = BEATS_PER_BAR) -> list[Hit]:
    """The same (start, length, pitches) pattern in both bars."""
    return [Hit(hand, start + bar * beats, length, pitches)
            for bar in range(BARS) for start, length, pitches in pattern]


_STEPS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def n(name: str) -> int:
    """A note's MIDI number: 'C4' -> 60 (middle C), 'Bb3' -> 58, 'F#2' -> 42."""
    letter, rest = name[0], name[1:]
    shift = rest.count("#") - rest.count("b")
    return 12 * (int(rest.lstrip("#b")) + 1) + _STEPS[letter] + shift


def chord(*names: str) -> tuple[int, ...]:
    """chord("C4", "E4", "G4") -> (60, 64, 67)."""
    return tuple(n(x) for x in names)


COUNT_WORDS = {2: ["", "&"], 3: ["", "&", "a"], 4: ["", "e", "&", "a"]}


def _repeat(hand: str, pattern: list[tuple[float, float, tuple[int, ...]]], every: float = BEATS_PER_BAR,
            times: int = BARS) -> list[Hit]:
    """The same (start, length, pitches) pattern once a bar (or every ``every`` beats)."""
    return [Hit(hand, start + n * every, length, pitches)
            for n in range(times) for start, length, pitches in pattern]


def _eighths(hand: str, notes: list[int], start: float = 0) -> list[Hit]:
    return [Hit(hand, start + i / 2, 0.5, (p,)) for i, p in enumerate(notes)]


def _say_each_bar(words: list[tuple[float, str]]) -> list[tuple[float, str]]:
    return [(b + n * BEATS_PER_BAR, w) for n in range(BARS) for b, w in words]


TRIAD = (C4, E4, G4)
TRIAD_UP = (E4, G4, C5)  # the first inversion, one shape higher
MID_CHORD = (E3, G3, C4)  # the "chick" a stride left hand jumps up to

_ARPEGGIO = [C3, E3, G3, C4, E4, G4, C5, E5]

STYLES: list[Style] = [
    Style(
        "Block Chords", "Every note of the chord, pressed down together.",
        "All the notes of the chord are pressed down at the same moment, giving a solid, rhythmic "
        "punch. It is the first accompaniment most players learn and the one every other style "
        "grows out of: break the block apart in time and you get the rest of this sheet.",
        "Hymns and chorales, rock and pop piano ballads (\"Let It Be\", \"Imagine\"), and any time a "
        "singer just needs the beat and the harmony.",
        ["Keep the three right-hand fingers landing at exactly the same instant; listen for one sound, not three.",
         "Bar 2 plays the same chord one shape higher ([E] [G] [C], the first inversion): moving between "
         "shapes keeps a block-chord part from sounding stuck.",
         "Then vary the rhythm: half notes for a slow song, eighths for a driving one."],
        _repeat("L", [(0, 2, (C2, C3)), (2, 2, (C2, C3))])
        + _repeat("R", [(b, 1, TRIAD) for b in range(4)], times=1)
        + _repeat("R", [(4 + b, 1, TRIAD_UP) for b in range(4)], times=1),
        on_organ='Put the bass on the pedals ([C] on 1 and 3) and play the right hand as written, each chord held its full length: nothing sustains it for you.',
        bpm=90,
        say=_say_each_bar([(0, "BOTH"), (1, "chord"), (2, "BOTH"), (3, "chord")])),
    Style(
        "Arpeggio", "The chord's notes one after another, rising, then falling.",
        "The notes of a chord are played one after another in rising or falling order rather than "
        "all at once. Also called a broken chord. Each note rings while the next is played, so a "
        "single chord turns into a rippling, harp-like wash of sound.",
        "Romantic piano music, film scores, \"Für Elise\"'s left hand, and the opening of countless "
        "pop ballads.",
        ["Hold the sustain pedal through each bar so the notes ring together; lift it as the chord changes.",
         "The left hand plays up to [G3], then the right hand takes over at middle C: practice the hand-off "
         "slowly until you can't hear the join.",
         "Try it as triplets (three notes a beat) for a gentler, rolling feel."],
        [Hit("L" if p < C4 else "R", i / 2, 0.5, (p,)) for i, p in enumerate(_ARPEGGIO + _ARPEGGIO[::-1])],
        on_organ='There is no sustain pedal: keep the whole chord shape under the hand and hold each note down after you play it, so the notes still overlap.',
        bpm=80,
        say=[(0, "up ..."), (4, "... and down")]),
    Style(
        "Alberti Bass", "Low – high – middle – high, over and over.",
        "The left hand plays the notes of a triad in a repeating lowest-highest-middle-highest "
        "pattern ([C]–[G]–[E]–[G]), creating a smooth, flowing pulse common in Classical-era music like "
        "Mozart. The hand stays in one place: the fingers do the work, not the arm.",
        "Mozart's Piano Sonata in C (K. 545), Haydn and Clementi sonatinas, and many beginner pieces.",
        ["Fingers 5 – 1 – 3 – 1 on [C] – [G] – [E] – [G], the hand never moving.",
         "Keep it quiet and even: the right hand sings the melody on top.",
         "Say \"low high mid high\" as you play until the pattern runs by itself."],
        _repeat("L", [(i / 2, 0.5, (p,)) for i, p in enumerate([C3, G3, E3, G3] * 2)]),
        on_organ="Rare on organ, where it sounds busy: play it lightly on a soft 8' flute, or just hold the chord instead.",
        bpm=100,
        say=_say_each_bar([(0, "low"), (0.5, "high"), (1, "mid"), (1.5, "high")])),
    Style(
        "Boom-Chick", "Root, chord, fifth, chord: the alternating bass.",
        "Similar to stride, the bass alternates between the root on beat 1 and the fifth of the chord "
        "on beat 3, with the chord on beats 2 and 4. Here the right hand plays the \"chick\" so "
        "the left hand only has to rock between [C] and [G]; on its own the left hand can do both, "
        "as in stride.",
        "Country, folk, bluegrass, polka and marches (\"Oh! Susanna\", \"You Are My Sunshine\").",
        ["The bass falls from [C] down to [G], the fifth below; it doesn't climb.",
         "Make the booms full and the chicks short and lighter.",
         "In 3/4 the same idea is the waltz: boom – chick – chick."],
        _repeat("L", [(0, 1, (C3,)), (2, 1, (G2,))])
        + _repeat("R", [(1, 0.6, TRIAD), (3, 0.6, TRIAD)]),
        on_organ='The booms go on the pedals ([C], then [G]), the left hand plays the chicks, short and detached.',
        bpm=112,
        say=_say_each_bar([(0, "BOOM"), (1, "chick"), (2, "BOOM"), (3, "chick")])),
    Style(
        "Stride", "Low bass, jump up to the chord, jump back.",
        "The left hand alternates between a low single bass note or octave on beats 1 and 3 and a "
        "mid-range chord on beats 2 and 4, creating a bouncy, energetic jazz and ragtime feel. "
        "The whole accompaniment is in the left hand, leaping more than an octave every beat, "
        "which leaves the right hand free for the tune.",
        "Ragtime and Harlem stride: Scott Joplin's \"The Entertainer\", Fats Waller, James P. Johnson.",
        ["Look at the jump, not the keys: aim for the chord before you play the bass.",
         "Bar 2 drops to the fifth ([G]) on beat 3, as stride players do to keep the bass moving.",
         "Start slowly; stride is about accuracy first and speed much later."],
        _repeat("L", [(0, 1, (C2, C3)), (1, 0.6, MID_CHORD), (2, 1, (C2, C3)), (3, 0.6, MID_CHORD)], times=1)
        + _repeat("L", [(4, 1, (C2, C3)), (5, 0.6, MID_CHORD), (6, 1, (G1, G2)), (7, 0.6, MID_CHORD)], times=1),
        on_organ='Organists put the bass notes on the pedals and keep the left hand on the middle chords, so nothing has to jump.',
        bpm=104,
        say=_say_each_bar([(0, "STRIDE"), (1, "chord"), (2, "STRIDE"), (3, "chord")])),
    Style(
        "Walking Bass", "A steady stream of quarter notes, stepping.",
        "The left hand plays a steady stream of quarter-note steps that smoothly connect the root "
        "of one chord to the next, forming the backbone of swing and jazz. Beat 1 lands on the "
        "root, the notes between walk through the chord and the scale, and the last note "
        "leads into the next chord.",
        "Swing, bebop and jazz standards, boogie-woogie, and the double bass line of a jazz trio.",
        ["Here the walk stays on [C]: up [C] [D] [E] [G], back [A] [G] [E] [D], and the [D] steps back into [C] as it repeats.",
         "To walk to a new chord, make beat 4 a step above or below its root.",
         "Swing the right-hand chords on 2 and 4 and keep them short, like a drummer's hi-hat."],
        [Hit("L", b, 1, (p,)) for b, p in enumerate([C2, D2, E2, G2, A2, G2, E2, D2])]
        + _repeat("R", [(1, 0.5, TRIAD_UP), (3, 0.5, TRIAD_UP)]),
        on_organ="The organ trio's job: walk the bass legato on the pedals or in the left hand (see Organ Bass in accompaniment_organ.pdf).",
        bpm=120,
        say=_say_each_bar([(0, "root"), (1, "step"), (2, "step"), (3, "lead")])),
    Style(
        "Ostinato (Vamp)", "One short riff, repeated under the melody.",
        "A short, rhythmic chord or bass riff repeats continuously underneath a melody, widely used "
        "in pop, rock and Latin styles. Here the left hand plays octaves in the 3 + 3 + 2 rhythm "
        "(DUM – – DUM – – DUM –, counting eighths) while the right hand loops a four-note figure.",
        "Pop and rock piano intros, Latin montunos, film-score tension cues, \"Clocks\" by Coldplay.",
        ["Count eight eighths a bar and play the left hand on 1, 4 and 7: ONE two three FOUR five six SEV-en eight.",
         "Learn each hand alone until it's automatic; then put them together very slowly.",
         "Once it runs by itself, sing or hum a melody over it."],
        _repeat("L", [(0, 1.5, (C2, C3)), (1.5, 1.5, (C2, C3)), (3, 1, (C2, C3))])
        + _eighths("R", [E4, G4, C5, G4] * 4),
        on_organ='Works as written; choose a bright, percussive sound and keep the left-hand octaves short (or put the low [C] on the pedals).',
        bpm=100,
        say=_say_each_bar([(0, "DUM"), (1.5, "DUM"), (3, "DUM")])),
    Style(
        "Shell Voicings", "Just the root, 3rd and 7th: no 5th.",
        "The pianist plays only the most essential harmonic tones, typically the root, 3rd and 7th, "
        "leaving out the 5th for a clean, modern jazz sound. The 3rd says major or minor, the 7th "
        "gives the jazz color, and the root anchors it; the 5th adds nothing they need. "
        "For [C major 7] that is [C], [E] and [B].",
        "Jazz piano comping (Bill Evans, Red Garland), big-band charts, and lead sheets with "
        "7th chords.",
        ["Bar 1: root and 7th in the left hand ([C] – [B]), the 3rd ([E]) on top in the right.",
         "Bar 2: root and 3rd in the left hand ([C] – [E]), the 7th ([B]) in the right.",
         "For [=C7] play [=Bb] instead of [=B]; for [=Cm7], [=Eb] and [=Bb]. The hands barely move from chord to chord."],
        [Hit("L", 0, 4, (C3, B3)), Hit("R", 0, 4, (E4,)), Hit("L", 4, 4, (C3, E3)), Hit("R", 4, 4, (B3,))],
        chord="Cmaj7",
        on_organ='The left hand plays the shells on the lower manual, the pedals take the root, and the right hand is free for the tune.',
        bpm=76,
        say=[(0, "root + 7th, 3rd on top"), (4, "root + 3rd, 7th on top")]),
]


# ---------------------------------------------------------------- drawing

def _degree_color(p: int) -> colors.Color:
    d = degree_of(p % 12, "C", "major")
    return DEGREE_COLORS[d] if d else CHROMATIC


def _dark_text(p: int) -> bool:
    return degree_of(p % 12, "C", "major") in LIGHT_TEXT_ON


def _degree_label(p: int) -> str:
    return str(degree_of(p % 12, "C", "major") or "")


def lanes_of(style: Style) -> list[tuple[str, int]]:
    """(hand, pitch) rows of the roll, top to bottom: the right hand, the
    left hand, then the pedals, each from high to low."""
    used = {(h.hand, p) for h in style.hits for p in h.pitches}
    return sorted(used, key=lambda lane: (HANDS.index(lane[0]), -lane[1]))


def _wrap(c, text: str, x: float, y: float, width: float, font: str = "Helvetica", size: float = 9.5,
          leading: float | None = None, color=INK) -> float:
    """Draw ``text`` wrapped to ``width``; returns the y below it."""
    leading = leading or size * 1.32
    c.setFont(font, size)
    c.setFillColor(color)
    for line in simpleSplit(text, font, size, width):
        c.drawString(x, y, line)
        y -= leading
    return y


def draw_roll(c, style: Style, x: float, top: float, width: float, height: float, detail: bool = True) -> None:
    """Two bars of the pattern: a lane per (hand, pitch), time across. With
    ``detail`` the lanes are named, the hands labelled, the chord written
    over each bar and the counting (and words to say) under the grid."""
    lanes = lanes_of(style)
    label_w = 64 if detail else 0
    swell_h = 26 if detail and style.swell else 0
    top_h = (16 if detail else 0) + swell_h
    under_h = 30 if detail else 0
    total = style.length
    x0, x1 = x + label_w, x + width
    beat_w = (x1 - x0) / total
    lane_h = min((height - top_h - under_h) / len(lanes), 22 if detail else 9)
    roll_top = top - top_h
    roll_bottom = roll_top - lane_h * len(lanes)

    def bx(beat: float) -> float:
        return x0 + beat * beat_w

    def ly(i: int) -> float:  # bottom of lane i (0 = top lane)
        return roll_top - (i + 1) * lane_h

    # hand bands and lane labels
    for i, (hand, p) in enumerate(lanes):
        c.setFillColor(HAND_BAND[hand])
        c.rect(x0, ly(i), x1 - x0, lane_h, stroke=0, fill=1)
        if detail:
            c.setFont("Helvetica-Bold" if p % 12 == 0 else "Helvetica", 8)
            c.setFillColor(INK if p % 12 == 0 else MUTED)
            c.drawRightString(x0 - 14, ly(i) + lane_h / 2 - 3, note_name(p, octave=True, spell=style.spell))
            c.setFillColor(_degree_color(p))
            c.setFont("Helvetica-Bold", 7.5)
            c.drawRightString(x0 - 4, ly(i) + lane_h / 2 - 2.6, _degree_label(p))
    c.setStrokeColor(GRID)
    c.setLineWidth(0.4)
    for i in range(len(lanes) + 1):
        c.line(x0, roll_top - i * lane_h, x1, roll_top - i * lane_h)
    # the lines between the hands, and their names down the left
    groups = []  # (hand, first lane, last lane + 1)
    for i, (hand, _) in enumerate(lanes):
        if groups and groups[-1][0] == hand:
            groups[-1][2] = i + 1
        else:
            groups.append([hand, i, i + 1])
    if detail:
        for hand, first, last in groups:
            ytop, ybot = roll_top - first * lane_h, roll_top - last * lane_h
            c.setStrokeColor(HAND_INK[hand])
            c.setLineWidth(1.4)
            c.line(x + 6, ybot + 2, x + 6, ytop - 2)
            c.saveState()
            c.translate(x + 2, (ytop + ybot) / 2)
            c.rotate(90)
            c.setFillColor(HAND_INK[hand])
            c.setFont("Helvetica-Bold", 7)
            short = "PED" if hand == "P" else hand + "H"
            text = HAND_NAME[hand].upper() if last - first > 1 else short
            c.drawCentredString(0, 0, text)
            c.restoreState()
    for _, first, _ in groups[1:]:
        c.setStrokeColor(INK)
        c.setLineWidth(1.0)
        c.line(x0, roll_top - first * lane_h, x1, roll_top - first * lane_h)

    # beats and bars
    for b in range(total + 1):
        for k in range(1, style.split if detail and b < total else 1):  # dotted lines between the beats
            c.setStrokeColor(GRID)
            c.setLineWidth(0.3)
            c.setDash(1, 2)
            c.line(bx(b + k / style.split), roll_bottom, bx(b + k / style.split), roll_top)
            c.setDash()
        bar = b % style.beats == 0
        c.setStrokeColor(BAR_LINE if bar else GRID)
        c.setLineWidth(1.0 if bar else 0.5)
        c.line(bx(b), roll_bottom, bx(b), roll_top)

    # notes
    radius = min(3, lane_h / 3)
    for h in style.hits:
        for p in h.pitches:
            i = lanes.index((h.hand, p))
            nx, nw = bx(h.start) + 0.8, h.length * beat_w - 1.6
            c.setFillColor(_degree_color(p))
            c.roundRect(nx, ly(i) + 1, nw, lane_h - 2, radius, stroke=0, fill=1)
            if detail and nw > 12:
                c.setFillColor(INK if _dark_text(p) else colors.white)
                size = min(lane_h - 6, 9)
                c.setFont("Helvetica-Bold", size)
                c.drawString(nx + 3.5, ly(i) + lane_h / 2 - size * 0.35, note_name(p, spell=style.spell))

    if not detail:
        return
    # over the grid: bar numbers and the chords
    for bar in range(BARS):
        c.setFont("Helvetica", 7)
        c.setFillColor(MUTED)
        c.drawString(bx(bar * style.beats) + 2, roll_top + 4, f"bar {bar + 1}")
    for beat, name in style.chord_marks():
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(INK)
        c.drawString(bx(beat) + (34 if beat % style.beats == 0 else 3), roll_top + 4, name)
    meter = style.meter + (", swing the eighths: long-short" if style.swing else "")
    c.setFont("Helvetica", 7.5)
    c.setFillColor(MUTED)
    c.drawRightString(x1, roll_top + 4, meter)
    if style.swell:  # the volume pedal as a line over the bars
        base, h = roll_top + 18, swell_h - 6
        c.setFont("Helvetica", 7)
        c.setFillColor(SWELL)
        c.drawRightString(x0 - 4, base + 2, style.swell_label)
        c.setStrokeColor(GRID)
        c.setLineWidth(0.4)
        c.line(x0, base, x1, base)
        path = c.beginPath()
        path.moveTo(bx(style.swell[0][0]), base)
        for beat, level in style.swell:
            path.lineTo(bx(beat), base + level * h)
        path.lineTo(bx(style.swell[-1][0]), base)
        path.close()
        c.setFillColor(tint(SWELL, 0.75))
        c.drawPath(path, stroke=0, fill=1)
        c.setStrokeColor(SWELL)
        c.setLineWidth(1.2)
        for (b1, l1), (b2, l2) in zip(style.swell, style.swell[1:]):
            c.line(bx(b1), base + l1 * h, bx(b2), base + l2 * h)
    # under it: counting, then the words to say
    count_y = roll_bottom - 11
    for b in range(total):
        c.setFont("Helvetica-Bold", 8)
        c.setFillColor(INK)
        c.drawString(bx(b) + 3, count_y, str(b % style.beats + 1))
        c.setFont("Helvetica", 7.5)
        c.setFillColor(MUTED)
        for k, word in enumerate(COUNT_WORDS[style.split][1:], start=1):
            c.drawString(bx(b + k / style.split) + (3 if style.split < 4 else 1.5), count_y, word)
    c.setFont("Helvetica", 7)
    c.setFillColor(MUTED)
    c.drawRightString(x0 - 4, count_y, "count")
    if style.say:
        c.drawRightString(x0 - 4, count_y - 13, "say")
        c.setFont("Helvetica-BoldOblique", 8.5)
        c.setFillColor(HAND_INK["R"])
        for beat, word in style.say:
            if word:
                c.drawString(bx(beat) + 3, count_y - 13, word)


def draw_keys_used(c, style: Style, x: float, top: float, width: float, kb_h: float = 62) -> float:
    """A keyboard with every key the pattern uses, in its scale-degree color,
    and a bracket under the keys of each hand. Returns the height used."""
    used = {(h.hand, p) for h in style.hits for p in h.pitches}
    pitches = sorted({p for _, p in used})
    lo, hi = (pitches[0] // 12) * 12, (pitches[-1] // 12) * 12 + 11
    pressed = {p: _degree_color(p) for p in pitches}
    labels = {p: f"{note_name(p, spell=style.spell)}\n{_degree_label(p)}" for p in pitches}
    dark = {p for p in pitches if _dark_text(p)}
    c.setFont("Helvetica-Bold", 10)
    c.setFillColor(INK)
    c.drawString(x, top - 10, "The keys it uses")
    c.setFont("Helvetica", 8)
    c.setFillColor(MUTED)
    c.drawString(x + c.stringWidth("The keys it uses", "Helvetica-Bold", 10) + 8, top - 10,
                 "colors and numbers: the note's place in the C major scale (1 = C, the root)")
    kb_top = top - 18
    _draw_keyboard(c, x, kb_top - kb_h, width, kb_h, lo, hi, pressed, labels=labels, dark_text=dark,
                   label_size=7.5)
    whites = [p for p in range(lo, hi + 1) if p % 12 not in _BLACK]
    ww = width / len(whites)

    def kx(p: int) -> float:  # the center of key p
        return x + (whites.index(p - 1) + 1) * ww if p % 12 in _BLACK else x + (whites.index(p) + 0.5) * ww

    y0 = kb_top - kb_h - 20
    spans = sorted(((min(p for h, p in used if h == hand), hand) for hand in {h for h, _ in used}))
    row_ends: list[float] = []  # where each row of brackets ends, so overlapping ones go a row lower
    lowest = y0
    for _, hand in spans:
        ps = sorted(p for h, p in used if h == hand)
        a, b = kx(ps[0]) - ww * 0.4, kx(ps[-1]) + ww * 0.4
        row = next((r for r, end in enumerate(row_ends) if a > end + 2), len(row_ends))
        if row == len(row_ends):
            row_ends.append(b)
        row_ends[row] = b
        y = y0 - 18 * row
        lowest = min(lowest, y)
        c.setStrokeColor(HAND_INK[hand])
        c.setLineWidth(1.4)
        c.line(a, y, b, y)
        c.line(a, y, a, y + 4)
        c.line(b, y, b, y + 4)
        c.setFont("Helvetica-Bold", 7.5)
        c.setFillColor(HAND_INK[hand])
        c.drawCentredString((a + b) / 2, y - 10, HAND_NAME[hand])
    return top - (lowest - 14)


def style_page(c, style: Style, page: int, total: int, label: str = "Accompaniment") -> None:
    y = draw_page_header(c, style.name, page_count_label(label, page, total))
    content_w = PAGE_W - 2 * MARGIN
    text_w = 300
    gap = 30
    # left: what it is (a long name in smaller type, to stay in its column)
    size = 22
    while size > 14 and c.stringWidth(style.name, "Helvetica-Bold", size) > text_w + 10:
        size -= 1
    c.setFont("Helvetica-Bold", size)
    c.setFillColor(INK)
    c.drawString(MARGIN, y - 8, style.name)
    ty = _wrap(c, plain(style.summary), MARGIN, y - 28, text_w, "Helvetica-Bold", 11, color=MUTED)
    ty = _wrap(c, plain(style.description), MARGIN, ty - 6, text_w, size=9.5)
    c.setFont("Helvetica-Bold", 9)
    c.setFillColor(INK)
    c.drawString(MARGIN, ty - 8, "Where you hear it")
    ty = _wrap(c, style.hear, MARGIN, ty - 20, text_w, size=8.5, color=MUTED)
    # right: the keys, then how to practice
    kx = MARGIN + text_w + gap
    kw = content_w - text_w - gap
    used = draw_keys_used(c, style, kx, y - 4, kw)
    c.setFont("Helvetica-Bold", 9)
    c.setFillColor(INK)
    py = y - 4 - used - 12
    c.drawString(kx, py, "Practice it")
    py -= 13
    for tip in style.tips:
        c.setFillColor(HAND_INK["R"])
        c.circle(kx + 3, py + 3, 1.8, stroke=0, fill=1)
        py = _wrap(c, plain(tip), kx + 10, py, kw - 10, size=8.5) - 3
    if style.on_organ:
        c.setFont("Helvetica-Bold", 8.5)
        c.setFillColor(HAND_INK["P"])
        c.drawString(kx, py - 4, "On organ")
        py = _wrap(c, plain(style.on_organ), kx + c.stringWidth("On organ", "Helvetica-Bold", 8.5) + 6, py - 4,
                   kw - 50, size=8.5) - 3
    # bottom: the pattern
    roll_top = min(ty, py) - 14
    c.setFont("Helvetica-Bold", 10)
    c.setFillColor(INK)
    c.drawString(MARGIN, roll_top, "Two bars of it")
    c.setFont("Helvetica", 8)
    c.setFillColor(MUTED)
    c.drawString(MARGIN + c.stringWidth("Two bars of it", "Helvetica-Bold", 10) + 8, roll_top,
                 "time runs left to right, one lane per key; dotted lines are the \"&\"s between beats")
    draw_roll(c, style, MARGIN, roll_top - 8, content_w, roll_top - 8 - MARGIN - 4)


@dataclass
class Sheet:
    """One accompaniment PDF: its styles and the words on its first page."""
    title: str  # the PDF's title and the first page's header
    label: str  # "Accompaniment (3 of 9)"
    heading: str  # big, on the first page
    intro: str
    styles: list[Style]
    examples: str  # the folder for the audio, next to the PDF
    extra_pages: list = field(default_factory=list)  # functions (c, page, total) drawn after the first page


def legend(c, x: float, y: float, hands=("R", "L")) -> None:
    """The color key: the chord's degrees, then the hands."""
    for d, word in ((1, "root (C)"), (3, "3rd (E)"), (5, "5th (G)"), (7, "7th (B)")):
        c.setFillColor(DEGREE_COLORS[d])
        c.roundRect(x, y - 1, 16, 9, 2, stroke=0, fill=1)
        c.setFillColor(INK if d in LIGHT_TEXT_ON else colors.white)
        c.setFont("Helvetica-Bold", 7)
        c.drawCentredString(x + 8, y + 1, str(d))
        c.setFillColor(INK)
        c.setFont("Helvetica", 8)
        c.drawString(x + 20, y, word)
        x += 20 + c.stringWidth(word, "Helvetica", 8) + 14
    for hand in hands:
        c.setFillColor(HAND_BAND[hand])
        c.setStrokeColor(HAND_INK[hand])
        c.setLineWidth(0.8)
        c.rect(x, y - 1, 16, 9, stroke=1, fill=1)
        c.setFillColor(HAND_INK[hand])
        c.setFont("Helvetica-Bold", 8)
        c.drawString(x + 20, y, HAND_NAME[hand])
        x += 20 + c.stringWidth(HAND_NAME[hand], "Helvetica-Bold", 8) + 14


def overview_page(c, sheet: Sheet, total: int) -> None:
    y = draw_page_header(c, sheet.title, page_count_label(sheet.label, 1, total))
    c.setFont("Helvetica-Bold", 22)
    c.setFillColor(INK)
    c.drawString(MARGIN, y - 8, plain(sheet.heading))
    _wrap(c, plain(sheet.intro), MARGIN, y - 28, 420, size=10, color=MUTED)
    # the chord itself, top right
    cw = 230
    entry = ChartEntry("C", "I", "C major", list(TRIAD), ["C", "E", "G"], label="C", roman_label="I")
    draw_chord_cell(c, entry, PAGE_W - MARGIN - cw, y - 4, cw, 48, 71, keyboard_h=52,
                    pressed={p: _degree_color(p) for p in TRIAD})
    ly = y - 100
    legend(c, MARGIN, ly, [hand for hand in HANDS if any(hand in s.hands() for s in sheet.styles)])
    # a card per style: two columns with the picture beside the words, or
    # three with it underneath when there are many
    first = 2 + len(sheet.extra_pages)
    cols = 2 if len(sheet.styles) <= 8 else 3
    gap = 24 if cols == 2 else 14
    card_w = (PAGE_W - 2 * MARGIN - gap * (cols - 1)) / cols
    grid_top = ly - 20
    rows = (len(sheet.styles) + cols - 1) // cols
    card_h = (grid_top - MARGIN) / rows
    text_w = 148 if cols == 2 else card_w - 20
    for n, style in enumerate(sheet.styles):
        row, col = divmod(n, cols)
        cx, cy = MARGIN + col * (card_w + gap), grid_top - row * card_h
        c.setStrokeColor(GRID)
        c.setLineWidth(0.6)
        c.roundRect(cx, cy - card_h + 8, card_w, card_h - 8, 6, stroke=1, fill=0)
        size = 12 if cols == 2 else 10.5
        while size > 7 and c.stringWidth(style.name, "Helvetica-Bold", size) > text_w - 40:
            size -= 0.5  # leave room for "page N"
        c.setFont("Helvetica-Bold", size)
        c.setFillColor(INK)
        c.drawString(cx + 10, cy - 20, style.name)
        c.setFont("Helvetica", 8)
        c.setFillColor(MUTED)
        c.drawRightString(cx + 10 + text_w, cy - 20, f"page {first + n}")
        if cols == 2:
            _wrap(c, plain(style.summary), cx + 10, cy - 34, text_w, size=8.5, color=MUTED)
            draw_roll(c, style, cx + 168, cy - 14, card_w - 178, card_h - 30, detail=False)
        else:
            below = _wrap(c, plain(style.summary), cx + 10, cy - 31, text_w, size=7.5, color=MUTED)
            roll_top = below + 4
            draw_roll(c, style, cx + 10, roll_top, card_w - 20, roll_top - (cy - card_h + 16), detail=False)


# ---------------------------------------------------------------- other chords

# Every style is written over C (C major, or C minor, C7, Cmaj7 ... where it says
# so). fit_to_chord moves a style to any of the 12 roots, major or minor, by one
# rule used everywhere (the accompaniment pages and songs played in a style):
#   - every note moves by the root's interval, to the nearer octave (at most a
#     tritone up or down, so the register stays where the style put it);
#   - for the other quality, the notes that make major and minor differ move a
#     half step: going to minor the 3rd, 6th and 7th above the root are lowered
#     (over C: E, A, B become Eb, Ab, Bb), going to major they are raised back;
#     passing tones and sevenths follow the same rule, so the pattern stays whole;
#   - chord symbols are rebuilt from their notes under the same rule (C -> Cm,
#     F/C -> Fm/C, G7/C -> Gm7/C, Cmaj7 -> Cm7), spelled in the new key.

ROOTS = ["C", "Db", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]  # major roots as written
MINOR_ROOTS = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "G#", "A", "Bb", "B"]  # minor roots as written
_SHARPS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
_FLATS = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
_FLAT_MAJOR = {1, 3, 5, 8, 10}  # Db Eb F Ab Bb
_FLAT_MINOR = {0, 2, 3, 5, 7, 10}  # Cm Dm Ebm Fm Gm Bbm
_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
_SUFFIXES = {  # chord symbol suffix -> intervals above the root
    "": (0, 4, 7), "m": (0, 3, 7), "dim": (0, 3, 6), "°": (0, 3, 6), "+": (0, 4, 8), "aug": (0, 4, 8),
    "7": (0, 4, 7, 10), "maj7": (0, 4, 7, 11), "m7": (0, 3, 7, 10), "m(maj7)": (0, 3, 7, 11), "6": (0, 4, 7, 9),
    "m6": (0, 3, 7, 9), "9": (0, 4, 7, 10, 2), "maj9": (0, 4, 7, 11, 2), "m9": (0, 3, 7, 10, 2),
    "6/9": (0, 4, 7, 9, 2), "m6/9": (0, 3, 7, 9, 2), "sus4": (0, 5, 7), "sus2": (0, 2, 7), "dim7": (0, 3, 6, 9),
    "m7b5": (0, 3, 6, 10), "7sus4": (0, 5, 7, 10), "add9": (0, 4, 7, 2), "madd9": (0, 3, 7, 2),
}
_BY_SET = {}
for _suffix, _ints in _SUFFIXES.items():  # the first spelling of each set is the one written
    _BY_SET.setdefault(frozenset(_ints), _suffix)


def parse_chord_name(name: str) -> tuple[int, str]:
    """'Dm' -> (2, 'minor'), 'Bb' -> (10, 'major'), 'F#m' -> (6, 'minor')."""
    m = re.match(r"^([A-G])([#b]?)(m?)$", name.strip())
    if not m:
        raise ValueError(f"not a chord: {name!r} (a root C to B, then m for minor)")
    pc = (_PC[m.group(1)] + {"#": 1, "b": -1, "": 0}[m.group(2)]) % 12
    return pc, ("minor" if m.group(3) else "major")


def chord_display(pc: int, quality: str) -> dict:
    """How a chord is written and named: {'symbol': 'Dm', 'name': 'D minor', 'tones': {...}}."""
    root = (MINOR_ROOTS if quality == "minor" else ROOTS)[pc % 12]
    names = _key_names(pc, quality)
    third = 3 if quality == "minor" else 4
    seventh = 10 if quality == "minor" else 11
    base = (60 if pc % 12 < 5 else 48) + pc % 12
    return {"symbol": root + ("m" if quality == "minor" else ""), "name": f"{root} {quality}", "root": root,
            "quality": quality, "tones": {"1": names[pc % 12], "3": names[(pc + third) % 12],
                                          "5": names[(pc + 7) % 12], "7": names[(pc + seventh) % 12]},
            "pitches": [base, base + third, base + 7]}  # root position, within C3..B4


def _key_names(pc: int, quality: str) -> list[str]:
    flats = pc % 12 in (_FLAT_MINOR if quality == "minor" else _FLAT_MAJOR)
    return list(_FLATS if flats else _SHARPS)


def home_quality(style: Style) -> str:
    """The quality of the chord a style is written over: minor for Cm, Cm7 ..."""
    first = style.chord_marks()[0][1] if style.chord_marks() else style.chord
    return "minor" if re.match(r"^Cm(?!aj)", first) else "major"


def _mode_shift(pc_over_c: int, home: str, quality: str) -> int:
    """How far a note over C moves for the quality change (0 or a half step)."""
    if home == "major" and quality == "minor" and pc_over_c in (4, 9, 11):
        return -1
    if home == "minor" and quality == "major" and pc_over_c in (3, 8, 10):
        return 1
    return 0


def _root_shift(pc: int) -> int:
    """The interval from C to the root, as the nearer move (-5 .. +6 semitones)."""
    pc %= 12
    return pc - 12 if pc > 6 else pc


def fit_pitch(p: int, pc: int, quality: str, home: str = "major") -> int:
    """One note of a style over C, moved to the chord ``pc`` ``quality``."""
    return p + _mode_shift(p % 12, home, quality) + _root_shift(pc)


def fit_symbol(symbol: str, pc: int, quality: str, home: str = "major") -> str:
    """A chord symbol of a style over C, rewritten for the chord ``pc`` ``quality``."""
    m = re.match(r"^([A-G][#b]?)(.*?)(?:/([A-G][#b]?))?$", symbol.strip())
    if not m:
        return symbol
    names = _key_names(pc, quality)
    shift = _root_shift(pc)

    def note_pc(text: str) -> int:
        return (_PC[text[0]] + text[1:].count("#") - text[1:].count("b")) % 12

    def move(n: int) -> int:
        return (n + _mode_shift(n, home, quality) + shift) % 12

    root = note_pc(m.group(1))
    suffix = m.group(2)
    if suffix in _SUFFIXES:
        moved = {(root + i + _mode_shift((root + i) % 12, home, quality)) % 12 for i in _SUFFIXES[suffix]}
        new_root = (root + _mode_shift(root, home, quality)) % 12
        ints = frozenset((n - new_root) % 12 for n in moved)
        suffix = _BY_SET.get(ints, _triad_suffix(ints))
        out = names[(new_root + shift) % 12] + suffix
    else:  # a symbol with words in it ("C (fourths)"): its root moves, the words stay
        out = names[move(root)] + suffix
    if m.group(3):
        out += "/" + names[move(note_pc(m.group(3)))]
    return out


def _triad_suffix(ints: frozenset) -> str:
    third = "m" if 3 in ints and 4 not in ints else ""
    if 6 in ints and 7 not in ints:
        return "dim"
    if 8 in ints and 7 not in ints:
        return "+"
    if 10 in ints:
        return third + "7"
    if 11 in ints:
        return "m(maj7)" if third else "maj7"
    return third


# The words of a style mark each note or chord of its example in brackets:
# "[C]–[G]–[E]–[G]", "[G7]", "[C3]" (a note at an octave, 2 to 5), "[C major 7]". fit_text moves each one to
# the chosen chord by the same rule as the notes; plain drops the brackets (the
# PDFs, always in C). "[=Eb]" only moves with the root, for words about the other
# quality ("on a minor chord ...", "the flat 3rd crushed into the 3rd").

_MARKED = re.compile(r"\[([^\[\]]+)\]")
_SAID = {"": "major", "m": "minor", "maj7": "major 7", "m7": "minor 7"}  # a chord written out in words


def plain(text: str) -> str:
    """The text as written, over C, without its brackets."""
    return _MARKED.sub(lambda m: m.group(1).lstrip("="), text)


def fit_text(text: str, pc: int, quality: str, home: str = "major") -> str:
    """A style's words, each bracketed note or chord moved from C to the chord
    ``pc`` ``quality`` (the brackets dropped)."""
    if pc % 12 == 0 and quality == home:
        return plain(text)

    def one(m: re.Match) -> str:
        token, q = m.group(1), quality
        if token.startswith("="):  # moves with the root only, keeping the quality it was written for
            token, q = token[1:], home
        note = re.fullmatch(r"([A-G][#b]?)([2-5]?)", token)  # an octave 2-5: a note; 6, 7, 9: a chord
        if note:
            letter, octave = note.groups()
            moved = fit_pitch(n(letter + (octave or "4")), pc, q, home)
            return _key_names(pc, q)[moved % 12] + (str(moved // 12 - 1) if octave else "")
        said = re.fullmatch(r"([A-G][#b]?) (major|minor)( 7)?", token)
        if said:
            suffix = {("major", ""): "", ("minor", ""): "m", ("major", " 7"): "maj7",
                      ("minor", " 7"): "m7"}[(said.group(2), said.group(3) or "")]
            moved = re.match(r"^([A-G][#b]?)(.*)$", fit_symbol(said.group(1) + suffix, pc, q, home))
            return f"{moved.group(1)} {_SAID.get(moved.group(2), moved.group(2))}"
        return fit_symbol(token, pc, q, home)
    return _MARKED.sub(one, text)


def fit_to_chord(style: Style, pc: int, quality: str) -> Style:
    """The style moved from its chord over C to the chord ``pc`` (0-11) ``quality``
    ("major" or "minor"), by the rule above: its notes, chord symbols, spelling
    and the notes and chords its words name."""
    from dataclasses import replace
    home = home_quality(style)

    def words(text: str) -> str:
        return fit_text(text, pc, quality, home)
    said = dict(summary=words(style.summary), description=words(style.description),
                tips=[words(t) for t in style.tips], on_organ=words(style.on_organ))
    if pc % 12 == 0 and quality == home:
        return replace(style, **said)
    hits = [Hit(h.hand, h.start, h.length, tuple(fit_pitch(p, pc, quality, home) for p in h.pitches)) for h in style.hits]
    marks = [(beat, fit_symbol(name, pc, quality, home)) for beat, name in style.chord_marks()]
    names = _key_names(pc, quality)
    return replace(style, hits=hits, chords=marks, chord=marks[0][1] if marks else style.chord,
                   spell={i: names[i] for i in range(12)}, **said)


# ---- a song played in a style

def accompany_song(song, style: Style | None) -> list[tuple[float, float, int, int, int]]:
    """The chords of ``song`` played in ``style`` (None: block chords on every beat):
    (start beat, length in beats, pitch, velocity, index of the song's chord), the
    chords taken in order of their start, as the song page numbers them.

    Each chord's own root and quality (the triad: minor when its third is minor)
    fits the style's pattern; the pattern keeps its place in the bar across chord
    changes (it runs from the start of the song and every chord picks it up where
    it is, so the rhythm never stumbles), and each note is cut at its chord's end.
    Swing, if the style swings, is applied as in the style's own audio."""
    chords = sorted(song.chords, key=lambda c: c.start)
    out = []
    fitted: dict[tuple[int, str], Style] = {}
    for i, c in enumerate(chords):
        start, end = c.start, c.start + c.duration
        if style is None:  # block chords: the chord as written, on every beat
            t = start
            while t < end - 1e-6:
                for p in c.pitches:
                    out.append((t, min(1.0, end - t) * 0.95, p, 60, i))
                t = float(int(t + 1e-6) + 1)
            continue
        pcs = c.triad_pcs or sorted({p % 12 for p in c.pitches})
        root = pcs[0] if pcs else 0
        quality = "minor" if len(pcs) > 1 and (pcs[1] - pcs[0]) % 12 == 3 else "major"
        key = (root, quality)
        if key not in fitted:
            fitted[key] = fit_to_chord(style, root, quality)
        pattern = fitted[key]
        cycle = pattern.length
        for h in pattern.hits:
            k = int((start - h.start) // cycle)
            t = k * cycle + h.start
            while t < end - 1e-6:
                if t >= start - 1e-6:
                    length = min(h.length, end - t)
                    strong = abs(h.start - round(h.start)) < 1e-6 and round(h.start) % 2 == 0
                    velocity = (58 if h.hand == "R" else 54) + (8 if strong else 0)  # under the melody
                    for p in h.pitches:
                        out.append((t, length, p, velocity, i))
                t += cycle
    if style is not None and style.swing:
        def swung(t: float) -> float:
            b = int(t // 1)
            f = t - b
            return b + (f * 4 / 3 if f <= 0.5 else 2 / 3 + (f - 0.5) * 2 / 3)
        out = [(swung(t), swung(t + length) - swung(t), p, v, i) for t, length, p, v, i in out]
    return sorted(out)


def find_style(key: str) -> Style:
    """A style by '<sheet>:<slug>' (the sheet as the app names it: basics, organ,
    blues-and-boogie ...; the slug as in its address)."""
    sheet_name, _, wanted = key.partition(":")
    for name in available_sheets():
        if (name.replace("_", "-") if name else "basics") == sheet_name:
            for style in load_sheet(name).styles:
                if slug(style).replace("_", "-") == wanted:
                    return style
    raise ValueError(f"no accompaniment style {key!r}")


# ---------------------------------------------------------------- audio

TICKS = 480
REPEATS = 4  # times through the two bars
ENDING = ((C2, C3), TRIAD)  # the held chord at the end: left hand, right hand
CHANNELS = {"R": (0, "Right hand"), "L": (1, "Left hand"), "P": (2, "Pedals")}


def slug(style: Style) -> str:
    """'Ostinato (Vamp)' -> 'ostinato_vamp'."""
    return re.sub(r"[^a-z0-9]+", "_", style.name.lower()).strip("_")


def style_midi(style: Style) -> mido.MidiFile:
    """The two bars ``REPEATS`` times, then a held C chord, in the style's
    sound: a track per hand (the left hand a little softer, the bass notes on
    the beat a little stronger), the swell pedal as expression (CC 11)."""
    mid = mido.MidiFile(type=1, ticks_per_beat=TICKS)
    length = style.length
    numerator, denominator = (style.beats * 3, 8) if style.meter.endswith("/8") else (style.beats, 4)
    tracks = {}
    hands = style.hands()
    for hand in hands:
        channel, name = CHANNELS[hand]
        events = [(0, 0, mido.MetaMessage("track_name", name=name)),
                  (0, 1, mido.Message("program_change", channel=channel, program=style.program))]
        if hand == hands[0]:
            events += [(0, 0, mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(style.bpm))),
                       (0, 0, mido.MetaMessage("time_signature", numerator=numerator, denominator=denominator)),
                       (0, 0, mido.MetaMessage("key_signature", key="C"))]
        tracks[hand] = (channel, events)

    def swung(t: float) -> float:
        """With swing, the second eighth of each beat comes two thirds of the way through it."""
        if not style.swing:
            return t
        b, f = divmod(t, 1)
        return b + (f * 4 / 3 if f <= 0.5 else 2 / 3 + (f - 0.5) * 2 / 3)

    def add(hand: str, start: float, beats: float, pitches, velocity: int) -> None:
        channel, events = tracks[hand]
        on, off = round(swung(start) * TICKS), round(swung(start + beats) * TICKS) - 10
        for p in pitches:
            events.append((on, 3, mido.Message("note_on", channel=channel, note=p, velocity=velocity)))
            events.append((max(off, on + 1), 2, mido.Message("note_off", channel=channel, note=p, velocity=0)))

    for n in range(REPEATS):
        for h in style.hits:
            on_beat = h.start == int(h.start)
            velocity = (72 if h.hand == "R" else 64) + (8 if on_beat and h.start % 2 == 0 else 0)
            add(h.hand, n * length + h.start, h.length, h.pitches, velocity)
        for (b1, l1), (b2, l2) in zip(style.swell, style.swell[1:]):  # the swell pedal, every sixteenth
            steps = max(1, round((b2 - b1) * 4))
            for k in range(steps):
                level = l1 + (l2 - l1) * k / steps
                for hand in hands:
                    channel, events = tracks[hand]
                    events.append((round((n * length + b1 + (b2 - b1) * k / steps) * TICKS), 1,
                                   mido.Message("control_change", channel=channel, control=style.swell_control,
                                                value=round(40 + 87 * level))))
    end = REPEATS * length
    for hand in hands:
        channel, events = tracks[hand]
        events.append((round(end * TICKS), 1, mido.Message("control_change", channel=channel, control=11, value=110)))
    add(hands[-1], end, style.beats, ENDING[0], 70)  # the bass in the lowest part
    add(hands[0], end, style.beats, ENDING[1], 70)
    for hand in hands:
        track = mido.MidiTrack()
        now = 0
        for tick, _, msg in sorted(tracks[hand][1], key=lambda e: (e[0], e[1])):
            track.append(msg.copy(time=tick - now))
            now = tick
        track.append(mido.MetaMessage("end_of_track", time=TICKS))
        mid.tracks.append(track)
    return mid


def write_examples(styles: list[Style], folder: Path, wav: bool = True) -> list[Path]:
    """Each style as NN_<name>.mid (and .wav when ``wav`` and FluidSynth can
    run) in ``folder``. Returns the files written."""
    from just_fantastic.outputs.wav import missing_requirement, render_midi
    folder.mkdir(parents=True, exist_ok=True)
    problem = missing_requirement() if wav else None
    if problem:
        print(f"no WAV examples: {problem}")
    written = []
    for n, style in enumerate(styles, start=1):
        midi = folder / f"{n:02d}_{slug(style)}.mid"
        style_midi(style).save(str(midi))
        written.append(midi)
        if wav and not problem:
            render_midi(midi, midi.with_suffix(".wav"))
            written.append(midi.with_suffix(".wav"))
    for old in [*folder.glob("*.mid"), *folder.glob("*.wav")]:  # examples of styles since renamed or removed
        if old not in written and not (old.suffix == ".wav" and not wav):
            old.unlink()
    return written


def wav_wanted() -> bool:
    return os.environ.get("WAV", "").strip().lower() not in ("0", "no", "false")


def write_sheet(sheet: Sheet, path: Path) -> int:
    """The first page listing the styles, any extra pages, then a landscape
    page per style; the audio examples go in ``sheet.examples`` next to it."""
    c = NumberedCanvas(str(path), pagesize=(PAGE_W, PAGE_H))
    c.setTitle(sheet.title)
    total = 1 + len(sheet.extra_pages) + len(sheet.styles)
    overview_page(c, sheet, total)
    page = 1
    for draw in sheet.extra_pages:
        c.showPage()
        page += 1
        draw(c, page, total)
    for style in sheet.styles:
        c.showPage()
        page += 1
        style_page(c, style, page, total, sheet.label)
    c.save()
    examples = write_examples(sheet.styles, Path(path).parent / sheet.examples, wav=wav_wanted())
    print(f"wrote {len(examples)} examples to {examples[0].parent.resolve()}")
    return total


SHEET = Sheet("Accompaniment Styles", "Accompaniment", "One chord, eight ways to play it",
              "Each style takes the same [C major] chord ([C] [E] [G]) and spreads it out differently in time and "
              "between the hands. Learn them on [C] first; every one works the same way on any chord.",
              STYLES, "accompaniment_examples")


# every accompaniment PDF: "" is accompaniment.pdf, the rest accompaniment_<name>.pdf from
# just_fantastic/accompaniment_<name>.py, each with a SHEET
SHEET_NAMES = ["", "organ", "blues_and_boogie", "pop_and_rock", "jazz", "ragtime_and_vintage", "classical",
               "latin", "synth", "vamps"]


def load_sheet(name: str) -> Sheet:
    if not name:
        return SHEET
    import importlib
    return importlib.import_module(f"just_fantastic.accompaniment_{name}").SHEET


def available_sheets() -> list[str]:
    """The sheet names whose modules exist."""
    import importlib.util
    return [name for name in SHEET_NAMES
            if not name or importlib.util.find_spec(f"just_fantastic.accompaniment_{name}") is not None]


def write_accompaniment(path: Path) -> int:
    return write_sheet(SHEET, path)
