# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drum Styles: Ballads. Grooves from notes/drumming/styles.md (12A-12C and the
fill) and styles-more.md (25A-25E). history.md has no verified blurb for ballads
as a whole, so the sheet has no "Where it came from"; the brushes and gated-reverb
notes sit on their pages. Drummers from the verify files' safe-to-publish lists.
Generic teaching patterns, not transcriptions.
"""

from __future__ import annotations

from just_fantastic.drum_styles import Example, Page, Sheet, add_sheet
from just_fantastic.drums import TryThis, groove, register

LAYERS = [("Kick", [36]), ("+ Backbeat", [37, 38]), ("+ Hi-hat", [42, 46, 51])]


def _g(*args, **kw):
    g = groove(*args, **kw)
    register(g)
    return g


_g("ballads-side-stick", "Eighth-note ballad, side stick", """
steps=16 bpm=60-80
Closed Hi-Hat (42)    RH | n.g. n.g. n.g. n.g.
Side Stick (37)       LH | .... n... .... n...
Bass Drum 1 (36)      RF | n... ...n n... ....
""", bpm=70, kit="Room", layers=LAYERS, tries=[
    TryThis("Snare", "The full snare in place of the side stick: the same beat, a chorus.",
            rows={37: ("LH", ""), 38: ("LH", ".... a... .... a...")}),
    TryThis("No pickup", "Take out the kick before beat 3: one well-placed kick was doing a lot.",
            rows={36: ("RF", "n... .... n... ....")}),
], summary="Soft eighths, a side-stick backbeat and one kick pickup before beat 3.")

_g("ballads-sixteenths", "Sixteenth-note ballad", """
steps=16 bpm=55-72
Closed Hi-Hat (42)    RH | ngng ngng ngng ngng
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... ...n n.n. ....
""", bpm=64, kit="Room", layers=LAYERS, tries=[
    TryThis("Eighths", "Drop the soft sixteenths: the bar suddenly feels twice as slow.",
            rows={42: ("RH", "n.n. n.n. n.n. n.n.")}),
    TryThis("Side stick", "The verse version: side stick in place of the snare.",
            rows={38: ("LH", ""), 37: ("LH", ".... n... .... n...")}),
], summary="One hand plays every sixteenth on the hi-hat, loud and soft, over a slow backbeat.")

_g("ballads-verse", "Rock ballad verse", """
steps=16 bpm=60-84
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Side Stick (37)       LH | .... n... .... n...
Bass Drum 1 (36)      RF | n... .... n.n. ....
""", bpm=72, kit="Room", layers=LAYERS, tries=[
    TryThis("Half-way", "Only the side stick becomes the snare: a second verse or pre-chorus.",
            rows={37: ("LH", ""), 38: ("LH", ".... n... .... n...")}),
], summary="Hi-hat eighths, side stick on 2 and 4, the kick on 1, 3 and the \"&\" of 3.")

_g("ballads-chorus", "Rock ballad chorus", """
steps=16 bpm=60-84
Crash Cymbal 1 (49)   RH | a... .... .... ....
Ride Cymbal 1 (51)    RH | ..n. a.n. a.n. a.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... .... n.n. ....
""", bpm=72, kit="Room", layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Ride", [51]), ("+ Crash", [49])], tries=[
    TryThis("Ride bell", "The beats on the ride's bell, for the last chorus.",
            rows={51: ("RH", "..n. ..n. ..n. ..n."), 53: ("RH", ".... a... a... a...")}),
], summary="The same kick; the hands move to the snare and the ride, with a crash on the first bar.")

_g("ballads-twelve-eight", "12/8 ballad, side stick", """
steps=12 bpm=50-70
Closed Hi-Hat (42)    RH | ngg ngg ngg ngg
Side Stick (37)       LH | ... n.. ... n..
Bass Drum 1 (36)      RF | n.. ... n.. ..n
""", bpm=58, kit="Room", layers=LAYERS, tries=[
    TryThis("Count it in 4", "Only the first hat of each beat: a slow rock beat.",
            rows={42: ("RH", "n.. n.. n.. n..")}),
], summary="Three soft hats to the beat, a side stick on 2 and 4: the slow-blues frame, softer.")

_g("ballads-twelve-eight-full", "12/8 ballad, full kit", """
steps=12 bpm=50-72
Closed Hi-Hat (42)    RH | ann ann ann ann
Acoustic Snare (38)   LH | ... a.. ... a..
Bass Drum 1 (36)      RF | n.. ... n.n ...
""", bpm=60, kit="Room", layers=LAYERS, tries=[
    TryThis("The triplet fill", "Three snare notes on beat 4, growing louder, in place of the hats.",
            rows={42: ("RH", "ann ann ann ..."), 38: ("L/R", "... a.. ... nna")}),
    TryThis("Count it in 4", "Only the first hat of each beat: a slow rock beat.",
            rows={42: ("RH", "a.. a.. a.. a..")}),
], summary="All twelve hats, the first of each three leading, and a full snare on 2 and 4.")

_g("ballads-brushes", "Brush ballad", """
steps=12 bpm=50-72
Brush swirl, on Electric Snare (40)   LH | n.. n.. n.. n..
Brush tap, on Acoustic Snare (38)     RH | ... n.. ... n.g
Bass Drum 1 (36)                      RF | g.. ... g.. ...
Pedal Hi-Hat (44)                     LF | ... n.. ... n..
""", bpm=60, kit="Brush", layers=[("Swirl", [40]), ("+ Hi-hat foot", [44]), ("+ Taps", [38]), ("+ Kick", [36])],
    tries=[
    TryThis("Double time", "More taps, on the ride rhythm: the medium-swing brush pattern.",
            rows={38: ("RH", "n.n n.. n.n n.g")}),
    TryThis("No feet", "Take out the kick and the hi-hat foot: an out-of-tempo introduction feel.",
            rows={36: ("RF", ""), 44: ("LF", "")}),
], summary="One brush sweeps on every beat, the other taps 2 and 4, the hi-hat foot on 2 and 4.")

_g("ballads-power-chorus", "Power-ballad chorus", """
steps=16 bpm=60-80
Crash Cymbal 1 (49)   RH | a... .... .... ....
Open Hi-Hat (46)      RH | ..n. a.n. a.n. a.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | a..n .... a.n. ....
""", bpm=70, kit="Power", layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Open hats", [46]), ("+ Crash", [49])],
    tries=[
    TryThis("Crash ride", "The beats move from the open hat to the crash.",
            rows={46: ("RH", "..n. ..n. ..n. ..n."), 49: ("RH", "a... a... a... a...")}),
    TryThis("Shrink it", "Closed hats in place of open ones: hear how much of the size was the hats.",
            rows={46: ("RH", ""), 42: ("RH", "..n. a.n. a.n. a.n.")}),
    TryThis("Tom fill", "On beat 4, the snare and then down the toms, in place of the hats.",
            rows={46: ("RH", "..n. a.n. a.n. ...."), 38: ("LH", ".... a... .... a..."),
                  48: ("RH", ".... .... .... .a.."), 47: ("LH", ".... .... .... ..a."),
                  41: ("RH", ".... .... .... ...a")}),
], summary="Everything rings: open hats, a big snare and a crash on the first bar.")

_g("ballads-fill-descent", "Slow tom descent", """
steps=16 bpm=55-80
Crash Cymbal 1 (49)   RH  | .... .... .... .... | .... .... .... .... | a... .... .... ....
Closed Hi-Hat (42)    RH  | n.g. n.g. n.g. n.g. | n.g. n.g. n... .... | .... n.g. n.g. n.g.
Side Stick (37)       LH  | .... n... .... n... | .... n... .... .... | .... .... .... ....
Acoustic Snare (38)   LH  | .... .... .... .... | .... .... .... .... | .... a... .... a...
Acoustic Snare (38)   R/L | .... .... .... .... | .... .... ..n. .... | .... .... .... ....
Hi-Mid Tom (48)       R/L | .... .... .... .... | .... .... .... n... | .... .... .... ....
Low Floor Tom (41)    R/L | .... .... .... .... | .... .... .... ..a. | .... .... .... ....
Bass Drum 1 (36)      RF  | n... ...n n... .... | n... ...n n... .... | a... ...n n... ....
""", bpm=66, kit="Room", summary="A verse bar, then three slow notes down the kit, landing on the crash with the "
   "full snare.")

BALLADS = add_sheet(Sheet(
    "ballads", "Ballads", 160, "#6E56CF",
    "Slow songs: side stick in the verse, the full kit in the chorus.",
    intro=["Ballad drumming is about space. The patterns are simple, the tempos slow, and every timing slip is "
           "heard. Build the song with the kit, not the pattern: side stick and soft hats in the verse, the full "
           "snare and the ride or open hats in the chorus.",
           "Three frames cover most ballads: straight eighths, sixteenths in one hand, and the slow triplets of "
           "12/8. Brushes and the big power-ballad chorus are the two ends of the range."],
    pages=[
        Page("side-stick", "", "Eighth-note ballad", "Soft eighths, a side-stick backbeat, one kick pickup.",
             body=["The hi-hat plays eighths, loud on the beat and soft between; the backbeat is a side stick, the "
                   "stick laid across the snare. One kick just before beat 3 is the only decoration.",
                   "Leave beat 4 empty before a fill, and let the backbeat sit slightly late and long."],
             listen=["The click of the side stick on 2 and 4.", "Try this, Snare: the same beat as a chorus."],
             examples=[Example("Eighth-note ballad", "ballads-side-stick")],
             note="A generic teaching pattern, as all the grooves in these sheets are."),
        Page("sixteenths", "", "Sixteenth-note ballad", "One hand plays every sixteenth on the hi-hat.",
             body=["The right hand plays all sixteen hats, loud on the eighths and soft between, so a slow tempo still "
                   "moves. The snare is a full, loud backbeat.",
                   "Keep the hat steady: at 64 bpm every uneven note is obvious."],
             listen=["The soft notes between the hats.", "Try this, Eighths: the same tempo, twice as slow."],
             examples=[Example("Sixteenth-note ballad", "ballads-sixteenths")]),
        Page("verse-chorus", "", "Verse to chorus", "The same rhythm on louder pieces: side stick to snare, hi-hat to ride.",
             body=["The kick doesn't change between verse and chorus; the hands move. Side stick becomes snare, the "
                   "hi-hat becomes the ride, and the first bar of the chorus gets a crash.",
                   "Don't add notes for the chorus. A one-beat fill, or a beat of silence, before the change lets "
                   "the chorus land."],
             listen=["The verse and the chorus have the same kick.", "The crash on the first bar of the chorus."],
             examples=[Example("Verse", "ballads-verse"), Example("Chorus", "ballads-chorus")]),
        Page("twelve-eight", "", "12/8 ballad", "Three hats to the beat, slow, with the backbeat on 2 and 4.",
             body=["Each beat is split in three, the first of each three leading. Softly, with a side stick, it is a "
                   "verse; with all twelve hats and a full snare it is the doo-wop and gospel ballad.",
                   "The classic fill is three snare notes on the last beat, growing louder into the next bar."],
             listen=["The constant triplet in the hats.", "Try this, The triplet fill, on the full kit."],
             examples=[Example("Soft, side stick", "ballads-twelve-eight"),
                       Example("Full kit", "ballads-twelve-eight-full")],
             research=["A published lesson on the slow blues shuffle gives the same frame: slow triplets with the "
                       "backbeat on 2 and 4."]),
        Page("brushes", "", "Brush ballad", "One brush sweeps, the other taps, and nothing is loud.",
             body=["One hand sweeps the brush round the snare head, one sweep to the beat; the other taps 2 and 4, with "
                   "a soft pickup on the last triplet. The hi-hat foot on 2 and 4 is the clearest sound.",
                   "On the grid the sweep is the Snare 2 row and the taps the Snare row. A sweep is one continuous "
                   "sound; the grid can only start it on each beat."],
             listen=["The hi-hat foot on 2 and 4.", "The soft pickup tap before beat 1."],
             examples=[Example("Brush ballad", "ballads-brushes")],
             history=["In 1913 a fly swatter with wire bristles and a retractable handle was patented. Drummers took it "
                      "up as a quiet substitute for sticks and called it a brush; brushes were in use in jazz in the "
                      "1920s."],
             drummers=[("Ed Thigpen", "brushes"), ("Jo Jones", "brushes")],
             note="Which hand sweeps and which taps varies between teachers."),
        Page("power-ballad", "", "Power-ballad chorus", "Everything rings: open hats, a big snare, the Power kit.",
             body=["Half-open hats, a loud snare with a long, suddenly cut-off reverb, and a crash on the first bar. "
                   "The size comes from the contrast with a nearly empty verse.",
                   "Announce the chorus with a slow tom fill and a crash."],
             listen=["The open hats washing between the backbeats.", "Try this, Shrink it: closed hats, a smaller song."],
             examples=[Example("Power-ballad chorus", "ballads-power-chorus")],
             history=["The gated-reverb drum sound, loud and then cut off, was found by accident in a London studio "
                      "around 1979 to 1980, and became the sound of much of the decade's pop drumming."],
             drummers=[("Phil Collins", "the gated drum sound, found by accident in a session")]),
        Page("fill", "", "Fill: slow tom descent", "Three slow notes down the kit into the chorus.",
             body=["The verse groove for a bar and a half, then three notes an eighth apart: the snare, the high tom, "
                   "and an accent on the floor tom. The crash and kick land on the next 1, where the full snare "
                   "takes over from the side stick.",
                   "At ballad tempos a fill needs few notes. Leave space around it."],
             listen=["How few notes the fill has.", "The side stick changing to the snare after the crash."],
             kind="fills", examples=[Example("Slow tom descent", "ballads-fill-descent")]),
    ],
))
