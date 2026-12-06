# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The classical accompaniment sheet: murky and drum basses, tremolo, rolled
chords, the nocturne left hand, chorale, broken basses, continuo, harp style
and two dances, all on C (moving where the technique is about moving),
drawn like accompaniment.pdf.

    python -m just_fantastic.study accompaniment-classical --output output/study/accompaniment_classical.pdf
"""

from __future__ import annotations

from just_fantastic.accompaniment import Hit, Sheet, Style, chord, each_bar, n

PIANO, HARPSICHORD, HARP = 0, 6, 46  # General MIDI sounds


def run(hand: str, start: float, step: float, names: list[str], length: float | None = None) -> list[Hit]:
    """One note after another, ``step`` beats apart."""
    return [Hit(hand, start + i * step, length or step, (n(x),)) for i, x in enumerate(names)]


def split_hands(hits: list[Hit]) -> list[Hit]:
    """Notes below middle C to the left hand, the rest to the right."""
    return [Hit("L" if p < 60 else "R", h.start, h.length, (p,)) for h in hits for p in h.pitches]


def roll(start: float, names: list[str], length: float, gap: float = 1 / 16) -> list[Hit]:
    """A chord rolled from the bottom, each note ``gap`` beats after the one below, all held to the
    same end, split between the hands at middle C."""
    end = start + length
    return split_hands([Hit("?", start + i * gap, end - (start + i * gap), (n(x),)) for i, x in enumerate(names)])


_HARP_UP = ["C2", "G2", "C3", "E3", "G3", "C4", "E4", "G4", "C5", "E5", "G5", "C6"]

STYLES: list[Style] = [
    Style(
        "Murky Bass", "The low root and the root an octave up, back and forth.",
        "The left hand rocks between the root and the root an octave higher, in eighths or "
        "sixteenths, under the right hand's chords or tune. An eighteenth-century keyboard figure; "
        "the same shape is the disco octave bass.",
        "Galant keyboard sonatas and sonatinas of the 1750s–80s; disco and dance pop basslines.",
        ["Pivot on the thumb and little finger: the wrist rocks, the fingers barely move.",
         "Bar 1 in eighths, bar 2 in sixteenths: keep them even and quiet.",
         "Slow, it plods; give it a tempo and keep the right hand singing on top."],
        run("L", 0, 0.5, ["C2", "C3"] * 4) + run("L", 4, 0.25, ["C2", "C3"] * 8)
        + [Hit("R", 0, 2, chord("E4", "G4", "C5")), Hit("R", 2, 2, chord("G4", "C5", "E5")),
           Hit("R", 4, 4, chord("E4", "G4", "C5"))],
        split=4, bpm=96, program=PIANO,
        on_organ="Sounds busy on organ; play the octave in the pedals as plain quarter notes instead.",
        say=[(0, "low high low high ..."), (4, "twice as fast")]),
    Style(
        "Drum Bass", "One bass note repeated in even eighths.",
        "The bass note restruck in steady eighths (or sixteenths) under the upper parts, like a drum "
        "keeping time, changing only when the harmony does. Orchestras do it with the cellos and basses "
        "while the violas repeat chord tones.",
        "Classical-era keyboard and orchestral music, baroque allegros, opening accompaniments of arias.",
        ["Keep the repeated notes light and exactly even; it's a pulse, not a tune.",
         "Bar 2 moves to [G7]: only the bass note changes its key, the repetition stays.",
         "Use the same finger and play from the wrist, or alternate fingers 1 and 2 for speed."],
        run("L", 0, 0.5, ["C3"] * 8) + run("L", 4, 0.5, ["G2"] * 8)
        + [Hit("R", 0, 4, chord("E4", "G4", "C5")), Hit("R", 4, 4, chord("D4", "F4", "B4"))],
        chords=[(0, "C"), (4, "G7")], bpm=100, program=PIANO,
        on_organ="Works well on organ with a light, detached touch; the repeated bass can go on the pedals.",
        say=[(0, "drum ..."), (4, "... a new note")]),
    Style(
        "Tremolo", "A fast shake between the chord's lower and upper notes.",
        "A fast alternation between the lower and upper notes of a chord (here [C] against [E]-[G]), or "
        "between a note and its octave. Soft and high it shimmers; loud and low it rumbles with tension. "
        "Faster than you can count: play it as fast as stays even.",
        "Silent-film accompaniment, romantic piano reductions of orchestral music, and blues right hands.",
        ["Bar 1: rock the hand between [C] and [E]-[G]; the wrist turns, the fingers stay on the keys.",
         "Bar 2: the octave tremolo, [C] and [C], thumb and fifth finger.",
         "Save it for a phrase end or a dramatic moment: all the time, it tires the ear."],
        [Hit("L", i / 8, 1 / 8, chord("C3") if i % 2 == 0 else chord("E3", "G3")) for i in range(32)]
        + run("L", 4, 1 / 8, ["C2", "C3"] * 16)
        + [Hit("R", 0, 8, chord("G4", "C5", "E5"))],
        split=4, bpm=72, program=PIANO,
        on_organ="An organ tremolo comes from the rotating speaker; with the fingers, use it only for climaxes.",
        say=[(0, "shake ..."), (4, "octave shake ...")]),
    Style(
        "Rolled Chord", "The chord's notes struck bottom to top, quickly, then held.",
        "Instead of striking the chord at once, the notes are played from the bottom up in quick "
        "succession, within about an eighth, and held. Like a harpist's chord, it softens the attack "
        "and lets every note be heard.",
        "Romantic ballads, hymn endings, slow movements, harp writing; marked with a wavy line before the chord.",
        ["Start the roll on the beat (or just before, in a slow piece) and finish it quickly.",
         "The left hand starts, the right hand continues the roll without a gap.",
         "Bar 2 rolls two shorter chords: the faster the music, the tighter the roll."],
        roll(0, ["C2", "G2", "C3", "E3", "G3", "C4", "E4", "G4", "C5"], 4)
        + roll(4, ["C3", "G3", "E4", "G4", "C5"], 2) + roll(6, ["C3", "G3", "E4", "G4", "C5"], 2),
        bpm=60, program=PIANO,
        on_organ="Organ notes don't fade, so a roll matters less: roll only the last chord of a piece.",
        say=[(0, "roll and hold"), (4, "roll"), (6, "roll")]),
    Style(
        "Nocturne Left Hand", "Root – 5th – octave – 10th and back, wide and pedaled.",
        "The romantic left hand: a broken chord spread wider than an octave, rising root, 5th, octave, "
        "10th and folding back ([C] [G] [C] [E] [C] [G]), in 6/8 eighths with the sustain pedal down, so the notes "
        "ring together into one wide chord.",
        "Chopin and Field nocturnes, romantic piano pieces, power ballads and film scores.",
        ["Let the hand open across the keys: the thumb reaches the [E], a tenth above the low [C].",
         "Change the pedal at the start of each bar (here each chord); never mid-bar.",
         "Lean on the low [C], then let the others ring softly above it."],
        run("L", 0, 1 / 3, ["C2", "G2", "C3", "E3", "C3", "G2"] * 2),
        beats=2, split=3, bpm=56, program=PIANO,
        on_organ="No damper pedal: hold the low [C] with the fifth finger, or play it on the pedals and arpeggiate the rest.",
        say=[(0, "up ..."), (1, "... and back")]),
    Style(
        "Chorale", "Four voices, each moving to the nearest note of the next chord.",
        "Four-part harmony, soprano and alto in the right hand, tenor and bass in the left, a chord on "
        "each change, held. Each voice keeps any note the next chord shares and otherwise steps to the "
        "nearest note: here [C], [F], [G], [C], a half note each.",
        "Bach chorales, hymns, gospel ballads, anthems, and the endings of many pieces.",
        ["Sing each line: the top holds [C], then steps down to [B] and back up.",
         "Tied notes stay down: the top [C] through [C] and [F], the tenor's [G] through [G] and [C].",
         "Only the bass leaps ([C], [F], [G], [C]); the other voices move as little as they can."],
        [Hit("R", 0, 4, chord("C5")), Hit("R", 4, 2, chord("B4")), Hit("R", 6, 2, chord("C5")),
         Hit("R", 0, 2, chord("E4")), Hit("R", 2, 2, chord("F4")), Hit("R", 4, 2, chord("D4")),
         Hit("R", 6, 2, chord("E4")),
         Hit("L", 0, 2, chord("G3")), Hit("L", 2, 2, chord("A3")), Hit("L", 4, 4, chord("G3")),
         Hit("L", 0, 2, chord("C3")), Hit("L", 2, 2, chord("F2")), Hit("L", 4, 2, chord("G2")),
         Hit("L", 6, 2, chord("C3"))],
        chords=[(0, "C"), (2, "F"), (4, "G"), (6, "C")], bpm=60, program=PIANO,
        on_organ="The organ's home ground: play the bass on the pedals and the upper three voices in the hands.",
        say=[(0, "hold what's shared ..."), (4, "... step to the rest")]),
    Style(
        "Broken Basses", "A broken tenth; a two-octave arpeggio under a held chord.",
        "Two classical ways to spread the bass. Bar 1: a broken tenth, the root and the 3rd an octave "
        "up taken in turn. Bar 2: a rising arpeggio over two octaves under a chord the right hand holds.",
        "Classical and early romantic piano music: Beethoven, Schubert and Clementi.",
        ["Bar 1: the hand stretches a tenth ([C] to [E]) and rocks across it; if it's too wide, roll the wrist.",
         "Bar 2: [C] [E] [G] [C] [E] [G] [C] [E], crossing the thumb under at each [C].",
         "The right hand's chord stays down through both bars."],
        run("L", 0, 0.5, ["C2", "E3"] * 4) + run("L", 4, 0.5, ["C2", "E2", "G2", "C3", "E3", "G3", "C4", "E4"])
        + [Hit("R", 0, 8, chord("G4", "C5", "E5"))],
        bpm=84, program=PIANO,
        on_organ="Play the low notes on the pedals and keep the hands for the upper notes.",
        say=[(0, "root, tenth ..."), (4, "up two octaves")]),
    Style(
        "Continuo", "A bass line, with three close notes above each bass note.",
        "The baroque accompaniment: a bass instrument plays the bass line, and a harpsichord or organ "
        "adds three close notes above it, a new chord on each bass note, the top voice moving as "
        "little as possible. At the cadence the top note is held over (a 4-3 suspension: [C] over [G], "
        "resolving to [B]).",
        "Baroque music: Bach, Handel, Vivaldi and Corelli sonatas, cantatas and operas.",
        ["The left hand plays the bass ([C] [F] [G] [C]); the right hand stays in one place above it.",
         "The top [C] is held from the [C] chord through the [F] into the [G], then falls to [B]: the suspension.",
         "At a cadence, players often trill on the suspended note before it resolves."],
        [Hit("L", 0, 2, chord("C3")), Hit("L", 2, 2, chord("F2")), Hit("L", 4, 2, chord("G2")),
         Hit("L", 6, 2, chord("C3")),
         Hit("R", 0, 5, chord("C5")), Hit("R", 5, 1, chord("B4")), Hit("R", 6, 2, chord("C5")),
         Hit("R", 0, 2, chord("G4")), Hit("R", 2, 2, chord("A4")), Hit("R", 4, 4, chord("G4")),
         Hit("R", 0, 2, chord("E4")), Hit("R", 2, 2, chord("F4")), Hit("R", 4, 2, chord("D4")),
         Hit("R", 6, 2, chord("E4"))],
        chords=[(0, "C"), (2, "F"), (4, "G 4-3"), (6, "C")], bpm=66, program=HARPSICHORD,
        on_organ="Continuo was often played on organ: hold the chords in slow music, the bass on the pedals.",
        say=[(0, "hold the top C ..."), (4, "4"), (5, "3"), (6, "home")]),
    Style(
        "Harp Style", "Sweeping arpeggios over three octaves; rolled chords.",
        "Piano imitating the harp: the chord's notes swept up and back down across three or four "
        "octaves in sextuplets (six to a beat), then rolled chords on the strong beats. With the "
        "sustain pedal down, it all rings together.",
        "Romantic piano music (Liszt, Debussy), film and dream sequences, harp parts in orchestras.",
        ["Bar 1: [C] [G] [C] [E] [G] [C] ... up for two beats and back for two, the hands taking turns at middle C.",
         "Keep the sweep smooth at the hand-over; practice the join slowly.",
         "Bar 2: roll each chord from the bottom, like a harpist's fingers."],
        split_hands(run("?", 0, 1 / 6, _HARP_UP + _HARP_UP[::-1]))
        + roll(4, ["C3", "G3", "C4", "E4", "G4", "C5"], 2) + roll(6, ["C3", "G3", "C4", "E4", "G4", "C5"], 2),
        bpm=60, program=HARP,
        on_organ="Sweeps work on a soft flute; roll less, since organ notes don't fade.",
        say=[(0, "sweep up ..."), (2, "... and down"), (4, "roll"), (6, "roll")]),
    Style(
        "Minuet", "3/4: a walking bass in quarters, the chord on 1.",
        "The minuet's accompaniment: a bass walking in even quarter notes, with the right hand's chord "
        "on beat 1 of each bar. Here the bass walks down from [C] to [A] over the [C] chord, then back up "
        "from [G] over the [G] chord.",
        "Baroque and classical minuets: Bach's Notebook for Anna Magdalena, Mozart's early minuets, Haydn.",
        ["Count \"1 2 3\", with weight on 1; the bass keeps an even step.",
         "Bar 1: [C] [B] [A] over [C]; bar 2: [G] [A] [B], leading back to [C].",
         "Keep the right hand's chord light and short: a dance, not a march."],
        run("L", 0, 1, ["C3", "B2", "A2", "G2", "A2", "B2"])
        + [Hit("R", 0, 1, chord("E4", "G4", "C5")), Hit("R", 3, 1, chord("D4", "G4", "B4"))],
        beats=3, chords=[(0, "C"), (3, "G")], bpm=100, program=PIANO,
        on_organ="Play the walking bass on the pedals, legato, and the chords in the hands.",
        say=[(0, "chord + step"), (1, "step"), (2, "step"), (3, "chord + step"), (4, "step"), (5, "step")]),
    Style(
        "Siciliana", "6/8: a lilting long – short – medium rhythm.",
        "A slow pastoral dance in 6/8. Its rhythm is a dotted eighth, a sixteenth and an eighth "
        "(long – short – medium), repeated: here in the right hand's chords, over the bass on each beat.",
        "Baroque slow movements: Bach's Siciliano (Flute Sonata in E flat), Handel; pastoral Christmas music.",
        ["Count \"1 & a 2 & a\": the chord on 1, a short one halfway between the \"&\" and the \"a\", another on the \"a\".",
         "Long – short – medium: a gentle limp, not a march.",
         "The bass falls from [C] to the [G] below on the second beat of each bar."],
        each_bar("R", [(0, 0.5, chord("E4", "G4", "C5")), (0.5, 1 / 6, chord("E4", "G4", "C5")),
                       (2 / 3, 1 / 3, chord("E4", "G4", "C5")), (1, 0.5, chord("E4", "G4", "C5")),
                       (1.5, 1 / 6, chord("E4", "G4", "C5")), (5 / 3, 1 / 3, chord("E4", "G4", "C5"))], beats=2)
        + each_bar("L", [(0, 1, chord("C3")), (1, 1, chord("G2"))], beats=2),
        beats=2, split=3, bpm=48, program=PIANO,
        on_organ="Works as written on a soft stop; the bass can go on the pedals.",
        say=[(b, "long – short – med") for b in range(4)]),
]

SHEET = Sheet("Classical Accompaniment", "Classical", "Classical accompaniment, on [C]",
              "Accompaniment figures of baroque, classical and romantic keyboard music, each on [C] (the "
              "chorale and continuo move through [C], [F], [G], [C], as they must). The Alberti bass is in "
              "accompaniment.pdf.",
              STYLES, "accompaniment_classical_examples")
