# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The Drumming study sheet: how drums work on a grid. The kit, feel (loudness,
the hi-hat, swing, ahead and behind the beat, humanize, syncopation), first
grooves, fills, drums through a song, and a drum grid workshop. One page per
topic, the same pages in the app and in drumming.pdf.

    python -m just_fantastic.study drumming --output output/study/drumming.pdf

Every "From the research" line states a finding its source was checked for
(notes/drumming, and the verify files there, which win where they differ). Grooves
are generic teaching patterns, not transcriptions; "Drummers known for it" names
only drummers whose trait a source confirmed. The grid model is drums.py.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.utils import simpleSplit

from just_fantastic import drums as d
from just_fantastic.drums import TryThis, groove, join, register
from just_fantastic.outputs.palette import INK, MUTED
from just_fantastic.outputs.pdf import HEADER_MARGIN, NumberedCanvas, draw_page_header, page_count_label

PAGE_W, PAGE_H = landscape(letter)
MARGIN = HEADER_MARGIN
LABEL = "Drumming"

# one color per limb, on the grid's row labels and hits (the screen uses the same)
LIMB_COLORS = {"RH": "#3E63DD", "LH": "#F76B15", "RF": "#30A46C", "LF": "#8E4EC6", "XP": "#8B8D98", "--": "#6B6B6B"}

CHAPTERS = [
    ("kit", "The kit", "The sounds, who plays them, and how to read a grid."),
    ("feel", "Feel", "Loudness, the hi-hat, swing, ahead and behind the beat."),
    ("first", "First grooves", "The beats nearly every style is built from."),
    ("fills", "Fills", "What a fill is for, how long it is, and where it goes."),
    ("song", "Through a song", "How the drums change from verse to chorus, and how songs start and end."),
    ("workshop", "Workshop", "A blank grid: load any groove, change it, hear it."),
]
CHAPTER_COLORS = {"kit": "#3E63DD", "feel": "#8E4EC6", "first": "#E5484D", "fills": "#F76B15", "song": "#30A46C",
                  "workshop": "#12A594"}


# ================================================================ the grooves

def _g(*args, **kw):
    g = groove(*args, **kw)
    register(g)
    return g


LAYERS = [("Kick", [36]), ("+ Snare", [38]), ("+ Hi-hat", [42, 46, 51])]

ROCK = _g("rock-eighths", "Eighth-note rock", """
steps=16 bpm=100-140
Closed Hi-Hat (42)    RH | a.n. a.n. a.n. a.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... .... n.n. ....
""", bpm=110, kit="Standard", layers=LAYERS, tries=[
    TryThis("Push the kick", "Move the kick from beat 3 to the \"and\" after it: the bar leans forward.",
            rows={36: ("RF", "n... .... ..n. ....")}),
    TryThis("Ride instead of hi-hat", "The same pattern on the ride cymbal: the sound of a chorus.",
            rows={42: ("RH", ""), 51: ("RH", "a.n. a.n. a.n. a.n.")}),
    TryThis("Snare on 1 and 3", "Put the snare on the beats where the kick is: the backbeat is gone and it marches.",
            rows={38: ("LH", "a... .... a... ....")}),
], summary="Hi-hat eighths, kick on 1 and 3, snare on 2 and 4: the template the others change.")

SIXTEENTHS = _g("sixteenth-hats", "Sixteenth-note hi-hat", """
steps=16 bpm=80-110
Closed Hi-Hat (42)    RH | nnnn nnnn nnnn nnnn
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... .... n.n. ....
""", bpm=92, velocities={42: [95, 55, 75, 50]}, layers=LAYERS, tries=[
    TryThis("Two hands", "Alternate the hands on the hi-hat; the hat drops out where the left hand plays the snare.",
            rows={42: ("R/L", "nnnn .nnn nnnn .nnn")}),
    TryThis("Every sixteenth the same", "No accents: hear how flat it gets.",
            rows={42: ("RH", "nnnn nnnn nnnn nnnn")}),
], summary="One hand on all sixteen hi-hat steps, loud on the beat and soft in between.")

FOUR_FLOOR = _g("four-on-the-floor", "Four on the floor", """
steps=16 bpm=110-130
Closed Hi-Hat (42)    RH | n... n... n... n...
Open Hi-Hat (46)      RH | ..n. ..n. ..n. ..n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | a... a... a... a...
""", bpm=120, layers=LAYERS, tries=[
    TryThis("Rock version", "Hi-hat eighths with no open hat: the garage and punk four on the floor.",
            rows={46: ("RH", ""), 42: ("RH", "a.n. a.n. a.n. a.n.")}),
    TryThis("Kick on 1 and 3 only", "Take the kick off 2 and 4 to hear the plain backbeat underneath.",
            rows={36: ("RF", "a... .... a... ....")}),
], summary="The kick on every beat, the hi-hat opening on every \"and\".")

BACKBEAT = _g("backbeat", "The backbeat", """
steps=16 bpm=100-140
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... .... n... ....
""", bpm=116, layers=LAYERS, tries=[
    TryThis("No backbeat", "Take the snare away: the beat is still there, but nothing pulls you to 2 and 4.",
            rows={38: ("LH", "")}),
    TryThis("Clap along", "Add hand claps on 2 and 4, the way an audience joins in (another player, not the drummer).",
            rows={39: ("XP", ".... n... .... n...")}),
], summary="A loud snare on beats 2 and 4: the hit almost every popular style shares.")

HALF_TIME = _g("half-time", "Half-time", """
steps=16 bpm=100-160
Closed Hi-Hat (42)    RH | a.n. n.n. a.n. n.n.
Acoustic Snare (38)   LH | .... .... a... ....
Bass Drum 1 (36)      RF | n... ..n. .... ..n.
""", bpm=120, kit="Power", layers=LAYERS, tries=[
    TryThis("Full time", "Move the snare back to 2 and 4: the same tempo suddenly feels twice as fast.",
            rows={38: ("LH", ".... a... .... a...")}),
    TryThis("Open up", "The ride instead of the hi-hat, as in a big chorus or a breakdown.",
            rows={42: ("RH", ""), 51: ("RH", "a.n. n.n. a.n. n.n.")}),
], summary="The tempo stays; the snare moves to beat 3 and the groove feels half as fast.")

DOUBLE_TIME = _g("double-time", "Double-time (the punk beat)", """
steps=16 bpm=150-200
Open Hi-Hat (46)      RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | ..a. ..a. ..a. ..a.
Bass Drum 1 (36)      RF | n... n... n... n...
""", bpm=168, layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Hi-hat", [46, 42])], tries=[
    TryThis("Half the speed, same tempo", "Snares back on 2 and 4, kicks on 1, the \"&\" of 2 and 3.",
            rows={38: ("LH", ".... a... .... a..."), 36: ("RF", "n... ..n. n... ....")}),
    TryThis("Tight hats", "Closed hi-hat instead of the sloshy open one: the thrash version.",
            rows={46: ("RH", ""), 42: ("RH", "n.n. n.n. n.n. n.n.")}),
], summary="Kick on every beat, snare on every \"and\": the backbeat twice as often.")

SHUFFLE = _g("shuffle", "The shuffle", """
steps=12 bpm=80-130
Closed Hi-Hat (42)    RH | a.n a.n a.n a.n
Acoustic Snare (38)   LH | ... a.. ... a..
Bass Drum 1 (36)      RF | n.. ... n.. ...
""", bpm=100, kit="Room", layers=LAYERS, tries=[
    TryThis("Double shuffle", "Both hands shuffle: ride long-short, the snare ghosting the same rhythm, kick on every beat.",
            rows={42: ("RH", ""), 51: ("RH", "a.n a.n a.n a.n"), 38: ("LH", "g.g a.g g.g a.g"),
                  36: ("RF", "n.. n.. n.. n..")}),
    TryThis("Kick on every beat", "Four kicks to the bar: heavier, more Chicago.",
            rows={36: ("RF", "n.. n.. n.. n..")}),
], summary="Long-short, long-short: the beat split in three, the first two tied together.")

# then and now: the straight version on the same 12-step grid, for the shuffle page
SHUFFLE_STRAIGHT = _g("rock-eighths-for-shuffle", "Rock eighths", """
steps=16 bpm=100-130
Closed Hi-Hat (42)    RH | a.n. a.n. a.n. a.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... .... n... ....
""", bpm=100)

# ---- the kit: double drumming and the pedal (then and now)
DOUBLE_DRUMMING = _g("double-drumming", "Then: double drumming", """
steps=16 bpm=90-120
Acoustic Snare (38)   LH | ..n. n.n. ..n. n.n.
Bass Drum 1 (36)      RH | n... .... n... ....
""", bpm=104, summary="One player, two drums, both hands and no feet.")
PEDAL = _g("pedal-drumming", "Now: the pedal", """
steps=16 bpm=90-120
Acoustic Snare (38)   R/L | n.nn n.nn n.nn n.nn
Bass Drum 1 (36)      RF  | n... n... n... n...
""", bpm=104, summary="The foot takes the bass drum; both hands are free for the snare.")

# ---- hands and feet: the low-boy and the hi-hat (then and now)
LOW_BOY = _g("low-boy", "Then: the low-boy", """
steps=12 bpm=120-180
Acoustic Snare (38)   RH | n.. a.. n.. a..
Bass Drum 1 (36)      RF | n.. ... n.. ...
Pedal Hi-Hat (44)     LF | ... n.. ... n..
""", bpm=140, kit="Jazz", summary="The cymbals near the floor, clapped by the foot on 2 and 4 under snare time.")
HIGH_HAT = _g("high-hat", "Now: the hi-hat", """
steps=12 bpm=120-180
Closed Hi-Hat (42)    RH | a.n a.n a.n a.n
Bass Drum 1 (36)      RF | n.. n.. n.. n..
Pedal Hi-Hat (44)     LF | ... n.. ... n..
""", bpm=140, kit="Jazz", summary="The stand raised so the sticks reach: the time moves up onto the cymbals.")
TWO_HANDS = _g("two-handed-hats", "Two hands on the hi-hat", """
steps=16 bpm=105-125
Closed Hi-Hat (42)    R/L | ngng .gng ngng .gng
Acoustic Snare (38)   RH  | .... a... .... a...
Bass Drum 1 (36)      RF  | a... a... a... a...
""", bpm=114, summary="Sixteenths with both hands; the right hand leaves the hat to play the snare.")

# ---- feel: loudness
_FUNK = """
steps=16 bpm=85-110
Closed Hi-Hat (42)    RH | a.n. a.n. a.n. a.n.
Acoustic Snare (38)   LH | .... a..g .g.. a..g
Bass Drum 1 (36)      RF | n..n .... ..n. ....
"""
FLAT = _g("velocity-flat", "Every hit the same", """
steps=16 bpm=85-110
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... n... .... n...
Bass Drum 1 (36)      RF | n..n .... ..n. ....
""", bpm=96)
ACCENTED = _g("velocity-accents", "Accents", """
steps=16 bpm=85-110
Closed Hi-Hat (42)    RH | a.s. a.s. a.s. a.s.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n..n .... ..n. ....
""", bpm=96)
GHOSTS = _g("velocity-ghosts", "With ghost notes", _FUNK, bpm=96,
            layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Hi-hat", [42]), ("+ Ghost notes", [-1])])

HATS_FLAT = _g("hats-flat", "Eighths, all the same", """
steps=16 bpm=90-130
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... .... n... ....
""", bpm=110)
HATS_BEATS = _g("hats-beats", "Eighths, the beats strong", """
steps=16 bpm=90-130
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... .... n... ....
""", bpm=110, velocities={42: [96, 66]})
HATS_OFF = _g("hats-offbeats", "Eighths, the off-beats strong", """
steps=16 bpm=90-130
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | a... a... a... a...
""", bpm=118, velocities={42: [64, 98]})
HATS_SIXTEENTHS = _g("hats-sixteenths", "Sixteenths, one hand", """
steps=16 bpm=80-110
Closed Hi-Hat (42)    RH | nnnn nnnn nnnn nnnn
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... .... n.n. ....
""", bpm=90, velocities={42: [95, 55, 75, 50]})

# ---- feel: swing (one groove, played at four settings)
SWING = _g("swing-sixteenths", "Sixteenth swing", """
steps=16 bpm=80-100
Closed Hi-Hat (42)    RH | nnnn nnnn nnnn nnnn
Acoustic Snare (38)   LH | .... a..g .... a...
Bass Drum 1 (36)      RF | n..n .... ..n. ..n.
""", bpm=90, velocities={42: [92, 58, 78, 54]})

# ---- feel: ahead, on and behind the beat. The click is the steady reference.
POCKET = _g("pocket", "Backbeat against a click", """
steps=16 bpm=80-100
Metronome Click (33)  -- | n... n... n... n...
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... .... n... ....
""", bpm=90, velocities={42: [92, 66], 33: [70]}, kit="Room", tries=[
    TryThis("No click", "Take the click away and listen to the band alone.", rows={33: ("--", "")}),
])

# ---- feel: humanize
HUMAN = _g("humanize-groove", "Rock with sixteenth hats", """
steps=16 bpm=90-110
Closed Hi-Hat (42)    RH | nnnn nnnn nnnn nnnn
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... ..n. n.n. ....
""", bpm=100, velocities={42: [92, 56, 76, 52]})

# ---- feel: syncopation (made up for the page: plain, moderate, busy)
SYNC_LOW = _g("sync-low", "Little syncopation", """
steps=16 bpm=100-120
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... n... n... n...
""", bpm=110)
SYNC_MID = _g("sync-mid", "Some syncopation", """
steps=16 bpm=100-120
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a..g .g.. a...
Bass Drum 1 (36)      RF | n..n .... ..n. ..n.
""", bpm=110)
SYNC_HIGH = _g("sync-high", "A lot of syncopation", """
steps=16 bpm=100-120
Closed Hi-Hat (42)    RH | .n.n .n.n .n.n .n.n
Acoustic Snare (38)   LH | ...a ..a. .a.. ..a.
Bass Drum 1 (36)      RF | .n.. .n.. ...n .n..
""", bpm=110)

# ================================================================ fills

# The reference groove the fills interrupt, and the landing on the next 1.
_REF = """
steps=16 bpm=90-140
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | a... .... a.n. ....
"""
REF = groove("fill-reference", "Reference groove", _REF, bpm=110)
LAND = groove("fill-landing", "Landing", """
steps=16 bpm=90-140
Crash Cymbal 1 (49)   RH | a... .... .... ....
Closed Hi-Hat (42)    RH | ..n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | a... .... a.n. ....
""", bpm=110)

FILL_GRIDS = [
    ("F1", "Lift: open hat on the last eighth", "none", "A changed note, not a fill: the end of a 4-bar phrase, or under a vocal.", """
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n...
Open Hi-Hat (46)      RH | .... .... .... ..n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | a... .... a.n. ....
"""),
    ("F2", "Pickup: two snare sixteenths", "half a beat", "Small changes, and the pickup that starts a song after a count-in.", """
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n...
Acoustic Snare (38)   LH | .... a... .... a...
Acoustic Snare (38)   R/L | .... .... .... ..na
Bass Drum 1 (36)      RF | a... .... a.n. ....
"""),
    ("F3", "One beat of snare sixteenths", "one beat", "The everyday fill: verse into chorus.", """
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. ....
Acoustic Snare (38)   LH | .... a... .... ....
Acoustic Snare (38)   L/R | .... .... .... nnna
Bass Drum 1 (36)      RF | a... .... a.n. ....
"""),
    ("F4", "Two beats of eighths down the kit", "two beats", "Slow songs, very fast songs, gentle changes.", """
Closed Hi-Hat (42)    RH | n.n. n.n. .... ....
Acoustic Snare (38)   LH | .... a... .... ....
Acoustic Snare (38)   RH | .... .... a... ....
High Tom (50)         LH | .... .... ..n. ....
Low-Mid Tom (47)      RH | .... .... .... n...
High Floor Tom (43)   LH | .... .... .... ..a.
Bass Drum 1 (36)      RF | a... .... n... n...
"""),
    ("F5", "Two beats: snare, then toms", "two beats", "The standard medium fill: into a chorus, out of a bridge.", """
Closed Hi-Hat (42)    RH | n.n. n.n. .... ....
Acoustic Snare (38)   LH | .... a... .... ....
Acoustic Snare (38)   R/L | .... .... annn ....
High Tom (50)         R/L | .... .... .... an..
High Floor Tom (43)   R/L | .... .... .... ..na
Bass Drum 1 (36)      RF | a... .... n... n...
"""),
    ("F6", "A full bar down the kit", "one bar", "The biggest change in the song: into the last chorus, or the ending.", """
Acoustic Snare (38)   R/L | annn .... .... ....
High Tom (50)         R/L | .... annn .... ....
Low-Mid Tom (47)      R/L | .... .... annn ....
High Floor Tom (43)   R/L | .... .... .... anna
Bass Drum 1 (36)      RF | n... n... n... n...
"""),
    ("F7", "A full bar of snare sixteenths, getting louder", "one bar", "The end of a pre-chorus: something is coming.", """
Acoustic Snare (38)   R/L | gggg nnnn nnnn aaaa
Bass Drum 1 (36)      RF | n... n... n... n...
"""),
    ("F8", "Eighths on snare and floor tom together", "one bar", "Rock and anthem choruses; heavier and easier than F7.", """
Acoustic Snare (38)   LH | n.n. n.n. n.n. a.a.
High Floor Tom (43)   RH | n.n. n.n. n.n. a.a.
Bass Drum 1 (36)      RF | n... n... n... n...
"""),
    ("F9", "Two beats, hands and foot", "two beats", "When tom rolls have been used already: the kick keeps it heavy.", """
Closed Hi-Hat (42)    RH | n.n. n.n. .... ....
Acoustic Snare (38)   LH | .... a... .... ....
Acoustic Snare (38)   R/L | .... .... an.. ....
High Floor Tom (43)   R/L | .... .... .... an..
Bass Drum 1 (36)      RF | a... .... ..n. ..n.
"""),
    ("F11", "Stop: the drums drop out", "silence", "Once a song, before the last chorus: silence is a fill too.", """
Crash Cymbal 1 (49)   RH | a... .... .... ....
Bass Drum 1 (36)      RF | a... .... .... ....
"""),
]
# F7, F8 and F12 rise evenly in loudness; set exact ramps
_RAMPS = {"F7": {38: [40 + round(85 * i / 15) for i in range(16)]}, "F8": {38: [60 + round(65 * i / 7) for i in range(8)],
                                                                             43: [60 + round(65 * i / 7) for i in range(8)]}}

FILLS: dict[str, d.Groove] = {}
for code, name, length, use, grid in FILL_GRIDS:
    bar = groove(f"fill-{code.lower()}-bar", name, "steps=16 bpm=90-140\n" + grid, bpm=110,
                 velocities=_RAMPS.get(code))
    landing = LAND if code not in ("F1", "F11") else REF
    g = join(f"fill-{code.lower()}", f"{code}. {name}", [REF, REF, REF, bar, landing], bpm=110,
             summary=f"Length: {length}. {use}")
    FILLS[code] = g
    register(g)

# F10, triplets, inside a shuffle; F12, two bars of rising density
F10_BAR = groove("fill-f10-bar", "Two-beat triplet fill", """
steps=12 bpm=60-130
Closed Hi-Hat (42)    RH | a.n a.n ... ...
Acoustic Snare (38)   LH | ... a.. ... ...
Acoustic Snare (38)   R/L | ... ... ann ...
High Tom (50)         LH | ... ... ... n..
Low-Mid Tom (47)      RH | ... ... ... .n.
High Floor Tom (43)   LH | ... ... ... ..a
Bass Drum 1 (36)      RF | n.. ... n.. ...
""")
_SHUF = groove("shuffle-ref", "Shuffle", """
steps=12 bpm=60-130
Closed Hi-Hat (42)    RH | a.n a.n a.n a.n
Acoustic Snare (38)   LH | ... a.. ... a..
Bass Drum 1 (36)      RF | n.. ... n.. ...
""")
_SHUF_LAND = groove("shuffle-land", "Shuffle landing", """
steps=12 bpm=60-130
Crash Cymbal 1 (49)   RH | a.. ... ... ...
Closed Hi-Hat (42)    RH | ..n a.n a.n a.n
Acoustic Snare (38)   LH | ... a.. ... a..
Bass Drum 1 (36)      RF | a.. ... n.. ...
""")
FILLS["F10"] = join("fill-f10", "F10. Two beats of triplets", [_SHUF, _SHUF, _SHUF, F10_BAR, _SHUF_LAND], bpm=96,
                    summary="Length: two beats. For shuffles, 12/8 ballads, swing and blues: triplet fills in triplet songs.")
F12_BARS = groove("fill-f12-bars", "Two-bar build", """
steps=16 bpm=90-140
Acoustic Snare (38)   R/L | n... n... n... n... n.n. n.n. aaaa aaaa
Bass Drum 1 (36)      RF | n... n... n... n... n... n... n... n...
""", velocities={38: [55 + round(70 * i / 21) for i in range(22)]})
FILLS["F12"] = join("fill-f12", "F12. Two bars of rising density", [REF, REF, F12_BARS, LAND], bpm=110,
                    summary="Length: two bars: quarters, eighths, sixteenths. The end of a pre-chorus or a breakdown.")
register(FILLS["F10"], FILLS["F12"])
FILL_ORDER = ["F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "F10", "F11", "F12"]

NO_FILL = join("phrase-no-fill", "Four bars, no fill", [REF, REF, REF, REF, REF], bpm=110)
register(NO_FILL)

# where fills go: eight bars three ways, then the next 1
_F3_BAR = groove("f3-bar", "", "steps=16\n" + FILL_GRIDS[2][4])
_F1_BAR = groove("f1-bar", "", "steps=16\n" + FILL_GRIDS[0][4])
_F5_BAR = groove("f5-bar", "", "steps=16\n" + FILL_GRIDS[4][4])
PLACE_EVERY = join("place-every-bar", "A fill in every bar", [_F3_BAR] * 8 + [LAND], bpm=110)
PLACE_EIGHT = join("place-bar-8", "A fill in bar 8", [REF] * 7 + [_F3_BAR, LAND], bpm=110)
PLACE_FOUR_EIGHT = join("place-bars-4-8", "A lift in bar 4, a fill in bar 8", [REF] * 3 + [_F1_BAR] + [REF] * 3 + [_F5_BAR, LAND],
                        bpm=110)
register(PLACE_EVERY, PLACE_EIGHT, PLACE_FOUR_EIGHT)
WHAT_FILL = join("phrase-with-fill", "Four bars, a fill, and the crash", [REF, REF, REF, _F3_BAR, LAND], bpm=110)
register(WHAT_FILL)

# ================================================================ through a song

def _bars(grid: str) -> d.Groove:
    return groove("", "", "steps=16 bpm=90-120\n" + grid)


COUNT_IN = _bars("""
Side Stick (37)       LH | n... n... n... n...
""")
VERSE = _bars("""
Closed Hi-Hat (42)    RH | a.n. a.n. a.n. a.n.
Acoustic Snare (38)   LH | .... n... .... n...
Bass Drum 1 (36)      RF | n... .... n... ....
""")
VERSE_F2 = _bars("""
Closed Hi-Hat (42)    RH | a.n. a.n. a.n. a...
Acoustic Snare (38)   LH | .... n... .... n...
Acoustic Snare (38)   R/L | .... .... .... ..na
Bass Drum 1 (36)      RF | n... .... n... ....
""")
VERSE_F3 = _bars("""
Closed Hi-Hat (42)    RH | a.n. a.n. a.n. ....
Acoustic Snare (38)   LH | .... n... .... ....
Acoustic Snare (38)   L/R | .... .... .... nnna
Bass Drum 1 (36)      RF | n... .... n... ....
""")
PRE = _bars("""
High Floor Tom (43)   RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... n... n... n...
""")
PRE_F7 = _bars("""
Acoustic Snare (38)   R/L | gggg nnnn nnnn aaaa
Bass Drum 1 (36)      RF | n... n... n... n...
""")
PRE_F7.hits = [replace(h, velocity=v) if h.note == 38 else h for h, v in
               zip(sorted(PRE_F7.hits, key=lambda h: (h.note != 38, h.step)), [40 + round(85 * i / 15) for i in range(16)] + [85] * 4)]
CHORUS_1 = _bars("""
Crash Cymbal 1 (49)   RH | a... .... .... ....
Ride Cymbal 1 (51)    RH | ..n. a.n. a.n. a.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | a... .... a.n. ....
""")
CHORUS = _bars("""
Ride Cymbal 1 (51)    RH | a.n. a.n. a.n. a.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... .... n.n. ....
""")
CHORUS_F5 = _bars("""
Ride Cymbal 1 (51)    RH | a.n. a.n. .... ....
Acoustic Snare (38)   LH | .... a... .... ....
Acoustic Snare (38)   R/L | .... .... annn ....
High Tom (50)         R/L | .... .... .... an..
High Floor Tom (43)   R/L | .... .... .... ..na
Bass Drum 1 (36)      RF | n... .... n... n...
""")
BRIDGE_1 = _bars("""
Crash Cymbal 1 (49)   RH | a... .... .... ....
High Floor Tom (43)   RH | ..n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... .... a... ....
Bass Drum 1 (36)      RF | a... ..n. .... ..n.
""")
BRIDGE = _bars("""
High Floor Tom (43)   RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... .... a... ....
Bass Drum 1 (36)      RF | n... ..n. .... ..n.
""")
STOP = _bars("""
Crash Cymbal 1 (49)   RH | a... .... .... ....
Bass Drum 1 (36)      RF | a... .... .... ....
Acoustic Snare (38)   R/L | .... .... .... ..na
""")
LAST_1 = _bars("""
Crash Cymbal 1 (49)   RH | a... .... .... ....
Ride Cymbal 1 (51)    RH | ..n. a.n. a.n. a.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | a... .... a.n. ....
""")
F6_BAR = _bars(FILL_GRIDS[5][4])
FINAL = _bars("""
Crash Cymbal 1 (49)   RH | a... .... .... ....
Acoustic Snare (38)   LH | a... .... .... ....
Bass Drum 1 (36)      RF | a... .... .... ....
""")
SILENT = _bars("")

_SONG_PARTS = [  # (name, kind, bars, the chord of each bar ("" for none), what the drums do)
    ("Count-in", "intro", [COUNT_IN], [""],
     "Four side-stick clicks on the beats, the bar before the song: everyone knows the tempo and where 1 is."),
    ("Intro", "intro", [VERSE, VERSE_F3], ["", ""],
     "Two bars of the verse groove alone, and a one-beat fill: the crash on 1 brings the band in."),
    ("Verse", "verse", [VERSE, VERSE, VERSE, VERSE_F2], ["C", "Am", "C", "G"],
     "Closed hi-hat eighths, a plain backbeat, a simple kick. It leaves room for the voice. A two-note pickup leads on."),
    ("Pre-chorus", "prechorus", [PRE, PRE_F7], ["F", "G"],
     "The right hand moves to the floor tom and the kick plays every beat; then a bar of snare sixteenths, getting louder."),
    ("Chorus", "chorus", [CHORUS_1, CHORUS, CHORUS, CHORUS_F5], ["C", "G", "Am", "F"],
     "The crash on 1, the ride instead of the hi-hat, a louder backbeat, a busier kick. A two-beat fill leaves it."),
    ("Bridge", "bridge", [BRIDGE_1, BRIDGE, BRIDGE, STOP], ["Am", "F", "Dm", ""],
     "Contrast: half-time on the floor tom, the snare only on 3. Then a stop: one hit, silence, and a pickup."),
    ("Last chorus", "chorus", [LAST_1, CHORUS, CHORUS, F6_BAR], ["C", "G", "Am", "F"],
     "The chorus again, a little louder; a full bar down the toms into the ending."),
    ("Ending", "outro", [FINAL, SILENT], ["C", ""],
     "Everyone stops together: crash, snare and kick on 1, then nothing while the cymbal rings."),
]


def _song() -> d.Groove:
    parts, sections, chords, bar = [], [], [], 0
    for name, kind, bars, bar_chords, text in _SONG_PARTS:
        sections.append({"name": name, "kind": kind, "bar": bar, "bars": len(bars), "text": text})
        for i, sym in enumerate(bar_chords):
            if sym:
                chords.append((float((bar + i) * 4), 4.0, sym))
        parts += bars
        bar += len(bars)
    return join("through-a-song", "A made-up song", parts, bpm=104, sections=sections, chords=chords)


SONG = _song()
register(SONG)

# intros and endings
INTRO_COUNT = join("intro-count-in", "A count-in, then the band", [COUNT_IN, VERSE, VERSE, VERSE, VERSE_F2], bpm=104,
                   chords=[(4.0, 4.0, "C"), (8.0, 4.0, "Am"), (12.0, 4.0, "C"), (16.0, 4.0, "G")])
INTRO_ALONE = join("intro-drums-alone", "Drums alone, then the band", [VERSE, VERSE_F3, CHORUS_1, CHORUS], bpm=104,
                   chords=[(8.0, 4.0, "C"), (12.0, 4.0, "G")])
_HATS_ONLY = _bars("Closed Hi-Hat (42)    RH | a.n. a.n. a.n. a.n.")
_HATS_KICK = _bars("""
Closed Hi-Hat (42)    RH | a.n. a.n. a.n. a.n.
Bass Drum 1 (36)      RF | n... .... n... ....
""")
INTRO_BUILD = join("intro-building", "Building up: hat, then kick, then snare",
                   [_HATS_ONLY, _HATS_ONLY, _HATS_KICK, _HATS_KICK, VERSE, VERSE_F3, CHORUS_1], bpm=104,
                   chords=[(16.0, 4.0, "C"), (20.0, 4.0, "G"), (24.0, 4.0, "C")])
END_STOP = join("end-stop", "Stop together", [CHORUS, CHORUS, CHORUS, F6_BAR, FINAL, SILENT], bpm=104,
                chords=[(0.0, 4.0, "C"), (4.0, 4.0, "G"), (8.0, 4.0, "F"), (12.0, 4.0, "G"), (16.0, 4.0, "C")])
_CHOKE = _bars("""
Crash Cymbal 1 (49)   RH | x... .... .... ....
Acoustic Snare (38)   LH | a... .... .... ....
Bass Drum 1 (36)      RF | a... .... .... ....
""")
END_CHOKE = join("end-choke", "Crash and choke", [CHORUS, CHORUS, CHORUS, F6_BAR, _CHOKE, SILENT], bpm=104,
                 chords=[(0.0, 4.0, "C"), (4.0, 4.0, "G"), (8.0, 4.0, "F"), (12.0, 4.0, "G"), (16.0, 1.0, "C")])
END_RIT = join("end-ritardando", "Slowing down", [CHORUS, CHORUS, CHORUS, _bars(FILL_GRIDS[7][4]), FINAL, SILENT], bpm=104,
               tempo_ramp=(3, 0.72),
               chords=[(0.0, 4.0, "C"), (4.0, 4.0, "G"), (8.0, 4.0, "F"), (12.0, 4.0, "G"), (16.0, 4.0, "C")])
END_FADE = join("end-fade", "Fade out", [CHORUS] * 8, bpm=104, fade=(6, 0.12),
                chords=[(float(i * 4), 4.0, s) for i, s in enumerate(["C", "G", "Am", "F"] * 2)])
register(INTRO_COUNT, INTRO_ALONE, INTRO_BUILD, END_STOP, END_CHOKE, END_RIT, END_FADE)


# ================================================================ the pages

@dataclass
class Example:
    """One thing to hear on a page: a groove, perhaps with its settings changed."""
    label: str
    groove: str
    swing: float | None = None
    offsets: dict[int, float] = field(default_factory=dict)
    humanize: str = "off"
    bpm: float | None = None
    note: str = ""


@dataclass
class Page:
    id: str
    chapter: str
    title: str
    summary: str
    body: list[str] = field(default_factory=list)
    listen: list[str] = field(default_factory=list)
    research: list[str] = field(default_factory=list)
    kinds: list[tuple[str, str]] = field(default_factory=list)  # named things: (name, what it is)
    examples: list[Example] = field(default_factory=list)
    history: list[str] = field(default_factory=list)
    drummers: list[tuple[str, str]] = field(default_factory=list)  # (name, what they're known for)
    kind: str = "grooves"  # grooves, kit, fills, song, workshop
    note: str = ""


PAGES = [
    # ---------------------------------------------------------------- the kit
    Page("the-kit", "kit", "The kit", "Every drum sound General MIDI has, in the order a drummer meets them.",
         body=["A drum kit is a set of instruments one person plays at once: a bass drum played with a pedal, a snare, "
               "a hi-hat opened and closed by the other foot, tom-toms, and cymbals. General MIDI gives each sound a "
               "number, and every drum kit in a synth uses the same numbers: a kick is 36 on any of them.",
               "Click a pad to hear it. Change the kit to hear the same notes as a room kit, a big rock kit, an "
               "electronic kit or brushes."],
         listen=["The three hi-hat sounds: closed, open, and the click of the pedal alone.",
                 "How long a crash rings compared with the ride, and how short the closed hi-hat is.",
                 "The toms from high to low: fills usually run down them."],
         kind="kit",
         examples=[Example("Then: double drumming", "double-drumming"), Example("Now: the pedal", "pedal-drumming")],
         history=["The snare and bass drum were once slung over soldiers' shoulders. In New Orleans brass bands, which "
                  "took root in the last decades of the nineteenth century, one player carried the bass drum with a "
                  "cymbal fixed on top and another the snare.",
                  "Before the pedal, one drummer could cover both drums only by \"double drumming\": bass drum and snare "
                  "with both hands and no feet. The only known photograph of the New Orleans drummer Dee Dee Chandler, "
                  "from 1896, shows a home-made pedal on his bass drum; in 1909 William F. Ludwig of Chicago patented a "
                  "sprung pedal.",
                  "The early kit was a \"trap set\": the traps were the extras theatre drummers used for sound effects, "
                  "such as whistles, cowbells and wood blocks. In the 1930s Gene Krupa helped set the modern layout by "
                  "dropping the theatre traps and giving the tom-toms a real part.",
                  "The hi-hat began on the floor as the low-boy, a pedal that clapped two cymbals together a foot or so "
                  "off the ground. Around 1926 the stand was made tall enough for the sticks to reach. The three General "
                  "MIDI hi-hat notes are that history in one instrument: the pedal is the low-boy, closed and open are "
                  "the raised stand.",
                  "In 1913 a fly swatter with wire bristles and a retractable handle was patented; drummers took it up "
                  "as a quiet substitute for sticks, and brushes were in use in jazz in the 1920s."],
         drummers=[("Hal Blaine", "a twelve-drum multi-tom set"),
                   ("Ginger Baker", "twin bass drums"), ("Keith Moon", "an early user of two bass drums"),
                   ("Mitch Mitchell", "among the 1960s players who tried two bass drums"),
                   ("Max Roach", "the ride cymbal as the centre of the kit"),
                   ("Tito Puente", "timbales brought to the front, played standing"),
                   ("Sheila E.", "timbales, cowbells and hand percussion beside the kit"),
                   ("Buddy Harman", "put the drum set on country records")]),
    Page("hands-and-feet", "kit", "Hands and feet", "One drummer, four limbs: every row of a grid belongs to one of them.",
         body=["Each row of a grid is played by one limb, shown at the start of the row: RH the right hand, LH the left "
               "hand, RF the right foot (the bass drum), LF the left foot (the hi-hat pedal). On a right-handed kit the "
               "right hand keeps time on the hi-hat or ride and the left hand plays the snare.",
               "A limb plays one thing at a time. When the hands play a fill the hi-hat stops, because the hand that "
               "plays it is busy. Patterns that need three hands at once are what make programmed drums sound "
               "programmed.",
               "R/L means the hands take turns. Two hands on the hi-hat play sixteenths faster than one; the right "
               "hand leaves the hat for the snare."],
         listen=["In the two-handed pattern, the gap in the hi-hat where the right hand is on the snare.",
                 "The low-boy against the hi-hat: the same pedal on 2 and 4, but now the stick plays the cymbals too."],
         kinds=[("RH", "right hand: hi-hat, ride, crash, often toms"), ("LH", "left hand: snare, ghost notes, toms"),
                ("RF", "right foot: the bass drum pedal"), ("LF", "left foot: the hi-hat pedal"),
                ("R/L", "the hands take turns, hit by hit")],
         examples=[Example("Rock eighths", "rock-eighths"), Example("Two hands on the hi-hat", "two-handed-hats"),
                   Example("Then: the low-boy", "low-boy"), Example("Now: the hi-hat", "high-hat")],
         history=["Around 1926 the hi-hat stand was raised so the sticks could reach, a change credited to Barney "
                  "Walberg, and the swing drummers moved the time onto it."],
         drummers=[("Ringo Starr", "a left-hander on a right-handed kit"),
                   ("Billy Cobham", "open-handed: the left hand leads"),
                   ("Steve Gadd", "grooves built from rudiments, including left-foot and left-hand hi-hat work"),
                   ("Jo Jones", "moved the pulse to the hi-hat"),
                   ("Tony Williams", "freed the hi-hat from marking 2 and 4"),
                   ("Art Blakey", "a strong hi-hat on 2 and 4")]),
    Page("reading-the-grid", "kit", "Reading the grid", "Time runs left to right; each row is a drum; each square is a step.",
         body=["A grid divides each bar into equal steps. With sixteen steps to a 4/4 bar there are four to each beat, "
               "counted \"1 e & a, 2 e & a\". With twelve, there are three to each beat, the triplet grid that shuffles, "
               "swing and 12/8 ballads use, counted \"1 & a\".",
               "A filled square is a hit. Its color says how loud: pale for a ghost note, full for an accent. Lines "
               "under the grid mark the beats and the bars.",
               "Build it up adds one drum at a time. Try this changes one thing so you can hear what it does."],
         listen=["Count along with the row under the grid while it plays.",
                 "Build it up: the kick alone, then the snare, then the hi-hat."],
         kinds=[("Step", "the smallest square: a sixteenth note on a 16-step bar"),
                ("Beat", "four steps on a 16-step bar, three on a 12-step bar"),
                ("Ghost", "a very soft hit, felt more than heard"), ("Accent", "a loud hit")],
         examples=[Example("Sixteen steps: rock eighths", "rock-eighths"), Example("Twelve steps: the shuffle", "shuffle")]),
    # ---------------------------------------------------------------- feel
    Page("velocity", "feel", "Loud and soft", "The same notes at different loudness are different grooves.",
         body=["Every hit has a loudness, its velocity, from 1 to 127. Drummers work with roughly four levels: ghost "
               "notes (about 15 to 45), soft, normal (about 70 to 100), and accents (about 101 to 127).",
               "Ghost notes are the soft snare hits between the backbeats. They are felt more than heard; the "
               "contrast between a ghost and the loud backbeat is the groove."],
         listen=["Every hit the same: it sounds like a machine.",
                 "Accents: the beats lean, and the backbeat stands out.",
                 "Ghost notes: the same backbeat, with a quiet rustle between."],
         kinds=[("Ghost", "about 15 to 45"), ("Soft", "about 46 to 69"), ("Normal", "about 70 to 100"),
                ("Accent", "about 101 to 127; not every one at 127")],
         examples=[Example("Every hit the same", "velocity-flat"), Example("Accents", "velocity-accents"),
                   Example("With ghost notes", "velocity-ghosts")],
         note="The four levels are a working convention from teaching and production advice, not a standard.",
         drummers=[("John Bonham", "a half-time shuffle with ghost notes"),
                   ("Art Blakey", "press rolls into fills"),
                   ("Harvey Mason", "clean, articulate and in the pocket")]),
    Page("hi-hat-dynamics", "feel", "The hi-hat across the bar", "Which hi-hat notes are loud decides how the groove leans.",
         body=["A row of hi-hat notes at one loudness sounds stiff. Drummers lean on the beats in rock, on the "
               "off-beats in disco, and with sixteenths play the beat loud, the \"&\" medium, and the \"e\" and \"a\" soft.",
               "Nothing else changes in these four: the kick and snare are the same."],
         listen=["The beats strong: steady and square.", "The off-beats strong: it bounces.",
                 "Sixteenths with one hand: loud, soft, medium, soft, on every beat."],
         examples=[Example("All the same", "hats-flat"), Example("The beats strong", "hats-beats"),
                   Example("The off-beats strong", "hats-offbeats"), Example("Sixteenths, one hand", "hats-sixteenths")],
         note="The step-by-step loudness is common practice; no measured profile was found to copy.",
         research=["Câmara and colleagues (2020): drummers asked to play laid back or pushed changed their hi-hat's "
                   "timing along with the snare and kick, by about 24 and 37 ms."]),
    Page("swing", "feel", "Swing", "Swing plays the second note of each pair late: 50% is straight, 66% a full triplet.",
         body=["Swing moves the second sixteenth of each pair later, so pairs become long-short. It is set as a "
               "percentage of the pair: 50% is straight, 54% loosens it without sounding swung, 62% is a loose swing, "
               "and 66% is a full triplet, the shuffle.",
               "Swing changes the rhythm between the beats. It is different from playing behind the beat, which slides "
               "hits you already have."],
         listen=["50%: straight and even.", "54%: loose, but not swung.", "62%: clearly swung.",
                 "66%: a full triplet shuffle."],
         examples=[Example("50% (straight)", "swing-sixteenths", swing=50), Example("54%", "swing-sixteenths", swing=54),
                   Example("62%", "swing-sixteenths", swing=62), Example("66% (triplet)", "swing-sixteenths", swing=66)],
         research=["Roger Linn, who put swing on drum machines (2013 interview): 50% is no swing, 66% a full triplet, and "
                   "54% \"will loosen up the feel without it sounding like swing\".",
                   "Honing and de Haas (2008): jazz drummers' ride swing settles near 2.2 to 1 at medium tempos, and "
                   "each drummer swings differently at each tempo.",
                   "Friberg and Sundström (2002): on recordings the ride's swing ratio falls as the tempo rises, from "
                   "about 3.5 to 1 at slow tempos toward even at very fast ones."],
         history=["Sequencer swing is one small move: the second sixteenth of each pair is played late. Timing correction "
                  "(quantize) and swing arrived together on one drum machine in 1980."],
         drummers=[("Jimmy Cobb", "quarter notes on the ride"), ("Roy Haynes", "\"snap, crackle\": crisp and driving"),
                   ("Ed Thigpen", "brushes")]),
    Page("behind-the-beat", "feel", "Ahead, on and behind the beat",
         "A note can land a hair before the beat, on it, or a hair after: same rhythm, different feel.",
         body=["The beat is a pulse the whole band feels. Behind the beat (laid back) means a little late; ahead of the "
               "beat (pushing) means a little early. The tempo doesn't change and the rhythm reads the same on paper.",
               "The amounts are tiny: tens of thousandths of a second, less than a quarter of a sixteenth note. Most "
               "often it is the snare on 2 and 4 that sits late while the kick and hi-hat keep time. Here only the "
               "snare moves; the click and the rest stay put.",
               "Late feels relaxed and heavy; early feels urgent; on feels tight. On the grid the snare hits are drawn "
               "early or late by the amount they move."],
         listen=["Ahead: the backbeat jumps in, eager.", "On: tight with the click.",
                 "Behind: the backbeat leans back, roomy.", "Then the whole kit late against the click: the band sounds "
                 "like it is leaning on the beat."],
         kinds=[("Levon Helm, 1984", "\"For me, that late, leave-a-pocket-for-the-backbeat style is the Memphis way of "
                 "playing\"; \"it gives the song breathing room.\" (Modern Drummer, August 1984)"),
                ("In the pocket", "the placement is steady and agreed, bar after bar, wherever it sits")],
         examples=[Example("Ahead (−25 ms)", "pocket", offsets={38: -25}), Example("On", "pocket"),
                   Example("Behind (+25 ms)", "pocket", offsets={38: 25}),
                   Example("A hair late (+10 ms)", "pocket", offsets={38: 10}),
                   Example("The whole kit late (+20 ms)", "pocket", offsets={42: 20, 38: 20, 36: 20})],
         research=["Danielsen and colleagues (2015): drummers asked to play laid back put the snare about 25 to 30 ms later "
                   "than their own on-the-beat playing, and about 30 to 45 ms earlier when pushing.",
                   "Câmara and colleagues (2020), 20 drummers at 96 bpm, against the click: snare +17 laid back, −10 on, "
                   "−52 pushed; kick +7, −14, −53; hi-hat +15, −9, −46 (ms). Even \"on\" ran a little early.",
                   "Measured on 1960s Memphis records, a late backbeat is small: about 10 ms, mostly on beat 2, and not "
                   "on every record.",
                   "Butterfield (2010): listeners did not reliably hear timing differences of up to about 30 ms between "
                   "bass and drums.",
                   "Frühauf, Kopiez and Platz (2013): in a plain rock beat, hits shifted 25 ms off the grid were rated "
                   "lower for groove than the quantized beat."],
         history=["In the late 1990s a Detroit producer programmed drums with the sampler's timing correction turned off "
                  "and set straight and swung parts against each other. Drummers then learned to play the result by "
                  "hand, so a feel that began as a machine setting came back to the kit."],
         drummers=[("Levon Helm", "the late, \"leave-a-pocket-for-the-backbeat\" feel; muffled, low drums"),
                   ("Al Jackson Jr.", "\"The Human Timekeeper\": a backbeat his bandmates describe as a hair late, most "
                                      "often on beat 2"),
                   ("Bill Ward", "playing behind the beat on slow, heavy music"),
                   ("John Bonham", "a laid-back feel learned from jazz"),
                   ("J Dilla", "a calculated time-feel on a drum machine: straight hi-hats and an early snare"),
                   ("Questlove", "set out to play that machine feel on a kit")],
         note="Ahead and behind are shown at ±25 ms, the size the studies measured for drummers asked to lay back; "
              "records usually show less."),
    Page("humanize", "feel", "Humanize", "Small random drift in time and loudness: useful a little, harmful a lot.",
         body=["Humanize moves every hit a tiny random amount in time and loudness, so a programmed part is never "
               "exactly the same twice. It is off by default here.",
               "Random scatter is not what makes a groove feel good: steady, intended placement (ahead, behind, swing) "
               "does more. Light humanize is a few thousandths of a second; heavy humanize starts to sound sloppy."],
         listen=["Off: exact.", "Light (±3 ms): hard to tell from off.", "Medium (±6 ms).", "Heavy (±10 ms): loose, "
                 "a little careless."],
         examples=[Example("Off", "humanize-groove"), Example("Light", "humanize-groove", humanize="light"),
                   Example("Medium", "humanize-groove", humanize="medium"),
                   Example("Heavy", "humanize-groove", humanize="heavy")],
         research=["Senn and colleagues (2016): quantized and as-played versions of real funk and swing performances were "
                   "rated about the same for groove; exaggerating the players' own timing was disliked.",
                   "Madison and colleagues (2011), as summarized by Senn (2016): groove went with event density, a clear "
                   "beat and syncopation, not with the size of timing deviations.",
                   "Frühauf, Kopiez and Platz (2013): 25 ms displacements in a plain rock beat lowered groove ratings."],
         drummers=[("Stephen Morris", "rigid, machine-like playing, on purpose"),
                   ("Klaus Dinger", "the motorik beat, steady as a machine"),
                   ("Vinnie Paul", "triggered drums mixed with the real drum sound"),
                   ("J Dilla", "timing taken off the grid on purpose, not at random")],
         note="The humanize amounts are a sensible default, kept below what listeners clearly hear."),
    Page("syncopation", "feel", "Syncopation and groove",
         "Hits off the beat make you want to move, up to a point.",
         body=["Syncopation is a hit where you don't expect one: on an \"e\", an \"&\" or an \"a\", with the beat itself left "
               "empty. A little makes a groove lean and bounce. None is steady and square; a great deal is hard to "
               "follow.",
               "These three are made up for this page: the same sounds, with more and more of the hits off the beat."],
         listen=["Little: everything on the beat.", "Some: the kick and ghost notes slip between beats.",
                 "A lot: almost nothing on the beat, hard to find 1."],
         examples=[Example("Little syncopation", "sync-low"), Example("Some syncopation", "sync-mid"),
                   Example("A lot of syncopation", "sync-high")],
         research=["Witek and colleagues (2014): 66 listeners rated 50 drum breaks. Wanting to move and pleasure were "
                   "highest for medium syncopation, lower for very plain and very syncopated patterns.",
                   "Janata, Tomic and Haberman (2012), as reported by later work: groove is \"a pleasurable urge to move to "
                   "music\"."],
         drummers=[("Clyde Stubblefield", "among the most sampled drummers"),
                   ("Stewart Copeland", "an offbeat feel, with the bass drum left off beat 1")]),
    # ---------------------------------------------------------------- first grooves
    Page("rock-eighths", "first", "Eighth-note rock", "Hi-hat eighths, kick on 1 and 3, snare on 2 and 4.",
         body=["The template the other grooves change. The right hand plays eighth notes on the closed hi-hat, a little "
               "louder on the beats; the kick takes 1 and 3 and the \"&\" of 3; the left hand plays the snare on 2 and 4."],
         listen=["The snare on 2 and 4, the backbeat, is the loudest thing.", "The hi-hat a little louder on the beats."],
         examples=[Example("Eighth-note rock", "rock-eighths")],
         history=["Rock drumming is rhythm-and-blues drumming with the shuffle ironed flat. In New Orleans studios of the "
                  "late 1940s and early 1950s drummers put a loud snare on beats 2 and 4; in the mid-1950s the piano "
                  "players started hammering even eighth notes, and the cymbal hand followed them from the shuffle to "
                  "straight eighths."],
         drummers=[("Earl Palmer", "in his own words, the move from a shuffle to straight eighths"),
                   ("Hal Blaine", "the most recorded drummer in history"),
                   ("Kenny Aronoff", "power with finesse")]),
    Page("sixteenth-hats", "first", "Sixteenth-note hi-hat", "Sixteen hi-hat notes to the bar, loud and soft in turn.",
         body=["The hi-hat doubles its speed and the rest stays. With one hand the beat is loud, the \"&\" medium, and "
               "the \"e\" and \"a\" soft; above about 110 bpm drummers use two hands and leave a gap where the right "
               "hand plays the snare."],
         listen=["The pattern of loud and soft inside every beat.", "Try two hands: the gap on 2 and 4."],
         examples=[Example("Sixteenth-note hi-hat", "sixteenth-hats")],
         note="The loudness of each sixteenth is common practice.",
         drummers=[("Harvey Mason", "clean, articulate and in the pocket, on 1970s sessions"),
                   ("Steve Gadd", "grooves built from rudiments")]),
    Page("four-on-the-floor", "first", "Four on the floor", "The kick on every beat, the hi-hat opening on every \"&\".",
         body=["Four kicks to the bar, the snare on 2 and 4, the closed hi-hat on the beats and the open hi-hat on "
               "the off-beats. The left foot closes the hat again on each beat: the next closed hat cuts the open one."],
         listen=["The open hi-hat on every \"&\": the \"tss\" that makes people dance.",
                 "Try the rock version: the same kick, the hats closed."],
         examples=[Example("Four on the floor", "four-on-the-floor")],
         history=["The bass drum on every beat with an open hi-hat on the off-beats was popularised by a Philadelphia "
                  "session drummer in the early 1970s. In Chicago and Detroit in the 1980s producers moved that beat "
                  "onto two Japanese drum machines that had both sold badly; both are programmed on a step sequencer, "
                  "the ancestor of this grid."],
         drummers=[("Hal Blaine", "the foot-operated open-and-closed hi-hat that became the disco hi-hat"),
                   ("Meg White", "minimalist: \"instinctual, hypnotic\"")]),
    Page("backbeat", "first", "The backbeat", "A loud snare on 2 and 4: the hit nearly every popular style shares.",
         body=["Counting \"1, 2, 3, 4\", the backbeat is on 2 and 4, the beats a march leaves weak. It is the loudest, "
               "most regular hit in the groove, and the one people clap on.",
               "Try taking it away: the time is still there, but nothing pulls you forward."],
         listen=["Where you'd clap: on the snare.", "Without the snare: the beat floats."],
         examples=[Example("The backbeat", "backbeat")],
         history=["A hard snare on beats 2 and 4 came into the recording studio in New Orleans in the late 1940s and "
                  "early 1950s. The session drummer most associated with it said the public was not buying jazz, so "
                  "rhythm-and-blues records used something simpler."],
         drummers=[("Earl Palmer", "Los Angeles sessions from 1957; Rock and Roll Hall of Fame, 2000"),
                   ("Al Jackson Jr.", "deceptively simple: few fills, few crashes"),
                   ("Benny Benjamin", "the essential Motown drummer")]),
    Page("half-time", "first", "Half-time", "Same tempo, the snare on 3 only: it feels half as fast.",
         body=["Half-time keeps the tempo and the hi-hat and moves the backbeat from 2 and 4 to 3 alone. The bar feels "
               "twice as long and twice as heavy, which is why choruses, bridges and slow heavy rock use it.",
               "Make the one snare long and loud: it has twice the room to fill."],
         listen=["The hi-hat runs exactly as before.", "Try Full time: the snare back on 2 and 4."],
         examples=[Example("Half-time", "half-time")],
         drummers=[("Levon Helm", "on half-time: \"it's the way to cut the time on country music\""),
                   ("John Bonham", "a half-time shuffle with ghost notes")]),
    Page("double-time", "first", "Double-time", "Kick on every beat, snare on every \"&\": the backbeat twice as often.",
         body=["The opposite of half-time: the backbeat comes twice as often, on every \"&\", with the kick on the beats "
               "between. It is the oom-pah of a polka at rock volume, and the drive of fast punk.",
               "Snare hits are all accents; the hi-hat is half-open and sloshy."],
         listen=["Kick, snare, kick, snare, eight to the bar.", "Try Half the speed: the same tempo suddenly relaxes."],
         examples=[Example("Double-time", "double-time")],
         drummers=[("Lars Ulrich", "thrash beats and double-kick bursts"),
                   ("Dave Lombardo", "fast, enduring double bass")]),
    Page("shuffle", "first", "The shuffle", "Long-short, long-short: each beat split in three, the first two tied.",
         body=["The shuffle uses the triplet grid: three steps to each beat. The hi-hat plays the first and third of "
               "each three, long then short, while kick and snare keep the rock pattern.",
               "Straighten the long-short and you have rock eighths: that is how rock and roll came out of rhythm and "
               "blues."],
         listen=["Long-short on the hi-hat.", "Then and now: the same beat straight."],
         examples=[Example("The shuffle", "shuffle"), Example("Straightened: rock eighths", "rock-eighths-for-shuffle")],
         history=["The shuffle is older than the blues band: a drum teacher's survey calls it common to country, jazz, "
                  "ragtime and blues. In the mid-1950s pianists began playing straight eighths over drummers who were "
                  "still shuffling, and for some years hit records sat between the two."],
         drummers=[("Alex Van Halen", "the fast double-bass shuffle"), ("John Bonham", "a half-time shuffle with ghost notes")]),
    # ---------------------------------------------------------------- fills
    Page("what-a-fill-is", "fills", "What a fill is for", "A fill is a signpost: a phrase is ending, something starts on the next 1.",
         body=["A fill is a short break from the groove that marks the end of a phrase. The tempo doesn't change and "
               "the groove comes straight back. Its main job is transition: from verse to chorus, into something "
               "bigger, or into a stop.",
               "Most drummers end a fill with a crash and the bass drum together on beat 1 of the new section."],
         listen=["Four bars with no fill: where does the phrase end?", "With a fill: you hear the end coming, and the "
                 "crash says \"here\"."],
         examples=[Example("Four bars, no fill", "phrase-no-fill"), Example("A fill, and the crash", "phrase-with-fill")],
         research=["Geary (2024), pop songs from 2012 to 2021: drum patterns changed about as often as the sections did, "
                   "so the drums regularly mark where sections begin.",
                   "Butterfield (2006): a groove's forward drive comes largely from pickups; a fill works like a large "
                   "one into the next downbeat."],
         history=["A break and a fill are the same event heard from two sides: the band stops and the drums go on."],
         drummers=[("Al Jackson Jr.", "few fills, few crashes: the groove first"),
                   ("Elvin Jones", "tom rolls and the whole kit driving the music")]),
    Page("fill-lengths", "fills", "How long a fill is", "Half a beat, one beat, two beats, or a whole bar.",
         body=["Rock fills usually last one beat, two beats or a whole bar. Match the size to the change: a small "
               "change gets a pickup or one beat; a medium change gets two beats; only the biggest moment in a song "
               "gets a full bar.",
               "Each example plays three bars of groove, the fill, then the next 1."],
         listen=["How much louder the change feels as the fill gets longer.", "The hi-hat stops while the hands fill."],
         examples=[Example("Half a beat (F2)", "fill-f2"), Example("One beat (F3)", "fill-f3"),
                   Example("Two beats (F5)", "fill-f5"), Example("A whole bar (F6)", "fill-f6")]),
    Page("fills", "fills", "Twelve fills", "A small catalog, from one changed note to two bars of build.",
         body=["Every fill here is the last bar before something new, after three bars of the same groove, and lands "
               "on a crash and kick on the next 1. Toms run from high to low; the loudness rises through the fill.",
               "Triplet fills (F10) belong in shuffles and other triplet grooves."],
         kind="fills",
         examples=[Example(FILLS[c].name, FILLS[c].id) for c in FILL_ORDER],
         note="These fills are common teaching patterns; no study of fills as such was found.",
         history=["Gene Krupa's tom-tom interludes in the 1930s are counted as the first extended drum solos recorded "
                  "commercially, made possible by toms that could be tuned. A fill down the toms needs toms tuned "
                  "high to low, which dates from the mid-1930s."]),
    Page("where-fills-go", "fills", "Where fills go", "At the end of 4- and 8-bar phrases: not everywhere.",
         body=["Popular songs mostly move in 4- and 8-bar phrases, so fills sit in bar 4 or 8, most often in the last "
               "bar of a section. Inside a section, a fill every bar buries the music; a small lift at bar 4 and a fill "
               "at bar 8 marks the shape.",
               "Each version is eight bars and the next 1."],
         listen=["A fill every bar: busy, and nothing stands out.", "Only at bar 8: the change is clear.",
                 "A lift at bar 4 and a fill at bar 8: you can hear the halfway point too."],
         kind="placement",
         examples=[Example("A fill every bar", "place-every-bar"), Example("A fill in bar 8", "place-bar-8"),
                   Example("Bars 4 and 8", "place-bars-4-8")],
         research=["Geary (2024): the drums' pattern changes line up with section boundaries in post-2012 pop."],
         note="The 4- and 8-bar phrase is common teaching practice."),
    # ---------------------------------------------------------------- through a song
    Page("through-a-song", "song", "Drums through a song",
         "The same drummer, eight sections: what changes from count-in to the last hit.",
         body=["The drums tell the band and the listener where they are. Verses keep it plain to leave room for the "
               "voice; the pre-chorus builds; the chorus arrives bigger, with the crash and the ride; the bridge "
               "contrasts; the last chorus is the biggest; then everyone stops together.",
               "Click a section to see its bars. Play runs the whole song."],
         kind="song", examples=[Example("A made-up song", "through-a-song")],
         research=["Geary (2024): verse, pre-chorus and chorus usually act as start, build-up and arrival, with energy "
                   "rising toward the chorus; patterns change by adding or removing layers in 96% of the songs studied.",
                   "Geary (2024): about 15% of songs with a pre-chorus start it with a drum drop instead of a build.",
                   "Summach (2011): the pre-chorus exists to build momentum toward the chorus."],
         drummers=[("Neil Peart", "meticulously composed drum parts"), ("Roger Hawkins", "core of the Muscle Shoals "
                    "rhythm section, dozens of 1960s and 1970s hits")]),
    Page("intros", "song", "How songs start", "A count-in, the drums alone, or building up one drum at a time.",
         body=["A count-in is four clicks on the beats in the bar before the song. A drums-alone intro plays a bar or "
               "two of the groove before the band comes in. A building intro starts with one drum and adds the others "
               "every two bars."],
         listen=["The count-in tells everyone where 1 is.", "Drums alone: a fill brings the band in on the crash.",
                 "Building: hi-hat, then kick, then snare."],
         examples=[Example("A count-in", "intro-count-in"), Example("Drums alone", "intro-drums-alone"),
                   Example("Building up", "intro-building")],
         research=["Geary (2024): intros often begin with no drums or a single drum layer and add layers."]),
    Page("endings", "song", "How songs end", "Stop together, choke the crash, slow down, or fade away.",
         body=["Pick one ending and add nothing after the final hit. Stop together: a big fill, then crash, snare and "
               "kick on 1 and silence. Crash and choke: the same, with the cymbal grabbed to cut it short. Slowing "
               "down: the tempo eases over the last bars into the final hit. Fade out: the groove repeats and fades.",
               "General MIDI has no way to grab a cymbal, so the choke here is the crash cut off after its step."],
         listen=["The silence after the last hit.", "The choked crash: short and sharp.",
                 "Slowing down: the last bars stretch."],
         examples=[Example("Stop together", "end-stop"), Example("Crash and choke", "end-choke"),
                   Example("Slowing down", "end-ritardando"), Example("Fade out", "end-fade")],
         note="The fade here lowers each hit's loudness; on a record a fade is the volume of the whole mix."),
    # ---------------------------------------------------------------- workshop
    Page("workshop", "workshop", "Drum grid workshop", "Start blank or from any groove; change it; hear it.",
         body=["Click a square to add a hit; click again for an accent, again for a ghost, and again to clear it. "
               "Choose a tool to give a hit a roll (×2, ×3, ×4), a flam, or a choke. Drag in the loudness lane to set "
               "a hit's exact loudness. Nothing is saved: print what you made if you want to keep it."],
         kind="workshop"),
]
PAGE_BY_ID = {p.id: p for p in PAGES}


def contents() -> dict:
    out = []
    for key, title, blurb in CHAPTERS:
        out.append({"key": key, "title": title, "blurb": blurb,
                    "pages": [{"id": p.id, "title": p.title, "summary": p.summary, "page": i + 2}
                              for i, p in enumerate(PAGES) if p.chapter == key]})
    return {"title": "Drumming", "heading": "How drums work on a grid",
            "intro": "Programming drums that sound like a person starts with knowing what a drummer does: four limbs, "
                     "loud and soft, a little ahead or behind the beat, a fill at the end of a phrase. These pages show "
                     "each idea on a grid you can play and change, with General MIDI drums.",
            "chapters": out, "total": len(PAGES) + 1, "colors": CHAPTER_COLORS}


def page_data(page_id: str) -> dict:
    p = PAGE_BY_ID[page_id]
    n = PAGES.index(p)
    chapter = next(c for c in CHAPTERS if c[0] == p.chapter)
    data = {"id": p.id, "chapter": p.chapter, "chapterTitle": chapter[1], "color": CHAPTER_COLORS[p.chapter],
            "title": p.title, "summary": p.summary, "body": p.body, "listen": p.listen, "research": p.research,
            "kinds": [{"name": a, "text": b} for a, b in p.kinds], "history": p.history,
            "drummers": [{"name": a, "text": b} for a, b in p.drummers], "kind": p.kind, "note": p.note,
            "examples": [{"label": e.label, "groove": e.groove, "swing": e.swing,
                          "offsets": {str(k): v for k, v in e.offsets.items()}, "humanize": e.humanize, "bpm": e.bpm,
                          "note": e.note} for e in p.examples],
            "page": n + 2, "total": len(PAGES) + 1,
            "prev": PAGES[n - 1].id if n > 0 else None, "next": PAGES[n + 1].id if n + 1 < len(PAGES) else None,
            "prevTitle": PAGES[n - 1].title if n > 0 else None,
            "nextTitle": PAGES[n + 1].title if n + 1 < len(PAGES) else None}
    if p.kind == "kit":
        data["pieces"] = kit_pieces()
    return data


def kit_pieces() -> list[dict]:
    out = []
    for fam, title in d.FAMILIES:
        notes = [n for n, (_, _, f) in d.PIECES.items() if f == fam]
        out.append({"family": fam, "title": title,
                    "pieces": [{"note": n, "name": d.piece_name(n), "short": d.short_name(n)} for n in notes]})
    return out


# ================================================================ the PDF

def _hex(color: str):
    return colors.HexColor(color)


def _wrap(c, text: str, x: float, y: float, width: float, font: str = "Helvetica", size: float = 9.5,
          color=INK, leading: float | None = None) -> float:
    c.setFont(font, size)
    c.setFillColor(color)
    lead = leading or size * 1.3
    for line in simpleSplit(text, font, size, width):
        c.drawString(x, y, line)
        y -= lead
    return y


def _mix(color: str, amount: float):
    """``color`` faded toward white (amount 0 = white, 1 = the color)."""
    col = colors.HexColor(color)
    return colors.Color(1 - (1 - col.red) * amount, 1 - (1 - col.green) * amount, 1 - (1 - col.blue) * amount)


def draw_grid(c, g: d.Groove, x: float, top: float, width: float, height: float, offsets: dict | None = None,
              title: str = "") -> float:
    """A groove's grid as on screen: a row per piece with its limb, the hits shaded by
    loudness, the counting row, beat and bar lines; rolls, flams and chokes marked.
    Returns the y below it."""
    notes = g.notes()
    if not notes:
        return top
    label_w = 108
    steps = g.length_steps
    if title:
        c.setFont("Helvetica-Bold", 9)
        c.setFillColor(INK)
        c.drawString(x, top - 2, title)
        c.setFont("Helvetica", 7.2)
        c.setFillColor(MUTED)
        settings = f"{g.bpm:g} bpm" + (f" · swing {g.swing:g}%" if g.swing > 50 else "") + f" · {dict(d.KITS).get(g.kit, 'Standard')} kit"
        c.drawRightString(x + width, top - 2, settings)
        top -= 12
    row_h = max(7.0, min(16.0, (height - 14) / len(notes)))
    cell_w = (width - label_w) / steps
    offs = {**g.offsets, **(offsets or {})}
    for i, note in enumerate(notes):
        y = top - (i + 1) * row_h
        limb = d.row_limb(g, note)
        main = limb.split("/")[0]
        c.setFillColor(_hex(LIMB_COLORS.get(main, "#6B6B6B")))
        c.roundRect(x, y + 1.5, 24, row_h - 3, 2, stroke=0, fill=1)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 5.6 if "/" in limb else 6.5)
        c.drawCentredString(x + 12, y + row_h / 2 - 2.2, limb if len(limb) <= 5 else main)
        c.setFillColor(INK)
        c.setFont("Helvetica", min(7.5, row_h * 0.62))
        c.drawString(x + 28, y + row_h / 2 - 2.5, d.short_name(note))
        c.setFillColor(_mix("#F2F2EF", 1) if i % 2 == 0 else colors.white)
        c.rect(x + label_w, y, width - label_w, row_h, stroke=0, fill=1)
    grid_top, grid_bottom = top, top - len(notes) * row_h
    per_beat = g.steps // g.beats
    for s in range(steps + 1):
        xx = x + label_w + s * cell_w
        bar_line, beat_line = s % g.steps == 0, s % per_beat == 0
        c.setStrokeColor(_hex("#1A1A1A") if bar_line else _hex("#C8C8C4") if beat_line else _hex("#ECECE8"))
        c.setLineWidth(1.0 if bar_line else 0.6 if beat_line else 0.3)
        c.line(xx, grid_top, xx, grid_bottom)
    step_s = d.step_seconds(g, g.bpm)
    for h in g.hits:
        if h.note not in notes:
            continue
        i = notes.index(h.note)
        y = top - (i + 1) * row_h
        shift = (offs.get(h.note, 0) / 1000) / step_s * cell_w
        cx = x + label_w + h.step * cell_w + shift
        color = LIMB_COLORS.get(h.limb, "#6B6B6B")
        amount = 0.28 if h.velocity <= 45 else 0.55 if h.velocity < 70 else 0.82 if h.velocity <= 100 else 1.0
        c.setFillColor(_mix(color, amount))
        c.roundRect(cx + 0.6, y + 1.2, cell_w - 1.2, row_h - 2.4, 1.5, stroke=0, fill=1)
        if h.repeat > 1:
            c.setStrokeColor(colors.white)
            c.setLineWidth(0.6)
            for k in range(1, h.repeat):
                lx = cx + cell_w * k / h.repeat
                c.line(lx, y + 2, lx, y + row_h - 2)
        if h.flam or h.choke:
            c.setFillColor(colors.white)
            c.setFont("Helvetica-Bold", 5.5)
            c.drawCentredString(cx + cell_w / 2, y + row_h / 2 - 2, "f" if h.flam else "×")
    c.setFont("Helvetica", 6)
    c.setFillColor(MUTED)
    count = d.counting(g.steps, g.beats)
    for s in range(steps):
        if cell_w < 9 and count[s % g.steps] not in "1234":
            continue
        lab = count[s % g.steps]
        c.setFont("Helvetica-Bold" if lab.isdigit() else "Helvetica", 6)
        c.drawCentredString(x + label_w + (s + 0.5) * cell_w, grid_bottom - 8, lab)
    return grid_bottom - 14


def draw_legend(c, x: float, y: float) -> None:
    c.setFont("Helvetica", 6.8)
    for limb in ("RH", "LH", "RF", "LF"):
        c.setFillColor(_hex(LIMB_COLORS[limb]))
        c.roundRect(x, y - 1, 18, 8, 1.5, stroke=0, fill=1)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 5.6)
        c.drawCentredString(x + 9, y + 1, limb)
        c.setFillColor(MUTED)
        c.setFont("Helvetica", 6.8)
        c.drawString(x + 21, y, d.LIMB_NAMES[limb])
        x += 21 + c.stringWidth(d.LIMB_NAMES[limb], "Helvetica", 6.8) + 12
    for label, amount in (("ghost", 0.28), ("soft", 0.55), ("normal", 0.82), ("accent", 1.0)):
        c.setFillColor(_mix("#3E63DD", amount))
        c.roundRect(x, y - 1, 10, 8, 1.5, stroke=0, fill=1)
        c.setFillColor(MUTED)
        c.drawString(x + 13, y, label)
        x += 13 + c.stringWidth(label, "Helvetica", 6.8) + 10
    c.drawString(x + 4, y, "×  choke    f  flam    lines: a roll in the step")


def _research_box(c, title: str, items: list[str], x: float, y: float, width: float, color: str = "#3E63DD",
                  size: float = 7.8) -> float:
    if not items:
        return y
    lines = [simpleSplit(t, "Helvetica", size, width - 22) for t in items]
    h = 22 + sum(len(ls) * (size + 2.2) + 3 for ls in lines)
    c.setFillColor(_mix(color, 0.07))
    c.roundRect(x, y - h, width, h, 6, stroke=0, fill=1)
    c.setFillColor(_hex(color))
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(x + 10, y - 14, title)
    ty = y - 27
    for ls in lines:
        c.setFillColor(_hex(color))
        c.circle(x + 13, ty + 2.6, 1.4, stroke=0, fill=1)
        c.setFillColor(INK)
        c.setFont("Helvetica", size)
        for line in ls:
            c.drawString(x + 19, ty, line)
            ty -= size + 2.2
        ty -= 3
    return y - h - 8


def example_groove(e: Example) -> d.Groove:
    g = d.find(e.groove)
    if e.swing is not None:
        g = replace(g, swing=e.swing)
    if e.bpm:
        g = replace(g, bpm=e.bpm)
    return g


def _box_height(c, items: list[str], width: float, size: float) -> float:
    return 22 + sum(len(simpleSplit(t, "Helvetica", size, width - 22)) * (size + 2.2) + 3 for t in items)


def notes_page(c, p: Page, number: int, total: int, label: str = LABEL, chapter_title: str | None = None,
               color: str | None = None) -> None:
    """A page as in the app: the words in two columns, the boxes (In a word, From the
    research, History, Drummers known for it) wherever there is room, and the
    page's first example on a band across the bottom. The Drum Styles sheets use it
    too, with their own label, chapter title and color."""
    y = draw_page_header(c, p.title, page_count_label(label, number, total))
    gap = 22
    col_w = (PAGE_W - 2 * MARGIN - gap) / 2
    right_x = MARGIN + col_w + gap
    color = color or CHAPTER_COLORS[p.chapter]
    c.setFillColor(_hex(color))
    c.setFont("Helvetica-Bold", 7.5)
    c.drawString(MARGIN, y - 2, (chapter_title or dict((k, t) for k, t, _ in CHAPTERS)[p.chapter]).upper())
    c.setFont("Helvetica-Bold", 21)
    c.setFillColor(INK)
    c.drawString(MARGIN, y - 24, p.title)
    ty = _wrap(c, p.summary, MARGIN, y - 42, col_w, "Helvetica-Bold", 10.5, color=MUTED) - 3
    for para in p.body:
        ty = _wrap(c, para, MARGIN, ty, col_w, size=8.6) - 4
    if p.listen:
        c.setFont("Helvetica-Bold", 8.5)
        c.setFillColor(INK)
        c.drawString(MARGIN, ty - 3, "What to listen for")
        ty -= 15
        for item in p.listen:
            c.setFillColor(_hex("#E5484D"))
            c.circle(MARGIN + 3, ty + 3, 1.7, stroke=0, fill=1)
            ty = _wrap(c, item, MARGIN + 10, ty, col_w - 10, size=8.2) - 1
    ty -= 8
    band = 0.0 if p.kind == "workshop" else (220.0 if p.kind == "kit" else 150.0)
    floor = MARGIN + 18 + band
    ry = y - 2
    if p.kinds:
        c.setFont("Helvetica-Bold", 8.5)
        c.setFillColor(INK)
        c.drawString(right_x, ry - 6, "In a word")
        ry -= 19
        for name, text in p.kinds:
            c.setFont("Helvetica-Bold", 7.8)
            c.setFillColor(_hex(color))
            c.drawString(right_x, ry, name)
            ry = _wrap(c, text, right_x + 84, ry, col_w - 84, size=7.6, color=MUTED) - 3
        ry -= 6
    boxes = [("From the research", p.research, "#3E63DD"), ("History", p.history[:2], "#AD7F58"),
             ("Drummers known for it", ["; ".join(f"{a}: {b}" for a, b in p.drummers)] if p.drummers else [], "#30A46C")]
    size = 7.4
    for title, items, col in boxes:
        if not items:
            continue
        need = _box_height(c, items, col_w, size)
        if ry - need >= floor or ry >= ty:  # the right column first, else wherever there's more room
            ry = _research_box(c, title, items, right_x, ry, col_w, color=col, size=size)
        else:
            ty = _research_box(c, title, items, MARGIN, ty, col_w, color=col, size=size)
    if p.kind == "kit":
        _kit_list(c, MARGIN, MARGIN + 18 + band - 4, PAGE_W - 2 * MARGIN)
        return
    if p.kind == "workshop":
        draw_legend(c, MARGIN, min(ty, ry) - 12)
        _wrap(c, "The workshop prints what you build from its own Print button.", MARGIN, min(ty, ry) - 28, 500,
              size=8.5, color=MUTED)
        return
    below = MARGIN + 18 + band - 6
    if p.examples:
        e = p.examples[0]
        g = example_groove(e)
        label = e.label + (f": {len(p.examples)} examples in the app" if len(p.examples) > 1 else "")
        below = draw_grid(c, g, MARGIN, below, PAGE_W - 2 * MARGIN, band - 22, offsets=e.offsets, title=label)
    if p.note:
        _wrap(c, p.note, MARGIN, below - 2, PAGE_W - 2 * MARGIN, "Helvetica-Oblique", 7, color=MUTED)
    draw_legend(c, MARGIN, MARGIN + 2)


def _kit_list(c, x: float, top: float, width: float) -> None:
    """Every GM drum note by group, flowing down five columns."""
    cols, lead = 5, 9.0
    cw = width / cols
    rows_per_col = int((top - MARGIN - 18) / lead)
    k, row = 0, 0
    for gr in kit_pieces():
        lines = [("head", gr["title"])] + [("piece", p) for p in gr["pieces"]]
        if row and row + 3 > rows_per_col:
            k, row = k + 1, 0
        for kind, item in lines:
            if row >= rows_per_col:
                k, row = k + 1, 0
            cx, cy = x + k * cw, top - row * lead
            if kind == "head":
                c.setFont("Helvetica-Bold", 8)
                c.setFillColor(INK)
                c.drawString(cx, cy, item)
            else:
                c.setFont("Helvetica-Bold", 6.8)
                c.setFillColor(MUTED)
                c.drawString(cx, cy, str(item["note"]))
                c.setFont("Helvetica", 7.2)
                c.setFillColor(INK)
                c.drawString(cx + 15, cy, item["name"])
            row += 1
        row += 1


def contents_page(c, total: int) -> None:
    data = contents()
    y = draw_page_header(c, data["title"], page_count_label(LABEL, 1, total))
    c.setFont("Helvetica-Bold", 24)
    c.setFillColor(INK)
    c.drawString(MARGIN, y - 10, data["heading"])
    ty = _wrap(c, data["intro"], MARGIN, y - 32, 600, size=10, color=MUTED) - 12
    cols = len(CHAPTERS)
    gap = 12
    cw = (PAGE_W - 2 * MARGIN - gap * (cols - 1)) / cols
    for i, ch in enumerate(data["chapters"]):
        cx = MARGIN + i * (cw + gap)
        c.setFillColor(_hex(CHAPTER_COLORS[ch["key"]]))
        c.roundRect(cx, ty - 4, cw, 4, 2, stroke=0, fill=1)
        c.setFont("Helvetica-Bold", 11)
        c.setFillColor(INK)
        c.drawString(cx, ty - 20, ch["title"])
        py = _wrap(c, ch["blurb"], cx, ty - 33, cw, size=7.6, color=MUTED) - 6
        for pg in ch["pages"]:
            py = _wrap(c, pg["title"], cx, py, cw - 20, size=8.6) + 11.2
            c.setFont("Helvetica", 7.4)
            c.setFillColor(MUTED)
            c.drawRightString(cx + cw, py, str(pg["page"]))
            py -= 14


def write_drumming(path: Path) -> int:
    c = NumberedCanvas(str(path), pagesize=(PAGE_W, PAGE_H))
    c.setTitle("Drumming")
    total = len(PAGES) + 1
    contents_page(c, total)
    for i, p in enumerate(PAGES):
        c.showPage()
        notes_page(c, p, i + 2, total)
    c.save()
    return total


def write_grid_pdf(g: d.Groove, path: Path, title: str = "") -> None:
    """One grid on a page: the workshop's (or any page's) Print what's on screen."""
    c = NumberedCanvas(str(path), pagesize=(PAGE_W, PAGE_H))
    c.setTitle(title or g.name or "Drum grid")
    y = draw_page_header(c, title or g.name or "Drum grid", "Drumming")
    bars_per_line = 2 if g.length_steps > 32 or g.steps > 16 else 4
    line_steps = g.steps * bars_per_line
    y -= 8
    for start in range(0, g.length_steps, line_steps):
        part_hits = [replace(h, step=h.step - start) for h in g.hits if start <= h.step < start + line_steps]
        part = replace(g, hits=part_hits, bars=min(bars_per_line, (g.length_steps - start) // g.steps))
        if y < MARGIN + 150:
            c.showPage()
            y = draw_page_header(c, title or g.name or "Drum grid", "Drumming") - 8
        y = draw_grid(c, part, MARGIN, y, PAGE_W - 2 * MARGIN, 170,
                      title=f"Bars {start // g.steps + 1}–{start // g.steps + part.bars}" if g.length_steps > line_steps else
                      (g.name or "Drum grid")) - 14
    draw_legend(c, MARGIN, MARGIN + 4)
    c.save()
