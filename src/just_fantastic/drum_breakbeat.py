# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drum Styles: Breakbeat and Drum & Bass. Grooves from notes/drumming/styles.md (10A-10C
and the fill), which were changed on purpose so that none matches a famous sampled break
(decision 86: no classic breaks are taught or named); the history blurb from history.md,
with the famous break it mentions left out; the drummer from the verify files'
safe-to-publish lists. Generic teaching patterns, not transcriptions.
"""

from __future__ import annotations

from just_fantastic.drum_styles import Example, Page, Sheet, add_sheet
from just_fantastic.drums import TryThis, groove, register

LAYERS = [("Kick", [36]), ("+ Snare", [38]), ("+ Hi-hat", [42, 46])]


def _g(*args, **kw):
    g = groove(*args, **kw)
    register(g)
    return g


_g("breakbeat-funk", "Breakbeat", """
steps=16 bpm=100-140
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n...
Open Hi-Hat (46)      RH | .... .... .... ..n.
Acoustic Snare (38)   LH | .... a..g .g.. a..g
Bass Drum 1 (36)      RF | n... ..n. ..n. ....
""", bpm=104, kit="Room", swing=54, layers=LAYERS, tries=[
    TryThis("No ghosts", "Take out the soft snare notes: it stops sounding like a drummer.",
            rows={38: ("LH", ".... a... .... a...")}),
    TryThis("Speed it up", "The same pattern at 160: the way jungle producers sped breaks up.", bpm=160),
    TryThis("Straight", "Swing off.", swing=50),
], summary="A funk drummer's bar: eighth hats opening at the end, ghost notes around the backbeat, lightly swung.")

_g("breakbeat-jungle", "Jungle break", """
steps=16 bpm=150-165
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | ..g. a... .g.. ..a.
Bass Drum 1 (36)      RF | n... ..n. ...n ....
""", bpm=160, kit="Room", layers=LAYERS, tries=[
    TryThis("Second snare on 4", "Put the second snare back on beat 4: the displacement was the point.",
            rows={38: ("LH", "..g. a... .g.. a...")}),
    TryThis("At funk tempo", "The same hits at 104: a plain, rather odd funk bar.", bpm=104),
], summary="Hits cut apart and put back in a new order at 160: the second snare lands an eighth late.")

_g("breakbeat-two-step", "Drum & bass two-step", """
steps=16 bpm=170-176
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a..g .... a...
Bass Drum 1 (36)      RF | a... .... ..n. ....
""", bpm=174, kit="Electronic", layers=LAYERS, tries=[
    TryThis("Half-time", "One snare, on beat 3, at the same tempo: half-time drum & bass.",
            rows={38: ("LH", ".... .... a... ....")}),
    TryThis("Kick before 3", "The second kick on the last sixteenth before beat 3.",
            rows={36: ("RF", "a... ...n .... ....")}),
    TryThis("Late second snare", "The second snare an eighth late, on the \"&\" of 4.",
            rows={38: ("LH", ".... a..g .... ..a.")}),
], summary="Two kicks and two snares at about 170: the second kick an eighth before the second snare.")

_g("breakbeat-fill", "Snare rush", """
steps=16 bpm=150-176
Closed Hi-Hat (42)    RH  | n.n. n.n. n.n. n.n. | n.n. n.n. .... ....
Acoustic Snare (38)   LH  | .... a..g .... a... | .... a... .... ....
Acoustic Snare (38)   R/L | .... .... .... .... | .... .... ..n. gnna
Bass Drum 1 (36)      RF  | a... .... ..n. .... | a... .... n... ....
""", bpm=172, kit="Electronic", summary="A bar of two-step, then the hats stop and the snare rushes into the 1.")

BREAKBEAT = add_sheet(Sheet(
    "breakbeat", "Breakbeat and Drum & Bass", 140, "#0090FF",
    "Funk drumming looped, cut up and sped up.",
    intro=["A breakbeat is a bar of a funk drummer's playing: busy, swung a little, full of ghost notes. Hip-hop "
           "looped such bars; jungle sped them up to around 160 and put the hits in a new order; drum & bass, at "
           "around 170, settled on the plainer two-step.",
           "The grooves here are generic patterns in that style, not copies of any record. Use the Room kit for the "
           "break sounds and the Electronic kit for drum & bass."],
    where=["A \"break\" is the few bars where a record drops to drums alone. DJs looped breaks for dancers, and "
           "hip-hop producers sampled them. In Britain in the early 1990s, in the rave scene and Jamaican "
           "sound-system culture, producers sped breaks up, cut them into single hits and put the hits back in a "
           "new order: jungle, and from the mid-1990s drum & bass."],
    research=["A production guide (2022): jungle was built by slicing funk breakbeats and resequencing them at "
              "around 160 bpm."],
    drummers=[("Clyde Stubblefield", "among the most sampled drummers")],
    pages=[
        Page("breakbeat", "", "Breakbeat", "A funk drummer's bar, the kind producers loop.",
             body=["Hats on the eighths, opening at the end of the bar; the snare on 2 and 4 with ghost notes around "
                   "it; a kick on 1 and two more on the off-beats. Every hit has its own loudness: that is what makes a "
                   "programmed break sound like a drummer.",
                   "Played at 100-140 it is the sound of sampled hip-hop and big beat. Do not copy a named break: "
                   "this one was changed on purpose so that it matches none."],
             listen=["The ghost notes around the snare.", "The open hat at the end of the bar."],
             examples=[Example("Breakbeat", "breakbeat-funk")]),
        Page("jungle", "", "Jungle break", "The break cut apart, put back in a new order, and sped up.",
             body=["At about 160 the hits of a break are re-ordered: here the second snare moves an eighth late, onto "
                   "the \"&\" of 4, and a kick on the \"a\" of 3 comes just before it. The hat keeps eighths underneath.",
                   "Producers got this sound by programming at funk tempo and then raising the tempo, not by writing "
                   "fast patterns from nothing."],
             listen=["The late second snare.", "Try this, At funk tempo: the same hits slowed down."],
             examples=[Example("Jungle break", "breakbeat-jungle"),
                       Example("Breakbeat, for comparison", "breakbeat-funk")],
             note="A generic pattern; the programming tip is common practice."),
        Page("two-step", "", "Drum & bass two-step", "Two kicks, two snares, at about 170.",
             body=["The plainest drum & bass pattern: snares on 2 and 4, a kick on 1 and another on the \"&\" of 3, an "
                   "eighth before the second snare. Variations move the second snare an eighth either way.",
                   "For half-time drum & bass, keep the tempo and play one snare on beat 3."],
             listen=["The kick just before the second snare.", "Try this, Half-time: the same speed, half the weight."],
             examples=[Example("Two-step", "breakbeat-two-step")],
             research=["A production guide (2022): at about 170, snares on 2 and 4, the second kick an eighth before "
                       "the second snare; half-time puts one snare on beat 3."]),
        Page("fill", "", "Fill: snare rush", "The hats stop and the snare rushes into the 1.",
             body=["A bar of two-step, then on beat 3 of the next bar the hats stop and the snare plays a short burst "
                   "of sixteenths, soft to loud, into the 1.",
                   "In sampled styles the fill is usually an edit of the break itself: repeat one slice, or restart "
                   "the bar early."],
             listen=["The hats dropping out.", "The last snare, the loudest."],
             kind="fills", examples=[Example("Snare rush", "breakbeat-fill")],
             note="Common practice."),
    ],
))
