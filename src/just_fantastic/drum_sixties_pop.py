# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drum Styles: 60s Pop and Motown. Grooves from notes/drumming/styles-more.md (14A-14E),
corrected by verify-soul-funk-gospel.md (items 2 and 15); the history blurb from
history.md; drummers from the verify files' safe-to-publish lists. Generic teaching
patterns, not transcriptions.
"""

from __future__ import annotations

from just_fantastic.drum_styles import Example, Page, Sheet, add_sheet
from just_fantastic.drums import TryThis, groove, register

LAYERS = [("Kick", [36]), ("+ Snare", [38]), ("+ Hi-hat", [42, 46, 51])]


def _g(*args, **kw):
    g = groove(*args, **kw)
    register(g)
    return g


_g("sixties-four-on-snare", "Four on the snare", """
steps=16 bpm=110-150
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | n... a... n... a...
Bass Drum 1 (36)      RF | n... .... n... ..n.
Tambourine (54)       XP | n... n... n... n...
""", bpm=128, kit="Room", layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Hi-hat", [42]), ("+ Tambourine", [54])],
    tries=[
    TryThis("Backbeat only", "Take the snare off 1 and 3: the plain backbeat, at least as common in the style.",
            rows={38: ("LH", ".... a... .... a...")}),
    TryThis("Tambourine in eighths", "The tambourine player doubles up: every eighth note instead of every beat.",
            rows={54: ("XP", "n.n. n.n. n.n. n.n.")}),
    TryThis("Claps", "Hand claps on 2 and 4, another player beside the drummer.",
            rows={39: ("XP", ".... n... .... n...")}),
    TryThis("Kicks in between", "Kicks between the snares, the tambourine on 2 and 4 only.",
            rows={36: ("RF", "n.n. ..n. ..n. ..n."), 54: ("XP", ".... a... .... a...")}),
], summary="The snare on every beat, 2 and 4 a little louder, with a tambourine beside it.")

_g("sixties-girl-group", "The girl-group beat", """
steps=16 bpm=100-135
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... .... .... a...
Hand Clap (39)        XP | .... .... .... a...
Tambourine (54)       XP | .... .... .... a...
Bass Drum 1 (36)      RF | a... ..n. a... ....
""", bpm=116, kit="Room", layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Clap and tambourine", [39, 54]),
                                  ("+ Hi-hat", [42])], tries=[
    TryThis("Backbeat on 2 as well", "Add the snare on beat 2: an ordinary rock beat, and what a chorus often does.",
            rows={38: ("LH", ".... a... .... a...")}),
    TryThis("No hats", "Take the hi-hat away: only the three kicks and the one backbeat are left.",
            rows={42: ("RH", "")}),
], summary="Three kicks, on 1, the \"&\" of 2 and 3, answered by one backbeat on 4.")

_g("sixties-surf", "Surf beat on the floor tom", """
steps=16 bpm=140-180
Low Floor Tom (41)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a.a. .... a...
Bass Drum 1 (36)      RF | n... .... n... ....
""", bpm=160, kit="Room", simplified=True, layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Floor tom", [41])],
    tries=[
    TryThis("On the ride", "The same eighths on the ride cymbal: the surf beat's other common form.",
            rows={41: ("RH", ""), 51: ("RH", "n.n. n.n. n.n. n.n.")}),
    TryThis("Tom break", "Everything but the kick becomes sixteenths on the floor tom, loud on each beat.",
            rows={41: ("R/L", "annn annn annn annn"), 38: ("LH", "")}),
    TryThis("Plain backbeat", "Take away the extra snare after beat 2.", rows={38: ("LH", ".... a... .... a...")}),
], summary="Eighths on the floor tom and a doubled first backbeat: 2, the \"&\" of 2, then 4.")

_g("sixties-british-beat", "British beat", """
steps=16 bpm=120-160
Open Hi-Hat (46)      RH | a.n. a.n. a.n. a.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... ..n. n.n. ....
""", bpm=140, kit="Room", layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Hi-hat", [46, 42])], tries=[
    TryThis("Tighten up", "Close the hi-hat: the wash goes and the beat turns neat.",
            rows={46: ("RH", ""), 42: ("RH", "a.n. a.n. a.n. a.n.")}),
    TryThis("Simple kick", "The kick on 1 and 3 only.", rows={36: ("RF", "n... .... n... ....")}),
], summary="Rock-and-roll backbeat on a half-open, washy hi-hat that pushes every beat.")

_g("sixties-twist", "Twist and early rock and roll", """
steps=16 bpm=130-170
Ride Cymbal 1 (51)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... n... n... n...
Pedal Hi-Hat (44)     LF | .... n... .... n...
""", bpm=148, swing_unit=8, layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Ride", [51]), ("+ Hi-hat foot", [44])],
    tries=[
    TryThis("Shuffle it", "Swing the eighths all the way (66%): the older shuffle feel.", swing=66),
    TryThis("Halfway", "Swing at 56%: between straight and shuffled, where many mid-1950s records sit.", swing=56),
    TryThis("Kick on 1 and 3", "Take the kick off 2 and 4.", rows={36: ("RF", "n... .... n... ....")}),
], summary="A swing drummer's setup played straight: ride eighths, a soft kick on every beat, a hard backbeat.")

_g("sixties-fill-eighths", "Eighths down the kit", """
steps=16 bpm=110-150
Crash Cymbal 1 (49)   RH | .... .... .... .... | .... .... .... .... | a... .... .... ....
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n. | n.n. n.n. .... .... | .... n.n. n.n. n.n.
Acoustic Snare (38)   LH | n... a... n... a... | n... a... .... .... | n... a... n... a...
Acoustic Snare (38)   RH | .... .... .... .... | .... .... a... .... | .... .... .... ....
Hi-Mid Tom (48)       LH | .... .... .... .... | .... .... ..n. .... | .... .... .... ....
Low-Mid Tom (47)      RH | .... .... .... .... | .... .... .... n... | .... .... .... ....
Low Floor Tom (41)    LH | .... .... .... .... | .... .... .... ..a. | .... .... .... ....
Bass Drum 1 (36)      RF | n... .... n... ..n. | n... .... n... n... | a... .... n... ..n.
Tambourine (54)       XP | n... n... n... n... | n... n... n... n... | n... n... n... n...
""", bpm=128, kit="Room", summary="A bar of four on the snare, then two beats of eighth notes from the snare down "
   "three toms, landing on the crash.")

SIXTIES_POP = add_sheet(Sheet(
    "sixties-pop", "60s Pop and Motown", 20, "#F76B15",
    "Session drummers, tambourines and one famous backbeat: the beats of sixties pop.",
    intro=["Sixties pop drumming keeps the rock-and-roll backbeat and decorates it: a snare on all four beats, a "
           "tambourine or claps beside the drummer, a backbeat left out, a floor tom instead of a cymbal. The kit is "
           "small and the parts are plain; the sound of the room does much of the work.",
           "Most of these records were made by a few studio drummers whose names were not on the sleeve. The Room "
           "kit suits them best."],
    where=["Sixties pop was made by small pools of session drummers: three house drummers did most of the work at "
           "the Detroit label, and a few Los Angeles players did the same for girl-group and surf records. The "
           "Detroit sound was described at the time as \"a four-beat drum pattern\" with tambourines on the "
           "backbeat. In February 1964 a British beat group played American television with the drum maker's name "
           "on the bass drum head, and that maker's sales roughly doubled within two years: the kit had become "
           "something to look at."],
    drummers=[("Benny Benjamin", "the Detroit label's essential drummer"),
              ("Hal Blaine", "\"the most recorded drummer in history\""),
              ("Ringo Starr", "the \"snatch\" hi-hat; time feel over display"),
              ("Earl Palmer", "in his own words, moved the beat from shuffle to straight eighths")],
    pages=[
        Page("four-on-the-snare", "", "Four on the snare", "The snare on every beat, with a tambourine beside it.",
             body=["The snare plays all four beats, 2 and 4 a little louder so the bar still has a backbeat, and a "
                   "tambourine player doubles it. It stomps where an ordinary backbeat rocks.",
                   "It is a signature Detroit beat, heard on some of the label's best-known uptempo records; the "
                   "plain backbeat on 2 and 4 was at least as common. Keep the tambourine as loud as the snare."],
             listen=["The snare on all four beats, louder on 2 and 4.", "The tambourine sitting right on the snare."],
             examples=[Example("Four on the snare", "sixties-four-on-snare")],
             research=["A published lesson on the style says it is \"not one single drum pattern\": the backbeat on "
                       "2 and 4 is a common frame and the snare on all four beats another important sound; the "
                       "tambourine marks the backbeat, all four beats or eighths, at about 110 to 150 bpm."],
             note="A generic teaching pattern; the kick part is common practice."),
        Page("girl-group-beat", "", "The girl-group beat", "Three kicks and one backbeat: boom, ba-boom, crack.",
             body=["Kicks on 1, the \"&\" of 2 and 3, then a single snare on 4, doubled by claps and tambourine. "
                   "Beat 2 is left empty: the wait for the one backbeat is the hook.",
                   "The sound is the room: a big, reverberant snare and a round, soft kick. The beat has been "
                   "quoted in pop, rock and indie records of every decade since the early 1960s."],
             listen=["Nothing on beat 2.", "Try this, Backbeat on 2 as well: an ordinary rock beat."],
             examples=[Example("The girl-group beat", "sixties-girl-group")],
             research=["Published accounts of the beat (Moorefield 2005, as cited in an encyclopedia article): the "
                       "snare strikes only on beat 4 until the chorus adds beat 2, with tambourine and handclaps on "
                       "the backbeat and heavy reverb."],
             drummers=[("Hal Blaine", "a famous beat of three bass-drum notes and one backbeat")]),
        Page("surf-beat", "", "Surf beat", "Eighths on the floor tom and a doubled first backbeat.",
             body=["The right hand plays its eighths on the floor tom instead of a cymbal, and the snare answers on 2, "
                   "the \"&\" of 2 and 4. Both snares of the pair are equally loud.",
                   "Play on top of the beat: surf drumming rushes forward where roots rock leans back. Heard in "
                   "instrumental surf rock of the early 1960s, and in punk and film music since."],
             listen=["The rumble of the floor tom.", "Two snares close together, then one."],
             examples=[Example("Surf beat", "sixties-surf")],
             note="The tom break in Try this is plain accents on every beat, not any recorded drum solo."),
        Page("british-beat", "", "British beat", "A backbeat on a washy, half-open hi-hat that pushes every beat.",
             body=["The rock-and-roll backbeat with a driving accent on all four beats, played on a half-open hi-hat "
                   "that washes rather than ticks. Little dynamic range and no ghost notes: steady, bright and a "
                   "little ahead.",
                   "Heard from the British beat groups of 1962 to 1966 and the guitar pop that copies them."],
             listen=["The hi-hat wash and its push on every beat.", "Try this, Tighten up: the wash goes."],
             examples=[Example("British beat", "sixties-british-beat")],
             research=["A music textbook (Hurry, Phillips and Richards 2001, as cited in an encyclopedia article): "
                       "the style's strong beat keeps the rock-and-roll backbeat, \"but often with a driving "
                       "emphasis on all the beats of a 4/4 bar\"."],
             note="The kick and the open hi-hat are common practice; no source gives them."),
        Page("twist", "", "Twist and early rock and roll", "Ride eighths, a soft kick on every beat, a hard backbeat.",
             body=["A swing drummer's kit and habits, straightened: the ride plays even eighths, the kick touches "
                   "every beat softly under the bass, and the hi-hat foot closes on 2 and 4. The snare is the only "
                   "loud thing.",
                   "Heard as rock and roll moved from the shuffle to straight eighths in the mid to late 1950s, and "
                   "on the dance-craze records of the early 1960s."],
             listen=["The soft, even kick under every beat.", "Try this, Shuffle it: the older swung feel."],
             examples=[Example("Twist and early rock and roll", "sixties-twist")],
             drummers=[("Earl Palmer", "in his own words, moved from the shuffle to that straight eighth-note feel")],
             note="A generic teaching pattern; no source gives a named twist beat."),
        Page("fill", "", "Fill: eighths down the kit", "Two beats of eighth notes from the snare down the toms.",
             body=["Sixties fills are short and plain: here a bar of four on the snare, then from beat 3 eighth notes "
                   "on the snare and three toms, high to low, and the crash with the kick on the next 1. The "
                   "tambourine keeps going through it.",
                   "At these tempos eighth notes are enough; sixteenths would crowd the singer."],
             listen=["The hi-hat stops when the hands go to the drums.", "Each tom lower than the last."],
             kind="fills", examples=[Example("Eighths down the kit", "sixties-fill-eighths")]),
    ],
))
