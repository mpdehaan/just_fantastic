# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drum Styles: Jazz. Grooves from notes/drumming/styles.md section 6 (6A-6C and
the fill) and styles-more.md 22A-22B; the history blurbs from history.md (Part 1,
and G2 and G3 of Part 2); drummers from the verify files' safe-to-publish lists.
Generic teaching patterns, not transcriptions.
"""

from __future__ import annotations

from just_fantastic.drum_styles import Example, Page, Sheet, add_sheet
from just_fantastic.drums import TryThis, groove, register

RIDE = "n.. a.n n.. a.n"


def _g(*args, **kw):
    g = groove(*args, **kw)
    register(g)
    return g


_g("jazz-ride", "Swing time on the ride", f"""
steps=12 bpm=100-180
Ride Cymbal 1 (51)    RH | {RIDE}
Acoustic Snare (38)   LH | ... ... ..g ...
Bass Drum 1 (36)      RF | g.. g.. g.. g..
Pedal Hi-Hat (44)     LF | ... n.. ... n..
""", bpm=140, kit="Jazz", layers=[("Ride", [51]), ("+ Hi-hat foot", [44]), ("+ Feathered kick", [36]),
                                  ("+ Snare", [38])], tries=[
    TryThis("No feathering", "Take the bass drum away: the time is still all there, in the ride and the foot.",
            rows={36: ("RF", "")}),
    TryThis("Kick too loud", "The same bass drum at normal loudness: it turns into a march.",
            rows={36: ("RF", "n.. n.. n.. n..")}),
    TryThis("Move the comment", "The snare note moves to the skip note of beat 2.", rows={38: ("LH", "... ..g ... ...")}),
], summary="\"Ding, ding-a, ding, ding-a\" on the ride, the hi-hat foot on 2 and 4, a feathered bass drum.")

_g("jazz-two-feel", "Two-feel on the hi-hat", """
steps=12 bpm=100-180
Open Hi-Hat (46)      RH | n.. ... n.. ...
Closed Hi-Hat (42)    RH | ... n.n ... n.n
Side Stick (37)       LH | ... ... ... n..
Bass Drum 1 (36)      RF | g.. ... g.. ...
""", bpm=132, kit="Jazz", layers=[("Hi-hat", [46, 42]), ("+ Kick", [36]), ("+ Side stick", [37])], tries=[
    TryThis("Move to the ride", "The same rhythm on the ride, with the foot on 2 and 4: the band goes into four.",
            rows={46: ("RH", ""), 42: ("RH", ""), 51: ("RH", RIDE), 44: ("LF", "... n.. ... n..")}),
    TryThis("No side stick", "Leave beat 4 to the hi-hat alone.", rows={37: ("LH", "")}),
], summary="The swing rhythm on the hi-hat, open on 1 and 3 and closed on 2 and 4, under a bass in two.")

_g("jazz-brushes", "Brushes", f"""
steps=12 bpm=90-160
Acoustic Snare (38)   RH | {RIDE}
Electric Snare (40)   LH | n.. n.. n.. n..
Bass Drum 1 (36)      RF | g.. g.. g.. g..
Pedal Hi-Hat (44)     LF | ... n.. ... n..
""", bpm=112, kit="Brush", layers=[("Sweep", [40]), ("+ Taps", [38]), ("+ Hi-hat foot", [44]), ("+ Kick", [36])],
    tries=[
    TryThis("Taps only", "Take the sweep away to hear the ride rhythm on the snare.", rows={40: ("LH", "")}),
    TryThis("Taps on 2 and 4", "The tapping hand plays only the backbeats, under the sweep: a ballad feel.",
            rows={38: ("RH", "... a.. ... a..")}),
], summary="One brush sweeps a stroke per beat while the other taps the ride rhythm on the snare.")

_g("jazz-waltz", "Jazz waltz", """
steps=9 beats=3 bpm=110-180
Ride Cymbal 1 (51)    RH | n.. a.n n.n
Acoustic Snare (38)   LH | ... ..g ...
Bass Drum 1 (36)      RF | g.. ... ...
Pedal Hi-Hat (44)     LF | ... n.. n..
""", bpm=144, kit="Jazz", layers=[("Kick", [36]), ("+ Hi-hat foot", [44]), ("+ Ride", [51]), ("+ Snare", [38])],
    tries=[
    TryThis("Hi-hat on 2 only", "A lighter, floating feel.", rows={44: ("LF", "... n.. ...")}),
    TryThis("One in a bar", "The ride plays plain quarter notes.", rows={51: ("RH", "n.. a.. n..")}),
], summary="The ride on 1, 2-and, 3-and, the hi-hat foot on 2 and 3, the bass drum feathered on 1.")

_g("jazz-bombs", "Dropping bombs", f"""
steps=12 bpm=120-180
Ride Cymbal 1 (51)    RH | {RIDE}
Acoustic Snare (38)   LH | ..n ... ... ..g
Bass Drum 1 (36)      RF | g.. g.. g.a ...
Pedal Hi-Hat (44)     LF | ... n.. ... n..
""", bpm=152, kit="Jazz", layers=[("Ride", [51]), ("+ Hi-hat foot", [44]), ("+ Kick and bomb", [36]),
                                  ("+ Snare", [38])], tries=[
    TryThis("Time only", "No comments: the ride, the foot and the feathered kick.",
            rows={38: ("LH", ""), 36: ("RF", "g.. g.. g.. g..")}),
    TryThis("Bomb on the snare too", "Snare and bass drum hit the bomb together.", rows={38: ("LH", "..n ... ..a ..g")}),
    TryThis("Move the bomb", "The bomb lands on the skip note of beat 2 instead.", rows={36: ("RF", "g.. g.a g.. ...")}),
], summary="Time stays on the ride and the foot; snare and one loud bass drum note answer the soloist.")

_g("jazz-fill-triplets", "Triplets from snare to toms", f"""
steps=12 bpm=100-180
Crash Cymbal 1 (49)   RH  | ... ... ... ... | ... ... ... ... | a.. ... ... ...
Ride Cymbal 1 (51)    RH  | {RIDE} | n.. a.n ... ... | ... a.n n.. a.n
Acoustic Snare (38)   R/L | ... ... ... ... | ... ... nnn ... | ... ... ... ...
High Tom (50)         LH  | ... ... ... ... | ... ... ... n.. | ... ... ... ...
Low-Mid Tom (47)      RH  | ... ... ... ... | ... ... ... .n. | ... ... ... ...
Low Floor Tom (41)    LH  | ... ... ... ... | ... ... ... ..a | ... ... ... ...
Bass Drum 1 (36)      RF  | g.. g.. g.. g.. | g.. g.. ... ... | n.. g.. g.. g..
Pedal Hi-Hat (44)     LF  | ... n.. ... n.. | ... n.. ... n.. | ... n.. ... n..
""", bpm=140, kit="Jazz", summary="A bar of time, half a bar more, then two beats of triplets from the snare down "
   "the toms, landing on the crash.")

JAZZ = add_sheet(Sheet(
    "jazz", "Jazz", 100, "#AD7F58",
    "The ride cymbal, a quiet bass drum, brushes, and comments that change every bar.",
    intro=["Jazz drumming keeps time on a cymbal, not on the drums. The ride plays \"ding, ding-a\", the hi-hat "
           "foot closes on 2 and 4, and the bass drum is felt more than heard. Everything is on the triplet grid: "
           "three steps to a beat.",
           "The snare and bass drum talk: they comment on the music, and the comments change every bar. A jazz "
           "pattern that loops exactly sounds wrong. Use the Jazz kit, or the Brush kit for brushes."],
    where=["Jazz drumming is the story of where the time is kept. In New Orleans it was on the snare drum, as a "
           "press roll; in the swing bands of the 1930s it moved to the hi-hat, a pair of cymbals that could be "
           "played by hand only after their stand was raised around 1926; in the 1940s it moved to the ride "
           "cymbal, and the bass drum was freed to \"drop bombs\"."],
    drummers=[("Jo Jones", "the pulse moved to the hi-hat; brushes"),
              ("Max Roach", "the ride cymbal as the centre of the kit"),
              ("Art Blakey", "a strong hi-hat on 2 and 4; press rolls into fills"),
              ("Roy Haynes", "\"snap, crackle\": crisp and driving"),
              ("Elvin Jones", "polyrhythms and tom rolls, the whole kit driving the music"),
              ("Tony Williams", "freed the hi-hat from marking 2 and 4")],
    pages=[
        Page("ride", "", "Swing time on the ride", "\"Ding, ding-a\" on the ride, the foot on 2 and 4.",
             body=["The ride plays every beat, with a skip note on the last third of beats 2 and 4. The hi-hat foot "
                   "closes on 2 and 4, and the bass drum is feathered: four notes so soft they are felt, not heard.",
                   "Lean on 2 and 4 in the ride, and let one soft snare note fall somewhere different each bar."],
             listen=["The skip note just before 3 and before 1.", "The hi-hat's chick on 2 and 4."],
             examples=[Example("Swing time on the ride", "jazz-ride")],
             research=["Friberg and Sundström (2002) measured jazz drummers' swing: the long-short ratio falls as "
                       "the tempo rises, towards even eighths at fast tempos."],
             drummers=[("Jimmy Cobb", "quarter notes on the ride")],
             note="The triplet grid suits medium tempos; slow swing is longer-short, fast swing nearly even."),
        Page("two-feel", "", "Two-feel on the hi-hat", "Open on 1 and 3, closed on 2 and 4, under a bass in two.",
             body=["When the bass plays two notes to the bar, the drummer keeps the swing rhythm on the hi-hat: the "
                   "stick hits it open on 1 and 3, and the foot snaps it shut on 2 and 4 as the stick strikes. A "
                   "side stick marks beat 4.",
                   "It is the opening chorus of many standards. When the band goes into four, move to the ride."],
             listen=["The hiss on 1 and 3, the tight chick on 2 and 4.", "Try this, Move to the ride: into four."],
             examples=[Example("Two-feel on the hi-hat", "jazz-two-feel")],
             history=["In the swing bands of the 1930s the beat was four soft notes on the bass drum, and one Kansas "
                      "City drummer moved the timekeeping from the bass drum up to the hi-hat."],
             note="Common practice; the left foot closes the hi-hat on 2 and 4 as the stick hits it."),
        Page("brushes", "", "Brushes", "One brush sweeps, the other taps the ride rhythm on the snare.",
             body=["One hand sweeps a long stroke across the head on every beat; the other taps the ride rhythm on "
                   "the snare. Teachers give the hands both ways round.",
                   "Brushes are for ballads and quiet medium tunes. Keep the bass drum as soft as on the ride."],
             listen=["The sweep's steady hiss.", "The taps playing the ride's \"ding, ding-a\"."],
             examples=[Example("Brushes", "jazz-brushes")],
             research=["A production guide to brushed drums: one hand taps the ride rhythm on the snare while the "
                       "other sweeps."],
             drummers=[("Ed Thigpen", "brushes")],
             note="The Brush kit's tap and sweep sounds vary between synths."),
        Page("waltz", "", "Jazz waltz", "Three beats of swing: the ride on 1, 2-and, 3-and.",
             body=["Three beats of triplets, nine steps to the bar. The ride plays 1, 2-and, 3-and; the hi-hat foot "
                   "closes on 2 and 3; the bass drum feathers beat 1 or stays out.",
                   "There is no one pattern: players move the ride's lift, or phrase two bars as one group of six "
                   "beats. Vary it."],
             listen=["The bar turning over every three beats.", "Try this, One in a bar: plain quarter notes."],
             examples=[Example("Jazz waltz", "jazz-waltz")],
             research=["A rhythm library gives the jazz waltz ride as \"1, 2-and, 3-and\", a practice pattern and "
                       "\"not a rule\", with the bass drum feathered or used for accents and the bars phrased in "
                       "twos."],
             note="The hi-hat foot on 2 and 3 is common teaching practice."),
        Page("bombs", "", "Dropping bombs", "Time on the ride; the snare and one loud kick answer the soloist.",
             body=["The ride and the hi-hat foot keep the time and never change. The snare and the bass drum are "
                   "free to comment from off the beat, and one loud bass drum note, the bomb, lands where it answers "
                   "the music.",
                   "This bar is one example, not a loop: move the bomb and the snare note every bar."],
             listen=["The bomb on the \"&\" of 3.", "The ride not changing when it falls."],
             examples=[Example("Dropping bombs", "jazz-bombs")],
             history=["In the early 1940s the time moved from the hi-hat to the ride cymbal, and the bass drum "
                      "stopped marking every beat and began to answer the soloist with single off-beat accents, "
                      "\"bombs\"."],
             note="Where the comments fall here is one generic choice."),
        Page("fill", "", "Fill: triplets down the toms", "Two beats of triplets from the snare down the toms.",
             body=["A bar and a half of time, then triplets: three on the snare, then one each on the high tom, the "
                   "middle tom and the floor tom. The hi-hat foot keeps going, and the crash lands with a light kick "
                   "on the next beat 1.",
                   "In jazz the fill sets up the next chorus or a band figure; keep it at the band's volume."],
             listen=["The six triplets falling from snare to floor tom.", "The hi-hat foot through the fill."],
             kind="fills", examples=[Example("Triplets from snare to toms", "jazz-fill-triplets")]),
    ],
))
