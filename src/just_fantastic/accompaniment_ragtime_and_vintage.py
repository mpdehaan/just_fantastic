# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The ragtime and vintage piano accompaniment sheet: ragtime left hand and
right hand, novelty breaks, stride with walking tenths, oom-pah, waltz,
parlor ballad left hands, barcarolle and honky-tonk, all on C, drawn like
accompaniment.pdf.

    python -m just_fantastic.study accompaniment-ragtime-and-vintage \\
        --output output/study/accompaniment_ragtime_and_vintage.pdf
"""

from __future__ import annotations

from just_fantastic.accompaniment import Hit, Sheet, Style, chord, each_bar, n

HONKY_TONK = 3  # General MIDI sounds
PIANO = 0


def run(hand: str, start: float, step: float, names: list[str], length: float | None = None) -> list[Hit]:
    """One note after another, ``step`` beats apart."""
    return [Hit(hand, start + i * step, length or step, (n(x),)) for i, x in enumerate(names)]


OCT_C, OCT_G = chord("C2", "C3"), chord("G1", "G2")
MID = chord("E3", "G3", "C4")  # the chord near middle C a ragtime left hand jumps up to

STYLES: list[Style] = [
    Style(
        "Ragtime Left Hand", "Low octave, middle chord, low octave, middle chord, in even eighths.",
        "In 2/4, in straight (never swung) eighths: a low octave on the root on 1, a three-note chord "
        "near middle C on the \"&\", a low octave on the 5th on 2, and the chord again. At the end of a "
        "phrase the octaves walk up the scale ([C], [D], [E]) into the next chord.",
        "Ragtime: Scott Joplin's \"Maple Leaf Rag\" and \"The Entertainer\", and early musical theater.",
        ["Keep the eighths dead even: swung, ragtime turns into stride.",
         "Practice the jump without looking: low octave, then the chord, then back down.",
         "Bar 2's walk [C] – [D] – [E] leads into [F], the next chord in most rags."],
        [Hit("L", 0, 0.5, OCT_C), Hit("L", 0.5, 0.5, MID), Hit("L", 1, 0.5, OCT_G), Hit("L", 1.5, 0.5, MID),
         Hit("L", 2, 0.5, OCT_C), Hit("L", 2.5, 0.5, MID), Hit("L", 3, 0.5, chord("D2", "D3")),
         Hit("L", 3.5, 0.5, chord("E2", "E3"))],
        beats=2, chords=[(0, "C"), (2, "C"), (3, "walk up to F")], bpm=76, program=PIANO,
        on_organ="Play single bass notes on the pedals and let the left hand take only the chords.",
        say=[(0, "OCT"), (0.5, "chord"), (1, "oct"), (1.5, "chord"), (2, "OCT"), (2.5, "chord"),
             (3, "walk"), (3.5, "up")]),
    Style(
        "Cakewalk Syncopation", "The ragtime right hand: short – long – short across the beat.",
        "The syncopation that gives ragtime its name: in the right hand a sixteenth, an eighth and a "
        "sixteenth (short – long – short), so the middle chord lands between the beats, then two even "
        "eighths. The left hand keeps the ragtime bass underneath, dead straight.",
        "Cakewalks and rags from around 1900: Joplin, Lamb and Scott; Debussy's \"Golliwogg's Cakewalk\".",
        ["Count sixteenths, \"1 e & a\": the right hand plays on 1, on the \"e\" (held over the \"&\"), and on the \"a\".",
         "Learn the right hand on its own, tapping the beat with your foot, before adding the bass.",
         "The two chord shapes take turns ([E] [G] [C], then [G] [C] [E]), as ragtime melodies often do."],
        each_bar("L", [(0, 0.5, OCT_C), (0.5, 0.5, MID), (1, 0.5, OCT_G), (1.5, 0.5, MID)], beats=2)
        + each_bar("R", [(0, 0.25, chord("E4", "G4", "C5")), (0.25, 0.5, chord("G4", "C5", "E5")),
                         (0.75, 0.25, chord("E4", "G4", "C5")), (1, 0.5, chord("G4", "C5", "E5")),
                         (1.5, 0.5, chord("E4", "G4", "C5"))], beats=2),
        beats=2, split=4, bpm=72, program=PIANO,
        on_organ="Works as written; keep the right hand detached so the syncopation stands out.",
        say=[(0, "short"), (0.25, "long"), (0.75, "short"), (2, "short"), (2.25, "long"), (2.75, "short")]),
    Style(
        "Novelty Break", "A three-note figure across the beat, then parallel fourths.",
        "The showy right hand of twenties novelty piano over a clean stride. Bar 1 is the "
        "\"secondary rag\": a three-note figure ([G] [E] [C]) in sixteenths, so it starts on a different part "
        "of the beat each time. Bar 2 slides down in parallel fourths. Too busy to accompany a "
        "singer, it makes intros, breaks and fills.",
        "Twenties novelty piano (Zez Confrey's \"Kitten on the Keys\"); ragtime breaks.",
        ["Bar 1: say \"one-two-three\" for the [G] [E] [C] while counting four sixteenths a beat; the accent moves.",
         "Bar 2: keep the hand in one fourth shape (thumb and fourth finger) and slide it down the white keys.",
         "Under it the left hand plays plain stride: octave, chord, octave, chord."],
        run("R", 0, 0.25, ["G5", "E5", "C5"] * 5 + ["G5"])
        + [Hit("R", 4 + i * 0.25, 0.25, pair) for i, pair in enumerate(
            [chord("E5", "A5"), chord("D5", "G5"), chord("C5", "F5"), chord("B4", "E5")] * 4)]
        + each_bar("L", [(0, 1, OCT_C), (1, 0.6, MID), (2, 1, OCT_C), (3, 0.6, MID)]),
        split=4, bpm=88, program=PIANO,
        say=[(0, "one-two-three ..."), (4, "fourths, sliding down")]),
    Style(
        "Stride with Walking Tenths", "Tenths that climb through passing diminished chords.",
        "A stride variant: instead of jumping, the left hand walks up in tenths (a bass note and the "
        "note a tenth above), through passing diminished chords: [C], [C#dim], [Dm], [D#dim], and onto [C] over [E]. "
        "Bar 2 goes back to stride with rolled tenths: few hands can stretch a tenth, so the bass is "
        "played a hair before the top note. Swung.",
        "Harlem stride and swing piano (Fats Waller, Teddy Wilson), and show tunes.",
        ["Bar 1: the bass climbs by half steps, [C] [C#] [D] [D#], the top note follows it up.",
         "Roll a tenth you can't reach: bass on the beat, the top a split second later.",
         "Bar 2 lands on [E] in the bass ([C] over [E]), the walk's goal, then strides from there."],
        [Hit("L", b, 1, pair) for b, pair in enumerate(
            [chord("C2", "E3"), chord("C#2", "E3"), chord("D2", "F3"), chord("D#2", "F#3")])]
        + [Hit("L", 4, 1, chord("E2")), Hit("L", 4.125, 0.875, chord("G3")), Hit("L", 5, 0.6, MID),
           Hit("L", 6, 1, chord("C2")), Hit("L", 6.125, 0.875, chord("E3")), Hit("L", 7, 0.6, MID)],
        chords=[(0, "C"), (1, "C#dim"), (2, "Dm"), (3, "D#dim"), (4, "C/E"), (6, "C")], swing=True, bpm=100, spell={3: "D#"},
        program=PIANO,
        on_organ="The pedals walk the bass ([C] [C#] [D] [D#] [E]) and the left hand plays just the top notes and chords.",
        say=[(0, "walk"), (1, "up"), (2, "in"), (3, "tenths"), (4, "roll"), (6, "roll")]),
    Style(
        "Oom-Pah", "Bass on the beat, a short chord on every offbeat, a run into the next chord.",
        "The polka and march accompaniment: the bass plays the root on 1 and the 5th on 2, the right "
        "hand a short chord on every \"&\". On the last beat before a change the bass runs up into the "
        "next chord.",
        "Polkas and marches, klezmer dances, music hall and comic songs.",
        ["\"Oom\" is the bass, \"pah\" the chord: the pah is short and lighter.",
         "Bar 2's run [G] – [A] – [B] leads back up to [C]; use it before any change.",
         "Put the 5th below the root ([G] under [C]) when there's room, so the bass falls rather than climbs."],
        each_bar("R", [(0.5, 0.3, chord("C4", "E4", "G4")), (1.5, 0.3, chord("C4", "E4", "G4"))], beats=2)
        + [Hit("L", 0, 0.5, chord("C3")), Hit("L", 1, 0.5, chord("G2")), Hit("L", 2, 0.5, chord("C3"))]
        + run("L", 3, 0.25, ["G2", "A2", "B2"]),
        beats=2, split=4, bpm=104, program=PIANO,
        on_organ="The classic fairground and theater organ sound: the oom on the pedals, the pah in the left hand.",
        say=[(0, "oom"), (0.5, "pah"), (1, "oom"), (1.5, "pah"), (2, "oom"), (2.5, "pah"), (3, "run")]),
    Style(
        "Waltz", "Bass on 1, short chords on 2 and 3.",
        "In 3/4: the root on 1, then a short chord on 2 and on 3. The next bar's bass is the 5th (or "
        "the 3rd), so the bass rocks. In the Viennese manner beat 2 comes a touch early.",
        "Waltzes from Strauss to music hall, country waltzes, musette, folk dances.",
        ["Count \"1 2 3\": BASS chord chord, the bass stronger.",
         "Bar 2's bass drops to [G], the 5th below; alternate [C] and [G] each bar on a long chord.",
         "For a Viennese lilt, play beat 2 a little early and beat 3 on time."],
        [Hit("L", 0, 1, chord("C3")), Hit("L", 3, 1, chord("G2"))]
        + each_bar("L", [(1, 0.6, MID), (2, 0.6, MID)], beats=3),
        beats=3, bpm=132, program=PIANO,
        on_organ="The bass goes on the pedals and the left hand plays the two chords: the roller-rink sound.",
        say=[(0, "BASS"), (1, "chord"), (2, "chord"), (3, "BASS"), (4, "chord"), (5, "chord")]),
    Style(
        "Parlor Ballad Left Hand", "A low octave and soft repeated chords; then a pedaled broken chord.",
        "Two left hands from the Victorian parlor song. Bar 1: a low octave on 1 and the middle chord "
        "repeated softly on each other beat. Bar 2: a broken chord spread over a tenth, root – 5th – "
        "10th – 5th, in pedaled eighths.",
        "Victorian and Edwardian parlor songs, hymn-like ballads, sentimental songs and early Tin Pan Alley.",
        ["Bar 1: the chords are an echo of the octave; much softer.",
         "Bar 2: [C] – [G] – [E] – [G], with the [E] a tenth above the [C]; hold the sustain pedal through the bar.",
         "Grow it: one chord, then the repeated chords, then the broken chord, then both hands pulsing."],
        [Hit("L", 0, 1, OCT_C)] + [Hit("L", b, 0.8, MID) for b in (1, 2, 3)]
        + run("L", 4, 0.5, ["C3", "G3", "E4", "G3"] * 2),
        bpm=72, program=PIANO,
        on_organ="With no sustain pedal, hold the low [C] with the fifth finger (or play it on the pedals).",
        say=[(0, "octave"), (1, "soft"), (2, "soft"), (3, "soft"), (4, "root 5 10 5 ...")]),
    Style(
        "Barcarolle", "A rocking 6/8: bass on 1 and 4, chord on 3 and 6.",
        "The boat song: in 6/8, six eighths a bar in two groups of three, the bass on the 1st and 4th "
        "eighths, a short chord on the 3rd and 6th. It rocks like a gondola.",
        "Barcarolles (Offenbach's from \"The Tales of Hoffmann\", Chopin's, Mendelssohn's \"Venetian Boat Songs\").",
        ["Count \"1 2 3 4 5 6\" (here \"1 & a 2 & a\"): bass on 1 and 4, chord on 3 and 6, nothing on 2 and 5.",
         "Two slow beats a bar, not six fast ones: let it sway.",
         "The bass rocks between [C] and the [G] below."],
        each_bar("L", [(0, 2 / 3, chord("C3")), (2 / 3, 1 / 3, MID), (1, 2 / 3, chord("G2")), (5 / 3, 1 / 3, MID)],
                 beats=2),
        beats=2, split=3, bpm=50, program=PIANO,
        on_organ="Bass on the pedals, chords in the left hand, on a soft flute stop.",
        say=[(0, "rock"), (2 / 3, "chord"), (1, "rock"), (5 / 3, "chord"), (2, "rock"), (8 / 3, "chord"),
             (3, "rock"), (11 / 3, "chord")]),
    Style(
        "Honky-Tonk Right Hand", "Octaves with a note inside, octave tremolo, triplet sixths.",
        "The bright, slightly out-of-tune saloon piano: the right hand plays octaves with a chord tone "
        "inside, shakes an octave fast (tremolo), and fills with triplets in sixths walking down, over "
        "a plain two-beat bass.",
        "Saloon and honky-tonk piano, Western films, music hall, early rock and roll.",
        ["Bar 1: [C]-[G]-[C], then [E]-[C]-[E], then shake [C] and [C] between thumb and fifth finger.",
         "Bar 2: three sixths walking down in a triplet ([E]-[C], [D]-[B], [C]-[A]) into the octave chords.",
         "The left hand stays simple: [C] on 1, [G] on 3."],
        [Hit("R", 0, 1, chord("C5", "G5", "C6")), Hit("R", 1, 1, chord("E5", "C6", "E6"))]
        + run("R", 2, 0.25, ["C5", "C6"] * 4)
        + [Hit("R", 4 + i / 3, 1 / 3, pair) for i, pair in enumerate(
            [chord("E5", "C6"), chord("D5", "B5"), chord("C5", "A5")])]
        + [Hit("R", 5, 1, chord("C5", "G5", "C6")), Hit("R", 6, 2, chord("E5", "C6", "E6"))]
        + each_bar("L", [(0, 1, chord("C3")), (2, 1, chord("G2"))]),
        bpm=112, program=HONKY_TONK,
        on_organ="Tremolo and octaves sound fine on a bright organ; the pedals take the two-beat bass.",
        say=[(0, "octave"), (1, "octave"), (2, "tremolo ..."), (4, "triplet"), (5, "octave")]),
]

SHEET = Sheet("Ragtime and Vintage Piano", "Ragtime and Vintage", "Ragtime and vintage piano, on [C]",
              "The left and right hands of ragtime, stride, the parlor, the dance hall and the saloon, each "
              "on [C]. Most are straight, not swung; the stride page is the exception. The plain stride "
              "and boom-chick are in accompaniment.pdf.",
              STYLES, "accompaniment_ragtime_and_vintage_examples")
