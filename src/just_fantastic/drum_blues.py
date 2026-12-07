# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drum Styles: Blues. Grooves from notes/drumming/styles.md section 7 (7A is the
Drumming pages' "shuffle"; 7B, 7C and the fill), styles-more.md 23A-23B, and the
half-time shuffle confirmed in verify-soul-funk-gospel.md (10, sketch D32); the
history blurb from history.md; drummers from the verify files' safe-to-publish
lists. Generic teaching patterns, not transcriptions.
"""

from __future__ import annotations

from just_fantastic.drum_styles import Example, Page, Sheet, add_sheet
from just_fantastic.drums import TryThis, groove, register

LAYERS = [("Kick", [36]), ("+ Snare", [38]), ("+ Hi-hat", [42, 51])]


def _g(*args, **kw):
    g = groove(*args, **kw)
    register(g)
    return g


_g("blues-double-shuffle", "Double shuffle", """
steps=12 bpm=80-130
Ride Cymbal 1 (51)    RH | a.n a.n a.n a.n
Acoustic Snare (38)   LH | g.g a.g g.g a.g
Bass Drum 1 (36)      RF | n.. n.. n.. n..
""", bpm=112, kit="Room", layers=[("Kick", [36]), ("+ Ride", [51]), ("+ Snare", [38])], tries=[
    TryThis("Backbeat only", "Take the ghosts out: the plain shuffle with a kick on every beat.",
            rows={38: ("LH", "... a.. ... a..")}),
    TryThis("On the hi-hat", "The right hand moves to the closed hi-hat: tighter, for a verse.",
            rows={51: ("RH", ""), 42: ("RH", "a.n a.n a.n a.n")}),
], summary="Both hands shuffle: the ride long-short, the snare ghosting the same rhythm, a kick on every beat.")

_g("blues-slow-12-8", "Slow blues in 12/8", """
steps=12 bpm=50-70
Closed Hi-Hat (42)    RH | ann ann ann ann
Acoustic Snare (38)   LH | ... a.. ... a..
Bass Drum 1 (36)      RF | n.. ..n n.. ...
""", bpm=60, kit="Room", layers=LAYERS, tries=[
    TryThis("Lay it back", "The backbeat a touch late, as slow blues drummers play it.", offsets={38: 20}),
    TryThis("Ride the triplets", "The triplets on the ride for the guitar solo.",
            rows={42: ("RH", ""), 51: ("RH", "ann ann ann ann")}),
], summary="Every triplet on the hi-hat, the first of each three accented, a heavy backbeat.")

_g("blues-chicago-straight", "Chicago straight eighths", """
steps=16 bpm=90-140
Closed Hi-Hat (42)    RH | a.n. a.n. a.n. a.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | s... .... s... ....
""", bpm=116, kit="Room", swing=54, swing_unit=8, layers=LAYERS, tries=[
    TryThis("Shuffle", "Swing it all the way: the eighths become a shuffle.", swing=66),
    TryThis("Ride it", "The eighths on the ride, for a solo chorus.",
            rows={42: ("RH", ""), 51: ("RH", "a.n. a.n. a.n. a.n.")}),
    TryThis("Lump", "A kick on the \"&\" of 2 pushes into beat 3.", rows={36: ("RF", "s... ...s s... ....")}),
], summary="Even eighths, a soft kick on 1 and 3 and a heavy backbeat, with a trace of swing.")

_g("blues-boogie", "Boogie", """
steps=12 bpm=100-140
Closed Hi-Hat (42)    RH | a.n a.n a.n a.n
Acoustic Snare (38)   LH | ... a.. ... a..
Bass Drum 1 (36)      RF | n.. ..s n.. ..s
""", bpm=120, kit="Room", layers=LAYERS, tries=[
    TryThis("Plain shuffle", "Take out the pickup kicks.", rows={36: ("RF", "n.. ... n.. ...")}),
    TryThis("Four on the floor", "The pickups move onto beats 2 and 4.", rows={36: ("RF", "n.. n.. n.. n..")}),
    TryThis("Ride", "The shuffle on the ride.", rows={42: ("RH", ""), 51: ("RH", "a.n a.n a.n a.n")}),
], summary="A shuffle whose kick copies the boogie bass line's pickups into beats 1 and 3.")

_g("blues-half-time-shuffle", "Half-time shuffle", """
steps=12 bpm=80-110
Closed Hi-Hat (42)    RH | a.n a.n a.n a.n
Acoustic Snare (38)   LH | .g. .g. ag. .g.
Bass Drum 1 (36)      RF | n.. ..n ... ...
""", bpm=92, kit="Room", layers=[("Kick", [36]), ("+ Backbeat", [38]), ("+ Hi-hat", [42])], tries=[
    TryThis("No ghosts", "Only the backbeat on 3: hear what the ghost notes add.", rows={38: ("LH", "... ... a.. ...")}),
    TryThis("Full time", "The backbeat back on 2 and 4, ghosts and all.", rows={38: ("LH", ".g. ag. .g. ag.")}),
], summary="A shuffle with the backbeat on 3 and ghost notes in every gap of the hi-hat.")

_g("blues-fill-pickup", "Triplet pickup", """
steps=12 bpm=50-130
Crash Cymbal 1 (49)   RH  | ... ... ... ... | ... ... ... ... | a.. ... ... ...
Closed Hi-Hat (42)    RH  | a.n a.n a.n a.n | a.n a.n a.. ... | ... a.n a.n a.n
Acoustic Snare (38)   LH  | ... a.. ... a.. | ... a.. ... ... | ... a.. ... a..
Acoustic Snare (38)   R/L | ... ... ... ... | ... ... ... nn. | ... ... ... ...
Low Floor Tom (41)    RH  | ... ... ... ... | ... ... ... ..a | ... ... ... ...
Bass Drum 1 (36)      RF  | n.. ... n.. ... | n.. ... n.. ... | a.. ... n.. ...
""", bpm=100, kit="Room", summary="A bar of shuffle, then the last beat of the next as a triplet from the snare to "
   "the floor tom, landing on the crash.")

BLUES = add_sheet(Sheet(
    "blues", "Blues", 110, "#3A5BC7",
    "The shuffle in all its forms, slow 12/8, and the straight Chicago backbeat.",
    intro=["Blues drumming lives on the triplet grid: three steps to a beat, the shuffle's long-short on the cymbal "
           "and a heavy backbeat on 2 and 4. The grooves here are the shuffle with one thing changed: both hands "
           "shuffling, every triplet played, the kick copying the bass, or the backbeat moved to 3.",
           "The drums serve the twelve-bar form: hold the groove, and save the fill for the turnaround. The Room kit "
           "suits it."],
    where=["The shuffle is older than the blues band: a drum teacher's survey calls it common to country, jazz, "
           "ragtime and blues. In 1950s Chicago a jazz-trained drummer became what one historian calls \"a creator "
           "of much of the rhythmic structure of Chicago blues, especially its backbeat\"."],
    drummers=[("Earl Palmer", "in his own words, the move from a shuffle to straight eighths"),
              ("John Bonham", "a half-time shuffle with ghost notes")],
    pages=[
        Page("shuffle", "", "The shuffle", "Long-short on the hi-hat, kick on 1 and 3, a heavy backbeat.",
             body=["The hi-hat plays the first and third step of each triplet, long then short. The kick plays 1 and "
                   "3 and the snare cracks on 2 and 4.",
                   "A shuffle is rarely an exact triplet: fast ones tighten towards even eighths, slow ones lean "
                   "later."],
             listen=["The long-short in the hi-hat.", "Try this, Kick on every beat: heavier, more Chicago."],
             examples=[Example("The shuffle", "shuffle")],
             research=["A rhythm library describes the blues shuffle as a triplet feel with the hi-hat or ride on "
                       "the first and third of each triplet."]),
        Page("double-shuffle", "", "Double shuffle", "Both hands shuffle; only 2 and 4 crack.",
             body=["The left hand plays the shuffle rhythm on the snare too, ghosted except on the backbeat, and the "
                   "kick plays every beat. It drives harder than the plain shuffle without getting louder.",
                   "Keep the ghosts very soft: if they rise, the backbeat disappears."],
             listen=["The rustle of ghost notes under the ride.", "Try this, Backbeat only: the ghosts gone."],
             examples=[Example("Double shuffle", "blues-double-shuffle")],
             research=["A percussion society's teaching blog gives three versions of the shuffle, the second with "
                       "more snare notes, and calls the shuffle common to country, jazz, ragtime and blues."]),
        Page("slow-12-8", "", "Slow blues in 12/8", "Every triplet on the hi-hat and a heavy backbeat.",
             body=["Four beats of three, all twelve played on the hi-hat with the first of each three accented. The "
                   "backbeat is big and can sit a little late; the kick adds a pickup into beat 3.",
                   "The tempo counts the four big beats, so the numbers are low."],
             listen=["The hi-hat's \"one-two-three\" on every beat.", "Try this, Lay it back: the snare 20 ms late."],
             examples=[Example("Slow blues in 12/8", "blues-slow-12-8")],
             research=["A rhythm library describes slow blues with the full triplet audible and the backbeat on 2 "
                       "and 4."],
             note="Tempo in dotted quarter notes."),
        Page("chicago-straight", "", "Chicago straight eighths", "Even eighths and a fat backbeat under a band that "
             "may shuffle.",
             body=["The plainest beat here: kick on 1 and 3, a heavy backbeat, eighths on the hi-hat. The backbeat "
                   "is the loudest thing in the bar and the kick is soft.",
                   "The band often shuffles while the drums play straight; a little swing (about 54%) keeps them from "
                   "fighting."],
             listen=["The backbeat over a soft kick.", "Try this, Shuffle: the same notes at 66% swing."],
             examples=[Example("Chicago straight eighths", "blues-chicago-straight")]),
        Page("boogie", "", "Boogie", "A shuffle whose kick doubles the boogie bass line.",
             body=["The kick adds the pickups of the boogie bass line, the last triplet of beats 2 and 4, into 1 and 3. "
                   "Lock it to the bass or the pianist's left hand: the line is theirs and the drums double it.",
                   "Keep the pickups softer than the kicks they lead into."],
             listen=["The kick's \"da-DUM\" into 1 and 3.", "Try this, Plain shuffle: the pickups gone."],
             examples=[Example("Boogie", "blues-boogie")]),
        Page("half-time-shuffle", "", "Half-time shuffle", "The backbeat on 3 and ghost notes in every gap.",
             body=["The hi-hat plays the shuffle, the snare cracks once, on beat 3, and soft ghost notes fill the "
                   "middle step of every triplet. The kick plays 1 and the last triplet of beat 2, leading into the "
                   "backbeat.",
                   "There is no one fixed pattern: move the ghosts and kicks, and keep the swing loose."],
             listen=["One loud snare, on 3.", "The ghost notes between the hi-hat notes."],
             examples=[Example("Half-time shuffle", "blues-half-time-shuffle")],
             research=["Two rhythm-library lessons describe the half-time shuffle: hi-hat on the first and third of "
                       "each triplet, the main snare accent on beat 3, quiet ghost notes inside the triplets, the kick "
                       "on 1 and the last triplet of 2. They add that there is no single required pattern."],
             note="The tempo range is this page's choice."),
        Page("fill", "", "Fill: triplet pickup", "The last beat as a triplet, snare to floor tom, into the crash.",
             body=["The groove runs until the last beat of the bar, then the hands play a triplet: two on the snare "
                   "and an accent on the floor tom, landing on the crash with the kick.",
                   "In a twelve-bar blues it goes in bar 12, the turnaround, to bring the band back to the top."],
             listen=["The hi-hat stops for one beat.", "The crash and kick together on the 1."],
             kind="fills", examples=[Example("Triplet pickup", "blues-fill-pickup")]),
    ],
))
