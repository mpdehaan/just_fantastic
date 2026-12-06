# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The pop and rock accompaniment study sheet: the keyboard figures of rock
ballads, rock and roll, sixties pop, soft rock and dance pop, on a C chord
(moving to another chord only where the figure is about moving), drawn like
accompaniment.pdf.

    python -m just_fantastic.study accompaniment-pop-and-rock --output output/study/accompaniment_pop_and_rock.pdf
"""

from __future__ import annotations

from just_fantastic.accompaniment import Hit, Sheet, Style, chord, each_bar

PIANO = 0
ELECTRIC_PIANO = 4

TRIAD = chord("C4", "E4", "G4")
TRIAD_UP = chord("E4", "G4", "C5")

STYLES: list[Style] = [
    Style(
        "Ballad Quarter Chords", "A close chord on every beat, the bass on 1 and 3.",
        "The right hand plays a close triad in the middle of the keyboard on every quarter note, smooth "
        "and connected, while the left hand plays the root on beats 1 and 3. Often the bass adds a "
        "pickup: a dotted quarter, then an eighth leading into beat 3, as in bar 2.",
        "Rock ballads, sixties pop and soul ballads: the piano under a slow song.",
        ["Keep the right hand legato: each chord joins the next, no gaps and no accents.",
         "Bar 2's bass is \"long, short-long\": [C] for a beat and a half, a quick [G], then [C] on 3.",
         "Play the chords softer than the tune; they are a cushion, not a drum."],
        each_bar("R", [(b, 1, TRIAD) for b in range(4)])
        + [Hit("L", 0, 2, chord("C3")), Hit("L", 2, 2, chord("C3")),
           Hit("L", 4, 1.5, chord("C3")), Hit("L", 5.5, 0.5, chord("G2")), Hit("L", 6, 2, chord("C3"))],
        on_organ="Hold each chord as a pad (a whole note) instead of restriking it, with the bass on the pedals.",
        bpm=72, program=PIANO, say=[(0, "1"), (1, "2"), (2, "3"), (3, "4"), (4, "long"), (5.5, "short"), (6, "long")]),
    Style(
        "Hammered Eighths", "The same chord, root doubled on top, struck on every eighth.",
        "The right hand hammers one chord in straight eighths, with the root doubled an octave up on "
        "top ([C] [E] [G] [C]), while the left hand plays octaves on the beats. It is the driving, even "
        "pulse of rock and roll piano and big rock choruses.",
        "Rock and roll, british invasion, glam and arena rock choruses.",
        ["Keep all eight eighths the same length and loudness; let the arm, not the fingers, bounce.",
         "The thumb and little finger hold the octave [C4]-[C5] shape; the middle fingers add [E] and [G].",
         "Stay relaxed: tension makes the eighths uneven and tires the hand fast."],
        each_bar("R", [(b / 2, 0.4, chord("C4", "E4", "G4", "C5")) for b in range(8)])
        + each_bar("L", [(b, 0.8, chord("C2", "C3")) for b in range(4)]),
        on_organ="Works on a rock organ sound; keep every chord detached so the eighths stay crisp.",
        bpm=140, program=PIANO),
    Style(
        "Slow-Dance Triplets", "Twelve triplets a bar, in 12/8.",
        "The right hand repeats the chord in triplets, three to a beat and twelve to a bar (12/8 "
        "time), with the backbeat (beats 2 and 4) a little stronger. The left hand plays the bass "
        "once a beat, under each group of three.",
        "Fifties ballads and doo-wop, slow blues and soul ballads.",
        ["Count \"1 & a, 2 & a\": three even notes to each beat.",
         "Lean slightly on the first triplet of beats 2 and 4: the backbeat.",
         "The bass rocks [C], [G], [C], [G], one note a beat; keep it soft and round."],
        each_bar("R", [(b / 3, 1 / 3, TRIAD) for b in range(12)])
        + each_bar("L", [(0, 1, chord("C3")), (1, 1, chord("G2")), (2, 1, chord("C3")), (3, 1, chord("G2"))]),
        on_organ="Play the triplets lightly on a soft sound, or hold the chord and swell it on the backbeat.",
        bpm=60, program=PIANO, split=3, say=[(1, "backbeat"), (3, "backbeat"), (5, "backbeat"), (7, "backbeat")]),
    Style(
        "Split-Hands Pop Groove", "Bass on 1 and 3; the chord on 1, the \"& of 2\" and 4.",
        "The left hand plays the root on beats 1 and 3 while the right hand plays the chord in the "
        "3 + 3 + 2 rhythm: on 1, the \"& of 2\" and 4. The hands don't line up on the \"& of 2\", "
        "which gives the groove its lift.",
        "Pop, soft rock, soul and new wave ballads.",
        ["Count eighths: the right hand plays on 1, 4 and 7 of \"1 2 3 4 5 6 7 8\".",
         "Learn the hands apart, then together slowly: the right hand's second chord falls between the bass notes.",
         "Hold each right-hand chord until the next one; it should sound smooth, not choppy."],
        each_bar("R", [(0, 1.5, TRIAD_UP), (1.5, 1.5, TRIAD_UP), (3, 1, TRIAD_UP)])
        + each_bar("L", [(0, 2, chord("C3")), (2, 2, chord("C3"))]),
        on_organ="Put the [C] on 1 and 3 on the pedals; the left hand can then double the chord an octave down.",
        bpm=96, program=PIANO, say=[(0, "1"), (1.5, "&"), (3, "4"), (4, "1"), (5.5, "&"), (7, "4")]),
    Style(
        "Rocking Broken Chord", "The lower two notes together, then the top, in eighths.",
        "The right hand rocks between the lower two notes of the chord played together ([C] and [E]) and "
        "the top note ([G]), in even eighths, while the left hand climbs root, 5th and octave and back.",
        "Rock ballads, sixties pop and folk rock piano.",
        ["The right hand barely moves: thumb and second finger on [C]-[E], the little finger on [G].",
         "The left hand plays [C2], [G2], [C3], [G2], one a beat.",
         "Keep it gentle; the rocking should sound like one flowing line."],
        each_bar("R", [(b / 2, 0.5, chord("C4", "E4") if b % 2 == 0 else chord("G4")) for b in range(8)])
        + each_bar("L", [(0, 1, chord("C2")), (1, 1, chord("G2")), (2, 1, chord("C3")), (3, 1, chord("G2"))]),
        on_organ="Hold the [C]-[E] down and only repeat the [G], so the chord keeps sounding without a sustain pedal.",
        bpm=84, program=PIANO),
    Style(
        "Electric Piano Ballad Comp", "Root and 7th below, 3rd-5th-9th above, gently rolled.",
        "The soft-rock electric piano: the left hand plays the root with the 7th (or the 5th), the "
        "right hand the 3rd, 5th or 7th and the 9th around middle C, so [C] becomes [Cmaj9]. Long chords, "
        "lightly rolled from the bottom, with a grace note from the 2nd slipping into the 3rd.",
        "Soul ballads, soft rock, pop and smooth jazz.",
        ["Bar 1: left hand [C] and [B], right hand [E], [G], [D] rolled upward, a hair apart.",
         "Bar 2: left hand [C] and [G], right hand [E], [B], [D], starting with a quick [D]-to-[E] slip.",
         "Use an electric piano sound and play softly: the 7th and 9th give the warmth."],
        [Hit("L", 0, 4, chord("C3", "B3")),
         Hit("R", 0, 4, chord("E4")), Hit("R", 0.08, 3.92, chord("G4")), Hit("R", 0.16, 3.84, chord("D5")),
         Hit("L", 4, 4, chord("C3", "G3")),
         Hit("R", 4, 0.15, chord("D4")), Hit("R", 4.15, 3.85, chord("E4")), Hit("R", 4.23, 3.77, chord("B4")),
         Hit("R", 4.31, 3.69, chord("D5"))],
        chord="Cmaj9",
        on_organ="Hold the chords on a soft drawbar setting (00 8000 000) and swell into each bar instead of rolling.",
        bpm=66, program=ELECTRIC_PIANO, say=[(0, "roll"), (4, "slip")]),
    Style(
        "Pushed Chords", "The next chord arrives early, on the \"& of 4\".",
        "Instead of changing on beat 1, the new chord is pushed: it arrives an eighth early, on the "
        "\"& of 4\", and is held over the barline. Here [C] pushes into [F], and [F] pushes back into [C] at "
        "the end of bar 2.",
        "Pop, rock and soul from the mid-sixties on; any chorus that needs a lift.",
        ["Play the [F] on the \"& of 4\" and hold it through beat 1: don't play beat 1 again.",
         "Both hands push together, bass and chord.",
         "Count out loud \"3 & 4 &\" and play on the last \"&\"."],
        [Hit("R", 0, 3.5, TRIAD), Hit("R", 3.5, 4, chord("C4", "F4", "A4")), Hit("R", 7.5, 0.5, TRIAD),
         Hit("L", 0, 3.5, chord("C3")), Hit("L", 3.5, 4, chord("F2")), Hit("L", 7.5, 0.5, chord("C3"))],
        chords=[(0, "C"), (3.5, "F"), (7.5, "C")],
        on_organ="Push the pedal note with the hands; the organ makes the push very clear because nothing fades.",
        bpm=104, program=PIANO, say=[(3.5, "push"), (7.5, "push")]),
    Style(
        "Slip-Note Fills", "A grace note a step below slipping into a chord tone, under a held top note.",
        "The top of the chord holds while a lower note slips into place from a step (or half step) "
        "below: [D] slipping into [E] under a held [G], or [F#] into [G] under a held [C]. Used as fills in the "
        "gaps of the tune.",
        "Country, country rock, folk rock and soul ballads.",
        ["Bar 1: hold [G] with the little finger; flick [D] into [E] with the thumb or second finger.",
         "Bar 2: hold [C] on top; slip [F#] into [G], then [D] into [E].",
         "The slip is a grace, almost no time at all; the note you land on gets the length."],
        [Hit("R", 0, 4, chord("G4")),
         Hit("R", 0, 0.25, chord("D4")), Hit("R", 0.25, 1.75, chord("E4")),
         Hit("R", 2, 0.25, chord("D4")), Hit("R", 2.25, 1.75, chord("E4")),
         Hit("R", 4, 4, chord("C5")),
         Hit("R", 4, 0.25, chord("F#4")), Hit("R", 4.25, 1.75, chord("G4")),
         Hit("R", 6, 0.25, chord("D4")), Hit("R", 6.25, 1.75, chord("E4")),
         Hit("L", 0, 8, chord("C3"))],
        on_organ="A natural organ move: the held top note never fades, so the slips sound clean and sweet.",
        bpm=80, program=PIANO, say=[(0, "slip"), (2, "slip"), (4, "slip"), (6, "slip")]),
    Style(
        "House Piano Stabs", "Short chords in 3 + 3 + 2 sixteenths over a four-on-the-floor beat.",
        "Short, bright chords on a syncopated sixteenth-note pattern (groups of 3, 3, 3, 3, 2, 2 "
        "sixteenths) against a bass drum on every beat. The top note barely moves; the rhythm is "
        "the hook.",
        "House music and dance pop.",
        ["Count sixteenths \"1 e & a\": stab on 1, the \"a\" of 1, the \"&\" of 2, the \"e\" of 3, 4 and the \"&\" of 4.",
         "Keep every stab very short and the same loudness.",
         "The left hand octave on every beat stands in for the kick drum: keep it steady as a clock."],
        each_bar("R", [(s, 0.25, TRIAD_UP) for s in (0, 0.75, 1.5, 2.25, 3, 3.5)])
        + each_bar("L", [(b, 0.25, chord("C2", "C3")) for b in range(4)]),
        on_organ="Use a bright, percussive organ sound; the stabs work as written.",
        bpm=122, program=PIANO, split=4,
        say=[(0, "stab"), (0.75, "stab"), (1.5, "stab"), (2.25, "stab"), (3, "stab"), (3.5, "stab")]),
]

SHEET = Sheet("Pop and Rock Accompaniment", "Pop and Rock", "Pop and rock keyboard, on one chord",
              "Nine keyboard figures from rock ballads, rock and roll, sixties pop, soft rock and dance pop. "
              "Each starts from a [C] chord; pushed chords move to [F] because moving is the point.",
              STYLES, "accompaniment_pop_and_rock_examples")
