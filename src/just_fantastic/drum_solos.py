# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drum Styles: Drum Solos. The six baseline solos of
notes/drumming/metal-and-solos.md (S-1 to S-6, each with the landing bar where the
band comes back in), a page on the rudiments crediting the Percussive Arts
Society's list (names and families only), the history blurb from history.md, and
drummers from the verify files' safe-to-publish lists. Generic teaching patterns,
not transcriptions; no named drummer's solo.
"""

from __future__ import annotations

from just_fantastic.drum_styles import Example, Page, Sheet, add_sheet
from just_fantastic.drums import TryThis, groove, register

LAYERS = [("Feet", [36, 44]), ("+ Hands", [38, 41, 50]), ("+ Cymbals", [42, 49, 51])]


def _g(*args, **kw):
    g = groove(*args, **kw)
    register(g)
    return g


_g("solos-rock-break", "Four-bar rock break", """
steps=16 bpm=100-140
Crash Cymbal 1 (49)   RH  | .... .... .... .... | .... .... .... .... | .... .... .... .... | .... .... .... .... | a... .... .... ....
Closed Hi-Hat (42)    RH  | n.n. n.n. n.n. n.n. | n.n. n.n. n.n. .... | .... .... .... .... | .... .... .... .... | ..n. n.n. n.n. n.n.
High Tom (50)         R/L | .... .... .... .... | .... .... .... .... | .... a.a. .... .... | .... .... nnna .... | .... .... .... ....
Low Floor Tom (41)    R/L | .... .... .... .... | .... .... .... .... | .... .... .... a.a. | .... .... .... aaaa | .... .... .... ....
Acoustic Snare (38)   LH  | .... a... .... a... | .... a... .... .... | .... .... .... .... | .... .... .... .... | .... a... .... a...
Acoustic Snare (38)   R/L | .... .... .... .... | .... .... .... a.nn | a.nn .... a.nn .... | gnnn nnna .... .... | .... .... .... ....
Bass Drum 1 (36)      RF  | n..n ..n. n..n ..n. | n..n ..n. n..n .... | n... ..n. n... ..n. | n... n... n... n... | a... .... n.n. ....
""", bpm=116, kit="Room", layers=LAYERS, tries=[
    TryThis("Groove only", "Four bars of plain groove: hear what the variation, the answer and the build add.",
            rows={50: ("R/L", ""), 41: ("R/L", ""),
                  42: ("RH", "n.n. n.n. n.n. n.n. | n.n. n.n. n.n. n.n. | n.n. n.n. n.n. n.n. | n.n. n.n. n.n. n.n. | "
                             "..n. n.n. n.n. n.n."),
                  38: ("LH", ".... a... .... a... | .... a... .... a... | .... a... .... a... | .... a... .... a... | "
                             ".... a... .... a...")}),
], summary="The band stops; the drums play the groove, vary it, answer it on the toms and build to the crash.")

_g("solos-ostinato", "Solo over an ostinato", """
steps=16 bpm=90-120
Crash Cymbal 1 (49)   RH  | .... .... .... .... | .... .... .... .... | .... .... .... .... | .... .... .... .... | a... .... .... ....
Ride Cymbal 1 (51)    RH  | .... .... .... .... | .... .... .... .... | .... .... .... .... | .... .... .... .... | ..n. n.n. n.n. n.n.
High Tom (50)         R/L | .... .... .... .... | a.nn ..a. .... .... | .... .... .... .... | .... .... anna .... | .... .... .... ....
Low Floor Tom (41)    R/L | .... .... .... .... | .... .... a.a. .... | .... .... .... .... | .... .... .... nnaa | .... .... .... ....
Acoustic Snare (38)   R/L | a.nn ..a. .... .... | .... .... .... .... | a.nn ..a. ..nn ..a. | angn angn .... .... | .... .... .... ....
Acoustic Snare (38)   LH  | .... .... .... .... | .... .... .... .... | .... .... .... .... | .... .... .... .... | .... a... .... a...
Pedal Hi-Hat (44)     LF  | ..n. ..n. ..n. ..n. | ..n. ..n. ..n. ..n. | ..n. ..n. ..n. ..n. | ..n. ..n. ..n. ..n. | ..n. ..n. ..n. ..n.
Bass Drum 1 (36)      RF  | n... n... n... n... | n... n... n... n... | n... n... n... n... | n... n... n... n... | a... n... n... n...
""", bpm=104, kit="Room", layers=LAYERS, tries=[
    TryThis("Feet alone", "Only the ostinato: the beat the hands play against.",
            rows={50: ("R/L", ""), 41: ("R/L", ""),
                  38: ("LH", ".... .... .... .... | .... .... .... .... | .... .... .... .... | .... .... .... .... | "
                             ".... a... .... a...")}),
], summary="The feet repeat one bar throughout while the hands play a call, an answer, and a build.")

_g("solos-trading-fours", "Trading fours", """
steps=12 bpm=120-180
Ride Cymbal 1 (51)    RH  | ... ... ... ... | ... ... ... ... | ... ... ... ... | ... ... ... ... | n.. a.n n.. a.n
High Tom (50)         R/L | ... ... ... ... | n.n ... .nn ... | ... ... ... ... | ... ... ... ... | ... ... ... ...
Low Floor Tom (41)    R/L | ... ... ... ... | ... a.. ... a.. | ... ... ... ... | ... nn. ... ... | ... ... ... ...
Acoustic Snare (38)   R/L | n.n a.. .nn a.. | ... ... ... ... | ann nan nna nnn | nna ... a.. ... | ... ... ... ...
Acoustic Snare (38)   LH  | ... ... ... ... | ... ... ... ... | ... ... ... ... | ... ... ... ... | ... ... ..g ...
Pedal Hi-Hat (44)     LF  | ... n.. ... n.. | ... n.. ... n.. | ... n.. ... n.. | ... n.. ... n.. | ... n.. ... n..
Bass Drum 1 (36)      RF  | ... ... ... ..n | ... ... ... ... | ... ... ... ... | ... ..n ... ... | g.. g.. g.. g..
repeat: 38 36 x2
""", bpm=150, kit="Jazz", layers=LAYERS, summary="The drummer's four bars between the band's, ending early so "
   "everyone hears where 1 is, then back to time on the ride.")

_g("solos-rudiments", "The four families on the snare", """
steps=16 bpm=60-120
Acoustic Snare (38)   R/L | nnnn nnnn nnnn nnnn | .... .... .... .... | .... .... .... .... | .... .... .... ....
Acoustic Snare (38)   RH  | .... .... .... .... | nn.. nn.. nn.. nn.. | a.nn .n.. a.nn .n.. | F... a... F... a...
Acoustic Snare (38)   LH  | .... .... .... .... | ..nn ..nn ..nn ..nn | .n.. a.nn .n.. a.nn | ...g .... ...g ....
Pedal Hi-Hat (44)     LF  | n... n... n... n... | n... n... n... n... | n... n... n... n... | n... n... n... n...
repeat: 38 52 x2, 38 60 x2
""", bpm=80, kit="Standard", layers=[("Hi-hat foot", [44]), ("+ Snare", [38])], tries=[
    TryThis("Slower", "Play it open (slow) first, as the rudiment sheet asks.", bpm=60),
    TryThis("Faster", "Then close it up (fast), and open it again.", bpm=116),
], summary="A bar each: single strokes, doubles, a paradiddle, then flams and drags.")

_g("solos-paradiddle", "Paradiddle around the kit", """
steps=16 bpm=80-130
Crash Cymbal 1 (49)   RH | .... .... .... .... | .... .... .... .... | a... .... .... ....
Closed Hi-Hat (42)    RH | .... .... .... .... | .... .... .... .... | ..n. n.n. n.n. n.n.
High Tom (50)         LH | .... a... .... a... | .... .... .... .... | .... .... .... ....
Low Floor Tom (41)    RH | a... .... a... .... | a.nn .n.. a.nn .n.. | .... .... .... ....
Acoustic Snare (38)   RH | ..nn .n.. ..nn .n.. | .... .... .... .... | .... .... .... ....
Acoustic Snare (38)   LH | .n.. ..nn .n.. ..nn | .n.. a.nn .n.. a.nn | .... a... .... a...
Bass Drum 1 (36)      RF | n... n... n... n... | n... n... n... n... | a... .... n.n. ....
""", bpm=96, kit="Room", layers=LAYERS,
    summary="R L R R, L R L L: the accents go to the toms, then every right-hand note to the floor tom.")

_g("solos-threes", "Double kick in threes", """
steps=16 bpm=110-180
Crash Cymbal 1 (49)   RH  | .... .... .... .... | .... .... .... .... | a... .... .... ....
Closed Hi-Hat (42)    RH  | .... .... .... .... | .... .... .... .... | ..n. n.n. n.n. n.n.
Low Floor Tom (41)    RH  | a... ..a. .... a... | ..a. .... a... .... | .... .... .... ....
Acoustic Snare (38)   LH  | ...a .... .a.. ...a | .... .a.. ...a .... | .... a... .... a...
Acoustic Snare (38)   R/L | .... .... .... .... | .... .... .... aaaa | .... .... .... ....
Bass Drum 1 (36)      RF  | .n.. n..n ..n. .n.. | n..n ..n. .n.. .... | a... .... n.n. ....
Bass Drum 1 (36)      LF  | ..n. .n.. n..n ..n. | .n.. n..n ..n. .... | .... .... .... ....
""", bpm=140, kit="Power", layers=LAYERS, summary="One hand note and two kicks, over and over: groups of three "
   "running across the bar line, squared up by four snare notes.")

_g("solos-back-in", "Getting back in", """
steps=16 bpm=100-140
Crash Cymbal 1 (49)   RH  | .... .... .... .... | .... .... .... .... | a... .... .... ....
Closed Hi-Hat (42)    RH  | .... .... .... .... | .... .... .... .... | ..n. n.n. n.n. n.n.
Low Floor Tom (41)    RH  | .... .... .... .... | n.n. n.n. a.a. .... | .... .... .... ....
Acoustic Snare (38)   RH  | a... ..n. a... ..n. | .... .... .... .... | .... .... .... ....
Acoustic Snare (38)   LH  | .... .... .... .... | n.n. n.n. a.a. .... | .... a... .... a...
Acoustic Snare (38)   R/L | .... .... .... .... | .... .... .... aaaa | .... .... .... ....
Pedal Hi-Hat (44)     LF  | n... n... n... n... | n... n... n... .... | .... .... .... ....
Bass Drum 1 (36)      RF  | n... .... n... .... | n... n... n... n... | a... .... n.n. ....
""", bpm=116, kit="Room", layers=LAYERS,
    velocities={41: [70, 80, 90, 100, 115, 125],
                38: [112, 85, 112, 85, 70, 80, 90, 100, 115, 125, 112, 115, 120, 125, 112, 112]},
    summary="The pulse back in the feet, a simple motif, then an eighth-note build to the crash.")

SOLOS = add_sheet(Sheet(
    "solos", "Drum Solos", 170, "#CA244D",
    "Breaks, trading fours, ostinatos and rudiments, and how to bring the band back in.",
    intro=["A drum solo is a lead part, not a string of licks. Think in two-, four- and eight-bar phrases that follow "
           "the song's form; state a short motif and bring it back changed; answer one phrase with another; start "
           "with space and soft notes, and keep the fastest, loudest playing for the end.",
           "Each page is a short solo written out on the grid, ending where the band comes back in."],
    where=["Early jazz drummers rarely soloed, and their solos sounded like marching cadences; melodic soloing came "
           "with the swing-era players. In the mid-1930s toms with tuning lugs on both heads arrived, and a swing "
           "drummer's tom-tom interludes are counted as the first extended drum solos on commercial records."],
    drummers=[("Max Roach", "solo drum pieces in 1966"),
              ("Buddy Rich", "the most technically advanced kit player of his century")],
    research=["Stark (2020, Percussive Arts Society): building a solo over the song's verse, chorus and bridge, he "
              "\"constantly knew exactly where I was\"."],
    pages=[
        Page("break", "", "Four-bar break", "The band stops and the drums carry on: groove, variation, answer, build.",
             body=["Bar 1 is the groove. Bar 2 is the same bar with its last beat changed into a pickup. Bar 3 calls on "
                   "the snare and answers on the toms; bar 4 builds from soft to loud down the kit, and the band "
                   "comes back on the crash.",
                   "The time and the form stay strict: a break is a long fill, and everyone is counting."],
             listen=["Bar 2 is bar 1 with only its last beat changed.",
                     "The hi-hat stopping when both hands are busy.", "The crash and the band on the next 1."],
             examples=[Example("Four-bar rock break", "solos-rock-break")],
             research=["Reference works define a break as a short passage, often one to four bars, where the band "
                       "stops and the drums carry on alone."],
             note="A generic teaching pattern, as all the solos on this sheet are."),
        Page("ostinato", "", "Solo over an ostinato", "The feet repeat one bar; the hands are free.",
             body=["The bass drum plays the beats and the hi-hat foot the off-beats, unchanged from start to end. Over "
                   "them the hands play a call on the snare, the same rhythm on the high tom, the call again with a "
                   "tail, and a build.",
                   "Because the listener never loses the beat, the hands can leave long gaps. Get the feet automatic "
                   "first; then start the hands with plain sixteenths, add accents, and move the accents to the toms."],
             listen=["The feet never changing while the hands do.", "The same rhythm on the snare, then the high tom.",
                     "The silence in bars 1 and 2."],
             examples=[Example("Solo over an ostinato", "solos-ostinato")],
             research=["Gianni (2011): over a foot ostinato, play steady sixteenths in the hands with no accents, then "
                       "add accents, then move right-hand accents to the floor tom and left-hand accents to the high "
                       "tom. He traces the idea from a 1966 jazz solo piece in waltz time to the multi-pedal players "
                       "of the 1990s."],
             drummers=[("Max Roach", "solo drum pieces in 1966")]),
        Page("trading-fours", "", "Trading fours", "Four bars for the band, four for the drums, and the form keeps going.",
             body=["In a jazz tune the band and the drummer take turns, four bars each, while the form runs on "
                   "underneath. Here are the drummer's four: a phrase, its answer on the toms, a bar of accents "
                   "every four triplets pulling against the beat, and a short last bar.",
                   "The solo ends on beat 3, leaving beat 4 empty so everyone hears where 1 is. Don't crash: go "
                   "straight back to time on the ride. Fast tunes trade eights; slow ones trade twos."],
             listen=["The hi-hat foot on 2 and 4 all the way through.", "The accents in bar 3 against the beat.",
                     "The empty beat 4, then the ride."],
             examples=[Example("Trading fours", "solos-trading-fours")],
             research=["Rothman (2017): trading fours is \"one of the basic skills required for playing jazz\"."],
             note="The hi-hat foot on 2 and 4 through the drum bars is common practice."),
        Page("rudiments", "", "The rudiments", "The stickings solos are built from, in four families.",
             body=["Rudiments are the snare drum's vocabulary: set stickings, practised until they are automatic, then "
                   "moved round the kit. The example plays one bar of each family on the snare.",
                   "Practise each one slowly, then fast, then slowly again, with the hi-hat foot keeping the beat."],
             kinds=[("Rolls", "single strokes (R L R L), doubles (R R L L), and the rolls built from them"),
                    ("Diddles", "paradiddles: R L R R, L R L L, the accent swapping hands"),
                    ("Flams", "a soft grace note in the other hand just before the stroke"),
                    ("Drags", "two soft grace notes before the stroke")],
             listen=["Singles and doubles at the same speed sound almost the same.",
                     "The flam's thick double sound; the drag's quick pickup."],
             examples=[Example("The four families on the snare", "solos-rudiments")],
             research=["The Percussive Arts Society's 40 International Drum Rudiments (1984), chosen by a committee "
                       "over five years, include the 26 Standard American rudiments and fall into four families: "
                       "roll, diddle, flam and drag rudiments. The sheet asks that all be practised \"open (slow) to "
                       "close (fast) to open (slow)\"."],
             drummers=[("Steve Gadd", "grooves built from rudiments"),
                       ("Giovanni Hidalgo", "snare rudiments on congas")],
             note="Rudiment names and families from the Percussive Arts Society's International Drum Rudiments; "
                  "the full sheet, with notation, is theirs."),
        Page("paradiddle", "", "Paradiddle around the kit", "R L R R, L R L L, with the accents on the toms.",
             body=["Bar 1 keeps the sticking on the snare and moves the accents: right-hand accents to the floor tom, "
                   "left-hand accents to the high tom, so a two-note tune comes out of the stream of sixteenths. "
                   "Bar 2 puts every right-hand note on the floor tom and every left-hand note on the snare.",
                   "The same idea works for any rudiment: keep the sticking, change the drums."],
             listen=["The tune of floor tom and high tom in bar 1.",
                     "The long-short pattern of low and high in bar 2."],
             examples=[Example("Paradiddle around the kit", "solos-paradiddle")],
             research=["A published lesson: a single paradiddle is \"two alternating single strokes followed by a "
                       "double stroke\", and moves round the kit by changing the surfaces it is played on."]),
        Page("threes", "", "Double kick in threes", "One hand note and two kicks, over and over, across the bar line.",
             body=["Each group of three sixteenths is a hand note and two kicks, right foot then left. The hands take "
                   "turns, right on the floor tom and left on the snare, so the low and high notes land in a different "
                   "place in every beat. Four snare notes square it up before the crash.",
                   "Fills and solos that alternate hands and feet like this are the usual metal sound."],
             listen=["An unbroken stream of sixteenths shared between hands and feet.",
                     "The four snare notes that square it up."],
             examples=[Example("Double kick in threes", "solos-threes")]),
        Page("back-in", "", "Getting back in", "The last two bars of any solo: the band has to know where 1 is.",
             body=["Bar 1 brings the pulse back in the feet, the hi-hat foot on every beat, under a simple motif. "
                   "Bar 2 is an eighth-note build with both hands together, getting louder, then four sixteenths and "
                   "the crash with the band.",
                   "Players usually cue the band in one of a few ways: quieten and thin out over the last bars, "
                   "return to the opening motif, bring the pulse back in the feet, or play a plain build to a crash "
                   "on 1."],
             listen=["The hi-hat foot stating four clear beats: the count-in.", "Nothing clever in bar 2."],
             kind="fills", examples=[Example("Getting back in", "solos-back-in")],
             research=["A published guide to drum solos: a strong finish \"gives fellow musicians a clear cue to "
                       "rejoin\"."],
             note="The cues are common practice; no authoritative source on them was found."),
    ],
))
