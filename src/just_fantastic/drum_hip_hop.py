# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drum Styles: Hip-hop. Grooves from notes/drumming/styles.md (3A-3C and the fill),
styles-more.md (19A) and drummers-roots-soul-funk.md (sketch D44, with the settings
verify-soul-funk-gospel.md confirms); the trap rolls follow the method verify-grooves-2.md
confirms; the history blurbs from history.md (Part 1, and F-2 and G15 in Part 2); the
drummer from the verify files' safe-to-publish lists. Generic teaching patterns, not
transcriptions.
"""

from __future__ import annotations

from just_fantastic.drum_styles import Example, Page, Sheet, add_sheet
from just_fantastic.drums import TryThis, groove, register

LAYERS = [("Kick", [36]), ("+ Snare", [38, 37]), ("+ Hi-hat", [42, 46])]
TRAP = [("Kick", [36]), ("+ Clap", [39]), ("+ Hi-hat", [42])]


def _g(*args, **kw):
    g = groove(*args, **kw)
    register(g)
    return g


_g("hip-hop-boom-bap", "Boom-bap", """
steps=16 bpm=85-96
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | a... ..n. ..n. ....
""", bpm=90, kit="Standard", swing=56, layers=LAYERS, tries=[
    TryThis("On the grid", "Swing off: the same hits, stiff and square.", swing=50),
    TryThis("Lazy snare", "The snare 12 ms late: the bounce producers get by nudging it.", offsets={38: 12}),
    TryThis("Sixteenth hats", "Hats on every sixteenth: with the swing on, now you can hear it.",
            rows={42: ("RH", "nsns nsns nsns nsns")}),
], summary="Eighth-note hats, snare on 2 and 4, kicks on 1, the \"&\" of 2 and the \"&\" of 3, lightly swung.")

_g("hip-hop-swung-kicks", "Boom-bap with swung sixteenth kicks", """
steps=16 bpm=85-96
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.ng
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | a... ...n ..n. .n..
""", bpm=90, kit="Standard", swing=58, layers=LAYERS, tries=[
    TryThis("On the grid", "Swing off: the kicks on the \"a\" and the \"e\" stop limping.", swing=50),
    TryThis("Kicks on the eighths", "Move the off-grid kicks back to the eighths: the plain boom-bap.",
            rows={36: ("RF", "a... ..n. ..n. ....")}),
], summary="Kicks on the sixteenths between the eighths, which the swing pulls late.")

_g("hip-hop-own-clock", "Each row on its own clock", """
steps=16 bpm=82-94
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... ...n ..n. .n..
""", bpm=90, kit="Standard", offsets={38: -14, 36: 18}, simplified=True, layers=LAYERS, tries=[
    TryThis("All on the grid", "Every row back on the step: the same notes lose their stumble.",
            offsets={38: 0, 36: 0}),
    TryThis("Snare only", "Only the snare early, the kick on time.", offsets={36: 0}),
], summary="Straight hats, a snare a little early, a kick a little late, the same in every bar.")

_g("hip-hop-lo-fi", "Lo-fi", """
steps=16 bpm=70-90
Closed Hi-Hat (42)    RH | n.g. n.g. n.g. n.gg
Acoustic Snare (38)   LH | .... n... .... n...
Bass Drum 1 (36)      RF | n... ...n .n.. ....
""", bpm=80, kit="Room", swing=57, offsets={38: 8}, layers=LAYERS, tries=[
    TryThis("Boom-bap", "Accent the snare and the first kick: the same beat with attitude.",
            rows={38: ("LH", ".... a... .... a..."), 36: ("RF", "a... ...n .n.. ....")}),
    TryThis("Rim", "The side stick instead of the snare.", rows={38: ("LH", ""), 37: ("LH", ".... n... .... n...")}),
    TryThis("On the grid", "Swing off and the snare on time.", swing=50, offsets={38: 0}),
], summary="Boom-bap made quiet: nothing accented, soft off-beat hats, a lazy snare, plenty of swing.")

_g("hip-hop-trap", "Trap", """
steps=16 bpm=130-150
Closed Hi-Hat (42)    R/L | n.n. n.n. n.n. gnna
Hand Clap (39)        LH  | .... .... a... ....
Bass Drum 1 (36)      RF  | a... ...n .... ..n.
""", bpm=140, kit="808/909", layers=TRAP, tries=[
    TryThis("Claps on 2 and 4", "Claps on 2 and 4 at the same tempo: the half-time feel is gone.",
            rows={39: ("LH", ".... a... .... a...")}),
], summary="Written at about 140 and felt at 70: one clap on beat 3, eighth-note hats with a run at the end.")

_g("hip-hop-trap-rolls", "Trap hi-hat rolls", """
steps=16 bpm=130-150
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.nn
Hand Clap (39)        LH | .... .... a... ....
Bass Drum 1 (36)      RF | a... ...n .... ..n.
repeat: 42 7 x2, 42 15 x3
""", bpm=140, kit="808/909", layers=TRAP, tries=[
    TryThis("No rolls", "Plain eighths on the hat: the rolls were the style.",
            rows={42: ("RH", "n.n. n.n. n.n. n.n.")}),
], summary="Rolls inside a step: two hits just before the clap, a triplet at the end of the bar.")

_g("hip-hop-fill", "Drop-out with a snare pickup", """
steps=16 bpm=85-96
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n. | n.n. n.n. n... ....
Open Hi-Hat (46)      RH | .... .... .... .... | .... .... ..n. ....
Acoustic Snare (38)   LH | .... a... .... a... | .... a... .... a.na
Bass Drum 1 (36)      RF | a... ..n. ..n. .... | a... ..n. .... ....
""", bpm=90, kit="Standard", swing=56, summary="A bar of boom-bap; then the kick and hats stop after beat 3 "
   "and the snare speaks alone.")

HIP_HOP = add_sheet(Sheet(
    "hip-hop", "Hip-hop", 70, "#3E63DD",
    "Kick and snare up front, swing set by a dial, and hats that roll.",
    intro=["Hip-hop drums began as loops of other records' drums, then as samplers and drum machines programmed step "
           "by step. The two big families are boom-bap, around 90 bpm with a swung, dry kick and snare, and trap, "
           "written around 140 with one clap a bar and hi-hats that roll.",
           "The feel lives in small settings: how much swing, how late or early the snare is, how soft the off-beat "
           "hats are. Leave humanize off and set those on purpose."],
    where=["Hip-hop drumming began without a drummer. At a party in the Bronx on 11 August 1973 a DJ used two copies "
           "of the same record to repeat the drum break, a method he called the merry-go-round. From 1987 a sampling "
           "drum machine with ten seconds of memory let one producer build a beat from pieces of old records, with "
           "swing set by a dial. Trap, from Atlanta, kept the 1980 machine's bass drum, stretched it into a bass "
           "note, and counted the beat in half time so the hi-hats could be divided finer."],
    research=["Production guides give 52-58% swing for classic sampler hip-hop, and some producers swing the hats "
              "harder than the kick and snare."],
    drummers=[("Questlove", "set out to play a producer's machine-made time feel on a real kit")],
    pages=[
        Page("boom-bap", "", "Boom-bap", "The basic sampler beat: eighth hats, a hard snare, three kicks.",
             body=["Hats on the eighths, the snare on 2 and 4, kicks on beat 1, the \"&\" of 2 and the \"&\" of 3. "
                   "The name is the sound: the kick's boom and the snare's bap.",
                   "Swing it a little (54-60%) and keep the snare loud and dry. The Standard or Room kit suits it, or "
                   "808/909 for a machine sound."],
             listen=["The kick on the \"&\" of 3, just before the snare.", "Try this, Lazy snare: the bounce."],
             examples=[Example("Boom-bap", "hip-hop-boom-bap")],
             research=["A producer's guide gives the basic boom-bap pattern as this one: closed hats on the eighths, "
                       "snare on 2 and 4, kicks on the first, fourth and sixth eighth notes."]),
        Page("swung-kicks", "", "Swung sixteenth kicks", "Kicks between the eighths, pulled late by the swing.",
             body=["Two of the kicks move off the eighths onto the sixteenths between, the \"a\" of 2 and the \"e\" "
                   "of 4. Those are the steps swing moves, so they land late and the beat limps in a good way.",
                   "Swing more here than in the plain boom-bap: 56 to 62%."],
             listen=["The kick on the \"a\" of 2, pulled late by the swing.", "Try this, On the grid: the limp is gone."],
             examples=[Example("Swung kicks", "hip-hop-swung-kicks"),
                       Example("Boom-bap, for comparison", "hip-hop-boom-bap")],
             note="The kick placements are common practice."),
        Page("own-clock", "", "Each row on its own clock", "Steady hats, an early snare, a late kick.",
             body=["The hats stay on the grid. The snare comes 14 ms early, the kick about 18 ms late, and the offsets "
                   "are the same in every bar: it is a feel, not sloppiness. Humanize stays off.",
                   "Drummers learned to play this by hand. The early snare is measured; the late kick is a judgment, "
                   "so check the amount by ear."],
             listen=["A snare that arrives a touch soon.", "A kick that seems to stumble while the hats stay calm."],
             examples=[Example("Each row on its own clock", "hip-hop-own-clock")],
             research=["Carter and von Appen measured one programmed hip-hop track at 94 bpm: the snare was 14 ms "
                       "early on both 2 and 4, varying by only about 1 ms from bar to bar."],
             history=["In the late 1990s a Detroit producer programmed drums with the sampler's timing correction "
                      "turned off and set straight and swung parts against each other. Drummers then learned to play "
                      "the result by hand, so a feel that began as a machine setting came back to the kit."],
             drummers=[("Questlove", "set out to play this machine-made feel on a real kit")]),
        Page("lo-fi", "", "Lo-fi", "Boom-bap made quiet: nothing accented, nothing quite on the grid.",
             body=["The same skeleton as boom-bap, played softly: the snare at normal, the off-beat hats at ghost "
                   "level, and no accents anywhere. The snare sits a few milliseconds late and the swing is heavy.",
                   "Use the Room kit and a slow tempo, 70 to 90."],
             listen=["The soft hats between the beats.", "Try this, Rim: the side stick instead of the snare."],
             examples=[Example("Lo-fi", "hip-hop-lo-fi")],
             research=["A guide to swing and humanizing gives about 55-60% swing for lo-fi and hip-hop, with lower "
                       "velocities on the off-beat hits."],
             note="The grid and the tempo range are common practice."),
        Page("trap", "", "Trap", "Written at about 140, felt at 70, with hats that roll.",
             body=["Trap is programmed at double tempo: this grid runs at 140, but the beat is felt at 70, with one "
                   "clap on beat 3, the half-time backbeat. Counted this way the hats are eighths and the sixteenth "
                   "run at the end of the bar is the plainest roll.",
                   "The faster rolls are two or three hits inside one step (the second example). Put them just "
                   "before the clap or at the end of the bar, not everywhere. Keep it on the grid: no swing, no "
                   "offsets."],
             listen=["One clap in the bar.", "The rolls: double and triple flickers in the hats."],
             examples=[Example("Trap", "hip-hop-trap"), Example("Trap hi-hat rolls", "hip-hop-trap-rolls")],
             research=["Sgrulloni (2018), a method book on trap-style drumming: the feel is \"typically in "
                       "half-time\", from 95 to 190 bpm, with \"clusters of double- and triple-timed hi-hats\"."],
             history=["Trap is written at about 140 but felt at 70: the beat is programmed in half time so that the "
                      "hi-hat row has room for double- and triple-time divisions. The modern sound took shape in "
                      "Atlanta in the 2000s, was spread by one producer's 200 or more tracks in 2010-11, and reached "
                      "the pop charts in 2013."]),
        Page("fill", "", "Fill: drop-out with a snare pickup", "The hip-hop fill is mostly taking things away.",
             body=["A bar of boom-bap, then on beat 3 of the next bar the kick and hats stop, an open hat rings, and "
                   "the snare plays three quick notes into the 1. The silence is the fill.",
                   "In trap the hi-hat roll is the fill: a longer, faster roll at the end of the phrase."],
             listen=["The kick and hats dropping out.", "The snare alone before the 1."],
             kind="fills", examples=[Example("Drop-out with a snare pickup", "hip-hop-fill")],
             note="Common practice."),
    ],
))
