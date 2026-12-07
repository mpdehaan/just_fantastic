# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drum Styles: Metal. Grooves from notes/drumming/styles.md (9A-9C and the fill)
and metal-and-solos.md (M-1 to M-15), with the blast beats as corrected in
verify-metal-fills-solos.md; the skank beat, the d-beat and the reverse gallop
on the kick stay unverified as notation (verify-grooves-2.md) and are marked
simplified. The history blurb is from history.md; drummers from the verify
files' safe-to-publish lists. Generic teaching patterns, not transcriptions.
"""

from __future__ import annotations

from just_fantastic.drum_styles import Example, Page, Sheet, add_sheet
from just_fantastic.drums import TryThis, groove, register

LAYERS = [("Kick", [36]), ("+ Snare", [38]), ("+ Cymbal", [42, 49, 51, 52])]


def _g(*args, **kw):
    g = groove(*args, **kw)
    register(g)
    return g


_g("metal-double-kick", "Running double kick", """
steps=16 bpm=140-190
Chinese Cymbal (52)   RH    | a... a... a... a...
Acoustic Snare (38)   LH    | .... a... .... a...
Bass Drum 1 (36)      RF/LF | nnnn nnnn nnnn nnnn
""", bpm=160, kit="Power", layers=LAYERS, tries=[
    TryThis("Two kick sounds", "Each foot on a slightly different kick, so the run doesn't sound like one sample.",
            rows={36: ("RF", "n.n. n.n. n.n. n.n."), 35: ("LF", ".n.n .n.n .n.n .n.n")}),
    TryThis("Bursts", "Sixteenths only into each backbeat: the run becomes an accent.",
            rows={36: ("RF/LF", "nnnn n... nnnn n...")}),
    TryThis("Half-time", "One snare on beat 3 over the same kicks: the breakdown sound.",
            rows={38: ("LH", ".... .... a... ....")}),
], summary="Both feet play every sixteenth under a China on the beats and a backbeat.")

_g("metal-gallop", "Gallop on the kick", """
steps=16 bpm=130-180
Ride Cymbal 1 (51)    RH | a.n. a.n. a.n. a.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n.n. n.n. n.n. n.n.
Bass Drum 1 (36)      LF | ...n ...n ...n ...n
""", bpm=150, kit="Power", layers=LAYERS, tries=[
    TryThis("In the hands", "The gallop moves to the hi-hat over a plain kick; one bass drum is enough.",
            rows={51: ("RH", ""), 42: ("RH", "a.nn a.nn a.nn a.nn"), 36: ("RF", "n... n.n. n... n.n.")}, bpm=120),
    TryThis("On one foot", "One foot plays the gallop, resting where the snare falls, at a slower tempo.",
            rows={51: ("RH", ""), 42: ("RH", "n.n. n.n. n.n. n.n."), 36: ("RF", "n.nn ..nn n.nn ..nn")}, bpm=96),
], summary="An eighth and two sixteenths on every beat, played by both feet with the guitars.")

_g("metal-triplet-gallop", "Triplet gallop", """
steps=12 bpm=120-200
Ride Cymbal 1 (51)    RH    | a.. a.. a.. a..
Acoustic Snare (38)   LH    | ... a.. ... a..
Bass Drum 1 (36)      RF/LF | n.n n.n n.n n.n
""", bpm=150, kit="Power", layers=LAYERS, tries=[
    TryThis("All three", "Fill in the middle triplet: a running triplet roll on the feet.",
            rows={36: ("RF/LF", "nnn nnn nnn nnn")}),
    TryThis("Plain kick", "One kick on each beat: hear what the gallop adds.", rows={36: ("RF", "n.. n.. n.. n..")}),
], summary="Triplets on the kick with the middle one left out: the shuffle on two feet.")

_g("metal-reverse-gallop", "Reverse gallop", """
steps=16 bpm=130-180
Chinese Cymbal (52)   RH    | a... a... a... a...
Acoustic Snare (38)   LH    | .... a... .... a...
Bass Drum 1 (36)      RF/LF | nnn. nnn. nnn. nnn.
""", bpm=150, kit="Power", layers=LAYERS, simplified=True, tries=[
    TryThis("Gallop", "Turn it round: an eighth, then two sixteenths.", rows={36: ("RF/LF", "n.nn n.nn n.nn n.nn")}),
], summary="Two sixteenths and an eighth: the gallop turned round, clipped instead of leaning forward.")

_g("metal-skank", "Thrash skank", """
steps=16 bpm=160-220
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | ..a. ..a. ..a. ..a.
Bass Drum 1 (36)      RF | n... n... n... n...
""", bpm=180, kit="Power", layers=LAYERS, simplified=True, tries=[
    TryThis("Cymbal with the kick", "The ride only on the beats, with the kick: easier at the top of the range.",
            rows={42: ("RH", ""), 51: ("RH", "a... a... a... a...")}, bpm=200),
    TryThis("Pickup kick", "A second foot adds a kick just before each beat.",
            rows={42: ("RH", ""), 51: ("RH", "a... a... a... a..."), 36: ("RF/LF", "n..n n..n n..n n..n")}, bpm=170),
], summary="Kick on every beat, snare on every \"&\", the cymbal hand with both.")

_g("metal-d-beat", "D-beat", """
steps=16 bpm=150-200
Crash Cymbal 1 (49)   RH | a..n .n.. a..n .n..
Acoustic Snare (38)   LH | ..a. ..a. ..a. ..a.
Bass Drum 1 (36)      RF | n..n .n.. n..n .n..
""", bpm=170, kit="Power", layers=LAYERS, simplified=True, tries=[
    TryThis("Hi-hat", "The looser form: eighths on the hi-hat instead of the crash.",
            rows={49: ("RH", ""), 42: ("RH", "n.n. n.n. n.n. n.n.")}),
    TryThis("Plain skank", "The kick back on the beats only: hear what the push adds.",
            rows={36: ("RF", "n... n... n... n..."), 49: ("RH", "a... a... a... a...")}),
], summary="The snare on every \"&\" and the kick pushing against it, with no hi-hat.")

_g("metal-blast-traditional", "Traditional blast", """
steps=16 bpm=180-210
Ride Cymbal 1 (51)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .n.n .n.n .n.n .n.n
Bass Drum 1 (36)      RF | n.n. n.n. n.n. n.n.
""", bpm=190, kit="Power", layers=LAYERS, tries=[
    TryThis("Two feet", "The feet take turns on the kick, which lets the blast go faster.",
            rows={36: ("RF/LF", "n.n. n.n. n.n. n.n.")}, bpm=230),
    TryThis("Snare first", "The same alternation starting on the snare.",
            rows={51: ("RH", ".n.n .n.n .n.n .n.n"), 38: ("LH", "n.n. n.n. n.n. n.n."),
                  36: ("RF", ".n.n .n.n .n.n .n.n")}),
], summary="Kick and cymbal together, the snare in between: a single-stroke roll at speed.")

_g("metal-blast-hammer", "Hammer blast", """
steps=16 bpm=180-250
Chinese Cymbal (52)   RH    | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH    | n.n. n.n. n.n. n.n.
Bass Drum 1 (36)      RF/LF | n.n. n.n. n.n. n.n.
""", bpm=200, kit="Power", layers=LAYERS, tries=[
    TryThis("One foot", "All the kicks on the right foot: keep it under about 210.",
            rows={36: ("RF", "n.n. n.n. n.n. n.n.")}, bpm=190),
    TryThis("Quarter-note cymbal", "The cymbal only on the beats, a lighter variation.",
            rows={52: ("RH", "a... a... a... a...")}),
], summary="Everything at once: cymbal, snare and kick together on every eighth.")

_g("metal-blast-bomb", "Bomb blast", """
steps=16 bpm=180-210
Ride Cymbal 1 (51)    RH    | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH    | n.n. n.n. n.n. n.n.
Bass Drum 1 (36)      RF/LF | nnnn nnnn nnnn nnnn
""", bpm=190, kit="Power", layers=LAYERS,
    summary="A hammer blast in the hands over sixteenths on both feet.")

_g("metal-breakdown", "Half-time breakdown", """
steps=16 bpm=90-140
Chinese Cymbal (52)   RH    | a... a... a... a...
Acoustic Snare (38)   LH    | .... .... a... ....
Bass Drum 1 (36)      RF/LF | n.nn ..n. ..nn .n..
""", bpm=110, kit="Power", layers=LAYERS, tries=[
    TryThis("Hi-hat", "The same beat on a closed hi-hat: hear why breakdowns use the China.",
            rows={52: ("RH", ""), 42: ("RH", "a... a... a... a...")}),
    TryThis("Fill the gaps", "Kicks on every sixteenth: the silence between the chugs was the effect.",
            rows={36: ("RF/LF", "nnnn nnnn nnnn nnnn")}),
], summary="The snare on beat 3, a China on the beats, and the kick copying the riff.")

_g("metal-threes", "Threes in the kick", """
steps=16 bpm=120-170
Closed Hi-Hat (42)    RH    | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH    | .... a... .... a...
Bass Drum 1 (36)      RF/LF | nn.n n.nn .nn. nnnn
""", bpm=140, kit="Power", layers=LAYERS, tries=[
    TryThis("Cymbal in threes", "The China goes round the bar in threes over running kicks; kick and snare stay square.",
            rows={42: ("RH", ""), 52: ("RH", "a..a ..a. .a.. a..."), 36: ("RF/LF", "nnnn nnnn nnnn nnnn")}),
    TryThis("Fives and threes", "Two fives and two threes fill the bar; the crash marks each group.",
            rows={42: ("RH", ""), 49: ("RH", "a... .a.. ..a. .a.."), 38: ("LH", ".... .... a... ...."),
                  36: ("RF/LF", "nnnn nnnn .nnn nnnn")}),
], summary="A cell of three sixteenths, cut to restart each bar (3+3+3+3+4), under ordinary hands.")

_g("metal-threes-across", "Threes across three bars", """
steps=16 bpm=120-170
Chinese Cymbal (52)   RH    | a... a... a... a... | a... a... a... a... | a... a... a... a...
Acoustic Snare (38)   LH    | .... .... a... .... | .... .... a... .... | .... .... a... ....
Bass Drum 1 (36)      RF/LF | nn.n n.nn .nn. nn.n | n.nn .nn. nn.n n.nn | .nn. nn.n n.nn .nn.
""", bpm=140, kit="Power", layers=LAYERS,
    summary="The same three-step cell left to drift: it lands on beat 1 again after three bars.")

_g("metal-sextuplets", "Sixteenth-triplet double kick", """
steps=24 bpm=90-140
Chinese Cymbal (52)   RH    | a..... a..... a..... a.....
Acoustic Snare (38)   LH    | ...... a..... ...... a.....
Bass Drum 1 (36)      RF/LF | nnnnnn nnnnnn nnnnnn nnnnnn
""", bpm=110, kit="Power", layers=LAYERS, tries=[
    TryThis("Bursts", "Six to the beat only into each backbeat, a common way to use it.",
            rows={36: ("RF/LF", "nnnnnn ...... nnnnnn ......")}),
    TryThis("Eighths on top", "Straight eighths on the hi-hat over the six-to-the-beat feet.",
            rows={52: ("RH", ""), 42: ("RH", "a..n.. a..n.. a..n.. a..n..")}),
], summary="Six kicks to the beat, the feet alternating, under a simple rock beat.")

_g("metal-fill-running", "Snare and toms over running kicks", """
steps=16 bpm=140-190
Crash Cymbal 1 (49)   RH    | .... .... .... .... | .... .... .... .... | a... .... .... ....
Chinese Cymbal (52)   RH    | a... a... a... a... | a... a... .... .... | .... a... a... a...
Acoustic Snare (38)   LH    | .... a... .... a... | .... a... .... .... | .... a... .... a...
Acoustic Snare (38)   R/L   | .... .... .... .... | .... .... aaaa .... | .... .... .... ....
High Tom (50)         R/L   | .... .... .... .... | .... .... .... aa.. | .... .... .... ....
Low Floor Tom (41)    R/L   | .... .... .... .... | .... .... .... ..aa | .... .... .... ....
Bass Drum 1 (36)      RF/LF | nnnn nnnn nnnn nnnn | nnnn nnnn nnnn nnnn | annn nnnn nnnn nnnn
""", bpm=160, kit="Power", summary="A bar of double kick, then sixteenths on the snare and toms while the feet keep "
   "running, landing on the crash.")

METAL = add_sheet(Sheet(
    "metal", "Metal", 130, "#646464",
    "Two bass drums, the gallop, blast beats and breakdowns.",
    intro=["Metal drumming keeps rock's backbeat and adds the feet: a double pedal or two bass drums running "
           "sixteenths, a gallop that doubles the guitar riff, and, at the extreme end, blast beats. Most of the "
           "style is the same few kick and snare frames at very different speeds.",
           "The kicks are level, the hands loud, and there are no ghost notes. Use the Power kit."],
    where=["Two bass drums are a big-band idea: a swing drummer is credited with pioneering them at the age of 15, "
           "and the first heavy metal drummer grew up on 1940s big bands. The gallop appears in British hard rock "
           "around 1970 to 1973 and was a metal trademark by 1988; the blast beat came out of hardcore punk and "
           "grindcore in the early to mid 1980s."],
    drummers=[("Bill Ward", "big-band roots; playing behind the beat on slow, heavy music"),
              ("Lars Ulrich", "thrash beats and double-kick bursts; parts built beside the rhythm guitar"),
              ("Dave Lombardo", "fast, enduring double bass; the main influence on speed metal drumming"),
              ("Vinnie Paul", "triggered drums mixed with the real drum sound"),
              ("Alex Van Halen", "the fast double-bass shuffle")],
    research=["Garza (2021): metal drummers usually play at least one cymbal hit for each kick or snare hit; a "
              "cymbal on every subdivision belongs mainly to the blast-beat end."],
    pages=[
        Page("double-kick", "", "Running double kick", "Both feet play every sixteenth under the backbeat.",
             body=["The feet alternate, right and left, on every sixteenth; the hands play a plain rock beat on top, "
                   "the cymbal on the beats and the snare on 2 and 4. The kick becomes a texture, not a rhythm.",
                   "Keep every kick the same loudness. Real players often trigger or reinforce the kicks so a fast "
                   "run stays even."],
             listen=["The rumble under the beat, with no gaps.", "Try this, Half-time: the same feet, a heavier bar."],
             examples=[Example("Running double kick", "metal-double-kick")],
             drummers=[("Dave Lombardo", "fast, enduring double bass"), ("Vinnie Paul", "triggered drums mixed "
                                                                          "with the real drum sound")],
             note="A generic teaching pattern, as all the grooves in these sheets are."),
        Page("gallop", "", "Gallop", "An eighth and two sixteenths, doubling the guitar riff.",
             body=["The gallop is a guitar rhythm first: an eighth note, then two sixteenths leading into the next "
                   "beat. The drummer chooses which limb doubles it: both feet (the modern default), the hand on "
                   "the hi-hat over a plain kick, or one foot at slower tempos.",
                   "Whichever limb plays it, the kick and the riff must agree note for note."],
             listen=["The kick and the guitar in the same rhythm.", "Try this, In the hands: the gallop on the hi-hat."],
             examples=[Example("Gallop on the kick", "metal-gallop")],
             research=["A guitar magazine lesson (2025): the gallop is an eighth note followed by two sixteenths, "
                       "counted \"1 _ & a\", and is not a triplet.",
                       "A drum magazine profile (2012) of a heavy metal drummer credits his single pedal with fast "
                       "doubles on the bass drum that most drummers could not play with one leg."],
             note="The three ways of placing the gallop are common practice."),
        Page("triplet-gallop", "", "Triplet gallop", "Triplets on the kick with the middle one left out.",
             body=["On a triplet grid the gallop becomes a shuffle on two feet: kick, rest, kick on every beat, the "
                   "feet alternating. It swings where the straight gallop drives.",
                   "Fill in the middle triplet for a running triplet roll, a common lift into a chorus."],
             listen=["The shuffle in the feet under a straight backbeat."],
             examples=[Example("Triplet gallop", "metal-triplet-gallop")],
             research=["A published double-bass lesson describes this groove as \"triplets on the kick but skipping "
                       "the middle one so it sounds like a gallop\"."],
             drummers=[("Alex Van Halen", "the fast double-bass shuffle")]),
        Page("reverse-gallop", "", "Reverse gallop", "Two sixteenths and an eighth: the gallop turned round.",
             body=["The reverse gallop starts on the beat and stops, so it sounds clipped where the gallop leans "
                   "forward. It belongs to the thrash riffs of the mid-1980s.",
                   "Riff and kick must agree on which of the two is being played."],
             listen=["Each beat starts with the burst and ends with a gap.",
                     "Try this, Gallop: the same notes in the other order."],
             examples=[Example("Reverse gallop", "metal-reverse-gallop")],
             research=["A guitar magazine lesson (2025): the reverse gallop is two sixteenth notes followed by an "
                       "eighth, counted \"1 e & _\"."],
             note="As a guitar rhythm it is confirmed; doubling it on the kick is common practice."),
        Page("skank", "", "Thrash skank", "Kick on every beat, snare on every \"&\": relentless and on top of the beat.",
             body=["Kick and snare alternate on the eighths, and the cymbal hand plays with both. It is the "
                   "slower relative of the blast beat, and the beat of thrash and hardcore from the early 1980s.",
                   "At the top of the range, play the cymbal only with the kick. A second pedal adds a pickup before "
                   "each beat."],
             listen=["Kick and snare taking turns eighth by eighth.",
                     "Try this, Pickup kick: the extra kick before each beat."],
             examples=[Example("Thrash skank", "metal-skank")],
             drummers=[("Lars Ulrich", "thrash beats and double-kick bursts")],
             note="The punk beat on the Rock sheet is the same kick and snare alternation; some write it at half the "
                  "rate with a backbeat on 2 and 4. That split is a convention, not a published distinction. "
                  "Tempos are common practice."),
        Page("d-beat", "", "D-beat", "The snare on every \"&\", the kick pushing against it, and no hi-hat.",
             body=["The snare is the same as the skank's. What makes the d-beat is the kick: one, then a push on the "
                   "\"a\" of 1 and the \"e\" of 2, around every two beats. The cymbal hand plays a crash with the "
                   "kick; the strict form has no hi-hat and one bass drum.",
                   "It is the beat of a British hardcore punk style of the early 1980s and the scenes that followed."],
             listen=["The kick's lopsided \"one, and-a\" push.", "Try this, Hi-hat: the looser form."],
             examples=[Example("D-beat", "metal-d-beat")],
             note="The kick's exact steps and the tempo range are common practice; no lesson giving them was found."),
        Page("blast-beats", "", "Blast beats", "Sixteenths divided among kick, snare and cymbal at very fast tempos.",
             body=["The traditional blast is a single-stroke roll between the cymbal and the snare, the kick under "
                   "every cymbal note, usually on one bass drum. In the hammer blast every limb hits at once on the "
                   "eighths. The bomb blast is a hammer blast in the hands over sixteenths on both feet.",
                   "At these speeds no one plays accents: keep every hit level. Some players put the right hand on "
                   "the snare in the bomb blast, so it lines up with the right foot."],
             listen=["Traditional: the snare between the kicks.", "Hammer: one big hit on every eighth.",
                     "Bomb: the feet running underneath."],
             examples=[Example("Traditional blast", "metal-blast-traditional"),
                       Example("Hammer blast", "metal-blast-hammer"), Example("Bomb blast", "metal-blast-bomb")],
             research=["Hudson (2021): blast beats usually consist of rapid sixteenth notes alternating between the "
                       "bass drum and another part of the kit.",
                       "A drum magazine lesson (2017): the traditional blast is usually played with one bass drum; in "
                       "the hammer blast \"everything hits at once\"."],
             note="The tempos, about 180 to 250 bpm, are common practice; sources disagree, and faster blasts are "
                  "specialist territory."),
        Page("breakdown", "", "Half-time breakdown", "The snare on 3, a China on the beats, the kick copying the riff.",
             body=["The tempo stays and the snare moves to beat 3, so the bar feels half as fast. The China marks the "
                   "quarter notes, and the kick plays the rhythm of the guitar riff note for note.",
                   "Write the riff's rhythm first, then put a kick on every riff note that isn't the snare. Leave the "
                   "rests alone: the silence between the chugs is the effect."],
             listen=["The gaps between the kicks.", "Try this, Hi-hat: the same beat, much smaller."],
             examples=[Example("Half-time breakdown", "metal-breakdown")],
             research=["Garza (2021): breakdowns feature slow time feels, low notes in the guitar and bass, and crash "
                       "or China cymbals; in half time the snare is on beat 3, and the breakdown riff takes its "
                       "rhythm from the kick."],
             note="The kick row stands for a made-up riff; in a song, use the riff's own rhythm."),
        Page("threes", "", "Threes across the bar", "A three-step kick cell against the 4/4 hands.",
             body=["Sixteen isn't a multiple of three, so a cell of three sixteenths drifts against the beat. Either cut "
                   "it so it restarts each bar (3+3+3+3+4), or let it run until it comes home three bars later.",
                   "The hands keep plain time, so the listener hears the drift."],
             listen=["The kick pattern starting in a different place on each beat.",
                     "The three-bar version landing on beat 1 again in bar 4."],
             examples=[Example("Restarting each bar", "metal-threes"),
                       Example("Running across three bars", "metal-threes-across")],
             research=["A published double-bass lesson: a three-note kick pattern under an ordinary rock beat gives "
                       "\"a cool polyrhythmic sound\"."]),
        Page("sixteenth-triplets", "", "Sixteenth-triplet double kick", "Six kicks to the beat under a simple rock beat.",
             body=["The feet alternate six to the beat, a rounder, rolling sound than straight sixteenths. The grid "
                   "has 24 steps to the bar here, so straight eighths can still sit on top.",
                   "Players often use it in short bursts into a backbeat rather than for a whole section."],
             listen=["The roll in the feet.", "Try this, Bursts: six to the beat only into each backbeat."],
             examples=[Example("Sixteenth-triplet double kick", "metal-sextuplets")],
             research=["A published double-bass lesson: sixteenth-note triplets on the feet under a simple rock groove "
                       "are \"a nice contrast\" to sixteenth-note double bass."],
             drummers=[("Lars Ulrich", "double-kick bursts")]),
        Page("fill", "", "Fill: toms over running kicks",
             "The hands go round the kit while the feet keep running.",
             body=["Half a bar of the groove, then sixteenths: four on the snare, two on the high tom, two on the floor "
                   "tom. The double kick never stops, so the fill sits on top of the drive instead of interrupting it.",
                   "Land with the crash and an accented kick on the next 1. Fills that alternate hands and feet, in "
                   "any subdivision, are the other usual metal fill."],
             listen=["The kicks running straight through the fill.", "The crash on the 1."],
             kind="fills", examples=[Example("Snare and toms over running kicks", "metal-fill-running")],
             research=["A published guide to metal drumming names hand-and-foot combinations, moved around the kit, "
                       "as the usual metal fill."]),
    ],
))
