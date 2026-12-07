# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drum Styles: Pop. Grooves from notes/drumming/styles.md (1B) and styles-more.md
(15A-15C, and 15B's tom fill); the history blurb from history.md; drummers from the
verify files' safe-to-publish lists. Generic teaching patterns, not transcriptions.
"""

from __future__ import annotations

from just_fantastic.drum_styles import Example, Page, Sheet, add_sheet
from just_fantastic.drums import TryThis, groove, register

LAYERS = [("Kick", [36]), ("+ Snare", [38]), ("+ Hi-hat", [42, 46])]


def _g(*args, **kw):
    g = groove(*args, **kw)
    register(g)
    return g


_g("pop-four-floor", "Four on the floor, one open hat", """
steps=16 bpm=95-125
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n...
Open Hi-Hat (46)      RH | .... .... .... ..n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... n... n... n...
""", bpm=112, kit="Room", layers=LAYERS, tries=[
    TryThis("Open every \"&\"", "Open the hat on every off-beat: the disco version.",
            rows={42: ("RH", "n... n... n... n..."), 46: ("RH", "..n. ..n. ..n. ..n.")}),
    TryThis("Kick on 1 and 3", "Take the kick off 2 and 4: a plain pop backbeat.",
            rows={36: ("RF", "n... .... n... ....")}),
], summary="The kick on every beat, eighth-note hats, and one open hat at the end of the bar.")

_g("pop-half-time-claps", "Half-time with claps", """
steps=16 bpm=120-140
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.nn
Hand Clap (39)        LH | .... .... a... ....
Bass Drum 1 (36)      RF | a... ..n. .... .n..
""", bpm=128, kit="Electronic", layers=[("Kick", [36]), ("+ Clap", [39]), ("+ Hi-hat", [42])], tries=[
    TryThis("Double time", "Claps on 2 and 4: the same grid suddenly twice as fast.",
            rows={39: ("LH", ".... a... .... a...")}),
    TryThis("Snare instead", "An acoustic snare where the clap was.",
            rows={39: ("LH", ""), 38: ("LH", ".... .... a... ....")}),
], summary="A fast grid felt at half speed: one wide clap on beat 3, and space before the next bar.")

_g("pop-big-snare", "The eighties big-snare beat", """
steps=16 bpm=100-125
Closed Hi-Hat (42)    RH | a.n. a.n. a.n. a.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | a..n .... a... ....
""", bpm=112, kit="Power", layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Hi-hat", [42])], tries=[
    TryThis("Claps", "Layer hand claps on the backbeat, another player or a machine.",
            rows={39: ("XP", ".... a... .... a...")}),
    TryThis("Even hats", "Every hi-hat at one level, the way a machine plays them.",
            rows={42: ("RH", "n.n. n.n. n.n. n.n.")}),
], summary="A plain beat on purpose: the style is the snare's sound, big and suddenly cut off.")

_g("pop-side-stick-verse", "Side-stick ballad verse", """
steps=16 bpm=60-80
Closed Hi-Hat (42)    RH | ngng ngng ngng ngng
Side Stick (37)       LH | .... n... .... n...
Bass Drum 1 (36)      RF | n... ..n. ..n. ....
""", bpm=70, layers=[("Kick", [36]), ("+ Side stick", [37]), ("+ Hi-hat", [42])], tries=[
    TryThis("Chorus", "The side stick becomes a full, loud snare.",
            rows={37: ("LH", ""), 38: ("LH", ".... a... .... a...")}),
    TryThis("Eighth hats", "Take out the soft sixteenths: a plainer verse.", rows={42: ("RH", "n.n. n.n. n.n. n.n.")}),
], summary="Slow sixteenths on the hi-hat, barely there between the eighths, and a side stick for the backbeat.")

_g("pop-fill-toms", "One beat of toms", """
steps=16 bpm=100-125
Crash Cymbal 1 (49)   RH  | .... .... .... .... | .... .... .... .... | a... .... .... ....
Closed Hi-Hat (42)    RH  | a.n. a.n. a.n. a.n. | a.n. a.n. a.n. .... | .... a.n. a.n. a.n.
Acoustic Snare (38)   LH  | .... a... .... a... | .... a... .... .... | .... a... .... a...
Hi-Mid Tom (48)       R/L | .... .... .... .... | .... .... .... aa.. | .... .... .... ....
Low Floor Tom (41)    R/L | .... .... .... .... | .... .... .... ..aa | .... .... .... ....
Bass Drum 1 (36)      RF  | a..n .... a... .... | a..n .... a... .... | a..n .... a... ....
""", bpm=112, kit="Power", summary="Two bars of the big-snare beat with beat 4 of the second given to the toms, "
   "landing on the crash.")

POP = add_sheet(Sheet(
    "pop", "Pop", 30, "#D6409F",
    "Simple parts and big sounds: in pop the drum sound changes more than the beat.",
    intro=["Pop drum parts are plain on purpose: four on the floor, a backbeat, a half-time chorus, a quiet "
           "side-stick verse. What changes from decade to decade is the sound: the room, the snare, a drum machine "
           "or claps in place of a drummer.",
           "Change the kit as you listen: the Power kit for the eighties, the Electronic kit for the 2010s, the "
           "Standard or Room kit for a ballad."],
    where=["Pop drumming changes when the recording changes. In 1962-63 a beat group's whole kit went to tape "
           "through two microphones in mono; by 1966 an engineer was stuffing a sweater into the bass drum and "
           "putting microphones close to each drum. Around 1979-80 a London studio found the gated-reverb snare by "
           "accident through the desk's talkback microphone, and in 1980 the first drum machine with sampled drums "
           "went on sale."],
    drummers=[("Phil Collins", "the gated drum sound, found by accident in a session")],
    pages=[
        Page("four-on-the-floor", "", "Four on the floor", "The kick on every beat, with one open hat to lift the bar.",
             body=["The kick plays every beat, the snare 2 and 4, the hi-hat eighths. One open hat on the last \"&\" "
                   "lifts the end of the bar; the next closed hat (the foot coming down) cuts it short.",
                   "Heard in pop and dance-pop from the late 1970s to today."],
             listen=["The open hat just before the next bar.", "Try this, Open every \"&\": the disco beat."],
             examples=[Example("Four on the floor, one open hat", "pop-four-floor")],
             note="A generic teaching pattern, as all the grooves in these sheets are."),
        Page("half-time-claps", "", "Half-time with claps", "A fast grid felt slow: one clap on beat 3.",
             body=["The grid runs at 120-140, but the one backbeat on beat 3 makes it feel half that. Beat 4 is "
                   "nearly empty: the space before the next bar is what makes it feel slow and wide.",
                   "Producers layer two or three claps a few milliseconds apart, or a clap and a snare, so the one "
                   "backbeat sounds wide. Heard in pop and electropop from the 2010s on."],
             listen=["One clap in the bar.", "The quick extra hat at the very end of the bar."],
             examples=[Example("Half-time with claps", "pop-half-time-claps")],
             note="The clap layering is common production practice."),
        Page("big-snare", "", "The eighties big-snare beat", "A plain beat with a huge, suddenly cut-off snare.",
             body=["The pattern is an ordinary rock beat; the sound is the style. The snare is loud and long, then "
                   "cut off sharply: gated reverb. On a General MIDI synth the Power kit comes closest; switch to "
                   "the Standard kit and hear the decade leave.",
                   "The hi-hats are machine-even, with accents only on the beats. Heard in pop, rock and power "
                   "ballads from about 1980 to 1990."],
             listen=["The snare's size, and how suddenly it stops.", "Try this, Even hats: a machine's hi-hat."],
             examples=[Example("The eighties big-snare beat", "pop-big-snare")],
             research=["Gated reverb was found at a London studio around 1979-80 while recording a drummer through "
                       "the desk's talkback microphone, then used heavily through the 1980s; credit is shared "
                       "between an engineer, a producer and two artists (a recording magazine and an encyclopedia "
                       "article; the sources differ on the date)."],
             drummers=[("Phil Collins", "the gated drum sound, found by accident in a session")]),
        Page("side-stick-verse", "", "Side-stick ballad verse", "Soft sixteenth hats and a side stick on 2 and 4.",
             body=["The sixteenth hats are nearly silent between the eighths: felt as motion, not heard as notes. "
                   "The side stick stays at a normal level; hit it harder and it turns into a rimshot.",
                   "Heard in pop and soft-rock ballad verses from the 1970s to today. For the chorus, the side stick "
                   "becomes the snare."],
             listen=["The whispering hi-hat notes between the eighths.", "Try this, Chorus: the same beat opens up."],
             examples=[Example("Side-stick ballad verse", "pop-side-stick-verse")],
             note="A generic teaching pattern; the side stick for a softer backbeat is standard practice."),
        Page("fill", "", "Fill: one beat of toms", "Four loud sixteenths on two toms, then the crash.",
             body=["Pop fills are short: here the big-snare beat, then on beat 4 of the second bar two sixteenths on "
                   "the high tom and two on the floor tom, all loud, and the crash with the kick on the next 1. The "
                   "hi-hat and the backbeat on 4 drop out so both hands can play the toms.",
                   "One beat is the everyday fill, from verse into chorus."],
             listen=["The backbeat on 4 replaced by the toms.", "The crash and kick together on the 1."],
             kind="fills", examples=[Example("One beat of toms", "pop-fill-toms")]),
    ],
))
