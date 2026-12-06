# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The Latin and Caribbean accompaniment study sheet: montuno, bossa nova,
tresillo and habanera, tumbao, samba bass, reggae skank, cumbia and tango,
on a C chord (and the chord a style needs to move to), drawn like
accompaniment.pdf.

    python -m just_fantastic.study accompaniment-latin --output output/study/accompaniment_latin.pdf
"""

from __future__ import annotations

from just_fantastic.accompaniment import Hit, Sheet, Style, chord, each_bar

C_UP = chord("E4", "G4", "C5")
G_UP = chord("D4", "G4", "B4")
CMAJ9 = chord("E4", "G4", "B4", "D5")  # Cmaj7 with the 9th on top, no root: the bass has it
CM_UP = chord("Eb4", "G4", "C5")


def _octaves(start: float, length: float, name: str) -> Hit:
    """A right-hand note doubled an octave up."""
    low = chord(name)[0]
    return Hit("R", start, length, (low, low + 12))


STYLES: list[Style] = [
    Style(
        "Montuno", "Two bars of offbeat octaves that weave through the chords.",
        "The piano figure of son and salsa: two bars of eighths in octaves, mostly off the beat, "
        "outlining each chord and anticipating the next one by an eighth. It's set to the clave, the "
        "two-bar rhythm the whole band follows; this one sits on the 2-3 side, starting on the bar "
        "with the clave's two notes.",
        "Son, salsa, mambo, Latin jazz, Latin rock and Latin soul.",
        ["The [B] on the \"& of 4\" in bar 1 is [G7] arriving early: let it ring into bar 2. The [E] does the same into [C].",
         "Play the octaves with thumb and little finger, the wrist loose; the hand barely moves.",
         "Learn the right hand alone at a slow tempo, then add the bass on 1, the \"& of 2\" and 4."],
        [_octaves(0, 0.5, "C4"), _octaves(0.5, 0.5, "E4"), _octaves(1.5, 0.5, "G4"), _octaves(2.5, 0.5, "E4"),
         _octaves(3.5, 0.5, "B3"),
         _octaves(4.5, 0.5, "D4"), _octaves(5.5, 0.5, "F4"), _octaves(6.5, 0.5, "D4"), _octaves(7.5, 0.5, "E4")]
        + [Hit("L", 0, 1.5, chord("C3")), Hit("L", 1.5, 1.5, chord("G2")), Hit("L", 3, 1, chord("G2")),
           Hit("L", 4, 1.5, chord("G2")), Hit("L", 5.5, 1.5, chord("D3")), Hit("L", 7, 1, chord("C3"))],
        chords=[(0, "C"), (4, "G7")], bpm=100,
        say=[(3.5, "early"), (7.5, "early")],
        on_organ="Works very well on organ, as in Latin soul and boogaloo: a bright, percussive sound, "
                 "every note short, the bass on the pedals."),
    Style(
        "Bossa Nova Comp", "Soft seventh chords on a syncopated two-bar cell over a thumb bass.",
        "The thumb (here the left hand) plays the root on 1 and the 5th on 3 like a soft bass, while "
        "the fingers play a seventh or ninth chord on a two-bar syncopated rhythm. It is quiet, "
        "straight (never swung) and the same every two bars.",
        "Bossa nova, light jazz, lounge pop.",
        ["Count eighths: the chords fall on 1, the \"& of 2\" and 4, then on 2 and the \"& of 3\".",
         "The chord has no root and no 5th: [E] [G] [B] [D] is [Cmaj7] with a 9th on top; the bass gives the root.",
         "Keep it soft and even; it should sound like a guitar brushed with the fingers."],
        each_bar("L", [(0, 2, chord("C3")), (2, 2, chord("G2"))])
        + [Hit("R", s, 0.75, CMAJ9) for s in (0, 1.5, 3, 5, 6.5)],
        chord="Cmaj9", bpm=120,
        on_organ="Use a soft flute sound with no percussion and put the root and 5th on the pedals."),
    Style(
        "Tresillo, Habanera", "3 + 3 + 2 in the left hand; then the habanera's four notes.",
        "Two old Afro-Cuban bass rhythms. The tresillo plays on 1, the \"& of 2\" and 4, eighths grouped "
        "3 + 3 + 2, on the root, 5th and 5th. The habanera adds beat 3: root, 5th, octave, 5th on 1, "
        "the \"& of 2\", 3 and 4.",
        "The habanera and older tango, New Orleans music, early rock and roll, and countless pop grooves.",
        ["Bar 1, tresillo: count eight eighths and play on 1, 4 and 7: ONE two three FOUR five six SEV-en eight.",
         "Bar 2, habanera: the same, plus beat 3 (the fifth eighth).",
         "Keep it straight, never swung; the right hand just holds the chord."],
        [Hit("L", 0, 1.5, chord("C3")), Hit("L", 1.5, 1.5, chord("G3")), Hit("L", 3, 1, chord("G3")),
         Hit("L", 4, 1.5, chord("C3")), Hit("L", 5.5, 0.5, chord("G3")), Hit("L", 6, 1, chord("C4")),
         Hit("L", 7, 1, chord("G3")),
         Hit("R", 0, 4, C_UP), Hit("R", 4, 4, C_UP)],
        bpm=92, say=[(0, "tre-"), (1.5, "si-"), (3, "llo"), (4, "ha-"), (5.5, "ba-"), (6, "ne-"), (7, "ra")]),
    Style(
        "Tumbao Bass", "No new note on 1: the bass anticipates every chord.",
        "The bass of son and salsa, played here by the left hand. After the first bar there's no "
        "new note on beat 1: the 5th comes on the \"& of 2\" and the next chord's root on 4, held "
        "over the barline. The bass is always a beat ahead of the harmony.",
        "Son, salsa, mambo, Latin jazz and Latin rock.",
        ["Bar 1 starts on [C] for the downbeat; from then on, beat 1 is a held note, not a new one.",
         "Beat 4 is the next chord's root: [F2] in bar 1 (for [F]), [C2] in bar 2 (for [C] again). Hold it across the barline.",
         "Don't play it under another part that hammers roots on beat 1: the two will smear."],
        [Hit("L", 0, 1.5, chord("C3")), Hit("L", 1.5, 1.5, chord("G2")), Hit("L", 3, 1, chord("F2")),
         Hit("L", 5.5, 1.5, chord("C3")), Hit("L", 7, 1, chord("C2")),
         Hit("R", 0, 4, C_UP), Hit("R", 4, 4, chord("F4", "A4", "C5"))],
        chords=[(0, "C"), (4, "F")], bpm=100, say=[(1.5, "5th"), (3, "next root"), (5.5, "5th"), (7, "next root")]),
    Style(
        "Bossa-Samba Bass", "Root, pickup, 5th, pickup; samba is the same twice as fast.",
        "The bass under bossa nova: the root as a dotted quarter on 1, an eighth pickup on the \"& of 2\", "
        "the 5th as a dotted quarter on 3, and a pickup on the \"& of 4\" leading back to the root. "
        "Samba plays the same pattern twice as fast, as in bar 2.",
        "Bossa nova, samba, soft pop and light jazz.",
        ["Bar 1, bossa: [C] – [G] – [G] – [C], long-short-long-short.",
         "Bar 2, samba: the same four notes in each half of the bar, in sixteenths.",
         "Lean on beats 1 and 3 (the long notes); the pickups are light."],
        [Hit("L", 0, 1.5, chord("C3")), Hit("L", 1.5, 0.5, chord("G2")), Hit("L", 2, 1.5, chord("G2")),
         Hit("L", 3.5, 0.5, chord("C3"))]
        + [Hit("L", 4 + h * 2 + s, length, chord(name)) for h in range(2)
           for s, length, name in ((0, 0.75, "C3"), (0.75, 0.25, "G2"), (1, 0.75, "G2"), (1.75, 0.25, "C3"))],
        bpm=96, split=4, say=[(0, "bossa"), (4, "samba")]),
    Style(
        "Reggae Skank", "A short chord on 2 and 4; in ska, on every offbeat.",
        "The skank is a short, clipped chord in the middle of the keyboard off the beat: on 2 and 4 in "
        "reggae (bar 1), on every \"&\" in ska (bar 2). Nothing on the beats: the bass and drums have those.",
        "Reggae, ska, rocksteady and two-tone new wave.",
        ["Play the chord and let go at once, as if the keys were hot.",
         "Bar 1 is reggae (2 and 4); bar 2 is ska, every \"&\", and faster in practice.",
         "Never put a chord on a beat: the gaps are the style."],
        [Hit("R", s, 0.3, C_UP) for s in (1, 3)] + [Hit("R", 4 + b + 0.5, 0.25, C_UP) for b in range(4)],
        bpm=80, say=[(1, "chop"), (3, "chop"), (4.5, "&"), (5.5, "&"), (6.5, "&"), (7.5, "&")],
        on_organ="The organ skank is exactly this, in the right hand; add the bubble in the left (see Reggae "
                 "Bubble in accompaniment_organ.pdf)."),
    Style(
        "Cumbia", "A half note on the root, then the 3rd and the 5th; offbeat chords above.",
        "The cumbia bass: a half note on the root, then quarter notes on the 3rd and 5th on beats 3 and 4. "
        "Above it the right hand plays short chords on every offbeat, like the scraper in the band. "
        "Cumbia usually swings between I and V, here [C] and [G].",
        "Cumbia from Colombia and its versions across Latin America.",
        ["Left hand: [C] (2 beats) [E] [G], then [G] (2 beats) [B] [D].",
         "Right hand: a short chord on every \"&\", even and light.",
         "Feel it in two: a slow ONE ... TWO under the busy offbeats."],
        [Hit("L", 0, 2, chord("C3")), Hit("L", 2, 1, chord("E3")), Hit("L", 3, 1, chord("G3")),
         Hit("L", 4, 2, chord("G2")), Hit("L", 6, 1, chord("B2")), Hit("L", 7, 1, chord("D3"))]
        + [Hit("R", b + 0.5, 0.35, C_UP) for b in range(4)] + [Hit("R", 4 + b + 0.5, 0.35, G_UP) for b in range(4)],
        chords=[(0, "C"), (4, "G")], bpm=92,
        on_organ="Cumbia is often played on organ or accordion: a reedy sound, the offbeat chords short."),
    Style(
        "Tango and Milonga", "Four strong, detached beats; then the habanera lilt.",
        "Tango marcato marks all four beats with short, heavy chords, the bass on the root (1 and 3) "
        "and the 5th (2 and 4), with a chromatic slide into the next downbeat. The milonga, tango's "
        "quicker cousin, uses the habanera rhythm instead (bar 2). Tango is usually minor; this one is on [Cm].",
        "Argentine tango, milonga, and tango color in film and stage music.",
        ["Bar 1: every beat detached and accented, as if stamping; the [B] on the \"& of 4\" slides into [C].",
         "Bar 2: the bass plays the habanera, [C] [G] [C] [G] on 1, the \"& of 2\", 3 and 4.",
         "Make the short notes really short: tango's drama is in the silences."],
        [Hit("L", b, 0.5, chord(name)) for b, name in ((0, "C3"), (1, "G2"), (2, "C3"), (3, "G2"))]
        + [Hit("L", 3.5, 0.5, chord("B2"))]
        + [Hit("R", b, 0.5, CM_UP) for b in range(4)]
        + [Hit("L", 4, 1.5, chord("C3")), Hit("L", 5.5, 0.5, chord("G3")), Hit("L", 6, 1, chord("C4")),
           Hit("L", 7, 1, chord("G3")), Hit("R", 4, 1.5, CM_UP), Hit("R", 6, 2, CM_UP)],
        chord="Cm", bpm=104, say=[(0, "marcato"), (3.5, "slide"), (4, "milonga")]),
]


SHEET = Sheet("Latin Accompaniment", "Latin", "Latin and Caribbean grooves",
              "Eight rhythms from Cuba, Brazil, Jamaica, Colombia and Argentina, each on [C] (moving to the "
              "chord it needs). Most are about the bass rhythm: learn the left hand first, slowly and "
              "straight, then add the right.",
              STYLES, "accompaniment_latin_examples")
