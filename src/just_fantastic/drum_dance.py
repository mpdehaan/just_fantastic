# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drum Styles: Disco, House and Techno. Grooves from notes/drumming/styles.md (2A-2D
and the fill) and styles-more.md (18A); the machine grid and the history blurbs from
history.md (Part 1, and G12 and G13 in Part 2); the drummer from the verify files'
safe-to-publish lists. Generic teaching patterns, not transcriptions.
"""

from __future__ import annotations

from just_fantastic.drum_styles import Example, Page, Sheet, add_sheet
from just_fantastic.drums import TryThis, groove, register

MACHINE = [("Kick", [36]), ("+ Clap", [39]), ("+ Hi-hats", [42, 46]), ("+ Cowbell", [56])]


def _g(*args, **kw):
    g = groove(*args, **kw)
    register(g)
    return g


_g("dance-disco-sixteenths", "Two-handed disco hats", """
steps=16 bpm=105-125
Closed Hi-Hat (42)    RH | n.n. ..n. n.n. ..n.
Closed Hi-Hat (42)    LH | .g.g .g.g .g.g .g.g
Acoustic Snare (38)   RH | .... a... .... a...
Bass Drum 1 (36)      RF | a... a... a... a...
""", bpm=116, kit="Standard", layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Hi-hat", [42])], tries=[
    TryThis("Right hand only", "Take out the left hand's soft notes: plain eighths, and the drive drops.",
            rows={42: ("RH", "n.n. ..n. n.n. ..n.")}),
    TryThis("No backbeat", "Take the snare away: the hats and the kick carry the dance on their own.",
            rows={38: ("RH", "")}),
], summary="Sixteenths on the hi-hat with both hands; the right hand leaves it for the snare on 2 and 4.")

_g("dance-machine", "On the machine", """
steps=16 bpm=110-130
Closed Hi-Hat (42)    -- | nnnn nnnn nnnn nnnn
Hand Clap (39)        -- | .... n... .... n...
Cowbell (56)          -- | ..n. .n.. n..n ..n.
Bass Drum 1 (36)      -- | n... ...n ..n. ....
""", bpm=118, kit="808/909", layers=MACHINE, tries=[
    TryThis("Kick on every beat", "Put the kick back on all four beats: the disco frame, on the machine.",
            rows={36: ("--", "n... n... n... n...")}),
    TryThis("Swing it", "Swing the sixteenths: the second of each pair comes a little late.", swing=58),
], summary="Every hit the same loudness and exactly on the step: no hands, no feet, a clap for a snare.")

_g("dance-house", "House", """
steps=16 bpm=118-130
Closed Hi-Hat (42)    R/L | .g.g .g.g .g.g .g.g
Open Hi-Hat (46)      R/L | ..n. ..n. ..n. ..n.
Hand Clap (39)        RH  | .... a... .... a...
Bass Drum 1 (36)      RF  | a... a... a... a...
""", bpm=124, kit="808/909", layers=[("Kick", [36]), ("+ Clap", [39]), ("+ Open hat", [46]), ("+ Closed hats", [42])],
    tries=[
    TryThis("Swing it", "Swing the sixteenths to 56%: the closed hats lean late and the groove loosens.", swing=56),
    TryThis("Snare and clap", "A snare under the clap on 2 and 4, for a fuller backbeat.",
            rows={38: ("LH", ".... a... .... a...")}),
    TryThis("Open hat only", "Take the closed hats out: the plainest house beat.", rows={42: ("RH", "")}),
], summary="The kick on every beat, a clap on 2 and 4, the open hat on the \"&\" and soft closed hats between.")

_g("dance-techno", "Techno", """
steps=16 bpm=125-145
Open Hi-Hat (46)      RH | ..n. ..n. ..n. ..n.
Side Stick (37)       LH | ...n ..n. .n.. ..n.
Bass Drum 1 (36)      RF | a... a... a... a...
""", bpm=132, kit="808/909", layers=[("Kick", [36]), ("+ Open hat", [46]), ("+ Side stick", [37])], tries=[
    TryThis("Clap on 2 and 4", "A clap on the backbeat: hear how it turns the groove back into house.",
            rows={39: ("XP", ".... a... .... a...")}),
    TryThis("Rim on the beat", "The side stick on the \"&\" only, in step with the hat: the threes are gone.",
            rows={37: ("LH", "..n. ..n. ..n. ..n.")}),
], summary="Four kicks, an open hat on the off-beats and a side stick in threes against them, with no backbeat.")

_g("dance-uk-garage", "UK garage two-step", """
steps=16 bpm=128-136
Closed Hi-Hat (42)    RH | ..ng .... ..ng ....
Open Hi-Hat (46)      RH | .... ..n. .... ..n.
Hand Clap (39)        LH | .... a... .... a...
Side Stick (37)       LH | .... ...g .... ...g
Bass Drum 1 (36)      RF | a..g .... ..n. ....
""", bpm=132, kit="808/909", swing=62,
    layers=[("Kick", [36]), ("+ Clap", [39]), ("+ Hi-hats", [42, 46]), ("+ Side stick", [37])], tries=[
    TryThis("Four on the floor", "Kicks on 2, 3 and 4 as well: the house frame two-step came from.",
            rows={36: ("RF", "a..g a... a.n. a...")}),
    TryThis("Straight", "Swing off: the shuffle goes and the hats sound stiff.", swing=50),
    TryThis("Heavier swing", "Push the swing past a triplet, as samplers set for this style do.", swing=68),
], summary="The kick skips beats 2, 3 and 4; heavily swung hats and ghost notes fill the gaps.")

_g("dance-fill", "Snare into toms over a steady kick", """
steps=16 bpm=110-130
Crash Cymbal 1 (49)   RH  | .... .... .... .... | .... .... .... .... | a... .... .... ....
Closed Hi-Hat (42)    RH  | n... n... n... n... | n... n... n... .... | .... n... n... n...
Open Hi-Hat (46)      RH  | ..n. ..n. ..n. ..n. | ..n. ..n. .... .... | ..n. ..n. ..n. ..n.
Acoustic Snare (38)   LH  | .... a... .... a... | .... a... .... .... | .... a... .... a...
Acoustic Snare (38)   R/L | .... .... .... .... | .... .... ..nn .... | .... .... .... ....
Hi-Mid Tom (48)       R/L | .... .... .... .... | .... .... .... nn.. | .... .... .... ....
Low Floor Tom (41)    R/L | .... .... .... .... | .... .... .... ..na | .... .... .... ....
Bass Drum 1 (36)      RF  | a... a... a... a... | a... a... a... a... | a... a... a... a...
""", bpm=120, kit="Standard", summary="A bar of disco, then two sixteenths on the snare and down the toms "
    "while the kick keeps going; the crash lands on the 1.")

_g("dance-build", "The build: a snare roll over the kick", """
steps=16 bpm=118-130
Crash Cymbal 1 (49)   -- | .... .... .... .... | .... .... .... .... | a... .... .... ....
Open Hi-Hat (46)      -- | ..n. ..n. ..n. ..n. | .... .... .... .... | .... ..n. ..n. ..n.
Hand Clap (39)        -- | .... a... .... a... | .... .... .... .... | .... a... .... a...
Acoustic Snare (38)   -- | .... .... .... .... | nnnn nnnn nnnn nnnn | .... .... .... ....
Bass Drum 1 (36)      -- | a... a... a... a... | a... a... a... .... | a... a... a... a...
""", bpm=124, kit="808/909", velocities={38: [40, 44, 48, 52, 56, 60, 66, 72, 78, 84, 90, 96, 104, 112, 120, 127]},
    summary="A bar of house, a bar of snare sixteenths rising from soft to loud, the kick dropping out on beat 4.")

DANCE = add_sheet(Sheet(
    "dance", "Disco, House and Techno", 60, "#12A594",
    "The kick on every beat, and everything else on top of it.",
    intro=["Dance drumming starts from four on the floor: the bass drum on every beat, the same loudness every time. "
           "Disco puts a snare on 2 and 4 and opens the hi-hat on every \"&\"; house trades the snare for a clap; "
           "techno often drops the backbeat altogether and lets a side stick or a hat run across the bar.",
           "Disco was played by drummers; house, techno and UK garage are programmed. Use the 808/909 kit for them, "
           "keep the kick level, and put the life in the hi-hats and the swing."],
    where=["The bass drum on every beat with an open hi-hat on the off-beats was popularised by a Philadelphia "
           "session drummer in the early 1970s. In Chicago and Detroit in the 1980s producers moved that beat onto "
           "two Japanese drum machines that had both sold badly: one made from 1980 to 1983, fewer than 12,000 sold, "
           "and its successor, made for about a year from 1983, about 10,000 built. Both are programmed on a step "
           "sequencer, the ancestor of the grid on these pages."],
    drummers=[("Hal Blaine", "the foot-operated open-and-closed hi-hat that became the disco hi-hat")],
    pages=[
        Page("disco", "", "Disco four on the floor", "The kick on every beat, the hi-hat opening on every \"&\".",
             body=["The kick plays all four beats, the snare 2 and 4. The right hand plays the hi-hat on every eighth: "
                   "the left foot closes it on the beat and lets it open on the \"&\", so the hat goes \"t-tss, "
                   "t-tss\".",
                   "Keep the kick even and steady. The open hat should be the loudest cymbal sound in the bar."],
             listen=["The \"tss\" of the open hi-hat between the beats.", "A kick under every beat, all the same."],
             examples=[Example("Disco four on the floor", "four-on-the-floor")]),
        Page("disco-sixteenths", "", "Two-handed disco hats", "Sixteenths on the hi-hat with both hands.",
             body=["Both hands play the closed hi-hat in sixteenths, right on the beats and the \"&\", left soft in "
                   "between. On 2 and 4 the right hand leaves the hat for the snare, so the hat has a gap there.",
                   "It is busier than the open-hat disco beat and drives harder; the kick stays on every beat."],
             listen=["The soft left-hand notes between the louder right-hand ones.",
                     "The small gap in the hats on 2 and 4."],
             examples=[Example("Two-handed disco hats", "dance-disco-sixteenths")],
             note="A generic teaching pattern from common practice."),
        Page("machine", "", "On the machine", "The same tempo and the same idea, with nobody playing it.",
             body=["A drum machine plays every hit at the same loudness and exactly on the step. One \"hand\" plays "
                   "all sixteen hi-hats, faster than a drummer could for long, a clap stands in for the snare, and a "
                   "cowbell adds a part a drummer would have no limb left for.",
                   "The grid marks these rows with \"--\": a machine, not a limb. Compare it with the two-handed "
                   "disco beat at the same tempo."],
             listen=["Every hi-hat the same: no accents at all.", "The cowbell's syncopated line over the kick."],
             examples=[Example("On the machine", "dance-machine"),
                       Example("Two-handed disco, for comparison", "dance-disco-sixteenths")],
             history=["The first rhythm boxes only played presets. A 1978 machine let the player store four patterns "
                      "of their own, and in 1980 a machine let them write a whole track step by step. That same year "
                      "the first machine with recordings of real drums appeared, and with it two buttons every grid "
                      "still has: timing correction (quantize) and shuffle (swing)."]),
        Page("house", "", "House", "A clap on 2 and 4, the open hat on the \"&\", soft closed hats between.",
             body=["The disco frame on a machine: the kick on every beat, a hand clap for the backbeat, the open hat "
                   "on every \"&\" and quiet closed hats on the sixteenths between. The open hat is the loudest hat; "
                   "the closed ones are barely there.",
                   "House is often a little swung. Try 54 to 56% for a looser feel without it sounding like a "
                   "shuffle."],
             listen=["The clap where the snare would be.", "Try this, Swing it: the closed hats lean later."],
             examples=[Example("House", "dance-house")],
             research=["The designer who put swing on a drum machine calls 50% no swing and 66% a full triplet, and "
                       "says 54% \"will loosen up the feel without it sounding like swing\" (an interview, 2013)."],
             note="The hat placements are common practice."),
        Page("techno", "", "Techno", "No backbeat: four kicks, an off-beat hat, and a side stick in threes.",
             body=["Harder techno drops the snare and clap. The open hat on the off-beats keeps the drive, and the "
                   "side stick plays a figure in threes (every three sixteenths) that keeps landing in a different "
                   "place against the four kicks before it starts again.",
                   "The kick is the loudest thing in the bar and never changes."],
             listen=["Nothing on 2 and 4.", "The side stick drifting against the kick, then resetting."],
             examples=[Example("Techno", "dance-techno")],
             note="The side-stick figure is common practice."),
        Page("uk-garage", "", "UK garage two-step", "The kick skips beats 2, 3 and 4; swing fills the gap.",
             body=["After beat 1 the kick returns only on the \"&\" of 3: that skip is the two-step. The clap keeps 2 "
                   "and 4, and short hats and side-stick ghosts fill in around them.",
                   "Swing it hard and keep every sound short; long hats smear the shuffle."],
             listen=["The empty beats 2, 3 and 4 in the kick.",
                     "Try this, Four on the floor: the house beat it came from."],
             examples=[Example("UK garage two-step", "dance-uk-garage")],
             research=["A published UK garage walkthrough: about 124-132 bpm, sampler swing in the high 60s, "
                       "the kick on the first downbeat and on the off-beat of beat 3."],
             note="The hat and ghost-note placements are common practice."),
        Page("fill", "", "Fill: toms over the kick", "The disco fill: the kick never stops.",
             body=["A bar of groove, then two beats more, then sixteenths: two on the snare, two on the high tom, two "
                   "on the floor tom, and the crash on the next 1. The kick keeps every beat through the fill, because "
                   "the dance floor needs it.",
                   "In house and techno the usual \"fill\" is an edit, not a drum fill: the kick drops out for a beat "
                   "or two, or a snare roll rises from soft to loud over a bar or two. Hear the second example."],
             listen=["The kick under the fill.", "In the build: the snare getting louder, then the kick dropping out."],
             kind="fills", examples=[Example("Snare into toms", "dance-fill"),
                                     Example("The build", "dance-build")],
             note="Common practice."),
    ],
))
