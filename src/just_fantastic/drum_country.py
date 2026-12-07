# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drum Styles: Country. Grooves from notes/drumming/styles.md section 8 (8A-8C
and the fill) and styles-more.md 24A-24C; the history blurb from history.md;
drummers from the verify files' safe-to-publish lists. Generic teaching
patterns, not transcriptions. The hambone beat is named after the folk rhythm
only, never a record.
"""

from __future__ import annotations

from just_fantastic.drum_styles import Example, Page, Sheet, add_sheet
from just_fantastic.drums import TryThis, groove, register

TRAIN = "nnan nnan nnan nnan"


def _g(*args, **kw):
    g = groove(*args, **kw)
    register(g)
    return g


_g("country-train-beat", "Train beat", f"""
steps=16 bpm=90-130
Acoustic Snare (38)   R/L | {TRAIN}
Bass Drum 1 (36)      RF  | n... n... n... n...
Pedal Hi-Hat (44)     LF  | ..n. ..n. ..n. ..n.
""", bpm=112, kit="Brush", layers=[("Kick", [36]), ("+ Hi-hat foot", [44]), ("+ Snare stream", [38])], tries=[
    TryThis("Chugga-chugga", "An extra left-hand accent on every other beat gives the lope.",
            rows={38: ("R/L", "nnan nnaa nnan nnaa")}),
    TryThis("Kick with the bass", "Kick on 1 and 3 only, as a bass playing root and fifth would.",
            rows={36: ("RF", "n... .... n... ....")}),
    TryThis("Flat stream", "No accents at all: the train loses its backbeat.", rows={38: ("R/L", "nnnn nnnn nnnn nnnn")}),
], summary="Both hands on the snare in an even stream, the right hand accenting each \"&\".")

_g("country-two-beat", "Two-beat with side stick", """
steps=16 bpm=90-130
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Side Stick (37)       LH | .... n... .... n...
Bass Drum 1 (36)      RF | n... .... n... ....
""", bpm=116, layers=[("Kick", [36]), ("+ Side stick", [37]), ("+ Hi-hat", [42])], tries=[
    TryThis("Full snare", "The backbeat on the snare instead of the rim: the same beat, now rock.",
            rows={37: ("LH", ""), 38: ("LH", ".... a... .... a...")}),
    TryThis("Ride", "The eighths on the ride for the chorus.", rows={42: ("RH", ""), 51: ("RH", "n.n. n.n. n.n. n.n.")}),
], summary="Kick on 1 and 3 with the bass, a side stick on 2 and 4, eighths on the hi-hat.")

_g("country-shuffle", "Country shuffle", """
steps=12 bpm=90-140
Closed Hi-Hat (42)    RH | n.g n.g n.g n.g
Side Stick (37)       LH | ... n.. ... n..
Bass Drum 1 (36)      RF | s.. ... s.. ...
""", bpm=116, kit="Jazz", layers=[("Kick", [36]), ("+ Side stick", [37]), ("+ Hi-hat", [42])], tries=[
    TryThis("Blues it up", "A full snare backbeat and louder skip notes: the blues shuffle.",
            rows={37: ("LH", ""), 38: ("LH", "... a.. ... a.."), 42: ("RH", "a.n a.n a.n a.n")}),
    TryThis("Walk with the bass", "Soft kicks on 2 and 4 as well.", rows={36: ("RF", "s.. g.. s.. g..")}),
], summary="The blues shuffle with a lighter touch: a cross-stick, a whispered skip note, a soft kick.")

_g("country-waltz", "Country waltz", """
steps=12 beats=3 bpm=80-130
Closed Hi-Hat (42)    RH | n... n... n...
Side Stick (37)       LH | .... n... n...
Bass Drum 1 (36)      RF | n... .... ....
""", bpm=96, layers=[("Kick", [36]), ("+ Side stick", [37]), ("+ Hi-hat", [42])], tries=[
    TryThis("Pickup", "A soft kick on the \"&\" of 3 leads into the next bar.", rows={36: ("RF", "n... .... ..g.")}),
    TryThis("Hi-hat foot", "The right hand to the ride, the foot on 2 and 3.",
            rows={42: ("RH", ""), 51: ("RH", "n... n... n..."), 44: ("LF", ".... n... n...")}),
    TryThis("Eighths", "Soft hi-hat notes between the beats.", rows={42: ("RH", "n.g. n.g. n.g.")}),
], summary="\"Boom, chick, chick\": kick on 1, cross-stick on 2 and 3, quarter notes in the right hand.")

_g("country-hambone", "Hambone beat on the toms", """
steps=16 bpm=90-120
Low Floor Tom (41)    R/L | agga ggag ggag aggg
Bass Drum 1 (36)      RF  | n... n... n... n...
Maracas (70)          XP  | nnnn nnnn nnnn nnnn
""", bpm=104, kit="Room", swing=57, layers=[("Kick", [36]), ("+ Toms", [41]), ("+ Maracas", [70])], tries=[
    TryThis("Accents only", "Take the taps away to hear the bare rhythm.", rows={41: ("R/L", "a..a ..a. ..a. a...")}),
    TryThis("Two toms", "The last two accents on a higher tom answer the first three.",
            rows={41: ("R/L", "agga ggag gg.g .ggg"), 48: ("RH", ".... .... ..a. a...")}),
    TryThis("Backbeat", "Add a snare on 2 and 4 and it turns into ordinary rock.",
            rows={38: ("RH", ".... a... .... a..."), 41: ("LH", "a..a ..a. ..a. ....")}),
    TryThis("Straight", "Take the swing out.", swing=50),
], summary="A soft stream on the floor tom with the \"shave and a haircut\" rhythm accented, and maracas.")

_g("country-fill-accents", "Accents take over the bar", f"""
steps=16 bpm=90-130
Crash Cymbal 1 (49)   RH  | .... .... .... .... | .... .... .... .... | a... .... .... ....
Acoustic Snare (38)   R/L | {TRAIN} | nnan nnan nana aaaa | .... .... .... ....
Acoustic Snare (38)   L/R | .... .... .... .... | .... .... .... .... | .nan nnan nnan nnan
Bass Drum 1 (36)      RF  | n... n... n... n... | n... n... n... n... | a... n... n... n...
Pedal Hi-Hat (44)     LF  | ..n. ..n. ..n. ..n. | ..n. ..n. ..n. ..n. | ..n. ..n. ..n. ..n.
""", bpm=112, kit="Brush", summary="A bar of train beat, then the accents spread until every note is one, landing "
   "on the crash.")

COUNTRY = add_sheet(Sheet(
    "country", "Country", 120, "#A18072",
    "The train beat, the two-beat, the country shuffle and the waltz, played for dancers.",
    intro=["Country drumming is quiet, even and made for dancing. The kick follows the bass player's root and fifth, "
           "the backbeat is often a cross-stick instead of the full snare, and brushes are as common as sticks.",
           "The grooves here are the train beat, a stream of single strokes on the snare; the two-beat; the shuffle "
           "and the waltz with a light touch; and a folk rhythm played on the toms. The Brush kit gives the classic "
           "train sound."],
    where=["The Grand Ole Opry had no regular drummer until a Nashville session player took the chair; he is "
           "credited with more than 18,000 sessions and called \"a master of the country shuffle that he helped "
           "invent\". The train beat, a steady stream of single strokes on the snare with accents on the off-beats, "
           "is also played with brushes."],
    drummers=[("Buddy Harman", "put the drum set on country records"),
              ("Larrie Londin", "the mainstay drummer of Nashville recording")],
    pages=[
        Page("train-beat", "", "Train beat", "An even stream on the snare, accents on each \"&\".",
             body=["Both hands alternate on the snare in an even stream of sixteenths; the right hand accents each "
                   "\"&\", and those accents are the backbeat of a fast two-beat feel. The kick plays every beat and "
                   "the hi-hat foot ticks between.",
                   "Keep the unaccented notes low and identical: only the accents rise."],
             listen=["The steady chug of the stream.", "Try this, Chugga-chugga: one more accent every other beat."],
             examples=[Example("Train beat", "country-train-beat")],
             research=["A percussion society's teaching blog: the steady, even stream is the vital part, the bass "
                       "drum follows the bass guitar, and the accent is played by the right hand. A drum lesson "
                       "adds that it is also played with brushes."]),
        Page("two-beat", "", "Two-beat with side stick", "Kick with the bass on 1 and 3, the rim on 2 and 4.",
             body=["The honky-tonk beat: the kick doubles the bass's root and fifth on 1 and 3, a side stick marks 2 "
                   "and 4, and the hi-hat plays even eighths. It is the rock frame played softly, with the rim "
                   "instead of the snare."],
             listen=["The dry click of the side stick.", "Try this, Full snare: the same beat turns into rock."],
             examples=[Example("Two-beat with side stick", "country-two-beat")],
             note="A common teaching pattern."),
        Page("shuffle", "", "Country shuffle", "The blues shuffle with a lighter touch, for dancers.",
             body=["The same frame as the blues shuffle, played softer: a cross-stick instead of the snare, a "
                   "whispered skip note on the hi-hat, and a soft kick on 1 and 3 under a bass walking in four.",
                   "Play it quietly and evenly; the cross-stick is never louder than normal."],
             listen=["How quiet the skip notes are.", "Try this, Blues it up: the same notes, harder."],
             examples=[Example("Country shuffle", "country-shuffle")],
             research=["A percussion society's teaching blog gives three ways to play the country shuffle: a basic "
                       "one for slow and moderate tempos, one with more snare notes that is easier fast, and a "
                       "heavier one for slow tempos."]),
        Page("waltz", "", "Country waltz", "\"Boom, chick, chick\": kick on 1, cross-stick on 2 and 3.",
             body=["Three beats of four sixteenths, played straight. Beat 1 belongs to the bass and the kick; the "
                   "cross-stick plays 2 and 3, and the right hand plays quarter notes.",
                   "Keep 2 and 3 light so the bar swings round like the dance. Brushes suit it."],
             listen=["The weight on beat 1.", "Try this, Pickup: a soft kick leading into the next bar."],
             examples=[Example("Country waltz", "country-waltz")],
             research=["A percussion society's teaching blog gives one basic groove for \"just about any country "
                       "waltz\", with quarter notes in the right hand, embellished with hi-hat foot notes, extra bass "
                       "drum notes and snare ghosts, and brushes as an option."]),
        Page("hambone", "", "Hambone beat on the toms", "The \"shave and a haircut\" rhythm accented in a tom "
             "stream.",
             body=["Both hands play a soft, even stream on the floor tom and accent five notes: three, then two, the "
                   "rhythm of \"shave and a haircut, two bits\" and of the hambone body-percussion tradition. It is "
                   "the 3-2 clave from the Latin sheet.",
                   "No cymbals at all: toms, kick and maracas are the whole sound, with a strong swing."],
             listen=["The five accents.", "Try this, Accents only: the bare rhythm."],
             examples=[Example("Hambone beat on the toms", "country-hambone")],
             research=["A drum set styles encyclopedia (Thomakos, 2010) calls the beat essentially the 3-2 clave "
                       "played with a strong swing; maracas were a basic part of its sound."],
             note="Heard in 1950s rhythm and blues, 1960s rock and roll and garage rock, and since. The tom stream "
                  "is common practice."),
        Page("fill", "", "Fill: accents take over", "The accents spread through the stream until every note is one.",
             body=["The stream never stops: in the last half bar more and more notes are accented, until the last "
                   "beat is all accents, and the crash lands with the kick on the next 1.",
                   "It keeps the train moving while it builds; nothing drops out."],
             listen=["The accents crowding together.", "The crash on the 1, and the stream starting again."],
             kind="fills", examples=[Example("Accents take over the bar", "country-fill-accents")]),
    ],
))
