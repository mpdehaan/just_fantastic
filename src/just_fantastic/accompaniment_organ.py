# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The organ accompaniment study sheet: organ techniques on a C chord (and the
chord or two a technique needs to move to), drawn like accompaniment.pdf,
with the pedals as a third part and the swell pedal as a line over the bars.

    python -m just_fantastic.study accompaniment-organ --output output/study/accompaniment_organ.pdf

Page 1 lists the techniques; page 2 is about the instrument itself (two
manuals and pedals, no sustain, the swell pedal, drawbars, the rotating
speaker); then a page per technique. accompaniment_organ_examples/ holds
each as MIDI and WAV, on the General MIDI drawbar or church organ.
"""

from __future__ import annotations

from reportlab.lib import colors

from just_fantastic.accompaniment import (
    HAND_BAND, HAND_INK, MARGIN, PAGE_W, SWELL, Hit, Sheet, Style, _wrap, chord, each_bar, n,
)
from just_fantastic.outputs.palette import INK, MUTED
from just_fantastic.outputs.pdf import draw_page_header, page_count_label

DRAWBAR = 16  # General MIDI sounds
PERCUSSIVE = 17
ROCK = 18
CHURCH = 19

C, F_C, C_HI = chord("E4", "G4", "C5"), chord("F4", "A4", "C5"), chord("C4", "E4", "G4")

# a white-key sweep up to C5, an eighth before bar 2
_GLISS = ["C4", "D4", "E4", "F4", "G4", "A4", "B4"]

STYLES: list[Style] = [
    Style(
        "Pad with Swells", "A held chord, the common tone kept, swelling into the change.",
        "A close chord in the middle register held through each chord, the notes the two chords share "
        "kept down and the rest moved to the nearest key, while the swell (volume) pedal rises into "
        "each change. The organ never fades on its own, so the foot shapes every chord.",
        "Gospel and soul backing, rock ballads, arena rock and british invasion organ parts.",
        ["Going [C] to [F] the [C] stays down: [E] moves up to [F] and [G] up to [A]. Don't restrike the [C].",
         "Push the swell pedal through each bar and ease off on the new chord, as the green line shows.",
         "The pedals play the roots, [C] then [F], legato: one foot lets go as the other lands."],
        [Hit("R", 0, 8, chord("C4")), Hit("R", 0, 4, chord("E4", "G4")), Hit("R", 4, 4, chord("F4", "A4")),
         Hit("P", 0, 4, chord("C2")), Hit("P", 4, 4, chord("F2"))],
        chords=[(0, "C"), (4, "F")], swell=[(0, 0.3), (3.5, 0.85), (4, 0.4), (7.5, 0.9), (8, 0.4)],
        bpm=72, program=DRAWBAR),
    Style(
        "Church Organ", "A four-voice chorale over a pedal point.",
        "The pedals hold the key's root (a pedal point) while the hands play four-part harmony "
        "above it: each voice holds a note the next chord shares and otherwise steps to the nearest "
        "note. Here [C], [F] over [C], [G7] over [C], and home to [C], a half note each.",
        "Hymns, chorales and anthems, gospel ballad introductions, endings of all kinds.",
        ["Play the voices as four singers: the top ([G] [A] [G]) and the middle ([E] [F] [F] [E]) barely move.",
         "Tied notes stay down: the left hand's [C] holds through the first two chords, the [F] through the middle two.",
         "The [B] in [G7] rises to [C] and the [F] falls to [E]: the two notes that pull the music home."],
        [Hit("R", 0, 2, chord("G4")), Hit("R", 2, 2, chord("A4")), Hit("R", 4, 4, chord("G4")),
         Hit("R", 0, 2, chord("E4")), Hit("R", 2, 4, chord("F4")), Hit("R", 6, 2, chord("E4")),
         Hit("L", 0, 4, chord("C4")), Hit("L", 4, 2, chord("B3")), Hit("L", 6, 2, chord("C4")),
         Hit("P", 0, 8, chord("C2"))],
        chords=[(0, "C"), (2, "F/C"), (4, "G7/C"), (6, "C")], bpm=60, program=CHURCH,
        say=[(0, "hold what's shared ..."), (4, "... step to the rest")]),
    Style(
        "Organ Bass", "The left hand walks the bass legato; a foot taps the root.",
        "In an organ combo with no bass player the left hand plays the bass line, smooth and connected, "
        "while the pedals tap the root on beats 1 and 3 for the thump a plucked bass would give. "
        "The right hand comps on top.",
        "Organ trios and soul jazz, jump blues and organ-led rhythm and blues bands.",
        ["The walk is the walking bass from accompaniment.pdf, an octave up: [C] [D] [E] [G], [A] [G] [E] [D].",
         "Keep the left hand legato, each key down until the next one sounds: that's what makes it a bass.",
         "The pedal taps are short; the right hand plays [C7] on 1 and the \"& of 2\"."],
        [Hit("L", b, 1, (p,)) for b, p in enumerate(chord("C3", "D3", "E3", "G3", "A3", "G3", "E3", "D3"))]
        + each_bar("P", [(0, 0.5, chord("C2")), (2, 0.5, chord("C2"))])
        + each_bar("R", [(0, 1.5, chord("E4", "G4", "Bb4")), (1.5, 0.5, chord("E4", "G4", "Bb4"))]),
        chord="C7", bpm=116, program=DRAWBAR, say=[(0, "tap + walk"), (2, "tap"), (4, "tap"), (6, "tap")]),
    Style(
        "Neighbor-Chord Vamp", "Over a held [C], the chord above rocks up to [F] and back.",
        "Over an unmoving root the upper chord [C]-[E]-[G] rises to [C]-[F]-[A] ([F] over [C]) and comes back, "
        "on 1, the \"& of 2\" and 4. Only two fingers move: [E] up to [F], [G] up to [A], while the top [C] stays.",
        "Gospel, soul, rock and roll and boogie rock organ and piano, country, arena rock.",
        ["The thumb's [C5] stays down the whole time; the other two fingers step up and back.",
         "The pedals and left hand hold [C] under it all, so the [F] chord sounds like a lift, not a change.",
         "Grow it: once every two bars, then every bar, then twice a bar."],
        each_bar("R", [(0, 1.5, C), (1.5, 1.5, F_C), (3, 1, C)])
        + [Hit("L", 0, 8, chord("C3", "G3")), Hit("P", 0, 8, chord("C2"))],
        chords=[(0, "C"), (1.5, "F/C"), (3, "C"), (4, "C"), (5.5, "F/C"), (7, "C")], bpm=92, program=DRAWBAR,
        say=[(0, "home"), (1.5, "up"), (3, "home"), (4, "home"), (5.5, "up"), (7, "home")]),
    Style(
        "Gospel Talk-Back and Walk-Up", "Answer the singer with V–I; walk up into the next chord.",
        "Two gospel organ moves. The talk-back: after the singer's line, the organ answers with "
        "the V chord then the I ([G], then [C]). The walk-up: the bass climbs [C], [D], [E] and lands on [F], "
        "the last step a half step, with the chords following it up.",
        "Gospel and soul, and the big finales of rock ballads.",
        ["Bar 1: hold [C] while the singer sings, then reply [G] – [C] on beats 3 and 4, short and clear.",
         "Bar 2: the left hand climbs [C] [D] [E] [F], one a beat, the right hand [C] – [Dm] – [C] – [F] above it.",
         "The [E] to [F] at the top of the walk is a half step: lean into it."],
        [Hit("R", 0, 2, C), Hit("R", 2, 1, chord("D4", "G4", "B4")), Hit("R", 3, 1, C),
         Hit("L", 0, 4, chord("C3")),
         Hit("R", 4, 1, C), Hit("R", 5, 1, chord("F4", "A4", "D5")), Hit("R", 6, 1, C), Hit("R", 7, 1, F_C)]
        + [Hit("L", 4 + i, 1, (p,)) for i, p in enumerate(chord("C3", "D3", "E3", "F3"))],
        chords=[(0, "C"), (2, "G"), (3, "C"), (4, "C"), (5, "Dm"), (6, "C/E"), (7, "F")], bpm=80, program=DRAWBAR,
        say=[(0, "(the singer's line)"), (2, "talk"), (3, "back"), (4, "walk"), (5, "up"), (6, "...")]),
    Style(
        "Held High Note", "One high note held through every chord change.",
        "The key's root (or 5th) two octaves above middle C, held through a whole verse while the "
        "chords change underneath. The organ can hold it forever without fading, and against each "
        "new chord it takes on a new color.",
        "Soul, rock and reggae organ parts, and big chorus builds with the rotating speaker going fast.",
        ["The right hand's little finger holds that high [C]; the rest of the hand (or the left) plays the chords.",
         "[C] sits in every chord here as the root, the 5th or the 4th above: listen to it change color.",
         "On a build, switch the rotating speaker to fast as you reach the held note."],
        [Hit("R", 0, 8, chord("C6")),
         Hit("L", 0, 2, C_HI), Hit("L", 2, 2, chord("C4", "F4", "A4")), Hit("L", 4, 2, chord("B3", "D4", "G4")),
         Hit("L", 6, 2, C_HI),
         Hit("P", 0, 2, chord("C2")), Hit("P", 2, 2, chord("F2")), Hit("P", 4, 2, chord("G2")),
         Hit("P", 6, 2, chord("C2"))],
        chords=[(0, "C"), (2, "F"), (4, "G"), (6, "C")], bpm=84, program=DRAWBAR),
    Style(
        "Percussive Comp", "Short, clicking stabs on the offbeats.",
        "Short chords with a sharp click at the start (the organ's percussion setting, or simply very "
        "short notes) on the offbeats: the \"& of 2\" and \"& of 4\", or every \"&\". It drives the "
        "rhythm the way a rhythm guitar does.",
        "Soul jazz, sixties garage and beat groups, ska.",
        ["Bar 1 plays the \"& of 2\" and the \"& of 4\"; bar 2 every \"&\".",
         "Bounce off the keys: on an organ the note stops the moment you let go.",
         "The left hand keeps the beat with a short [C] on 1 and 3."],
        each_bar("L", [(0, 0.5, chord("C3")), (2, 0.5, chord("C3"))])
        + [Hit("R", b, 0.25, C) for b in (1.5, 3.5, 4.5, 5.5, 6.5, 7.5)],
        bpm=112, program=PERCUSSIVE,
        say=[(1.5, "&"), (3.5, "&"), (4.5, "&"), (5.5, "&"), (6.5, "&"), (7.5, "&")]),
    Style(
        "Percussive Stab", "Two notes, the 3rd and the b7, slid from a half step below.",
        "A detached two-note tritone, the 3rd and the flat 7th of a dominant chord ([E] and [Bb] for [C7]), "
        "around middle C, slid into from a half step below ([Eb] and [A]) as a fast grace. Played on "
        "2 and 4 like a backbeat, or on the \"ands\".",
        "Soul and instrumental soul, soul jazz, british invasion rhythm and blues.",
        ["The grace notes are almost no time at all: crush [A]-[Eb] into [Bb]-[E] with the same two fingers.",
         "The two notes are what make it [C7]: the bass's [C] fills in the rest.",
         "Bar 2 moves the first stab to the \"& of 2\": the same sound, pushed."],
        [Hit("R", s - 0.125, 0.125, chord("A3", "Eb4")) for s in (1, 3, 5.5, 7)]
        + [Hit("R", s, 0.5, chord("Bb3", "E4")) for s in (1, 3, 5.5, 7)]
        + each_bar("P", [(0, 1, chord("C2")), (2, 1, chord("C2"))]),
        chord="C7", bpm=104, program=PERCUSSIVE, say=[(1, "slide"), (3, "slide"), (5.5, "slide"), (7, "slide")]),
    Style(
        "Reggae Bubble", "A soft chord on each beat, a short one an octave up on each offbeat.",
        "The organ's job in reggae: the left hand plays a low, short, quiet chord on every beat, and "
        "the right hand the same chord an octave higher, short, on every offbeat, locked with the "
        "guitar's skank. The shuffle form adds a third touch on the \"a\" (the last sixteenth of the "
        "beat), as in bar 2.",
        "Reggae, rocksteady, dub. The organ skank is the right hand alone on 2 and 4.",
        ["The left hand is barely there; the right hand's offbeats are what you hear.",
         "Keep both very short and exactly even: the bubble is a clock.",
         "Bar 2 adds the \"a\": \"1 & a 2 & a\", lightly swung."],
        [Hit("L", b, 0.3, chord("C3", "G3")) for b in range(8)]
        + [Hit("R", b + 0.5, 0.2, C_HI) for b in range(4)]
        + [Hit("R", b + o, 0.18, C_HI) for b in range(4, 8) for o in (0.5, 0.75)],
        bpm=74, program=DRAWBAR, say=[(0.5, "&"), (1.5, "&"), (2.5, "&"), (3.5, "&"), (4.5, "& a"),
                                       (5.5, "& a"), (6.5, "& a"), (7.5, "& a")]),
    Style(
        "Reed-Tone Eighths", "Straight, detached chords in eighths, then a one-finger riff.",
        "The sixties combo organ: a thin, reedy sound playing detached middle-register chords in "
        "straight eighths, or a simple one-finger riff doubling the guitar.",
        "Garage rock, british invasion, punk and new wave.",
        ["Bar 1: eight short [C] chords, all the same length, no accents.",
         "Bar 2: a one-finger riff ([C] [C] [Bb] [C], [G] [G] [Bb] [C]), the kind a guitar would double.",
         "Use a thin, bright sound with vibrato; on a drawbar organ pull out the higher bars."],
        [Hit("R", b / 2, 0.35, C_HI) for b in range(8)]
        + [Hit("R", 4 + i / 2, 0.4, (p,)) for i, p in enumerate(chord("C5", "C5", "Bb4", "C5",
                                                                         "G4", "G4", "Bb4", "C5"))],
        bpm=132, program=ROCK),
    Style(
        "Glissando and Palm Smear", "A sweep up the white keys into a chord; a quick smear into another.",
        "Two organ gestures. The glissando: a sweep up the white keys from an octave below, an eighth "
        "before the downbeat, landing on the chord. The palm smear: a short slide across three or "
        "four keys just before a chord, like a grace note.",
        "Rock and roll, soul, gospel, hard and arena rock: section starts and big entrances.",
        ["The glissando: turn the hand over and slide the back of the nails up the white keys from [C4].",
         "Land on [C5]-[E5]-[G5] exactly on bar 2's downbeat; the sweep starts on the \"& of 4\".",
         "The smear before beat 3 of bar 2 is quicker, three keys ([D] [E] [F]) into the chord."],
        [Hit("R", 0, 3.5, C_HI)]
        + [Hit("R", 3.5 + i / 14, 1 / 14, (n(x),)) for i, x in enumerate(_GLISS)]
        + [Hit("R", 4, 2, chord("C5", "E5", "G5"))]
        + [Hit("R", 5.82 + i * 0.06, 0.06, (n(x),)) for i, x in enumerate(["D4", "E4", "F4"])]
        + [Hit("R", 6, 2, chord("G4", "C5", "E5")), Hit("P", 0, 8, chord("C2"))],
        bpm=96, program=DRAWBAR, say=[(3.5, "sweep"), (4, "land"), (5.8, "smear")]),
    Style(
        "Trills and Crushed Notes", "A shake between [G] and [A]; [=Eb] struck with [=E] and let go.",
        "Blues and gospel ornaments. The trill: the top finger shakes fast between the 5th and the "
        "6th ([G] and [A]) over a held chord. The crushed note: the flat 3rd ([=Eb]) struck together with "
        "the 3rd ([=E]) and let go at once, so only a smear of blue is left.",
        "Blues, gospel and soul organ, and blues piano too.",
        ["Bar 1: hold [C] and [E] with the thumb and second finger; the fourth and fifth shake [G]-[A].",
         "Bar 2: strike [=Eb] and [=E] together with one finger (or two), let the [=Eb] go straight away.",
         "Keep the trill even and light: a shimmer, not a tune."],
        [Hit("R", 0, 4, chord("C4", "E4"))]
        + [Hit("R", i / 4, 0.25, (n("G4") if i % 2 == 0 else n("A4"),)) for i in range(16)]
        + [Hit("R", s, 0.125, chord("Eb4")) for s in (4, 6)]
        + [Hit("R", s, 1.5, chord("E4", "G4", "C5")) for s in (4, 6)]
        + [Hit("P", 0, 8, chord("C2"))],
        bpm=72, program=DRAWBAR, say=[(0, "shake ..."), (4, "crush"), (6, "crush")]),
]


# ---------------------------------------------------------------- the instrument page

DRAWBAR_FEET = ["16'", "5 1/3'", "8'", "4'", "2 2/3'", "2'", "1 3/5'", "1 1/3'", "1'"]
DRAWBAR_COLORS = ["#7a4a2a", "#7a4a2a", "#f2f2f2", "#f2f2f2", "#222222", "#f2f2f2", "#222222", "#222222", "#f2f2f2"]
REGISTRATIONS = [("888000000", "The classic: the first three bars out. Gospel, rock, jazz."),
                 ("838000000", "Lighter, for jazz comping and soft parts."),
                 ("008000000", "Just the 8': a soft, round flute for ballad pads."),
                 ("888888888", "Everything out: full organ for the loudest moments.")]


def draw_drawbars(c, x: float, top: float, setting: str, bar_w: float = 13, full_h: float = 66) -> float:
    """Nine drawbars pulled out to ``setting`` (0 in, 8 all the way out).
    Returns the width used."""
    for i, (digit, color, feet) in enumerate(zip(setting, DRAWBAR_COLORS, DRAWBAR_FEET)):
        bx = x + i * (bar_w + 3)
        c.setStrokeColor(colors.HexColor("#cfcfcf"))
        c.setLineWidth(0.5)
        c.setDash(1, 2)
        c.line(bx + bar_w / 2, top, bx + bar_w / 2, top - full_h)
        c.setDash()
        h = 6 + (full_h - 6) * int(digit) / 8
        c.setFillColor(colors.HexColor(color))
        c.setStrokeColor(INK)
        c.roundRect(bx, top - h, bar_w, h, 2, stroke=1, fill=1)
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 8)
        c.drawCentredString(bx + bar_w / 2, top - full_h - 10, digit)
        c.setFont("Helvetica", 5)
        c.setFillColor(MUTED)
        c.drawCentredString(bx + bar_w / 2, top + 3, feet)
    return 9 * (bar_w + 3)


# the words on the instrument page (also served to the app)
ORGAN_LEFT = [
    ("Three parts, not two",
     "A full organ has two keyboards (manuals) and a pedalboard. The upper manual usually takes the "
     "tune or the right-hand chords, the lower the left hand, and the feet the bass. On a single "
     "keyboard the left hand plays the bass instead. In these pages pedal notes are in their own "
     "purple lanes."),
    ("No sustain, no fading",
     "A note sounds exactly as long as the key is down and never fades. So the hands play legato, "
     "each key held until the next sounds, and keep down any note two chords share. Lift early and "
     "there's a hole; a piano's sustain pedal won't cover it."),
    ("Touch doesn't change the volume",
     "Pressing harder isn't louder. The swell (expression) pedal under the right foot is the volume: "
     "chords swell into changes and drop under the singer. The green line on some pages shows it."),
    ("Finger substitution",
     "To keep a held note down while the hand moves on, swap fingers on the key without lifting it: "
     "put the new finger on beside the old one, then slide the old one off. It's how organists play "
     "smooth chords and lines."),
    ("Heel and toe",
     "The feet play the pedals with toe and heel, both feet, mostly without looking: the left foot "
     "for the lower notes, the right for the higher. Start with roots on 1, then roots and 5ths."),
]
ORGAN_DRAWBARS = ("A drawbar organ builds its sound from nine pipes' worth of pitches for every key, from an "
                  "octave below (16') to three octaves above (1'). Each bar is pulled out from 0 (silent) to "
                  "8 (loudest); settings are written as nine digits. Pulling out more upper bars while a "
                  "chord sounds brightens it into a new section.")
ORGAN_SPEAKER = ("The organ's speaker cabinet spins its horn slow (a gentle sway) or fast (a shimmering "
                 "tremolo). Slow for verses and pads; switch to fast for the bar before a chorus, a held "
                 "high note or the peak of a solo, then back. The change takes a second or two to speed up, "
                 "and that rise is the lift.")



def instrument_page(c, page: int, total: int) -> None:
    y = draw_page_header(c, "The Organ", page_count_label("Organ", page, total))
    c.setFont("Helvetica-Bold", 22)
    c.setFillColor(INK)
    c.drawString(MARGIN, y - 8, "How the organ is different")
    col_w = (PAGE_W - 2 * MARGIN - 30) / 2
    left = ORGAN_LEFT
    ty = y - 34
    for title, text in left:
        c.setFont("Helvetica-Bold", 10.5)
        c.setFillColor(INK)
        c.drawString(MARGIN, ty, title)
        ty = _wrap(c, text, MARGIN, ty - 14, col_w, size=9) - 10
    # the hands and pedals key
    for hand in ("R", "L", "P"):
        c.setFillColor(HAND_BAND[hand])
        c.setStrokeColor(HAND_INK[hand])
        c.rect(MARGIN, ty - 1, 16, 9, stroke=1, fill=1)
        c.setFillColor(HAND_INK[hand])
        c.setFont("Helvetica-Bold", 8)
        c.drawString(MARGIN + 20, ty, {"R": "right hand: upper manual", "L": "left hand: lower manual",
                                       "P": "pedals: the feet, the bass"}[hand])
        ty -= 14
    c.setFillColor(SWELL)
    c.rect(MARGIN, ty - 1, 16, 9, stroke=0, fill=1)
    c.drawString(MARGIN + 20, ty, "the swell pedal: the volume")

    # right column: drawbars and the rotating speaker
    rx = MARGIN + col_w + 30
    ry = y - 34
    c.setFont("Helvetica-Bold", 10.5)
    c.setFillColor(INK)
    c.drawString(rx, ry, "Drawbars: the sound")
    ry = _wrap(c, ORGAN_DRAWBARS, rx, ry - 14, col_w, size=9) - 18
    for setting, text in REGISTRATIONS:
        w = draw_drawbars(c, rx, ry, setting, bar_w=9, full_h=40)
        c.setFont("Helvetica-Bold", 9)
        c.setFillColor(INK)
        c.drawString(rx + w + 10, ry - 12, f"{setting[:2]} {setting[2:6]} {setting[6:]}")
        _wrap(c, text, rx + w + 10, ry - 25, col_w - w - 10, size=8, color=MUTED)
        ry -= 66
    c.setFont("Helvetica-Bold", 10.5)
    c.setFillColor(INK)
    c.drawString(rx, ry - 2, "The rotating speaker")
    _wrap(c, ORGAN_SPEAKER, rx, ry - 16, col_w, size=9)


SHEET = Sheet("Organ Accompaniment", "Organ", "Organ techniques, on one chord",
              "Twelve ways organists accompany, each on [C] (moving to the chord or two the technique "
              "needs). Page 2 explains what makes the organ different: pedals, no sustain, the swell "
              "pedal, drawbars and the rotating speaker.",
              STYLES, "accompaniment_organ_examples", extra_pages=[instrument_page])

