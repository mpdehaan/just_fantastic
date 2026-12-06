# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The synth and electronic accompaniment study sheet: arpeggiator, sequenced
and offbeat basses, acid lines, gated pads, stabs, sub-bass, bell-tone
ostinatos and filter sweeps, on a C chord (Cm where the style is minor),
drawn like accompaniment.pdf.

    python -m just_fantastic.study accompaniment-synth --output output/study/accompaniment_synth.pdf
"""

from __future__ import annotations

from just_fantastic.accompaniment import Hit, Sheet, Style, chord

SAW_LEAD = 81  # General MIDI sounds (0-based)
SYNTH_BASS = 38
SYNTH_BRASS = 62
WARM_PAD = 89
GLOCKENSPIEL = 9

KICK = [(b, "kick") for b in range(8)]


def _steps(hand: str, notes: list, step: float = 0.25, start: float = 0, gate: float = 0.2) -> list[Hit]:
    """A step sequence: one entry per sixteenth, a note name, None (rest) or
    (name, steps) for a longer note."""
    hits, t = [], start
    for entry in notes:
        if entry is None:
            t += step
            continue
        name, count = entry if isinstance(entry, tuple) else (entry, 1)
        hits.append(Hit(hand, t, step * (count - 1) + gate * step / 0.25, chord(name)))
        t += step * count
    return hits


_UP = ["C4", "E4", "G4", "C5", "E5", "G5"]
_UP_DOWN = ["C4", "E4", "G4", "C5", "E5", "G5", "E5", "C5", "G4", "E4"]
_ACID = ["C2", "C2", "C3", None, "C2", "Bb2", "C2", ("Eb3", 2), "C2", "C3", "C2", None, "Bb2", "C3", "Eb3"]

STYLES: list[Style] = [
    Style(
        "Arpeggiator", "The chord's notes in fast, even sixteenths, up or up and down.",
        "An arpeggiator plays the notes you hold one at a time in a steady stream, here in "
        "sixteenths over two octaves, each note short (a short gate). Bar 1 goes up and starts "
        "again; bar 2 goes up and back down.",
        "Synth pop, new wave, trance, film and game music.",
        ["Bar 1: six notes repeating in groups of four sixteenths, so the pattern slides against the beat.",
         "Bar 2: up and down without repeating the top or bottom note.",
         "By hand, keep every note the same length and loudness: be the machine."],
        _steps("R", (_UP * 3)[:16]) + _steps("R", (_UP_DOWN * 2)[:16], start=4),
        bpm=112, split=4, program=SAW_LEAD, say=[(0, "up"), (4, "up and down")]),
    Style(
        "Sequenced Bass", "Sixteenths on the root, jumping an octave at fixed steps.",
        "A sequencer bass plays the root in constant sixteenths, jumping up an octave on the same "
        "steps every bar. When the chord changes, the whole pattern moves to the new root without "
        "changing shape (here [C], then [F]).",
        "Synth pop, new wave, Italo disco and electronic dance music.",
        ["The octave jumps fall on the 3rd, 6th, 11th and 14th sixteenths of every bar.",
         "Bar 2 is the same pattern on [F]: move the hand, keep the fingering.",
         "Short and even: let each note stop before the next."],
        _steps("L", ["C2", "C2", "C3", "C2", "C2", "C3", "C2", "C2", "C2", "C2", "C3", "C2", "C2", "C3", "C2", "C2"])
        + _steps("L", ["F2", "F2", "F3", "F2", "F2", "F3", "F2", "F2", "F2", "F2", "F3", "F2", "F2", "F3", "F2", "F2"],
                 start=4),
        chords=[(0, "C"), (4, "F")], bpm=116, split=4, program=SYNTH_BASS),
    Style(
        "Offbeat Bass", "A short root on every \"&\", nothing on the beats.",
        "The kick drum takes every beat (four on the floor), and the bass answers on every offbeat "
        "eighth with a short root. Together they make the pumping bounce of dance music.",
        "House, disco-influenced dance pop, trance.",
        ["Tap your foot on the beats and play only between the taps.",
         "Keep the notes short: the bass should stop before the next kick.",
         "Bar 2 goes up to the octave for the last two: a small lift before the pattern repeats."],
        [Hit("L", b + 0.5, 0.25, chord("C2")) for b in range(6)]
        + [Hit("L", b + 0.5, 0.25, chord("C3")) for b in (6, 7)],
        bpm=124, program=SYNTH_BASS, say=KICK),
    Style(
        "Rolling Bass", "Three sixteenths on the root after every kick.",
        "The kick plays on the beat and the bass fills the rest of each beat with three short "
        "sixteenths on the root, so kick and bass together make a continuous rolling stream.",
        "Psytrance and some techno and electronic dance music.",
        ["Count \"1 e & a\" and play on e, & and a: never on the number.",
         "Very short notes, all the same.",
         "The rhythm is the whole style: practice with a metronome on the beats as the kick."],
        [Hit("L", b + k / 4, 0.2, chord("C2")) for b in range(8) for k in (1, 2, 3)],
        bpm=128, split=4, program=SYNTH_BASS, say=KICK),
    Style(
        "Acid Line", "A one-bar sixteenth riff on [C], [Bb], [Eb] and the octave.",
        "A one-note-at-a-time sixteenth line, mostly on the root with steps to the flat 7th, the "
        "octave and the flat 3rd, some notes accented, some held and gliding into the next. The same "
        "bar repeats while a knob slowly changes the sound.",
        "Acid house, techno and their descendants.",
        ["Learn it slowly in sixteenths: the gaps (rests) are part of the riff.",
         "The long [Eb] is tied over two steps; on a synth it would glide into the next [C].",
         "Once the notes run by themselves, play with accents: lean on the octave jumps."],
        _steps("L", _ACID) + _steps("L", _ACID, start=4),
        chord="Cm", bpm=126, split=4, program=SYNTH_BASS),
    Style(
        "Gated Pad", "A held chord chopped into a sixteenth rhythm.",
        "A pad chord that would normally be held is switched on and off in a fixed sixteenth "
        "rhythm, so it pulses with the beat. The rhythm stays the same while the chords change, "
        "here [C] then [Am], sharing two notes.",
        "Trance, electronic dance music and dance pop.",
        ["Keep the hand on the chord and bounce on the rhythm: the hand never leaves the shape.",
         "[C] to [Am]: only [G] moves, down to [A]; [C] and [E] stay.",
         "The pattern is the same in both bars: learn it as a word, not counts."],
        [Hit("R", bar * 4 + k / 4, 0.2, chord(*names)) for bar, names in ((0, ("C4", "E4", "G4")), (1, ("A3", "C4", "E4")))
         for k in (0, 1, 3, 4, 6, 8, 9, 11, 12, 14)],
        chords=[(0, "C"), (4, "Am")], bpm=124, split=4, program=WARM_PAD,
        on_organ="A drawbar organ with the rotating speaker on fast gives a similar pulse without chopping."),
    Style(
        "Dance Chord Stabs", "One short minor-seventh chord on a syncopated rhythm, moved in parallel.",
        "A single short chord, usually a minor or minor 7th, played on a syncopated sixteenth "
        "pattern and moved up or down in parallel, the same shape on a new root. Here [Cm7], then "
        "[Fm7], the same shape a fifth lower.",
        "House, garage and dance pop.",
        ["Keep the hand in the [Cm7] shape and move the whole shape down a fifth: [C] [Eb] [G] [Bb] becomes [F] [Ab] [C] [Eb].",
         "The hits fall on 1, the \"a of 1\", the \"& of 2\", the \"& of 3\" and the \"e of 4\".",
         "Short and punchy: every stab exactly the same length."],
        [Hit("R", bar * 4 + s, 0.25, chord(*names)) for bar, names in ((0, ("C4", "Eb4", "G4", "Bb4")),
                                                                     (1, ("F3", "Ab3", "C4", "Eb4")))
         for s in (0, 0.75, 1.5, 2.5, 3.25)],
        chords=[(0, "Cm7"), (4, "Fm7")], bpm=122, split=4, program=SYNTH_BRASS),
    Style(
        "Long Sub-Bass", "One very low root per chord, held.",
        "Under busy drums the bass is often just one deep root per chord, held for the whole chord, "
        "felt more than heard. Here [C] for a bar, then [A] for [Am]; on a synth the second note often "
        "glides down from the first.",
        "Electronic music, modern pop, hip hop and film.",
        ["Hold each note for its whole length: no gaps between them.",
         "Play it low: on a small speaker you may hardly hear it.",
         "If your synth has glide (portamento), turn it on and slide from [C] down to [A]."],
        [Hit("L", 0, 4, chord("C2")), Hit("L", 4, 4, chord("A1"))],
        chords=[(0, "C"), (4, "Am")], bpm=90, program=SYNTH_BASS),
    Style(
        "Bell-Tone Ostinato", "A three-note figure in eighths, [G] always on top.",
        "A small repeating figure on a bell-like sound: three notes in eighths, which fall into 3 + 3 "
        "+ 2 groups against the beat. The top note stays on [G], the key's 5th, while the lower notes "
        "follow the chord: [C] and [E], then [A] and [E] for [Am].",
        "Synth pop, new wave and modern pop.",
        ["Bar 1: [G] [E] [C], [G] [E] [C], [G] [E]: the accents fall on 1, the \"& of 2\" and 4.",
         "Bar 2: the [C] becomes [A] for [Am], and the [G] stays put.",
         "Keep it light and even; it sits above everything else."],
        [Hit("R", i / 2, 0.45, chord(x)) for i, x in enumerate(["G5", "E5", "C5"] * 2 + ["G5", "E5"])]
        + [Hit("R", 4 + i / 2, 0.45, chord(x)) for i, x in enumerate(["G5", "E5", "A4"] * 2 + ["G5", "E5"])],
        chords=[(0, "C"), (4, "Am")], bpm=112, program=GLOCKENSPIEL,
        say=[(0, "1"), (1.5, "2"), (3, "3"), (4, "1"), (5.5, "2"), (7, "3")]),
    Style(
        "House Piano Stabs", "Short chords in 3 + 3 + 2 sixteenths over a four-on-the-floor kick.",
        "Short piano chords on a 3 + 3 + 2 sixteenth grouping (on 1, the \"a of 1\" and the \"& of 2\") "
        "against a kick on every beat. The top note barely moves: [C] stays on top as [C] becomes [Am].",
        "House and dance pop.",
        ["Count sixteenths in each half bar: hits on 1, 4 and 7 of eight.",
         "[C] to [Am]: [E] and [C] stay, only [G] moves up to [A].",
         "Bright and short: a piano sound, every chord clipped."],
        [Hit("R", bar * 4 + h * 2 + s, 0.25, chord(*names)) for bar, names in ((0, ("E4", "G4", "C5")),
                                                                              (1, ("E4", "A4", "C5")))
         for h in range(2) for s in (0, 0.75, 1.5)],
        chords=[(0, "C"), (4, "Am")], bpm=124, split=4, program=0, say=KICK),
    Style(
        "Pad with Filter Sweep", "A held chord that slowly opens from dark to bright.",
        "A pad chord held for a whole section while the synth's filter opens, so the sound grows "
        "from dull and dark to bright. Here the opening is drawn as the green filter line over the bars "
        "(and the audio example swells in volume, the nearest General MIDI can do).",
        "Synth pop, trance and dance builds, film scores.",
        ["Hold [Cmaj7] for both bars without restriking.",
         "On a synth, turn the filter cutoff knob slowly up as the line rises.",
         "Time the sweep to finish just as the next section starts."],
        [Hit("R", 0, 8, chord("C4", "E4", "G4", "B4")), Hit("L", 0, 8, chord("C3"))],
        chord="Cmaj7", swell=[(0, 0.05), (8, 1.0)], swell_label="filter", bpm=100, program=WARM_PAD,
        on_organ="Pull out the upper drawbars slowly while the chord sounds: the organ's own version of a filter "
                 "sweep (see Drawbars in accompaniment_organ.pdf)."),
]


SHEET = Sheet("Synth and Electronic Accompaniment", "Synth", "Synth and electronic patterns",
              "Eleven patterns from synth pop and dance music, on [C] ([Cm] where the style is minor). Most "
              "are machine-steady sixteenths: practice with a metronome as the kick drum, keep every "
              "note the same length, and let the rhythm do the work.",
              STYLES, "accompaniment_synth_examples")
