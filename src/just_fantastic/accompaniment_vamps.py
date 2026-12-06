# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The vamps accompaniment study sheet: short figures, one or two bars,
repeated while something else happens (an intro, a solo, a fade), on a C
chord and the few chords each vamp moves through, drawn like
accompaniment.pdf.

    python -m just_fantastic.study accompaniment-vamps --output output/study/accompaniment_vamps.pdf
"""

from __future__ import annotations

from just_fantastic.accompaniment import Hit, Sheet, Style, chord, each_bar

PIANO = 0

TRIAD = chord("C4", "E4", "G4")

STYLES: list[Style] = [
    Style(
        "Suspension Vamp", "The 3rd swapped for the 4th, resolved, then for the 2nd.",
        "Over one chord, the 3rd ([E]) is replaced by the 4th ([F], a sus4 chord) and resolves back, then "
        "by the 2nd ([D], a sus2) and resolves again, always in the same rhythm. The [C] and [G] stay put; "
        "only the middle finger moves.",
        "Folk rock, jangle pop, arena rock and new wave.",
        ["Hold [C] and [G] with the thumb and little finger; the middle finger plays [E], [F], [E], then [E], [D], [E].",
         "The rhythm is 3 + 3 + 2 eighths: the change comes on the \"& of 2\", back on 4.",
         "On a guitar-heavy song, this is what the rhythm guitar is often doing: double it."],
        [Hit("R", 0, 8, chord("C4", "G4")),
         Hit("R", 0, 1.5, chord("E4")), Hit("R", 1.5, 1.5, chord("F4")), Hit("R", 3, 1, chord("E4")),
         Hit("R", 4, 1.5, chord("E4")), Hit("R", 5.5, 1.5, chord("D4")), Hit("R", 7, 1, chord("E4")),
         Hit("L", 0, 8, chord("C3"))],
        chords=[(0, "C"), (1.5, "Csus4"), (3, "C"), (4, "C"), (5.5, "Csus2"), (7, "C")],
        on_organ="Ideal on organ: the held [C] and [G] never fade, so only the moving note is heard changing.",
        bpm=100, program=PIANO, say=[(0, "3rd"), (1.5, "4th"), (3, "3rd"), (4, "3rd"), (5.5, "2nd"), (7, "3rd")]),
    Style(
        "Line over a Held Chord", "One voice climbs by half steps while the chord holds.",
        "The chord holds still while one voice moves by half steps: on a major chord the 5th rises to "
        "#5, 6 and b7 ([=C], [=C+], [=C6], [=C7]). On a minor chord the root falls instead: [=C], [=B], [=Bb], [=A] over "
        "[=Cm]. The moving line turns one chord into four.",
        "Sixties pop, rock ballads, british invasion and film music.",
        ["Hold [=C] and [=E] with the thumb and second finger; the top finger walks [=G], [=G#], [=A], [=Bb].",
         "Try the minor version on [=Cm]: hold [=Eb] and [=G] and walk the top [=C] down [=C], [=B], [=Bb], [=A].",
         "Two beats each, then try one bar each: slower lines sound grander."],
        [Hit("R", 0, 8, chord("C4", "E4")),
         Hit("R", 0, 2, chord("G4")), Hit("R", 2, 2, chord("G#4")), Hit("R", 4, 2, chord("A4")),
         Hit("R", 6, 2, chord("Bb4")),
         Hit("L", 0, 8, chord("C3"))],
        chords=[(0, "C"), (2, "C+"), (4, "C6"), (6, "C7")],
        on_organ="A classic organ sound: hold the chord and let the line sing on top, with a slow swell.",
        bpm=72, program=PIANO, spell={8: "G#"}, say=[(0, "5"), (2, "#5"), (4, "6"), (6, "b7")]),
    Style(
        "Turnaround Vamp", "I – vi – ii – V, two beats each, round and round.",
        "Four chords, two beats each, that lead back to the start: [C], [Am], [Dm], [G] (I, vi, ii, V). Played "
        "over and over for an intro, a fade or while the band waits. The jazz version makes the "
        "middle chords dominant: [C], [A7], [D7], [G7].",
        "Rock and roll, sixties pop, doo-wop and vocal groups, jazz endings.",
        ["Keep the right hand close: [C] stays for [C] and [Am], then the hand moves down a step for [Dm] and [G].",
         "The left hand plays the roots, [C], [A], [D], [G], two beats each.",
         "When it's comfortable, try [C], [A7], [D7], [G7]: the same roots, a jazzier pull."],
        [Hit("R", 0, 2, TRIAD), Hit("R", 2, 2, chord("C4", "E4", "A4")),
         Hit("R", 4, 2, chord("D4", "F4", "A4")), Hit("R", 6, 2, chord("B3", "D4", "G4")),
         Hit("L", 0, 2, chord("C3")), Hit("L", 2, 2, chord("A2")), Hit("L", 4, 2, chord("D3")),
         Hit("L", 6, 2, chord("G2"))],
        chords=[(0, "C"), (2, "Am"), (4, "Dm"), (6, "G")],
        on_organ="Bass on the pedals ([C], [A], [D], [G]), the chords held smoothly in the hands.",
        bpm=100, program=PIANO, say=[(0, "I"), (2, "vi"), (4, "ii"), (6, "V")]),
    Style(
        "Vamp Till Ready", "Oom-pah on [C] until the singer is ready, then hold [G7].",
        "The show and music-hall intro: a one- or two-bar oom-pah on the home chord repeated as many "
        "times as needed while the performer gets ready, ending on a held [G7] that says \"go\". "
        "Here bar 1 is the oom-pah and bar 2 the held [G7].",
        "Music hall, vaudeville, show tunes and their pastiches.",
        ["Repeat bar 1 as often as you need, then play bar 2 when the singer is ready.",
         "Oom on 1 and 3 ([C], then [G] below), pah on 2 and 4, short and light.",
         "Hold the [G7] until the singer starts: the [B] and [F] want to resolve to [C] and [E]."],
        each_bar("L", [(0, 1, chord("C3")), (2, 1, chord("G2"))])[:2]
        + [Hit("R", 1, 0.5, TRIAD), Hit("R", 3, 0.5, TRIAD),
           Hit("R", 4, 4, chord("B3", "D4", "F4", "G4")), Hit("L", 4, 4, chord("G2"))],
        chords=[(0, "C"), (4, "G7")],
        on_organ="Oom on the pedals, pah in the left hand; hold the [G7] and swell it until the singer comes in.",
        bpm=112, program=PIANO,
        say=[(0, "oom"), (1, "pah"), (2, "oom"), (3, "pah"), (4, "hold till ready...")]),
    Style(
        "Triads over a Pedal Bass", "The bass hammers [C] while the chords above move [C], [F], [Bb].",
        "The bass repeats the key's root in eighths, never moving, while the triads above change "
        "[C], [F], [Bb] and back, each change pushed (arriving an eighth early). Against the unmoving bass "
        "the chords sound like a rising, restless build.",
        "Arena and hard rock, new wave, trance build-ups.",
        ["The left hand plays [C2] eighths all the way through: steady and even.",
         "The right hand pushes each change on an \"&\": [F] on the \"& of 4\", [Bb] on the \"& of 2\".",
         "[Bb] over [C] sounds tense and bright; it pulls back home to [C]."],
        [Hit("L", b / 2, 0.45, chord("C2")) for b in range(16)]
        + [Hit("R", 0, 3.5, TRIAD), Hit("R", 3.5, 2, chord("C4", "F4", "A4")),
           Hit("R", 5.5, 2, chord("D4", "F4", "Bb4")), Hit("R", 7.5, 0.5, TRIAD)],
        chords=[(0, "C"), (3.5, "F/C"), (5.5, "Bb/C"), (7.5, "C")],
        on_organ="Hold the low [C] on the pedals (or repeat it) and play the moving triads on a bright sound.",
        bpm=120, program=PIANO, say=[(3.5, "push"), (5.5, "push"), (7.5, "push")]),
    Style(
        "Modal Vamp", "Fourths stacks a step apart over root and 5th, on the Charleston rhythm.",
        "A one-chord modal jazz vamp on [Cm7] ([C] Dorian): the left hand plays root and 5th on the "
        "Charleston rhythm (1 and the \"& of 2\"), the right hand a chord built in fourths ([F], [Bb], [Eb]) "
        "alternating with the same shape a step higher ([G], [C], [F]). Swung.",
        "Modal and soul jazz, psychedelic rock and funk vamps.",
        ["The right hand keeps one shape, fourths apart, and slides it up a step and back.",
         "The left hand [C] and [G] hit on 1 and the \"& of 2\": the Charleston rhythm.",
         "Swing the eighths and keep it light; bass players add the b7 ([Bb]) to the [C] and [G]."],
        each_bar("L", [(0, 1.5, chord("C3", "G3")), (1.5, 0.5, chord("C3", "G3"))])
        + [Hit("R", 0, 1.5, chord("F4", "Bb4", "Eb5")), Hit("R", 1.5, 2.5, chord("G4", "C5", "F5")),
           Hit("R", 4, 1.5, chord("G4", "C5", "F5")), Hit("R", 5.5, 2.5, chord("F4", "Bb4", "Eb5"))],
        chord="Cm7",
        on_organ="The organ trio sound: root and 5th on the pedals or lower manual, the fourths on top.",
        bpm=132, program=PIANO, swing=True, say=[(0, "1"), (1.5, "&"), (4, "1"), (5.5, "&")]),
    Style(
        "Bass Riff Vamp", "A one-bar riff, moved to each chord's root.",
        "A one-bar bass riff, root on 1, octave on the \"& of 2\", b7 on 3 and 5th on 4, moved to "
        "the root of each chord: [C7] in bar 1, [F7] in bar 2. The right hand answers with the chord's "
        "3rd and 7th on beats 2 and 4.",
        "Rock and roll, soul, hard rock and blues.",
        ["Bar 1: [C], [C] (octave up), [Bb], [G]. Bar 2: the same shape from [F]: [F], [F], [Eb], [C].",
         "The right hand plays just two notes, the 3rd and 7th: [E] and [Bb] for [C7], [Eb] and [A] for [F7].",
         "Keep the riff identical on each chord; that's what makes it a riff."],
        [Hit("L", 0, 1, chord("C2")), Hit("L", 1.5, 0.5, chord("C3")), Hit("L", 2, 1, chord("Bb2")),
         Hit("L", 3, 1, chord("G2")),
         Hit("L", 4, 1, chord("F2")), Hit("L", 5.5, 0.5, chord("F3")), Hit("L", 6, 1, chord("Eb3")),
         Hit("L", 7, 1, chord("C3")),
         Hit("R", 1, 0.5, chord("E4", "Bb4")), Hit("R", 3, 0.5, chord("E4", "Bb4")),
         Hit("R", 5, 0.5, chord("Eb4", "A4")), Hit("R", 7, 0.5, chord("Eb4", "A4"))],
        chords=[(0, "C7"), (4, "F7")],
        on_organ="Play the riff in the left hand, legato, with the pedals tapping the root on 1.",
        bpm=112, program=PIANO),
    Style(
        "Building Vamp", "Each time round: up an inversion, and a part added.",
        "The same bars repeated, each time a little bigger: the chord moves up an inversion, a part is "
        "added, or the whole vamp goes up a half step. Here bar 2 moves the right hand up to the first "
        "inversion and the left hand from single notes to octaves on every beat.",
        "Gospel and soul finales, rock ballad endings.",
        ["Bar 1: root position [C] [E] [G] on each beat, the bass on 1 and 3.",
         "Bar 2: up to [E] [G] [C], and the left hand doubles to octaves on every beat.",
         "Next time round go up again ([G] [C] [E]), then up a half step to [Db] for the big finish."],
        [Hit("R", b, 1, TRIAD) for b in range(4)] + [Hit("R", 4 + b, 1, chord("E4", "G4", "C5")) for b in range(4)]
        + [Hit("L", 0, 2, chord("C3")), Hit("L", 2, 2, chord("C3"))]
        + [Hit("L", 4 + b, 1, chord("C2", "C3")) for b in range(4)],
        on_organ="Add drawbars or swell each time round, and add the pedals for the last build.",
        bpm=96, program=PIANO, say=[(0, "first time"), (4, "bigger")]),
    Style(
        "Tag Vamp", "The last two bars, again and again, to the end.",
        "The ending trick: the song's last two bars, often a IV – V – I, repeated three times (or to "
        "a fade) before the final chord. Here [F] to [G] to [C], the end of a phrase, ready to repeat.",
        "Many styles: pop, soul, gospel, jazz and show endings.",
        ["Play the two bars three times, then hold the [C] to finish.",
         "Let the singer (or the tune) lead; the tag repeats until they stop.",
         "Try the jazz tag too: [Em], [A7], [Dm], [G7] (iii, VI, ii, V) leading back to [C]."],
        [Hit("R", 0, 2, chord("C4", "F4", "A4")), Hit("R", 2, 2, chord("B3", "D4", "G4")), Hit("R", 4, 4, TRIAD),
         Hit("L", 0, 2, chord("F2")), Hit("L", 2, 2, chord("G2")), Hit("L", 4, 4, chord("C3"))],
        chords=[(0, "F"), (2, "G"), (4, "C")],
        on_organ="Hold each chord with the bass on the pedals; swell up a little each time round.",
        bpm=92, program=PIANO, say=[(0, "IV"), (2, "V"), (4, "I ... and again")]),
]

SHEET = Sheet("Vamps", "Vamps", "Ways of vamping, on one chord",
              "A vamp is a short figure, one or two bars, repeated while something else happens: an intro, "
              "a solo, a fade. Nine vamps on [C] and the chords they move through. The neighbor-chord vamp is "
              "in accompaniment_organ.pdf.",
              STYLES, "accompaniment_vamps_examples")
