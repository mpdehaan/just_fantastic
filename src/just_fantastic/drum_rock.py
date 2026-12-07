# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drum Styles: Rock. Grooves from notes/drumming/styles.md (1A and the fill) and
styles-more.md (13A-13F); the history blurb from history.md; drummers from the
verify files' safe-to-publish lists. Generic teaching patterns, not transcriptions.

This sheet is the model for the others: register the grooves (``_g``), then the
sheet (``add_sheet``) with a page per groove and one for the fill.
"""

from __future__ import annotations

from just_fantastic.drum_styles import Example, Page, Sheet, add_sheet
from just_fantastic.drums import TryThis, groove, register

LAYERS = [("Kick", [36]), ("+ Snare", [38]), ("+ Hi-hat", [42, 46, 51])]


def _g(*args, **kw):
    g = groove(*args, **kw)
    register(g)
    return g


_g("rock-pushed-kick", "Pushed kick", """
steps=16 bpm=90-135
Closed Hi-Hat (42)    RH | a.n. a.n. a.n. a.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... .... ..n. ....
""", bpm=112, kit="Standard", layers=LAYERS, tries=[
    TryThis("Kick back on 3", "Put the kick back on beat 3: the plain eighth-note rock beat.",
            rows={36: ("RF", "n... .... n.n. ....")}),
    TryThis("Push the next bar", "Add a kick on the last \"&\": the bar leans into the next one.",
            rows={36: ("RF", "n... .... ..n. ..n.")}),
], summary="The kick on beat 3 moves to the \"&\" after it; beat 3 is left empty.")

_g("rock-garage-four", "Garage four on the floor", """
steps=16 bpm=140-180
Closed Hi-Hat (42)    RH | a.n. a.n. a.n. a.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | a... a... a... a...
""", bpm=156, kit="Room", layers=LAYERS, tries=[
    TryThis("Sloshy hats", "The same eighths on a half-open hi-hat: looser and louder.",
            rows={42: ("RH", ""), 46: ("RH", "a.n. a.n. a.n. a.n.")}),
    TryThis("Stomp", "The right hand moves from the hi-hat to the floor tom.",
            rows={42: ("RH", ""), 41: ("RH", "a.n. a.n. a.n. a.n.")}),
    TryThis("Kick off 2 and 4", "Take the kick off 2 and 4 to hear the plain backbeat underneath.",
            rows={36: ("RF", "a... .... a... ....")}),
], summary="The kick on every beat with a rock backbeat, at punk and garage speed.")

_g("rock-tom-groove", "Tom groove", """
steps=16 bpm=100-140
Low Floor Tom (41)    RH | a.n. a.n. a.n. a.n.
Acoustic Snare (38)   LH | .... a... .... a...
Low-Mid Tom (47)      LH | .... ..n. .... ..n.
Bass Drum 1 (36)      RF | n... .... n.n. ....
Pedal Hi-Hat (44)     LF | n... n... n... n...
""", bpm=118, kit="Room", layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Floor tom", [41]), ("+ Second tom", [47]),
                                  ("+ Hi-hat foot", [44])], tries=[
    TryThis("Back to cymbals", "The same rhythm on the hi-hat: hear how much lighter it is.",
            rows={41: ("RH", ""), 42: ("RH", "a.n. a.n. a.n. a.n.")}),
    TryThis("No backbeat", "Take the snare away for a pure tom pattern.", rows={38: ("LH", "")}),
], summary="The right hand rides the floor tom instead of a cymbal; the left adds a second tom after each backbeat.")

_g("rock-laid-back", "Laid-back roots rock", """
steps=16 bpm=75-110
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... .... a..g
Bass Drum 1 (36)      RF | n... ..n. n... ..n.
""", bpm=88, kit="Room", swing=53, offsets={38: 17},
    velocities={42: [88, 64, 80, 60, 86, 66, 78, 62]},
    layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Hi-hat", [42])], tries=[
    TryThis("On top", "Take the snare's delay away: the groove tightens up.", offsets={38: 0}),
    TryThis("Lose the ghost", "Take out the soft snare before beat 1.", rows={38: ("LH", ".... a... .... a...")}),
], summary="Kick, snare and eighths, with the snare a little behind the beat and the eighths barely swung.")

_g("rock-fill-toms", "Sixteenths down the toms", """
steps=16 bpm=100-140
Crash Cymbal 1 (49)   RH  | .... .... .... .... | .... .... .... .... | a... .... .... ....
Closed Hi-Hat (42)    RH  | a.n. a.n. a.n. a.n. | a.n. a.n. .... .... | .... a.n. a.n. a.n.
Acoustic Snare (38)   LH  | .... a... .... a... | .... a... .... .... | .... a... .... a...
Acoustic Snare (38)   R/L | .... .... .... .... | .... .... nnnn .... | .... .... .... ....
Hi-Mid Tom (48)       R/L | .... .... .... .... | .... .... .... nn.. | .... .... .... ....
Low Floor Tom (41)    R/L | .... .... .... .... | .... .... .... ..na | .... .... .... ....
Bass Drum 1 (36)      RF  | n... .... n.n. .... | n... .... n... .... | a... .... n.n. ....
""", bpm=116, summary="A bar of groove, half a bar more, then sixteenths from the snare down the toms, "
   "landing on the crash.")

ROCK = add_sheet(Sheet(
    "rock", "Rock", 10, "#E5484D",
    "Eighth notes, a hard backbeat, and the ways rock drummers bend them.",
    intro=["Rock drumming is built on one frame: eighth notes on the hi-hat or ride, the kick on beats 1 and 3, and a "
           "loud snare on 2 and 4. Almost every rock groove moves one thing in that frame: a kick pushed early, the "
           "snare moved to beat 3, the kick on every beat, or the cymbal traded for a tom.",
           "Rock is played on a real kit at real volume: the Room and Power kits suit it better than the Standard one."],
    where=["Rock drumming is rhythm-and-blues drumming with the shuffle ironed flat. In New Orleans studios of the late "
           "1940s and early 1950s drummers put a loud snare on beats 2 and 4, the backbeat; in the mid-1950s the piano "
           "players started hammering even eighth notes, and the cymbal hand followed them from the shuffle to straight "
           "eighths. For a while records had both at once, a straight band over a drummer who still swung."],
    drummers=[("Ringo Starr", "time feel over display"), ("John Bonham", "kick doubles from one foot"),
              ("Levon Helm", "a late feel that leaves a pocket for the backbeat"),
              ("Meg White", "minimalist"), ("Kenny Aronoff", "power with finesse")],
    pages=[
        Page("eighth-note-rock", "", "Eighth-note rock", "The frame every rock groove starts from.",
             body=["Eighths on the closed hi-hat, kick on 1 and 3 (and the \"&\" of 3), a loud snare on 2 and 4. The "
                   "hi-hat leans on the beats: loud on the beat, softer on the \"&\"."],
             listen=["The snare is the loudest thing in the bar.", "The hi-hat is loud on the beat and softer between."],
             examples=[Example("Eighth-note rock", "rock-eighths")],
             note="A generic teaching pattern, as all the grooves in these sheets are."),
        Page("pushed-kick", "", "Pushed kick", "The kick on 3 moves to the \"&\" after it, and the bar leans forward.",
             body=["Beat 3 is left empty and the kick lands an eighth note later. Put the pushed kick where the bass "
                   "or the rhythm guitar pushes; against a bass note on beat 3 it sounds like a mistake.",
                   "Keep the hi-hat accent on beat 3 so the empty beat is still felt."],
             listen=["The gap on beat 3, and the kick just after it."],
             examples=[Example("Pushed kick", "rock-pushed-kick"), Example("The frame, for comparison", "rock-eighths")]),
        Page("half-time", "", "Half-time", "The tempo stays; the snare moves to beat 3, and the groove feels half as fast.",
             body=["The bar is the same length and the hi-hat keeps the same eighths; only the backbeat moves, from 2 "
                   "and 4 to 3. It is the sound of heavy choruses, bridges and breakdowns.",
                   "Make the one snare long and loud: it has twice the space to fill. The Power or Room kit helps."],
             listen=["One snare in the bar, on beat 3.", "Try this, Full time: the same tempo suddenly feels twice as fast."],
             examples=[Example("Half-time", "half-time")]),
        Page("garage-four", "", "Garage four on the floor", "The kick on every beat, the backbeat on top, at punk speed.",
             body=["The same frame as the disco beat, with rock sounds, rock tempos and no open hi-hat on the off-beats. "
                   "Hit everything hard and level: this beat is about drive, not detail.",
                   "Let the hats ring a little, half-open, instead of clamping them shut."],
             listen=["The kick under every beat.", "Try this, Stomp: the floor tom in place of the hi-hat."],
             examples=[Example("Garage four on the floor", "rock-garage-four")]),
        Page("punk-beat", "", "Punk beat", "Kick on every beat, snare on every \"&\": the backbeat twice as often.",
             body=["The fast two-beat: the oom-pah of a polka at rock volume. The snares are accents, all equal, over a "
                   "loose, sloshy hi-hat. At the top of the tempo range drummers play the hat on the beats only.",
                   "Thrash metal took the same skeleton with tight, closed hats."],
             listen=["Kick and snare alternate eighth by eighth.",
                     "Try this, Half the speed: the same tempo with an ordinary backbeat."],
             examples=[Example("Punk beat", "double-time")],
             research=["A published lesson on punk beats puts the backbeats on the \"ands\", played as accents or "
                       "rimshots, over steady, sloshy open eighths, with examples from about 142 to 189 bpm."]),
        Page("tom-groove", "", "Tom groove", "The right hand on the floor tom instead of a cymbal.",
             body=["With no cymbal there is no high end, so the hi-hat foot keeps ticking on every beat to hold the "
                   "time. Toms need shape: lean on the beats and let the notes between fall away.",
                   "Heard in verses and intros, and in the \"tribal\" sections of alternative rock and film music."],
             listen=["The low rumble of the floor tom where the hi-hat would be.",
                     "The second tom answering each backbeat."],
             examples=[Example("Tom groove", "rock-tom-groove")]),
        Page("laid-back", "", "Laid-back roots rock", "The snare a little behind the beat, the eighths barely swung.",
             body=["The hi-hat stays on the grid and the snare sits behind it: the gap is the laid-back feel. The "
                   "eighths sit between straight and shuffled (swing about 53%), and no two hats are quite the same.",
                   "Heard in the roots rock and country rock of the late 1960s and 1970s, and in Americana today."],
             listen=["The snare landing just after the hi-hat.", "Try this, On top: the same groove with the snare on time."],
             examples=[Example("Laid back (snare 17 ms late)", "rock-laid-back")],
             research=["Câmara and colleagues (2020): drummers asked to play laid back put the snare about 17 ms later "
                       "than the click at 96 bpm."]),
        Page("fill", "", "Fill: sixteenths down the toms", "The rock fill: snare, then down the toms, then the crash.",
             body=["Half a bar of groove, then even sixteenths: four on the snare, two on the high tom, two on the floor "
                   "tom, and the crash with the kick on the next beat 1. The hands alternate, so the hi-hat stops.",
                   "The fill goes at the end of a phrase, usually the fourth or eighth bar, and the crash marks the new "
                   "section."],
             listen=["The hi-hat drops out when the hands go to the drums.", "The crash and kick together on the 1."],
             kind="fills", examples=[Example("Sixteenths down the toms", "rock-fill-toms")]),
    ],
))
