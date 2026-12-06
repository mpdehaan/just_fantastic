# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The blues and boogie accompaniment sheet: boogie-woogie left hands,
New Orleans rumba-boogie, barrelhouse, right-hand blues fills, stop-time,
slow-dance triplets and the 12/8 slow blues, on C (C7 where the style
needs the flat seventh), drawn like accompaniment.pdf.

    python -m just_fantastic.study accompaniment-blues-and-boogie \
        --output output/study/accompaniment_blues_and_boogie.pdf
"""

from __future__ import annotations

from just_fantastic.accompaniment import Hit, Sheet, Style, chord, each_bar, n

C7 = chord("E4", "G4", "Bb4")  # the right hand's C7: 3, 5, b7
_UP, _DOWN = ["C", "E", "G", "A"], ["Bb", "A", "G", "E"]  # R 3 5 6, b7 6 5 3


def _octaves(bar: int, letters: list[str]) -> list[Hit]:
    """Each letter as a broken octave, low then high, in eighths."""
    out = []
    for i, x in enumerate(letters):
        b = bar * 4 + i
        out += [Hit("L", b, 0.5, (n(x + "2"),)), Hit("L", b + 0.5, 0.5, (n(x + "3"),))]
    return out


def _pairs(dyads: list[tuple[int, ...]], start: float) -> list[Hit]:
    """Each two-note chord twice, in eighths, one a beat."""
    return [Hit("L", start + i + half, 0.5, d) for i, d in enumerate(dyads) for half in (0, 0.5)]


R5, R6, Rb7 = chord("C3", "G3"), chord("C3", "A3"), chord("C3", "Bb3")

STYLES: list[Style] = [
    Style(
        "Boogie Walking Octaves", "Broken octaves walking up the chord and back down.",
        "The left hand plays each note as a broken octave, low then high, in swung eighths: one bar "
        "climbs the root, 3rd, 5th and 6th ([C] [E] [G] [A]), the next comes down from the flat 7th "
        "([Bb] [A] [G] [E]). Detached, with the beats leaning forward, it's the engine of boogie-woogie.",
        "Boogie-woogie piano, jump blues, early rock and roll.",
        ["Thumb on the high note, little finger on the low: the hand keeps its octave shape as it walks.",
         "[Bb] is the flat 7th: it's what makes the line bluesy rather than major.",
         "Start with plain quarters ([C] [E] [G] [A]), then break them into octaves, then swing them."],
        _octaves(0, _UP) + _octaves(1, _DOWN),
        chord="C7", swing=True, bpm=150,
        on_organ="A classic on organ too: put the low notes on the pedals with the left hand on the upper "
                 "octave, or keep it in the left hand alone with a bright, percussive sound.",
        say=[(0, "up ..."), (4, "... and down")]),
    Style(
        "Boogie Chop", "[C] with [G], [C] with [A]: the shuffle left hand.",
        "Two-note chords in swung eighths, the root with the 5th twice, then the root with the 6th "
        "twice, rocking back and forth. The fuller form climbs to the flat 7th: 5, 6, b7, 6. The "
        "thumb does all the moving; the little finger stays on [C].",
        "Shuffle blues, boogie, rock and roll, and countless guitar riffs played the same way.",
        ["Bar 1 rocks 5 – 6, bar 2 climbs 5 – 6 – b7 – 6.",
         "Keep [C] under the little finger the whole time; only the thumb walks.",
         "Accent the beats and keep the second eighth of each pair light and short."],
        _pairs([R5, R6, R5, R6], 0) + _pairs([R5, R6, Rb7, R6], 4),
        chord="C7", swing=True, bpm=132,
        on_organ="Works as written in the left hand; keep the pairs short and detached, or the organ smears them.",
        say=[(0, "five"), (1, "six"), (2, "five"), (3, "six"), (4, "five"), (5, "six"), (6, "flat 7"), (7, "six")]),
    Style(
        "Rolling Boogie Bass", "Single notes rolling up and down: R 3 5 6 b7 6 5 3.",
        "The boogie line in single notes, swung eighths without stopping: up the chord to the 6th and "
        "flat 7th, then back down. Lighter than walking octaves and the easiest boogie left hand to "
        "start with.",
        "Boogie-woogie, rock and roll piano and guitar, rhythm and blues bass lines.",
        ["Fingers 5 4 3 2 1 2 3 4 on [C] [E] [G] [A] [Bb] [A] [G] [E]: one hand position.",
         "Keep it even before you swing it; then lean on each beat.",
         "When the chord moves to [F] or [G], play the same shape from its root."],
        each_bar("L", [(i / 2, 0.5, (n(x + "2"),)) for i, x in enumerate(["C", "E", "G", "A", "Bb", "A", "G", "E"])]),
        chord="C7", swing=True, bpm=144,
        on_organ="A natural organ bass line: play it in the left hand or on the pedals, legato.",
        say=[(0, "up ..."), (2, "... down"), (4, "up ..."), (6, "... down")]),
    Style(
        "Boogie Stomp", "Root and 5th on every beat, the right hand answering.",
        "The simplest, loudest boogie left hand: a two-note chord on every quarter, the root with the "
        "5th or the 6th, stomped like a foot. The right hand answers with short [C7] chords on the "
        "\"& of 2\" and the \"& of 4\".",
        "Boogie-woogie, barrelhouse, boogie rock and the light state of any boogie.",
        ["Bar 1 stomps [C]+[G] four times; bar 2 rocks [C]+[G], [C]+[A].",
         "Play the left hand heavy and the right hand short and late, on the \"&\"s.",
         "This is where to start a boogie; the chop and the walking octaves grow out of it."],
        [Hit("L", b, 1, chord("C2", "G2")) for b in range(4)]
        + [Hit("L", 4 + b, 1, chord("C2", "G2") if b % 2 == 0 else chord("C2", "A2")) for b in range(4)]
        + each_bar("R", [(1.5, 0.5, C7), (3.5, 0.5, C7)]),
        chord="C7", swing=True, bpm=126,
        on_organ="The stomp suits the pedals ([C] on every beat) with the left hand adding the 5th and 6th above.",
        say=[(0, "stomp"), (1, "stomp"), (1.5, "&"), (2, "stomp"), (3, "stomp"), (3.5, "&")]),
    Style(
        "Rumba-Boogie", "A straight 3 + 3 + 2 left hand under right-hand triplets.",
        "New Orleans rhythm and blues piano: the left hand plays the tresillo, three notes in a "
        "3 + 3 + 2 eighth rhythm (on 1, the \"& of 2\" and 4) on the root, 3rd and 5th, perfectly "
        "straight, while the right hand hammers triplet chords against it: three against two.",
        "New Orleans rhythm and blues and rock and roll piano.",
        ["Learn the left hand alone first: DUM – – DUM – – DUM –, counting eighths.",
         "Then the right hand alone: three even chords to every beat.",
         "Together, let the left hand stay straight; don't let it slide into the triplets."],
        each_bar("L", [(0, 1.5, chord("C2")), (1.5, 1.5, chord("E2")), (3, 1, chord("G2"))])
        + [Hit("R", i / 3, 1 / 3, C7) for i in range(24)],
        chord="C7", bpm=104,
        on_organ="Play the tresillo on the pedals or in the left hand, and the triplets short on a bright setting.",
        say=[(0, "DUM"), (1.5, "DUM"), (3, "DUM"), (4, "DUM"), (5.5, "DUM"), (7, "DUM")]),
    Style(
        "Barrelhouse", "Rough and loud: open fifths, shaking thirds, crushed blue notes.",
        "The rough end of the blues: the left hand plays a loose stride in open fifths and two-note "
        "chords (the 3rd and flat 7th), and the right hand shakes a third back and forth (a tremolo) "
        "or crushes the flat 3rd ([=Eb]) into the 3rd ([=E]), struck together and the [=Eb] let go.",
        "Barrelhouse and juke-joint piano, early boogie-woogie, blues.",
        ["Left hand: [C]+[G] low on 1 and 3, [E]+[Bb] on 2 and 4.",
         "Bar 1: shake [E] and [G] as fast and even as you can; bar 2: crush [=Eb] into [=E] three times.",
         "Loud and loose is the style, but keep the left hand exactly in time."],
        each_bar("L", [(0, 1, chord("C2", "G2")), (1, 0.6, chord("E3", "Bb3")),
                       (2, 1, chord("C2", "G2")), (3, 0.6, chord("E3", "Bb3"))])
        + [Hit("R", i / 4, 0.25, (n("E4") if i % 2 == 0 else n("G4"),)) for i in range(16)]
        + [Hit("R", s, 0.125, chord("Eb4")) for s in (4, 5.5, 6)]
        + [Hit("R", 4, 1.5, chord("E4", "G4", "C5")), Hit("R", 5.5, 0.5, chord("E4", "G4", "C5")),
           Hit("R", 6, 2, chord("E4", "G4", "C5"))],
        chord="C7", swing=True, bpm=116,
        on_organ="The tremolo and the crushed notes are organ staples; put the low fifths on the pedals.",
        say=[(0, "shake ..."), (4, "crush"), (5.5, "crush"), (6, "crush")]),
    Style(
        "Right-Hand Blues Fills", "High triplet chords, then sixths walking down.",
        "What the right hand plays in the gaps between sung lines: a two-note chord hammered high in "
        "triplets, then sixths walking down the [C7] scale from [C] to [G] ([C]-[E], [Bb]-[D], [A]-[C], [G]-[Bb]), "
        "ending on a chord tone. The left hand keeps a plain beat underneath.",
        "Blues, rhythm and blues, rock and roll piano, and organ blues.",
        ["Bar 1: [E] and [C] hammered in triplets, the wrist loose, three to a beat.",
         "Bar 2: the sixths walk down, the top note [C] – [Bb] – [A] – [G] with the lower note a sixth under it.",
         "Play fills only in the singer's gaps, and end on a note of the chord."],
        each_bar("L", [(b, 1, chord("C3", "G3")) for b in range(4)])
        + [Hit("R", i / 3, 1 / 3, chord("E5", "C6")) for i in range(12)]
        + [Hit("R", 4 + i, 1, d) for i, d in enumerate([chord("E5", "C6"), chord("D5", "Bb5"),
                                                         chord("C5", "A5"), chord("Bb4", "G5")])],
        chord="C7", bpm=100,
        on_organ="Organists play these too: the triplets on a bright setting, the sixths legato with a swell.",
        say=[(0, "triplets ..."), (4, "C"), (5, "Bb"), (6, "A"), (7, "G")]),
    Style(
        "Stop-Time Hits", "One chord on beat 1, then silence.",
        "The whole band hits one short chord on beat 1 (or on 1 and the \"& of 2\") and stops, leaving "
        "the bar empty for the singer or soloist, usually for four or eight bars before the groove "
        "comes back in.",
        "Blues, rock and roll, jazz and funk breakdowns, and every blues jam.",
        ["Short and together: both hands strike and let go at once.",
         "Count the silence out loud; coming back in on time is the hard part.",
         "Bar 2 adds a second hit on the \"& of 2\"."],
        [Hit("L", s, 0.4, chord("C2", "C3")) for s in (0, 4, 5.5)]
        + [Hit("R", s, 0.4, C7) for s in (0, 4, 5.5)],
        chord="C7", swing=True, bpm=112,
        on_organ="The same, with the swell pedal up for the hits; let go cleanly, because the organ won't fade.",
        say=[(0, "HIT"), (1, "(the singer ...)"), (4, "HIT"), (5.5, "HIT")]),
    Style(
        "Slow-Dance Triplets", "Twelve chords a bar in triplets, the bass on each beat.",
        "The fifties ballad accompaniment: the right hand repeats the chord in triplets, three to every "
        "beat (twelve a bar, counted in 12/8), the backbeat a little stronger, while the left hand "
        "plays one bass note a beat.",
        "Fifties and doo-wop ballads, slow blues and soul ballads.",
        ["Count \"1 & a 2 & a 3 & a 4 & a\" and play a chord on every syllable.",
         "Lean a little on beats 2 and 4, the backbeat.",
         "The left hand rocks [C] – [G] – [C] – [G], one note a beat."],
        [Hit("R", i / 3, 1 / 3, chord("C4", "E4", "G4")) for i in range(24)]
        + each_bar("L", [(0, 1, chord("C2")), (1, 1, chord("G2")), (2, 1, chord("C3")), (3, 1, chord("G2"))]),
        split=3, bpm=60,
        on_organ="Play the bass on the pedals and the triplets a little detached on a soft, mellow sound.",
        say=[(1, "lean"), (3, "lean"), (5, "lean"), (7, "lean")]),
    Style(
        "Slow Blues in 12/8", "R 3 5 6 up, b7 6 5 down, a triplet pickup into the next chord.",
        "The slow blues left hand in 12/8: one bass note a beat, up the chord ([C] [E] [G] [A]) and down "
        "from the flat 7th ([Bb] [A] [G]), then a quick chromatic triplet ([D] [Eb] [E]) leading into the next "
        "chord, [F]. The right hand answers on beats 2 and 4.",
        "Slow blues and soul ballads.",
        ["Each bass note lasts a whole beat, three triplets: let it ring into the next.",
         "The pickup [D] – [Eb] – [E] climbs a half step at a time into the [F] that comes next.",
         "Right hand: [E]-[G]-[Bb], the [C7] chord, held on 2 and 4."],
        [Hit("L", b, 1, (n(x),)) for b, x in enumerate(["C3", "E3", "G3", "A3", "Bb3", "A3", "G3"])]
        + [Hit("L", 7 + i / 3, 1 / 3, (n(x),)) for i, x in enumerate(["D3", "Eb3", "E3"])]
        + each_bar("R", [(1, 1, C7), (3, 1, C7)]),
        chord="C7", split=3, bpm=52,
        on_organ="A natural for organ: the bass on the pedals or left hand, the right hand swelling on 2 and 4.",
        say=[(0, "up ..."), (4, "... down"), (7, "to F")]),
]

SHEET = Sheet("Blues and Boogie Accompaniment", "Blues and Boogie", "Blues and boogie, on one chord",
              "Ten blues and boogie-woogie accompaniments on [C] ([C7] where the flat seventh belongs). Most are "
              "swung: play the eighths long-short. Two are in 12/8, counted in triplets.",
              STYLES, "accompaniment_blues_and_boogie_examples")
