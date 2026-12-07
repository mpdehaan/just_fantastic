# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drum Styles: R&B and Soul. Grooves from notes/drumming/styles-more.md (17A-17E),
with the settings and labels of verify-soul-funk-gospel.md (items 1, 3, 6, 11, 12, 14
and 16) and verify-grooves-2.md (items 8, 9, 11 and 12): the gospel shout and the
gospel fill from those files too. The history blurb from history.md; drummers from the
verify files' safe-to-publish lists. Generic teaching patterns, not transcriptions.
"""

from __future__ import annotations

from just_fantastic.drum_styles import Example, Page, Sheet, add_sheet
from just_fantastic.drums import TryThis, groove, register


def _g(*args, **kw):
    g = groove(*args, **kw)
    register(g)
    return g


_g("soul-sixties", "Sixties soul with tambourine", """
steps=16 bpm=95-130
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... .... n.n. ..n.
Tambourine (54)       XP | n.n. a.n. n.n. a.n.
""", bpm=108, kit="Room", layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Hi-hat", [42]), ("+ Tambourine", [54])],
    tries=[
    TryThis("A hair late", "The snare 10 ms behind the beat, as on some records of the style.", offsets={38: 10}),
    TryThis("Quarter-note hats", "The hi-hat on the beats only: even less to play.",
            rows={42: ("RH", "n... n... n... n...")}),
    TryThis("Tambourine on 2 and 4", "The tambourine on the backbeat only.", rows={54: ("XP", ".... a... .... a...")}),
], summary="A plain, solid backbeat with a tambourine in eighths doing the moving.")

_g("soul-ballad-12-8", "Slow 12/8 soul ballad", """
steps=12 bpm=50-72
Ride Cymbal 1 (51)    RH | ngn ngn ngn ngn
Acoustic Snare (38)   LH | ... a.. ... a..
Bass Drum 1 (36)      RF | n.. ..n n.. .n.
""", bpm=60, kit="Room", layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Ride", [51])], tries=[
    TryThis("Verse", "Closed hi-hat for the ride and a side stick for the snare: the quiet verse.",
            rows={51: ("RH", ""), 42: ("RH", "ngn ngn ngn ngn"), 38: ("LH", ""), 37: ("LH", "... n.. ... n..")}),
    TryThis("Triplet pickup", "Two snares at the end of the bar lead into the next one.",
            rows={38: ("LH", "... a.. ... ann"), 36: ("RF", "n.. ..n n.. ...")}),
], summary="Each beat split in three, the middle note softest, and a full backbeat on 2 and 4.")

_g("soul-new-jack-swing", "New jack swing", """
steps=16 bpm=100-115
Closed Hi-Hat (42)    R/L | ngng ngng ngng ngn.
Acoustic Snare (38)   LH  | .... a... .... a..g
Bass Drum 1 (36)      RF  | a..n ..n. ..n. .n..
repeat: 38 16 x2
""", bpm=108, swing=62, kit="808/909", simplified=True,
    layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Hi-hat", [42])], tries=[
    TryThis("Straighten it", "Swing at 50%: plain late-1980s dance pop.", swing=50),
    TryThis("Clap", "Layer a clap on the backbeat.", rows={39: ("--", ".... a... .... a...")}),
], summary="A drum machine playing hard-swung sixteenths, with a loud, bright snare.")

_g("soul-neo-soul", "Neo-soul", """
steps=16 bpm=70-92
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... a... .g.. a...
Bass Drum 1 (36)      RF | n... ..nn .... .n..
""", bpm=84, swing=58, offsets={36: 20}, kit="Room",
    layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Hi-hat", [42])], tries=[
    TryThis("Quantise", "Kick back on the grid and no swing: tidy and lifeless.", swing=50, offsets={36: 0}),
    TryThis("More drunk", "The kick 60 ms behind the hats: the layers pulled far apart.", offsets={36: 60}),
    TryThis("Early snare", "The kick on the grid and the snare 14 ms early instead.", offsets={36: 0, 38: -14}),
], summary="Loose swing, and the kick dragging behind a backbeat that stays put.")

_g("soul-hat-rolls", "Modern R&B with hat rolls", """
steps=16 bpm=110-140
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.nn
Hand Clap (39)        LH | .... .... a... ....
Bass Drum 1 (36)      RF | a... ..n. .n.. ....
repeat: 42 11 x2, 42 15 x3
""", bpm=124, kit="808/909", simplified=True, layers=[("Kick", [36]), ("+ Clap", [39]), ("+ Hi-hat", [42])], tries=[
    TryThis("No rolls", "Every hat a single note: the plain half-time beat.", rows={42: ("RH", "n.n. n.n. n.n. n.nn")}),
    TryThis("Snap", "A side stick instead of the clap, for a quieter verse.",
            rows={39: ("LH", ""), 37: ("LH", ".... .... a... ....")}),
], summary="Half-time on a fast grid, with quick rolls on the hi-hat.")

_g("soul-gospel-shout", "Gospel shout", """
steps=16 bpm=100-130
Ride Cymbal 1 (51)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | ..a. ..a. ..a. ..a.
Bass Drum 1 (36)      RF | n... n... n... n...
Hand Clap (39)        XP | ..a. ..a. ..a. ..a.
""", bpm=120, simplified=True, layers=[("Kick", [36]), ("+ Snare", [38]), ("+ Claps", [39]), ("+ Ride", [51])],
    tries=[
    TryThis("Tambourine too", "A tambourine with the claps on every upbeat.", rows={54: ("XP", "..a. ..a. ..a. ..a.")}),
    TryThis("Faster", "Push the tempo to 150.", bpm=150),
], summary="Bass drum on every beat, snare and claps on every upbeat, fast.")

_g("soul-fill-gospel", "Hands, then feet", """
steps=24 bpm=60-70
Crash Cymbal 1 (49)   RH  | ...... ...... ...... ...... | ...... ...... ...... ...... | a..... ...... ...... ......
Closed Hi-Hat (42)    RH  | n..n.. n..n.. n..n.. n..n.. | n..n.. n..n.. ...... ...... | ...n.. n..n.. n..n.. n..n..
Acoustic Snare (38)   LH  | ...... a..... ...... a..... | ...... a..... ...... ...... | ...... a..... ...... a.....
Acoustic Snare (38)   R/L | ...... ...... ...... ...... | ...... ...... nnnn.. ...... | ...... ...... ...... ......
Low Floor Tom (41)    R/L | ...... ...... ...... ...... | ...... ...... ...... nnnn.. | ...... ...... ...... ......
Bass Drum 1 (36)      RF  | n..... ...... n..... ...... | n..... ...... ....nn ....nn | a..... ...... n..... ......
""", bpm=64, simplified=True, summary="A bar of groove, then sextuplets: four on the snare and two on the bass drum, "
   "four on the floor tom and two more, then the crash.")

SOUL = add_sheet(Sheet(
    "soul", "R&B and Soul", 50, "#AB4ABA",
    "The backbeat played wide and plain, then swung by machines and dragged by hand.",
    intro=["Soul drumming is the backbeat played wide and plain, with a tambourine for motion and almost no fills. "
           "R&B since then has gone two ways: drum machines with hard swing and quick hi-hat rolls, and live "
           "drummers copying the loose, unquantised feel of programmed beats.",
           "Several of these grooves depend on timing more than notes: listen for what sits early or late, and use "
           "Try this to put it back on the grid."],
    where=["Soul drumming is the backbeat played wide and plain: in Memphis the house drummer was called \"the Human "
           "Timekeeper\", and the band waited for him to settle on the beat. In the late 1980s the drum machine "
           "brought swing back, in a style whose swung rhythm is credited to one producer; in the late 1990s a "
           "Detroit producer programmed his sampler with the timing correction switched off, and live drummers "
           "learned to play that way."],
    drummers=[("Al Jackson Jr.", "\"The Human Timekeeper\": deceptively simple, few fills, few crashes"),
              ("Roger Hawkins", "core of the Muscle Shoals rhythm section, on dozens of 1960s and 1970s hits"),
              ("Benny Benjamin", "the Detroit label's essential drummer"),
              ("J Dilla", "a deliberate time-feel made on a drum machine: straight hats, an early snare"),
              ("Questlove", "tried to reproduce that feel on a kit")],
    pages=[
        Page("sixties-soul", "", "Sixties soul", "A plain, solid backbeat; the tambourine does the moving.",
             body=["Hi-hat eighths, a loud snare on 2 and 4, a kick that pushes into beat 4, and a tambourine player in "
                   "eighths, loud on the backbeat. No fills inside the groove.",
                   "Heard in Southern soul of the mid to late 1960s and in retro-soul since. Try the snare a hair "
                   "late: bandmates of the Memphis house drummer describe his backbeat that way."],
             listen=["How little the drummer plays.", "Try this, A hair late: the backbeat settles back."],
             examples=[Example("Sixties soul", "soul-sixties")],
             research=["Carter and von Appen (2024-25) measured seven records by the Memphis house drummer: on two, "
                       "beat 2 sat about 10 ms late; on the other five there was no consistent delay."],
             drummers=[("Al Jackson Jr.", "a backbeat his bandmates describe as a hair late, most often on beat 2")]),
        Page("ballad-12-8", "", "Slow 12/8 ballad", "Three to a beat, the middle note softest, a full backbeat.",
             body=["Each beat splits into three; the cymbal leans on the first of each three and drops the middle one "
                   "so the line rocks instead of ticking. The backbeat on 2 and 4 is full, with a long reverb.",
                   "Heard in soul and gospel ballads of the 1960s, and in the slow songs of blues and soul bands "
                   "since. Start the verse on hi-hat and side stick."],
             listen=["The rocking ride: loud, soft, medium.", "Try this, Triplet pickup: two snares into the next bar."],
             examples=[Example("Slow 12/8 ballad", "soul-ballad-12-8")],
             research=["A published lesson on the slow triplet frame: backbeat on 2 and 4, a kick that often supports "
                       "1 and 3, often around 40 to 70 bpm."],
             drummers=[("Roger Hawkins", "core of the Muscle Shoals rhythm section")]),
        Page("new-jack-swing", "", "New jack swing", "A drum machine playing hard-swung sixteenths.",
             body=["Machine-made: hard drum-machine sounds with every sixteenth swung heavily, but the machine's "
                   "timing is exact; the feel is a shuffle played by a sequencer. The snare is loud, bright and short, "
                   "often with a clap; a quick double leads into the next bar.",
                   "Heard in R&B, pop and hip-hop crossover of about 1987 to 1993."],
             listen=["The swung hi-hat sixteenths.", "Try this, Straighten it: the swing goes and the style with it."],
             examples=[Example("New jack swing", "soul-new-jack-swing")],
             research=["An encyclopedia article on the style (citing Britannica and Burnim and Maultsby): drum machines "
                       "and samplers give it \"distinctive, syncopated, swung rhythms\", the snare \"especially "
                       "prominent\"."],
             note="Generic: the swing (60-66%) and the tempo are this page's choice, not a source's."),
        Page("neo-soul", "", "Neo-soul", "Loose swing, with the kick dragging behind a steady backbeat.",
             body=["The hats play even eighths and the snare stays where it is; the kick sits about 20 ms late, and the "
                   "kick's sixteenths swing. Straight and swung, early and late at once: the \"drunk\" feel. Swing "
                   "alone can't do it; it takes a timing offset on one row.",
                   "Heard in neo-soul from the late 1990s and 2000s, and the jazz, hip-hop and gospel drumming that "
                   "grew from it."],
             listen=["The kick landing just after the hats.", "Try this, Quantise: everything back on the grid."],
             examples=[Example("Neo-soul (kick 20 ms late)", "soul-neo-soul")],
             research=["Carter and von Appen (2024-25): on two neo-soul tracks at 80 bpm the snare sat 11 to 23 ms ahead "
                       "of the bass drum's downbeats, and 14 ms ahead, exactly every time, on a programmed hip-hop "
                       "track.",
                       "Danielsen (2023): in neo-soul the layers are pulled 50 to 80 ms apart, and up to 100."],
             drummers=[("J Dilla", "a deliberate time-feel made on a drum machine: straight hats, an early snare"),
                       ("Questlove", "tried to reproduce that feel on a kit")],
             note="The swing amount and which layer moves are a judgment; the distances are measured."),
        Page("hat-rolls", "", "Modern R&B with hat rolls", "Half-time on a fast grid, with quick rolls on the hi-hat.",
             body=["Written at 110-140 and felt at half that: one clap on beat 3. Two hi-hat cells roll, a double on the "
                   "\"&\" of 3 and a triple near the end of the bar. Use few rolls, and move them every other bar.",
                   "Trap-style rolls in an R&B setting, heard from the mid-2010s on. Keep it rigid on the grid."],
             listen=["The two quick rolls in the hi-hat.", "Try this, No rolls: the plain half-time beat."],
             examples=[Example("Modern R&B with hat rolls", "soul-hat-rolls")],
             research=["Sgrulloni, Trap Style Drumming (2018): the style is typically half-time, anywhere from 95 to "
                       "190 bpm, with \"twitchy\" clusters of double- and triple-timed hi-hats."],
             note="The rolls are a machine's: no drummer plays the triple at this speed."),
        Page("gospel-shout", "", "Gospel shout", "Bass drum on the beat, snare and claps on every upbeat, fast.",
             body=["The fast section of a church service: the bass drum marks every beat, the snare and the "
                   "congregation's claps answer on every upbeat, and the organ and bass run underneath.",
                   "It is the same skeleton as the punk beat; the difference is the ride, the claps and the tempo. "
                   "Push it to 150 and beyond."],
             listen=["Snare and claps together between the beats.", "Try this, Faster."],
             examples=[Example("Gospel shout", "soul-gospel-shout")],
             research=["An encyclopedia article and a published lesson (2022): shout music is played at fast "
                       "tempos, with snare hits and hand claps on the upbeat of each beat."],
             note="The ride and bass-drum parts and the tempo are generic."),
        Page("fill", "", "Fill: gospel hands and feet", "Sextuplets shared between the hands and the bass drum.",
             body=["Soul barely fills; gospel drumming is known for its fills. Gospel chops are fast fills shared "
                   "between hands and feet, often in sextuplets, that grew out of church drumming and spread through "
                   "drum videos from the mid-2000s.",
                   "Here each beat splits into six: four snare strokes then two kicks, four floor-tom strokes then two "
                   "kicks, and the crash."],
             listen=["The bass drum as an equal voice inside the fill.", "The crash and kick together on the 1."],
             kind="fills", examples=[Example("Hands, then feet", "soul-fill-gospel")],
             research=["A drum magazine (2015) and a music magazine (2018): a style from Black church drumming, "
                       "known for aggressive fills shared between hands and feet; a published lesson (2022): gospel sixteenths are often "
                       "played as sextuplets."]),
    ],
))
