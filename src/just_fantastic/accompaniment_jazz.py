# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The jazz accompaniment sheet: the two-feel, walking bass under shells,
the Charleston rhythm, comping, shell to rootless voicings, a rootless
ii-V-I, quartal voicings and locked hands, on C (Cmaj7, C6 or C7 as the
style needs), drawn like accompaniment.pdf.

    python -m just_fantastic.study accompaniment-jazz --output output/study/accompaniment_jazz.pdf
"""

from __future__ import annotations

from just_fantastic.accompaniment import Hit, Sheet, Style, chord, each_bar, n

A_FORM = chord("E4", "G4", "B4", "D5")  # Cmaj7 without its root: 3 5 7 9
SHELL = chord("E4", "B4")  # Cmaj7's 3rd and 7th

STYLES: list[Style] = [
    Style(
        "Two-Feel", "Half notes: the root on 1, the 5th on 3.",
        "The bass plays two notes a bar, the root on beat 1 and the 5th on beat 3, with a quarter-note "
        "pickup on beat 4 leading into the next root. It's how a jazz tune often starts, relaxed, "
        "before the bass begins to walk. The right hand comps lightly on 2 and 4.",
        "Swing tunes' first choruses and heads, country, bluegrass and early rock and roll.",
        ["Bar 1: [C], then [G]. Bar 2: [C], [G], and [B] on beat 4, a half step under the [C] it leads back to.",
         "Let each bass note last its whole half note.",
         "The right hand plays just [E] and [B], [Cmaj7]'s 3rd and 7th, short, on 2 and 4."],
        [Hit("L", 0, 2, chord("C2")), Hit("L", 2, 2, chord("G2")),
         Hit("L", 4, 2, chord("C2")), Hit("L", 6, 1, chord("G2")), Hit("L", 7, 1, chord("B1"))]
        + each_bar("R", [(1, 0.5, SHELL), (3, 0.5, SHELL)]),
        chord="Cmaj7", swing=True, bpm=126,
        on_organ="The organ trio's way: the bass on the pedals (or legato in the left hand), the right hand comping.",
        say=[(0, "root"), (2, "fifth"), (4, "root"), (6, "fifth"), (7, "lead")]),
    Style(
        "Walking with Shells", "The bass walks from [C] to [F]; the right hand's 3rd and 7th move a step.",
        "A walking line connecting two chords: up from [C] through [E] and [G], then [F#] (a half step above [F]) "
        "leading into [F7]; then [F]'s chord and [B] (a half step below [C]) leading home. Above it the right "
        "hand plays shells, the 3rd and 7th, which move by only a half step from chord to chord.",
        "Swing, bebop and jazz standards; any jazz trio.",
        ["Beat 1 of each bar is the chord's root; beat 4 is a half step from the next root.",
         "The shells: [E] and [B] over [Cmaj7] slide to [Eb] and [A] over [F7], each a half step down.",
         "Right hand in the Charleston rhythm: on 1, and short on the \"& of 2\"."],
        [Hit("L", b, 1, (n(x),)) for b, x in enumerate(["C2", "E2", "G2", "F#2", "F2", "A2", "C3", "B2"])]
        + [Hit("R", 0, 1.5, SHELL), Hit("R", 1.5, 0.5, SHELL),
           Hit("R", 4, 1.5, chord("Eb4", "A4")), Hit("R", 5.5, 0.5, chord("Eb4", "A4"))],
        chords=[(0, "Cmaj7"), (4, "F7")], swing=True, bpm=132,
        on_organ="Walk on the pedals or in the left hand, legato; the right hand's shells stay short.",
        say=[(0, "root"), (3, "lead"), (4, "root"), (7, "lead")]),
    Style(
        "Charleston Rhythm", "A chord on 1, another on the \"& of 2\".",
        "The basic rhythm cell of jazz comping, from the twenties dance: a chord on beat 1 (a dotted "
        "quarter) and another, short, on the \"& of 2\". Moved a beat later (as in bar 2) it becomes "
        "a displaced Charleston, which keeps the comping from getting predictable.",
        "Twenties dance music, swing and every style of jazz comping.",
        ["Say \"ONE ... (and) TWO-and\": the second chord is short and lands just before beat 3.",
         "Bar 2 starts a beat later, on 2 and the \"& of 3\".",
         "The chord is [C6/9] without its root ([E] [G] [A] [D]) over [C] in the left hand."],
        [Hit(h, s, length, v) for h, v in (("L", chord("C3")), ("R", chord("E4", "G4", "A4", "D5")))
         for s, length in ((0, 1.5), (1.5, 0.5), (5, 1.5), (6.5, 0.5))],
        chord="C6/9", swing=True, bpm=144,
        on_organ="A favorite organ comp: chords short on a percussive setting, the bass on the pedals.",
        say=[(0, "ONE"), (1.5, "&"), (5, "TWO"), (6.5, "&")]),
    Style(
        "Jazz Comping", "Short and long hits answering the soloist, one pushed across the bar.",
        "The pianist's chords behind a soloist or singer: irregular hits, some short, some held, "
        "falling on 1, the \"& of 2\" and the \"& of 4\", which anticipates the next bar. "
        "Rootless voicings leave the root to the bass player.",
        "Swing, bebop, jump blues and soul jazz.",
        ["The chord is [Cmaj7] rootless: [E] [G] [B] [D] (3 5 7 9).",
         "The hit on the \"& of 4\" belongs to the next bar: it pushes it early.",
         "Listen to the soloist and fill the gaps; leave space when they play."],
        [Hit("R", s, length, A_FORM) for s, length in ((0, 0.5), (1.5, 1), (3.5, 1.5), (6, 0.5), (7.5, 0.5))],
        chord="Cmaj7", swing=True, bpm=144,
        on_organ="Comp in the right hand on a short, percussive sound; walk the bass on the pedals or left hand.",
        say=[(0, "short"), (1.5, "long"), (3.5, "push"), (6, "short"), (7.5, "push")]),
    Style(
        "Shell to Rootless", "Drop the root, add the 5th and 9th.",
        "Two ways to voice [C major 7] in the left hand. The shell ([C] [E] [B]) has the root, 3rd and 7th. "
        "With a bass player the root isn't needed: drop it and add the 5th and 9th, giving a rootless "
        "voicing, [E] [G] [B] [D] (the A form), or turned over, [B] [D] [E] [G] (the B form).",
        "Jazz piano since the fifties, neo-soul and modern gospel.",
        ["Bar 1: the shell, [C] – [E] – [B].",
         "Bar 2: the A form [E] – [G] – [B] – [D], then the B form [B] – [D] – [E] – [G], the same four notes another way up.",
         "Practice both forms on every major 7th chord; the hand barely moves between chords."],
        [Hit("L", 0, 4, chord("C3", "E3", "B3")), Hit("L", 4, 2, chord("E3", "G3", "B3", "D4")),
         Hit("L", 6, 2, chord("B3", "D4", "E4", "G4"))],
        chord="Cmaj7", bpm=72,
        on_organ="Play the rootless voicings in the left hand on the lower manual and the root on the pedals.",
        say=[(0, "shell: 1 3 7"), (4, "A form: 3 5 7 9"), (6, "B form: 7 9 3 5")]),
    Style(
        "Rootless ii–V–I", "[Dm7] – [G7] – [Cmaj7], the hand barely moving.",
        "The most common chord move in jazz, [D minor 7] to [G7] to [C major 7], in rootless voicings. "
        "Each voice moves by a step or not at all: [F] stays then falls to [E], [A] stays then falls to "
        "[G], [C] falls to [B], [E] stays then falls to [D].",
        "Jazz standards everywhere: this progression is in nearly every one.",
        ["[Dm7]: [F] [A] [C] [E]. [G7]: [F] [A] [B] [E] (7 9 3 13). [Cmaj7]: [E] [G] [B] [D].",
         "Only one note changes from [Dm7] to [G7]: [C] moves to [B].",
         "Play it in all twelve keys: it's the jazz pianist's scale exercise."],
        [Hit("L", 0, 2, chord("F3", "A3", "C4", "E4")), Hit("L", 2, 2, chord("F3", "A3", "B3", "E4")),
         Hit("L", 4, 4, chord("E3", "G3", "B3", "D4"))],
        chords=[(0, "Dm7"), (2, "G7"), (4, "Cmaj7")], bpm=80,
        on_organ="Hold each voicing legato in the left hand and give the roots ([D], [G], [C]) to the pedals.",
        say=[(0, "ii"), (2, "V"), (4, "I")]),
    Style(
        "Quartal Voicings", "Chords stacked in fourths, moved up and down the scale.",
        "Instead of thirds, stack fourths: [D]-[G]-[C], [E]-[A]-[D]. Moved in parallel along the [C major] scale "
        "over a [C] and [G] in the bass, they sound open and modern, neither major nor minor.",
        "Modal jazz, fusion, some new wave keyboard parts.",
        ["Keep the same hand shape and move it a step at a time: [D] [G] [C], [E] [A] [D], [F] [B] [E], [E] [A] [D].",
         "[F] – [B] is the one fourth in [C] that's a half step wider (a tritone): it works as a passing shape.",
         "The left hand holds an open fifth, [C] and [G], under it all."],
        [Hit("L", 0, 8, chord("C2", "G2")), Hit("R", 0, 2, chord("D4", "G4", "C5")),
         Hit("R", 2, 2, chord("E4", "A4", "D5")), Hit("R", 4, 1, chord("F4", "B4", "E5")),
         Hit("R", 5, 1, chord("E4", "A4", "D5")), Hit("R", 6, 2, chord("D4", "G4", "C5"))],
        chord="C (fourths)", swing=True, bpm=96,
        on_organ="Lovely on organ: hold the open fifth on the pedals and let the fourths ring legato.",
        say=[(0, "D G C"), (2, "E A D"), (4, "F B E"), (5, "E A D"), (6, "D G C")]),
    Style(
        "Locked Hands", "The tune on top, a chord under every note, doubled an octave down.",
        "A block-chord way to play a melody: every melody note gets three chord notes packed under "
        "it in the right hand, and the left hand doubles the melody an octave below, so the hands "
        "move together, locked. Here the tune [E] [G] [A] [G] | [E] [C] on [C6] ([C] [E] [G] [A]).",
        "Swing and big-band piano, vocal-group arrangements.",
        ["The right hand's top finger plays the tune; the chord notes fill in just under it.",
         "The left hand plays the tune too, an octave lower, exactly with the right.",
         "Start slowly, one melody note at a time, saying its name."],
        [Hit("R", s, length, chord(*v)) for s, length, v in (
            (0, 1, ("G4", "A4", "C5", "E5")), (1, 1, ("A4", "C5", "E5", "G5")), (2, 1, ("C5", "E5", "G5", "A5")),
            (3, 1, ("A4", "C5", "E5", "G5")), (4, 2, ("G4", "A4", "C5", "E5")), (6, 2, ("E4", "G4", "A4", "C5")))]
        + [Hit("L", s, length, (n(x),)) for s, length, x in
           ((0, 1, "E4"), (1, 1, "G4"), (2, 1, "A4"), (3, 1, "G4"), (4, 2, "E4"), (6, 2, "C4"))],
        chord="C6", swing=True, bpm=108,
        on_organ="Play it with both hands on the upper manual, or the right hand alone, with a full drawbar sound.",
        say=[(0, "E"), (1, "G"), (2, "A"), (3, "G"), (4, "E"), (6, "C")]),
]

SHEET = Sheet("Jazz Accompaniment", "Jazz", "Jazz accompaniment, on one chord",
              "Eight jazz ways to accompany, on [C] ([Cmaj7], [C6] or [F7] where the style needs them). Most are "
              "swung: play the eighths long-short. The rootless voicings leave the root to a bass player.",
              STYLES, "accompaniment_jazz_examples")
