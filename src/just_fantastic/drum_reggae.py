# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drum Styles: Reggae and Ska. Grooves from notes/drumming/styles.md (4A-4C and the
fill), styles-more.md (20A, with the standard beat its method-book source gives) and
drummers-roots-soul-funk.md (sketches D37 and D38, D38 titled as verify-grooves-2.md
says); the history blurb from history.md; drummers from the verify files'
safe-to-publish lists. Generic teaching patterns, not transcriptions.
"""

from __future__ import annotations

from just_fantastic.drum_styles import Example, Page, Sheet, add_sheet
from just_fantastic.drums import TryThis, groove, register

LAYERS = [("Kick", [36]), ("+ Snare", [37, 38]), ("+ Hi-hat", [42, 46])]


def _g(*args, **kw):
    g = groove(*args, **kw)
    register(g)
    return g


_g("reggae-one-drop", "One drop", """
steps=16 bpm=120-150
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Side Stick (37)       LH | .... .... a... ....
Bass Drum 1 (36)      RF | .... .... a... ....
""", bpm=140, kit="Standard", swing_unit=8, layers=LAYERS, tries=[
    TryThis("Swung hats", "Swing the hats: most players lean them towards a shuffle.", swing=62),
    TryThis("Kick on 1", "Put a kick on beat 1: the one drop is gone, and it starts to sound like rock.",
            rows={36: ("RF", "a... .... a... ....")}),
], summary="Beat 1 left empty; kick and side stick land together on beat 3.")

_g("reggae-one-drop-shuffled", "One drop with a triplet flicker", """
steps=12 bpm=120-150
Closed Hi-Hat (42)    RH | n.n n.n n.n nnn
Side Stick (37)       LH | ... ... a.. ...
Bass Drum 1 (36)      RF | ... ... a.. ...
""", bpm=140, kit="Standard", layers=LAYERS, tries=[
    TryThis("Flicker on beat 2", "Move the triplet to beat 2: change where it falls from bar to bar.",
            rows={42: ("RH", "n.n nnn n.n n.n")}),
], summary="The one drop on a triplet grid: shuffled hats, with a three-note flicker before the 1.")

_g("reggae-rockers", "Rockers", """
steps=16 bpm=120-150
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Side Stick (37)       LH | .... .... a... ....
Bass Drum 1 (36)      RF | n... .... a... ....
""", bpm=140, kit="Standard", swing_unit=8, layers=LAYERS, tries=[
    TryThis("Back to the one drop", "Take the kick off beat 1.", rows={36: ("RF", ".... .... a... ....")}),
    TryThis("Kick on every beat", "Four kicks to the bar: what some players also call rockers, and others steppers.",
            rows={36: ("RF", "a... a... a... a...")}),
    TryThis("Swung hats", "Swing the hats towards a shuffle.", swing=62),
], summary="The one drop with a kick on beat 1: more forward drive.")

_g("reggae-steppers", "Steppers", """
steps=16 bpm=120-150
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... .... a... ....
Bass Drum 1 (36)      RF | a... a... a... a...
""", bpm=140, kit="Standard", swing_unit=8, layers=LAYERS, tries=[
    TryThis("Side stick", "The drop on the side stick instead of the snare.",
            rows={38: ("LH", ""), 37: ("LH", ".... .... a... ....")}),
], summary="The kick on every beat and the snare on beat 3: the most relentless reggae beat.")

_g("reggae-double-rim", "Rockers / steppers with a double rim tap", """
steps=16 bpm=120-150
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Side Stick (37)       LH | .... .... a.n. ....
Bass Drum 1 (36)      RF | a... a... a... a...
""", bpm=140, kit="Standard", simplified=True, layers=LAYERS, tries=[
    TryThis("One tap", "One rim click on beat 3, as in the plain steppers.", rows={37: ("LH", ".... .... a... ....")}),
], summary="Four kicks with two rim clicks where the one drop has one.")

_g("reggae-ska", "Ska", """
steps=16 bpm=110-136
Open Hi-Hat (46)      RH | n.n. ..n. n.n. ..n.
Closed Hi-Hat (42)    RH | .... n... .... n...
Side Stick (37)       LH | .... a... .... a...
Bass Drum 1 (36)      RF | .... a... .... a...
""", bpm=120, kit="Standard", swing=54, swing_unit=8,
    layers=[("Kick", [36]), ("+ Side stick", [37]), ("+ Hi-hat", [42, 46])], tries=[
    TryThis("Closed hats", "All the hats closed, the off-beats accented: the other common version.",
            rows={46: ("RH", ""), 42: ("RH", "n.a. n.a. n.a. n.a.")}),
    TryThis("Kick answer", "Add a kick on the \"&\" of 2.", rows={36: ("RF", ".... a.n. .... a...")}),
    TryThis("Rock it", "Kicks on 1 and 3 instead: the style disappears.", rows={36: ("RF", "a... .... a... ....")}),
], summary="Beats 1 and 3 empty on the drums; side stick and kick together on 2 and 4 under open hats.")

_g("reggae-fill", "High snare and tom pickup", """
steps=16 bpm=120-150
Crash Cymbal 1 (49)   RH | .... .... .... .... | .... .... .... .... | a... .... .... ....
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n. | n.n. n.n. n.n. .... | ..n. n.n. n.n. n.n.
Side Stick (37)       LH | .... .... a... .... | .... .... a... .... | .... .... a... ....
Acoustic Snare (38)   RH | .... .... .... .... | .... .... .... a.n. | .... .... .... ....
High Tom (50)         LH | .... .... .... .... | .... .... .... .n.n | .... .... .... ....
Bass Drum 1 (36)      RF | .... .... a... .... | .... .... a... .... | .... .... a... ....
""", bpm=140, kit="Standard", summary="A bar of one drop, a quick snare-and-high-tom pickup on beat 4, "
   "and a crash on the 1 with no kick under it.")

REGGAE = add_sheet(Sheet(
    "reggae", "Reggae and Ska", 80, "#30A46C",
    "The empty beat 1, the drop on 3, and the off-beat bounce of ska.",
    intro=["Reggae drumming turns the rock frame inside out: beat 1 is left empty and bass drum and side stick land "
           "together on beat 3. The grooves are written at 120-150 bpm with eighth-note hats and felt at half that, "
           "so the drop on 3 sounds like a slow backbeat. Rockers adds a kick on 1, steppers a kick on every beat.",
           "Ska, the older style, puts side stick and kick together on 2 and 4 under off-beat hats. Use a high, dry "
           "snare and the side stick; keep fills short and late in the bar."],
    where=["Ska's beat is credited to one Kingston drummer, who brought in burru and nyabinghi hand drumming he had "
           "learned in a Rastafarian drum group. Reggae then did what no rock beat does: it left beat 1 empty and put "
           "bass drum and snare together on beat 3, the one drop. Two drummers are credited with it, one as its "
           "creator in the late 1960s and one as the player who made it known."],
    drummers=[("Sly Dunbar", "associated with rockers; an early user of electronic drums and drum machines"),
              ("Carlton \"Santa\" Davis", "\"flying cymbals\" on the hi-hat, brought back in 1974"),
              ("Stewart Copeland", "a reggae-inspired off-beat feel in rock, the bass drum left off beat 1")],
    pages=[
        Page("one-drop", "", "One drop", "Beat 1 empty; kick and side stick together on beat 3.",
             body=["The hats play eighths; nothing else happens until beat 3, where kick and side stick hit together. "
                   "Leave beat 1 alone: a kick there turns it into rock.",
                   "The grid runs at 140 and the music is felt at 70, so the drop works like a slow backbeat. The hats "
                   "need not be swung, but they usually are; the second example puts them on a triplet grid with a "
                   "flicker before the 1."],
             listen=["The empty downbeat.", "Kick and side stick as one sound on 3."],
             examples=[Example("One drop", "reggae-one-drop"),
                       Example("One drop with a triplet flicker", "reggae-one-drop-shuffled")],
             research=["Strong's Drums For Dummies (2011) describes the one drop as beat 1 left empty with bass drum "
                       "and snare, usually a cross-stick, together on beat 3; a published one-drop lesson adds that "
                       "the hats \"don't have to be swung\" but usually are."]),
        Page("rockers", "", "Rockers", "The one drop with a kick on beat 1.",
             body=["Adding the kick on 1 gives the one drop more forward drive. The side stick stays on beat 3, alone.",
                   "The names overlap: some players call a four-on-the-floor groove rockers too, so kick count alone "
                   "does not separate rockers from steppers."],
             listen=["Kick on 1, kick and side stick on 3.",
                     "Try this, Kick on every beat: the other thing called rockers."],
             examples=[Example("Rockers", "reggae-rockers"), Example("One drop, for comparison", "reggae-one-drop")],
             research=["Two lessons teach rockers with the kick on beats 1 and 3; Drums For Dummies (2011) describes "
                       "it as the one drop with a bass drum on every beat."]),
        Page("steppers", "", "Steppers", "The kick on every beat, the snare on 3.",
             body=["Four kicks to the bar under the one-drop snare: a march. Felt at half the grid tempo, it is a kick "
                   "on every eighth note.",
                   "The second example adds a second rim click after the drop, a double tap many drummers copied. "
                   "Where the two taps fall is a guess."],
             listen=["The steady, marching kick.", "In the second example: two rim clicks where the one drop has one."],
             examples=[Example("Steppers", "reggae-steppers"),
                       Example("Rockers / steppers with a double rim tap", "reggae-double-rim")],
             research=["Three lessons describe steppers with the bass drum on every beat. A reggae history (Bradley, "
                       "2001) describes a double tap on the rim that other drummers copied once it reached number 1."],
             drummers=[("Sly Dunbar", "associated with rockers; an early user of electronic drums")]),
        Page("ska", "", "Ska", "Side stick and kick together on 2 and 4, open hats on the off-beats.",
             body=["Beats 1 and 3 are empty on the drums. Kick and side stick land together on 2 and 4, and the right "
                   "hand plays eighths on an open hi-hat that the foot shuts on 2 and 4.",
                   "The feel sits between straight and swung. Lean towards the off-beats, where the guitar and piano "
                   "play. Later revivals play the same beat much faster."],
             listen=["Nothing on 1 and 3.", "The open hat shutting with each backbeat."],
             examples=[Example("Ska", "reggae-ska")],
             research=["Sharone's method book on Jamaican drumming (2017) gives the standard ska beat as straight "
                       "eighths on an open hi-hat, cross-stick and bass drum together on 2 and 4 and the hi-hat foot "
                       "closing on 2 and 4, at 110-136 bpm, with a \"straight/swung kind of feel\"."]),
        Page("fill", "", "Fill: high snare and tom pickup", "Short, late in the bar, and landing with no kick.",
             body=["A bar of one drop, then on beat 4 of the next bar a quick snare and high-tom pickup. The crash "
                   "lands on the 1 with no kick under it, because the one drop leaves beat 1 empty.",
                   "Reggae fills are short and placed late. Use a high, timbale-like snare or tom, not a run down the "
                   "kit."],
             listen=["The pickup on beat 4.", "The crash alone on the 1."],
             kind="fills", examples=[Example("High snare and tom pickup", "reggae-fill")],
             note="Common practice."),
    ],
))
