# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Drum Styles: Afrobeat. Grooves from notes/drumming/styles.md section 11 (11B,
and a fill rebuilt on it) and the suggested version in
verify-latin-afro-reggae.md; 11A is left out, as that file and
verify-grooves-2.md advise. No step-level source was found for any Afrobeat
groove, so every one is marked simplified. The history blurb from history.md.
No drummer line: the style's founding drummer is not on the safe-to-publish
lists. Generic teaching patterns, not transcriptions.
"""

from __future__ import annotations

from just_fantastic.drum_styles import Example, Page, Sheet, add_sheet
from just_fantastic.drums import TryThis, groove, register

HATS = "n.nn n.nn n.nn n.nn"
SNARE = "..g. n... ..g. n..g"
KICK = "n... .g.. n.n. .g.."


def _g(*args, **kw):
    g = groove(*args, **kw)
    register(g)
    return g


_g("afrobeat-groove", "Afrobeat groove", f"""
steps=16 bpm=95-120
Closed Hi-Hat (42)    RH | {HATS}
Acoustic Snare (38)   LH | {SNARE}
Bass Drum 1 (36)      RF | {KICK}
""", bpm=108, kit="Jazz", swing=54, simplified=True,
    layers=[("Hi-hat", [42]), ("+ Kick", [36]), ("+ Snare", [38])], tries=[
    TryThis("Let the hat breathe", "Open the hi-hat briefly on the last \"&\" instead of keeping it shut.",
            rows={42: ("RH", "n.nn n.nn n.nn n..."), 46: ("RH", ".... .... .... ..n.")}),
    TryThis("Shaker", "Add another player on cabasa, every sixteenth.", rows={69: ("XP", "nnnn nnnn nnnn nnnn")}),
    TryThis("Straight", "Take the light swing out.", swing=50),
], summary="A busy hi-hat leading, a soft snare talking around the beat, the kick leaning on 1 and 3.")

_g("afrobeat-kick", "Kick leaning on 1 and 3", """
steps=16 bpm=95-120
Closed Hi-Hat (42)    RH | n.n. n.n. n.n. n.n.
Acoustic Snare (38)   LH | .... n... .... n...
Bass Drum 1 (36)      RF | a... .g.. a... .g..
""", bpm=104, kit="Jazz", swing=54, simplified=True,
    layers=[("Kick", [36]), ("+ Hi-hat", [42]), ("+ Snare", [38])], tries=[
    TryThis("Soft kicks off", "Only 1 and 3: hear how the soft kicks open the space around 2 and 4.",
            rows={36: ("RF", "a... .... a... ....")}),
    TryThis("Busier hats", "The hi-hat adds the last sixteenth of each beat.", rows={42: ("RH", HATS)}),
], summary="Eighths on the hi-hat, a light snare on 2 and 4, and a kick that slopes the bar towards 1 and 3.")

_g("afrobeat-fill", "Short snare and tom answer", f"""
steps=16 bpm=95-120
Closed Hi-Hat (42)    RH | {HATS} | n.nn n.nn n.nn .... | {HATS}
Acoustic Snare (38)   LH | {SNARE} | ..g. n... ..g. .... | {SNARE}
Acoustic Snare (38)   RH | .... .... .... .... | .... .... .... n... | .... .... .... ....
Hi-Mid Tom (48)       LH | .... .... .... .... | .... .... .... .n.. | .... .... .... ....
Low-Mid Tom (47)      RH | .... .... .... .... | .... .... .... ..n. | .... .... .... ....
Low Floor Tom (41)    LH | .... .... .... .... | .... .... .... ...n | .... .... .... ....
Bass Drum 1 (36)      RF | {KICK} | {KICK} | {KICK}
""", bpm=108, kit="Jazz", swing=54, simplified=True,
    summary="A bar of groove, then one beat from the snare down the toms, and straight back into the groove.")

AFROBEAT = add_sheet(Sheet(
    "afrobeat", "Afrobeat", 150, "#EC9455",
    "A leading hi-hat, a talking snare and a kick that leans on 1 and 3, played softly for a long time.",
    intro=["In Afrobeat the hi-hat leads. The bass drum plays syncopated figures, often in double strokes, and the "
           "snare talks around the beat instead of hammering 2 and 4. The sources agree on these traits, not on one "
           "pattern, so the grooves here are built from them and marked simplified.",
           "Play quietly, with a light sixteenth swing, and change one small thing every bar or two: the grooves run "
           "for many minutes. Afrobeats, the pop style of the 2010s, is a different rhythm."],
    where=["Afrobeat's drumming is one man's synthesis: a Lagos drummer, from 1964, fused jazz, highlife, soul and "
           "Yoruba rhythm, with a jazz drummer as his model. His bandleader said that without him \"there would be "
           "no Afrobeat\". The hi-hat, not the snare, is the foundation, played with ideas taken from the jazz ride "
           "cymbal."],
    research=["Writing on the style's founding drummer describes the hi-hat as the foundation, adapted from jazz "
              "ride ideas and not kept closed, and a dry snare over a bass drum \"often kicked in double strokes\"; "
              "he called his touch \"a caress rather than a beating\"."],
    pages=[
        Page("groove", "", "Afrobeat groove", "A busy hi-hat, a soft talking snare, the kick leaning on 1 and 3.",
             body=["The hi-hat plays a busy figure and carries the groove. The snare plays one firm note on 2 and 4 "
                   "with ghosts around it, and the kick plays 1 and 3 with soft notes just after 2 and 4.",
                   "Use normal and ghost notes far more than accents, and open the hi-hat now and then."],
             listen=["The hi-hat in front of everything.", "The soft kicks just after 2 and 4."],
             examples=[Example("Afrobeat groove", "afrobeat-groove")],
             note="Simplified: no published score was found. Swing about 54% is this page's choice."),
        Page("kick", "", "Kick leaning on 1 and 3", "The bar slopes towards 1 and 3 and opens around "
             "the backbeat.",
             body=["A plainer version built on one description: the kick accents 1 and 3 and adds a softer kick "
                   "just after 2 and 4. That slopes the bar towards 1 and 3 and leaves room around the backbeat.",
                   "Keep the snare at normal or lower; it never cracks."],
             listen=["The accented kicks on 1 and 3.", "Try this, Soft kicks off: the space they fill."],
             examples=[Example("Kick leaning on 1 and 3", "afrobeat-kick")],
             research=["A former drummer of an Afrobeat revival band describes the kick accenting beats 1 and 3, "
                       "with a slightly softer kick just after 2 and 4."],
             note="Simplified: the kick follows that description; the hi-hat and snare are this page's choice."),
        Page("fill", "", "Fill: a short answer", "One beat on the snare and toms, and back into the groove.",
             body=["Afrobeat fills are short and conversational: they answer the horns and rarely stop the groove. "
                   "Here the last beat of a bar goes once round the snare and toms, the kick carries on, and the "
                   "groove comes straight back without a crash."],
             listen=["The hi-hat dropping out for one beat only.", "No crash: the groove just carries on."],
             kind="fills", examples=[Example("Short snare and tom answer", "afrobeat-fill")],
             note="Simplified, like the grooves."),
    ],
))
