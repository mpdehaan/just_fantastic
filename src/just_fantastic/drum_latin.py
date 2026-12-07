# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drum Styles: Latin. Grooves from notes/drumming/styles.md section 5 and
styles-more.md 21A, as corrected by verify-latin-afro-reggae.md and
verify-grooves-2.md (songo and samba corrected, the left-foot clave and the
cáscara confirmed, the 6/8 bell confirmed for the bell row only); the history
blurb from history.md; drummers from the verify files' safe-to-publish lists.
Generic teaching patterns, not transcriptions.

Tempos are written as the charts write them (notes/drumming/PLAN.md): a 16-step
clave cycle is two bars of eighth notes (``steps=8``, four beats), so the bpm is
the chart's quarter note, twice the 16th-step rate; samba is two bars of 2/4 in
sixteenths (``steps=8 beats=2``); the cha-cha-chá is one bar of 4/4.
"""

from __future__ import annotations

from just_fantastic.drum_styles import Example, Page, Sheet, add_sheet
from just_fantastic.drums import TryThis, groove, register

CHART = ("Tempo as charts write it: each bar of the grid is a bar of eighth notes, so the bpm counts quarter notes, "
         "twice the rate of the sixteenth-note grids elsewhere.")

SON = "n..n..n. ..n.n..."
SON_23 = "..n.n... n..n..n."
RUMBA = "n..n...n ..n.n..."


def _g(*args, **kw):
    g = groove(*args, **kw)
    register(g)
    return g


_g("latin-son-clave", "Son clave, 3-2", f"""
steps=8 bpm=160-220
Claves (75)           RH | {SON}
Pedal Hi-Hat (44)     LF | n...n... n...n...
""", bpm=180, layers=[("Claves", [75]), ("+ Hi-hat foot", [44])], tries=[
    TryThis("2-3", "The same cycle started from its second bar: two strokes, then three.",
            rows={75: ("RH", SON_23)}),
    TryThis("Rumba clave", "The third stroke moves one step later.", rows={75: ("RH", RUMBA)}),
], summary="Five strokes over two bars: three, then two.")

_g("latin-rumba-clave", "Rumba clave, 3-2", f"""
steps=8 bpm=160-220
Claves (75)           RH | {RUMBA}
Pedal Hi-Hat (44)     LF | n...n... n...n...
""", bpm=180, layers=[("Claves", [75]), ("+ Hi-hat foot", [44])], tries=[
    TryThis("Son clave", "Pull the third stroke back one step.", rows={75: ("RH", SON)}),
], summary="The son clave with the third stroke one step later.")

_g("latin-bossa-nova", "Bossa nova", """
steps=8 bpm=100-160
Closed Hi-Hat (42)    RH | ssssssss ssssssss
Side Stick (37)       LH | n..n..n. ..n..n..
Bass Drum 1 (36)      RF | s..ss..s s..ss..s
""", bpm=136, kit="Jazz", layers=[("Kick", [36]), ("+ Side stick", [37]), ("+ Hi-hat", [42])], tries=[
    TryThis("Ride instead", "The same eighths on the ride cymbal, for a louder chorus.",
            rows={42: ("RH", ""), 51: ("RH", "ssssssss ssssssss")}),
    TryThis("Son clave", "The side stick plays the son clave: hear the one stroke that moves.",
            rows={37: ("LH", SON)}),
], summary="Soft eighths, a side stick on the bossa clave, and the kick on 1 and the \"&\" of 2.")

_g("latin-samba", "Samba", """
steps=8 beats=2 bpm=80-104
Ride Cymbal 1 (51)    RH | n.nnn.nn n.nnn.nn
Side Stick (37)       LH | n..n..n. ..n..n..
Bass Drum 1 (36)      RF | n..ga..g n..ga..g
Pedal Hi-Hat (44)     LF | ..n...n. ..n...n.
""", bpm=96, simplified=True,
    layers=[("Kick", [36]), ("+ Hi-hat foot", [44]), ("+ Side stick", [37]), ("+ Ride", [51])], tries=[
    TryThis("Even kick", "Beat 1 and beat 2 the same: hear how the strong second beat drives the bar.",
            rows={36: ("RF", "n..gn..g n..gn..g")}),
    TryThis("Hi-hat foot off", "Take the left foot away: the kick alone carries the bottom.", rows={44: ("LF", "")}),
], summary="The bossa nova's feet, faster, with the second beat of each bar the strong one.")

_g("latin-songo", "Songo", """
steps=8 bpm=180-220
Cowbell (56)          RH | n...n... n...n...
Acoustic Snare (38)   LH | ..a..n.a .na..n.a
Bass Drum 1 (36)      RF | ...n..n. ...n..n.
Pedal Hi-Hat (44)     LF | n...n... n...n...
""", bpm=200, layers=[("Bell", [56]), ("+ Kick", [36]), ("+ Left hand", [38]), ("+ Hi-hat foot", [44])], tries=[
    TryThis("Upbeat foot", "The hi-hat foot moves to the off-beats.", rows={44: ("LF", "..n...n. ..n...n.")}),
    TryThis("Around the kit", "The same left-hand notes spread over side stick, snare and two toms.",
            rows={38: ("LH", ".....n.. .n...n.."), 37: ("LH", "..n..... ..n....."), 48: ("LH", ".......n ........"),
                  47: ("LH", "........ .......n")}),
], summary="Bell on the main beats, the kick off beat 1, and left-hand accents running against it.")

_g("latin-clave-groove", "Son clave groove", f"""
steps=8 bpm=160-220
Closed Hi-Hat (42)    RH | n.n.n.n. n.n.n.n.
Side Stick (37)       LH | {SON}
Bass Drum 1 (36)      RF | ...n..n. ...n..n.
""", bpm=180, layers=[("Clave", [37]), ("+ Kick", [36]), ("+ Hi-hat", [42])], tries=[
    TryThis("Rumba clave", "Swap the son clave for the rumba clave.", rows={37: ("LH", RUMBA)}),
    TryThis("2-3", "Start the clave from its other side.", rows={37: ("LH", SON_23)}),
    TryThis("Bombo only", "Keep only the kick on the \"&\" of 2.", rows={36: ("RF", "...n.... ...n....")}),
], summary="The son clave on the side stick, over quarter notes on the hi-hat and the bass tumbao in the kick.")

_g("latin-cha-cha", "Cha-cha-chá", """
steps=16 bpm=90-110
Cowbell (56)          RH | n... n... n... n...
Side Stick (37)       LH | .... n... .... ....
Hi-Mid Tom (48)       LH | .... .... .... n.n.
Bass Drum 1 (36)      RF | n... .... n... ....
Pedal Hi-Hat (44)     LF | .... n... .... n...
Long Guiro (74)       XP | n... .... n... ....
Short Guiro (73)      XP | .... n.n. .... n.n.
""", bpm=100, layers=[("Bell", [56]), ("+ Kick", [36]), ("+ Conga part", [37, 48]), ("+ Hi-hat foot", [44]),
                      ("+ Güiro", [73, 74])], tries=[
    TryThis("Without the güiro", "Take the scraper away: it starts to sound like a rock beat with a bell.",
            rows={73: ("XP", ""), 74: ("XP", "")}),
    TryThis("Bell on the ride", "The quarter notes on the ride bell instead of the cowbell.",
            rows={56: ("RH", ""), 53: ("RH", "n... n... n... n...")}),
    TryThis("Congas", "The left-hand part on the congas it copies.",
            rows={37: ("LH", ""), 48: ("LH", ""), 62: ("LH", ".... n... .... ...."), 64: ("LH", ".... .... .... n.n.")}),
], summary="Even quarter notes on the bell, the conga's slap and two open tones, and the güiro.")

_g("latin-left-foot-clave", "Cáscara with the clave in the left foot", f"""
steps=8 bpm=160-210
Ride Cymbal 1 (51)    RH | n.nn.n.n n.n.nn.n
Side Stick (37)       LH | ......n. ......n.
Bass Drum 1 (36)      RF | ...n.... ...n....
Claves (75)           LF | {SON}
""", bpm=180, layers=[("Cáscara", [51]), ("+ Clave", [75]), ("+ Kick", [36]), ("+ Left hand", [37])], tries=[
    TryThis("Clave in the hand", "The clave moves to the side stick and the foot rests: the easier way round.",
            rows={75: ("LF", ""), 37: ("LH", SON)}),
    TryThis("Shell sound", "The cáscara on the timbale's shell, where it comes from.",
            rows={51: ("RH", ""), 65: ("RH", "n.nn.n.n n.n.nn.n")}),
], summary="The cáscara on the ride, the clave played by the left foot, the kick on the bombo.")

_g("latin-six-eight-bell", "The 6/8 bell", """
steps=12 bpm=90-120
Ride Bell (53)        RH | n.n .nn .n. n.n
Pedal Hi-Hat (44)     LF | n.. n.. n.. n..
""", bpm=104, simplified=True, layers=[("Bell", [53]), ("+ Hi-hat foot", [44])], tries=[
    TryThis("Fill out the kit", "One way to add the rest of the kit: side stick, two toms, a kick under the bell.",
            rows={37: ("LH", "... n.. ... ..."), 47: ("LH", "... ... ... .nn"), 36: ("RF", "... ..n ... ..n")}),
    TryThis("Son clave in 12", "Leave out the bell's sixth and twelfth steps: the son clave in triplets.",
            rows={53: ("RH", "n.n .n. .n. n..")}),
], summary="Seven strokes over four beats of three: the bell pattern under Afro-Cuban music in 12/8.")

_g("latin-fill-samba", "Samba fill: sixteenths grouped 3+3+2", """
steps=8 beats=2 bpm=80-104
Crash Cymbal 1 (49)   RH  | ........ | ........ | ........ | ........ | a.......
Ride Cymbal 1 (51)    RH  | n.nnn.nn | n.nnn.nn | n.nnn.nn | ........ | ..nnn.nn
Side Stick (37)       LH  | n..n..n. | ..n..n.. | n..n..n. | ........ | n..n..n.
Acoustic Snare (38)   R/L | ........ | ........ | ........ | annannan | ........
Bass Drum 1 (36)      RF  | n..ga..g | n..ga..g | n..ga..g | n..ga..g | a..ga..g
Pedal Hi-Hat (44)     LF  | ..n...n. | ..n...n. | ..n...n. | ..n...n. | ..n...n.
""", bpm=96, simplified=True, summary="Three bars of samba, then a bar of snare sixteenths accented 3+3+2 over the "
   "running feet, landing on the crash.")

LATIN = add_sheet(Sheet(
    "latin", "Latin", 90, "#E54666",
    "The clave, bossa nova, samba, songo and cha-cha-chá on the kit.",
    intro=["Latin grooves on the kit are one drummer's version of a whole percussion section. The drummer takes a "
           "part from each player: the bell or the shell from the timbales, the clave, the conga's tones, the bass "
           "drum's figure. Most of them are organised around the clave, a five-stroke pattern over two bars that "
           "the whole band feels.",
           "These grids are written as the charts write them: two bars of eighth notes for one clave, so the tempos "
           "are about twice the numbers on the sixteenth-note pages. Play softly; the Jazz kit suits bossa nova."],
    where=["These grooves are kit versions of music first played by several percussionists, each with one part, "
           "organised around a five-stroke timeline, the clave. Brazilian drummers moved samba onto the kit: "
           "\"samba on the cymbal\" is said to have started when a snare head broke on a job in 1949. In Havana from "
           "1970 the drummer of one band shaped songo, playing timbales and bell parts at once."],
    drummers=[("Tito Puente", "timbales brought to the front and played standing"),
              ("Giovanni Hidalgo", "snare-drum rudiments on the congas"),
              ("Sheila E.", "timbales, cowbells and hand percussion alongside the kit")],
    pages=[
        Page("clave", "", "The clave", "Five strokes over two bars: the timeline the band lines up with.",
             body=["Son clave is three strokes, then two: 1, the \"&\" of 2 and 4, then 2 and 3. Rumba clave moves "
                   "the third stroke one step later, which makes the three side lean forward.",
                   "Started from its second bar it is 2-3 clave. The song decides the direction, and it does not "
                   "change halfway through a phrase."],
             listen=["Three strokes, then two.", "Try this, Rumba clave: only the third stroke moves."],
             examples=[Example("Son clave, 3-2", "latin-son-clave"), Example("Rumba clave, 3-2", "latin-rumba-clave")],
             research=["The son and rumba clave positions, and 3-2 and 2-3 as the same cycle entered at different "
                       "points, agree across an encyclopedia's text grids and two published lesson scores."],
             note=CHART),
        Page("bossa-nova", "", "Bossa nova", "Soft eighths, the bossa clave on the side stick, a quiet kick.",
             body=["The side stick plays the son clave with its fourth stroke one step later. The kick plays 1 and "
                   "the \"&\" of 2 in every bar, heel down and soft, under the bass rather than on top of it.",
                   "Everything is quiet: light eighths on the hi-hat, no backbeat at all."],
             listen=["The side stick's pattern over two bars.", "Try this, Son clave: hear the one stroke that differs."],
             examples=[Example("Bossa nova", "latin-bossa-nova")],
             research=["A published lesson gives all three parts count for count: cross-stick on 1, the \"&\" of 2 "
                       "and 4, then 2 and the \"&\" of 3; bass drum on 1, the \"&\" of 2, 3 and the \"&\" of 4.",
                       "A rhythm library gives roughly 100 to 160 bpm with the quarter note clicked."],
             note=CHART),
        Page("samba", "", "Samba", "The bossa nova's feet, faster, with the second beat strong.",
             body=["Samba is felt in two. The kick plays each beat and the sixteenth before the next, and the second "
                   "beat is the strong one: on the street it is the lowest surdo's note. The hi-hat foot ticks on "
                   "each \"&\" between the kicks.",
                   "The left hand here borrows the bossa figure as a starting point; samba players vary it far more."],
             listen=["The kick leaning on beat 2.", "The hi-hat foot between the kicks."],
             examples=[Example("Samba", "latin-samba")],
             research=["A Brazilian drumset method gives the bass drum on each beat and the sixteenth before the "
                       "next, and calls the second beat, the low surdo's, \"the strongest part of the samba rhythm\"."],
             note="Written as samba charts write it: two bars of 2/4 in sixteenths. The ride figure is simplified."),
        Page("songo", "", "Songo", "Bell on the main beats, kick off beat 1, the left hand against it.",
             body=["Songo was made for the drum set from the start. The right hand keeps the main beats on a bell, "
                   "the kick plays the bass tumbao (the \"&\" of 2 and beat 4), and the left hand's accents run "
                   "against it. Nothing lands on beat 1 but the bell and the hi-hat foot.",
                   "Once it sits, spread the left hand around the kit."],
             listen=["The empty downbeat in the kick.", "Try this, Around the kit: the same notes on four sounds."],
             examples=[Example("Songo", "latin-songo")],
             research=["A drumset method's songo lesson, counted from its score: bell on the half-note beats, bass "
                       "drum on the \"&\" of 2 and on 4, left-hand accents against the tumbao, and the hi-hat foot "
                       "on the beats or the off-beats."],
             note=CHART),
        Page("clave-groove", "", "Clave on the kit", "The son clave on the side stick, the tumbao in the kick.",
             body=["A first Cuban groove: the left hand plays the clave on the side stick, the kick plays the bass "
                   "tumbao on the \"&\" of 2 and on 4, and the right hand keeps quarter notes. Keep the kick off "
                   "beat 1 and let the clave lead."],
             listen=["The clave on the rim.", "Try this, Rumba clave: the three side leans forward."],
             examples=[Example("Son clave groove", "latin-clave-groove")],
             note=CHART + " The clave row is the standard one; the hi-hat and kick around it are a common "
                  "arrangement."),
        Page("cha-cha", "", "Cha-cha-chá", "Even quarter notes on the bell, the conga part, and the güiro.",
             body=["The right hand plays the timbale player's bell, four even beats. The left hand copies the conga: "
                   "a slap on 2 on the side stick and two open tones on 4 and its \"&\" on a tom. The güiro plays "
                   "long on 1 and 3 with two short strokes after.",
                   "This one is written as one bar of 4/4. Keep it unhurried: people dance to it."],
             listen=["The güiro's long-short-short.", "Try this, Without the güiro: suddenly a rock beat."],
             examples=[Example("Cha-cha-chá", "latin-cha-cha")],
             research=["A percussion ensemble method gives quarter = 90 to 110; the timbales stay on the small bell, "
                       "and the bongo player switches to güiro.",
                       "A jazz education guide gives the bell in straight quarter notes and the güiro as a quarter "
                       "note and two eighths."],
             note="The kick on 1 and 3 and the hi-hat foot on 2 and 4 are common practice. The güiro is another "
                  "player."),
        Page("left-foot-clave", "", "Cáscara and left-foot clave", "The shell pattern in the right hand, the clave "
             "in the left foot.",
             body=["The cáscara is the timbale player's pattern on the drum's shell; on the kit it goes on the ride. "
                   "With both hands busy, the clave moves to the left foot on a pedal block, and the kick plays only "
                   "the bombo note, the \"&\" of 2.",
                   "The hard part is the foot: start with Try this, Clave in the hand, then move it down."],
             listen=["The clave under the ride.", "The single kick on the \"&\" of 2."],
             examples=[Example("Cáscara with the clave in the left foot", "latin-left-foot-clave")],
             research=["A college lesson gives the basic cáscara against the clave stroke for stroke.",
                       "A drum magazine lesson moves the clave to the left foot when the hands are busy, and names "
                       "the hard part: keeping the hi-hat closed with the toes."],
             note=CHART + " The left hand's side stick is one option."),
        Page("six-eight-bell", "", "The 6/8 bell", "Seven strokes over four beats of three: the 12/8 bell pattern.",
             body=["Under Afro-Cuban music in 12/8 runs a bell pattern of seven strokes: the son clave in triplets "
                   "plus two more. On the kit it goes on the ride bell, with the hi-hat foot marking the four beats "
                   "the bell is counted against.",
                   "Count four beats of three, not twelve: the bell sits across them."],
             listen=["The bell against the four steady foot beats.", "Try this, Son clave in 12: the clave inside it."],
             examples=[Example("The 6/8 bell", "latin-six-eight-bell")],
             research=["The bell's seven strokes are the standard pattern in two encyclopedia articles, which cite "
                       "the ethnomusicologists who named it."],
             note="Tempo in dotted quarter notes. Only the bell and the beat are sourced; the kit around them is "
                  "simplified."),
        Page("fill", "", "Fill: sixteenths grouped 3+3+2", "Snare sixteenths accented 3+3+2 over the running feet.",
             body=["After three bars of samba the hands go to the snare for a bar of sixteenths, accented in groups "
                   "of three, three and two. The feet never stop: in Latin styles the kick and the hi-hat foot keep "
                   "the time through the fill.",
                   "The crash and kick land on the next downbeat, and the ride picks up after them."],
             listen=["The accents falling 3+3+2.", "The feet running under the fill."],
             kind="fills", examples=[Example("Samba fill: sixteenths grouped 3+3+2", "latin-fill-samba")],
             note="Written as two bars of 2/4 per samba cycle, as charts write samba."),
    ],
))
