# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drum Styles: Funk. Grooves from notes/drumming/styles.md (1C) and styles-more.md
(16A-16D), with the second line in the two-bar form of verify-soul-funk-gospel.md
(item 4); the history blurb from history.md; drummers from the verify files'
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


_g("funk-on-the-one", "On the one", """
steps=16 bpm=90-115
Closed Hi-Hat (42)    RH | a.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... .g.. a.g.
Bass Drum 1 (36)      RF | a... ...n ..n. ....
""", bpm=104, layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Hi-hat", [42]), ("+ Ghost notes", [-1])], tries=[
    TryThis("Take away the one", "Beat 1 no louder than the rest: the groove loses its anchor.",
            rows={36: ("RF", "n... ...n ..n. ...."), 42: ("RH", "n.n. n.n. n.n. n.n.")}),
    TryThis("Snare on the one", "A snare accent with the kick on beat 1: the whole band lands together.",
            rows={38: ("LH", "a... a... .g.. a.g.")}),
    TryThis("Crash the one", "A crash in place of the hi-hat on beat 1.",
            rows={42: ("RH", "..n. n.n. n.n. n.n."), 49: ("RH", "a... .... .... ....")}),
], summary="Beat 1 is the heaviest moment of the bar; after it, everything may syncopate.")

_g("funk-linear", "Linear funk", """
steps=16 bpm=80-110
Closed Hi-Hat (42)    RH | .nn. .n.n ..n. .nn.
Acoustic Snare (38)   LH | .... a... g... a..g
Bass Drum 1 (36)      RF | n..n ..n. .n.n ....
""", bpm=96, layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Hi-hat", [42])], tries=[
    TryThis("Layer it", "Add the hi-hat on every beat, on top of the kick and snare: the linear sound vanishes.",
            rows={42: ("RH", "nnn. nn.n n.n. nnn.")}),
    TryThis("Swap voices", "Two hi-hat notes near the end move to a tom.",
            rows={42: ("RH", ".nn. .n.n ..n. ...."), 48: ("RH", ".... .... .... .nn.")}),
], summary="Every sixteenth has exactly one piece: no two are ever struck together.")

_g("funk-open-hat", "Open-hat splash", """
steps=16 bpm=85-110
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Open Hi-Hat (46)      RH | ...n .... ...n ....
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n..n .... n..n ....
""", bpm=98, layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Closed hats", [42]), ("+ Open hats", [46])], tries=[
    TryThis("Move the splash", "Open the hat on the \"&\" of 1 and 3 instead: the disco version.",
            rows={42: ("RH", "n... n.n. n... n.n."), 46: ("RH", "..n. .... ..n. ....")}),
    TryThis("No splash", "Take the open hats away.", rows={46: ("RH", "")}),
], summary="The hi-hat opens on the last sixteenth before each backbeat, with a kick under it.")

_g("funk-second-line", "New Orleans second line", """
steps=16 bpm=90-120
Acoustic Snare (38)   R/L | n.ga .ga. g.ga g.ag | n.ga .ga. g.ga g.ag
Bass Drum 1 (36)      RF  | n... .... n... .... | n... .... n... a.n.
Pedal Hi-Hat (44)     LF  | .... n... .... n... | .... n... .... n...
repeat: 38 16 x2, 38 32 x2
""", bpm=100, swing=58, kit="Room", layers=[("Kick", [36]), ("+ Hi-hat foot", [44]), ("+ Snare", [38])], tries=[
    TryThis("March it", "Straighten the swing to 50%: a plain street march.", swing=50),
    TryThis("No big four", "Take away the heavy beat 4 of the second bar.",
            rows={36: ("RF", "n... .... n... .... n... .... n... ....")}),
], summary="A street-parade beat on the kit: a broken snare line over a bass drum on 1 and 3, and a big "
   "beat 4 every other bar.")

_g("funk-fill-pickup", "Snare pickup", """
steps=16 bpm=85-110
Crash Cymbal 1 (49)   RH  | .... .... .... .... | .... .... .... .... | a... .... .... ....
Closed Hi-Hat (42)    RH  | a.n. a.n. a.n. a.n. | a.n. a.n. a.n. .... | .... a.n. a.n. a.n.
Acoustic Snare (38)   LH  | .... a..g .g.. a..g | .... a..g .g.. .... | .... a..g .g.. a..g
Acoustic Snare (38)   R/L | .... .... .... .... | .... .... .... agna | .... .... .... ....
Bass Drum 1 (36)      RF  | n..n .... ..n. .... | n..n .... ..n. .... | a..n .... ..n. ....
""", bpm=96, summary="Two bars of the ghost-note groove; on the last beat the hands share four snare sixteenths, "
   "then the crash.")

FUNK = add_sheet(Sheet(
    "funk", "Funk", 40, "#8E4EC6",
    "Beat 1 heavy, sixteenths busy, ghost notes everywhere and fills almost nowhere.",
    intro=["Funk drumming is built on sixteenth notes: the hi-hat runs, the kick syncopates, and quiet ghost notes on "
           "the snare fill the space between loud backbeats. Beat 1 carries the weight of the bar; the rest can move "
           "around it.",
           "The contrast is the groove: keep the ghosts far below the backbeat, and leave the kick out where the bass "
           "is silent. A little sixteenth swing (52-56%) loosens it."],
    where=["Funk moved the weight of the bar to beat 1, \"the One\", and filled the space between the backbeats with "
           "quiet sixteenth notes on the snare. One bandleader's drummers \"laid the foundation for modern funk "
           "drumming\" between the mid-1960s and the early 1970s, and a drummer from his early-1960s band is "
           "credited with teaching him the One. In New Orleans in the late 1960s the parade beat turned into funk "
           "by another road."],
    research=["An encyclopedia article on funk: snare backbeats \"with additional soft ghost notes\", hi-hat "
              "\"splash\" accents, \"motoring\" sixteenths, and fills that are \"few and economical\"."],
    drummers=[("Clyde Stubblefield", "among the most sampled drummers"),
              ("Harvey Mason", "clean, articulate, in the pocket; 1970s sessions"),
              ("Steve Gadd", "grooves built from rudiments; music first")],
    pages=[
        Page("ghost-notes", "", "Ghost-note funk", "Sixteenth hats, a syncopated kick, ghost notes around the backbeat.",
             body=["The hi-hat plays eighths, loud on the beat; the kick lands on 1, the last sixteenth of beat 1 and "
                   "the \"&\" of 3; the snare plays loud backbeats with ghost notes just before and after them. A "
                   "ghost should be felt more than heard.",
                   "Heard in funk and soul from the late 1960s and 1970s, then in fusion, R&B and gospel drumming."],
             listen=["The quiet snare notes around each backbeat.", "The second example: the same groove at 54% swing."],
             examples=[Example("Ghost-note funk", "velocity-ghosts"),
                       Example("With a little swing (54%)", "velocity-ghosts", swing=54)],
             drummers=[("Clyde Stubblefield", "among the most sampled drummers")],
             note="A generic teaching pattern, as all the grooves in these sheets are."),
        Page("on-the-one", "", "On the one", "Beat 1 gets the weight; everything after it may syncopate.",
             body=["Beat 1 has the only accented kick and the only accented hi-hat. After it there is air: no kick "
                   "again until the end of beat 2.",
                   "Heard in funk from the mid-1960s through the 1970s, and in the hip-hop built on samples of it."],
             listen=["The weight on beat 1.", "Try this, Take away the one: the groove loses its anchor."],
             examples=[Example("On the one", "funk-on-the-one")],
             research=["Doleac (2013): the beat was known as \"the One\" as taught to the bandleader by his early-1960s "
                       "drummer; a funk recording he analyses sets an \"on the one\" feel with a bass drum and snare "
                       "accent on every downbeat."],
             note="The principle is documented; the other steps are a generic pattern."),
        Page("linear", "", "Linear funk", "One piece on every sixteenth, never two at once.",
             body=["Kick, snare and hi-hat take turns: each of the sixteen steps has exactly one of them. Because "
                   "nothing lines up, every note is exposed, and three clear levels (ghost, normal, accent) matter more "
                   "here than anywhere.",
                   "The hi-hat no longer keeps time; count the beats aloud while it plays. Heard in 1970s funk and "
                   "fusion, and in gospel, R&B and hip-hop drumming since."],
             listen=["No two sounds together.", "Try this, Layer it: hats on the beats and the effect is gone."],
             examples=[Example("Linear funk", "funk-linear")],
             research=["Chaffee (1993), as cited in an encyclopedia article, and a drum magazine (2018): linear "
                       "drumming strikes no two drums or cymbals at the same time."],
             note="Built from the rule, not from a record."),
        Page("open-hat-splash", "", "Open-hat splash", "The hi-hat opens just before each backbeat.",
             body=["On the last sixteenth before 2 and before 4 the hi-hat opens, with a kick under it so they speak as "
                   "one sound; the foot shuts the hat again on the backbeat. Keep the splash short: one step.",
                   "Heard in funk and disco-funk of the 1970s, then in funk-rock and pop."],
             listen=["The splash and the kick together, leading into each backbeat."],
             examples=[Example("Open-hat splash", "funk-open-hat")],
             note="The placement of the splash is common practice."),
        Page("second-line", "", "New Orleans second line", "A street-parade beat on the kit, swung between the cracks.",
             body=["The snare plays a broken, accented stream with a soft drag into each bar; the bass drum marches on 1 "
                   "and 3 and, every other bar, leans hard on beat 4: the \"Big Four\". The snare part is improvised; "
                   "change an accent every bar or two.",
                   "The swing sits between straight and shuffled, about 58%. Heard in brass-band parades, New "
                   "Orleans rhythm and blues and funk, and the jazz and rock drummers who borrow it."],
             listen=["The heavy kick on beat 4 of the second bar.", "Try this, March it: the swing taken out."],
             examples=[Example("Second line", "funk-second-line")],
             research=["Doleac (2013): in the parade the bass drum plays 1 and 3 and the snare improvises; the Big "
                       "Four is an emphasis on beat 4 of every other bar. The swing measured about 4:3 (57%) in one "
                       "record's horn lines and 4:2.75 (59%) in another's drums."],
             note="The snare accents are generic, chosen to match no recording."),
        Page("fill", "", "Fill: snare pickup", "Funk barely fills: one beat of snare sixteenths, then the crash.",
             body=["Two bars of the ghost-note groove; on beat 4 of the second the hands share four snare sixteenths, "
                   "loud, soft, medium, loud, and the right hand moves to the crash on the next 1. The hi-hat drops "
                   "out for that one beat.",
                   "Funk loops for minutes without a fill. When one comes, it is short and on the snare."],
             listen=["How little changes: one beat out of eight.", "The crash and kick together on the 1."],
             kind="fills", examples=[Example("Snare pickup", "funk-fill-pickup")]),
    ],
))
