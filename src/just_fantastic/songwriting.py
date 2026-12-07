# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The Songwriting study sheet: the shapes of songs, the parts of a song, what a
hook is, five hook labs and a chorus workshop. One page per topic, the same
pages in the app and in songwriting.pdf.

    python -m just_fantastic.study songwriting --output output/study/songwriting.pdf

Every "From the research" line states a finding its source was checked for;
the examples are public-domain tunes (The Public Domain Song Anthology, CC0) or
short tunes made up for these pages. The labs' music is songwriting_labs.py.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.utils import simpleSplit

from just_fantastic import songwriting_labs as labs
from just_fantastic.outputs.palette import CHROMATIC, DEGREE_COLORS, INK, LIGHT_TEXT_ON, MUTED, tint
from just_fantastic.outputs.pdf import HEADER_MARGIN, NumberedCanvas, draw_page_header, page_count_label
from just_fantastic.songwriting_tunes import TUNES

PAGE_W, PAGE_H = landscape(letter)
MARGIN = HEADER_MARGIN
LABEL = "Songwriting"

# one color per kind of section, on the strips (the screen uses the same)
SECTION_COLORS = {
    "verse": "#3E63DD", "strophe": "#3E63DD", "a": "#3E63DD", "line": "#0090FF",
    "chorus": "#E5484D", "refrain": "#E2B203", "prechorus": "#F76B15", "bridge": "#8E4EC6", "b": "#8E4EC6",
    "intro": "#30A46C", "outro": "#6B6B6B", "break": "#12A594", "answer": "#F5D90A", "tag": "#AD7F58",
}
SECTION_DARK_TEXT = {"refrain", "answer"}

CHAPTERS = [
    ("shapes", "Song shapes", "The usual orders of sections, each with a tune to hear."),
    ("parts", "Parts of a song", "What a verse, chorus, pre-chorus or bridge is for, and how songs start and end."),
    ("hooks", "Hooks", "The part you can't forget: melody, title, riff or rhythm."),
    ("labs", "Hook labs", "Five ways writers build a hook. Build one yourself."),
    ("workshop", "Chorus workshop", "Write a verse and a chorus, arrange them, and hear the difference."),
]


@dataclass
class Page:
    id: str
    chapter: str
    title: str
    summary: str
    body: list[str] = field(default_factory=list)
    listen: list[str] = field(default_factory=list)
    research: list[str] = field(default_factory=list)
    kinds: list[tuple[str, str]] = field(default_factory=list)  # named kinds: (name, what it is)
    demos: list[tuple[str, str]] = field(default_factory=list)  # (demo id, label)
    strip: str = ""  # the demo whose sections the strip shows
    tune: str = ""  # the example's name and date, under the strip
    kind: str = "notes"  # notes, decades, table, lab-motif ... workshop
    note: str = ""  # small print


# ---------------------------------------------------------------- the made-up song

# A short song in C made up for these pages (verse, pre-chorus, chorus, bridge),
# four bars each: the verse low and busy on the home chord, the pre-chorus
# climbing to G, the chorus higher with longer notes (a a' a b), the bridge
# starting away from home and stopping on 2 over G.
SONG = {
    "verse": ([(0, .5, 64), (.5, .5, 64), (1, .5, 64), (1.5, .5, 62), (2, 1, 60), (3, .5, 62), (3.5, .5, 64),
               (4, .5, 64), (4.5, .5, 64), (5, .5, 67), (5.5, .5, 64), (6, 1.5, 62), (7.5, .5, 60),
               (8, .5, 64), (8.5, .5, 64), (9, .5, 64), (9.5, .5, 62), (10, 1, 60), (11, .5, 62), (11.5, .5, 64),
               (12, .5, 65), (12.5, .5, 64), (13, .5, 62), (13.5, .5, 60), (14, 2, 57)],
              [(0, "C"), (4, "Am"), (8, "C"), (12, "Am")]),
    "prechorus": ([(0, 1, 65), (1, 1, 65), (2, 1, 67), (3, 1, 69), (4, 1, 67), (5, 1, 67), (6, 2, 71),
                   (8, 1, 69), (9, 1, 69), (10, 1, 71), (11, 1, 72), (12, 1, 71), (13, 1, 74), (14, 2, 74)],
                  [(0, "F"), (4, "G"), (8, "F"), (12, "G")]),
    "chorus": ([(0, 1, 76), (1, 1, 74), (2, 2, 72), (4, 1, 76), (5, 1, 74), (6, 2, 71),
                (8, 1, 76), (9, 1, 74), (10, 2, 72), (12, 1, 72), (13, 1, 71), (14, 2, 72)],
               [(0, "C"), (4, "G"), (8, "Am"), (12, "F"), (14, "C")]),
    "bridge": ([(0, 1, 69), (1, 1, 72), (2, 2, 71), (4, 1, 69), (5, 1, 65), (6, 2, 67),
                (8, 1, 65), (9, 1, 69), (10, 2, 72), (12, 2, 71), (14, 2, 74)],
               [(0, "Am"), (4, "F"), (8, "Dm"), (12, "G")]),
    "solo": ([(0, .5, 72), (.5, .5, 75), (1, .5, 76), (1.5, .5, 79), (2, 1, 76), (3, 1, 72),
              (4, .5, 69), (4.5, .5, 72), (5, 1, 76), (6, .5, 74), (6.5, .5, 72), (7, 1, 69),
              (8, .5, 72), (8.5, .5, 75), (9, .5, 76), (9.5, .5, 79), (10, 1, 81), (11, 1, 79),
              (12, .5, 76), (12.5, .5, 74), (13, .5, 72), (13.5, .5, 69), (14, 2, 72)],
             [(0, "C"), (4, "Am"), (8, "C"), (12, "Am")]),
    "riff": ([(0, .5, 60), (.5, .5, 63), (1, .5, 65), (1.5, .5, 63), (2, 1, 60), (3, .5, 58), (3.5, .5, 55),
              (4, .5, 60), (4.5, .5, 63), (5, .5, 65), (5.5, .5, 67), (6, 1, 65), (7, .5, 63), (7.5, .5, 60)],
             [(0, "C7")]),
}
SONG_BPM = 100
TITLES = {"verse": "Verse", "prechorus": "Pre-chorus", "chorus": "Chorus", "bridge": "Bridge", "solo": "Solo",
          "riff": "Riff"}

# chord symbols the made-up song and the labs use -> (root pitch class, intervals)
_ROOTS = {"C": 0, "Db": 1, "D": 2, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "Ab": 8, "A": 9, "Bb": 10, "B": 11}
_KINDS = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10), "dim": (0, 3, 6), "m7": (0, 3, 7, 10)}


def chord_notes(symbol: str) -> tuple[list[int], list[int]]:
    """A chord symbol's pitches (root in C3..B3) and root-third-fifth pitch classes."""
    root = symbol[:2] if len(symbol) > 1 and symbol[1] in "#b" else symbol[:1]
    rest = symbol[len(root):].split("/")[0]
    ints = _KINDS.get(rest, (0, 4, 7))
    pc = _ROOTS[root]
    return [48 + pc + i for i in ints], [(pc + i) % 12 for i in ints[:3]]


# ---------------------------------------------------------------- demos: what the play buttons play

def _tune(key: str, start: float = 0, end: float | None = None):
    beats, _, melody, chords = TUNES[key]
    end = end if end is not None else max(t + d for t, d, _ in melody)
    mel = [(t - start, d, p) for t, d, p in melody if start <= t < end]
    ch = [(t - start, min(d, end - t), name, list(pitches), list(triad)) for t, d, name, pitches, triad in chords
          if start <= t < end]
    return beats, mel, ch, end - start


def _song_part(name: str, velocity_from: int = 92, velocity_to: int | None = None):
    melody, marks = SONG[name]
    length = 8 if name == "riff" else 16
    ch = []
    for i, (t, sym) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else length
        pitches, triad = chord_notes(sym)
        ch.append((t, end - t, sym, pitches, triad))
    return 4, [(t, d, p) for t, d, p in melody], ch, length


@dataclass
class Demo:
    title: str
    bpm: int
    beats_per_bar: float
    melody: list = field(default_factory=list)  # (t, d, pitch, velocity)
    chords: list = field(default_factory=list)  # (t, d, symbol, pitches, triad, velocity)
    sections: list = field(default_factory=list)  # (label, kind, start, end)
    mode: str = "major"
    tune: str = ""

    def add(self, part, label: str, kind: str, melody: bool = True, chords: bool = True, fade=None,
            label_kind=None, section: bool = True):
        beats, mel, ch, length = part
        t0 = self.length()
        for t, d, p in (mel if melody else []):
            v = 92 if fade is None else int(fade[0] + (fade[1] - fade[0]) * (t / max(length, 1)))
            self.melody.append((t0 + t, d, p, v))
        for t, d, sym, pitches, triad in (ch if chords else []):
            v = 64 if fade is None else int((fade[0] + (fade[1] - fade[0]) * (t / max(length, 1))) * 0.7)
            self.chords.append((t0 + t, d, sym, pitches, triad, v))
        if section:
            self.sections.append((label, kind, t0, t0 + length))
        self._end = t0 + length
        return self

    def length(self) -> float:
        return getattr(self, "_end", 0.0)


def _blocks(demo: Demo, blocks) -> Demo:
    demo.sections = [(label, kind, a, b) for label, kind, a, b in blocks]
    return demo


def demo(demo_id: str) -> Demo:
    """A demo by id: a public-domain tune, or parts of the made-up song."""
    v, p, c, b, solo, riff = (_song_part(n) for n in ("verse", "prechorus", "chorus", "bridge", "solo", "riff"))
    if demo_id == "old-smoky":
        d = Demo("On Top of Old Smoky", 132, 3, tune="On Top of Old Smoky (Appalachian folk song), two stanzas")
        return (d.add(_tune("old-smoky", 0, 48), "Stanza 1: On top of old Smoky…", "strophe")
                .add(_tune("old-smoky", 48, 96), "Stanza 2: Now, courtin's a pleasure…", "strophe"))
    if demo_id == "johnny":
        d = Demo("When Johnny Comes Marching Home", 132, 3, mode="minor",
                 tune="When Johnny Comes Marching Home (1863), one verse")
        d.add(_tune("johnny"), "", "")
        return _blocks(d, [("When Johnny comes marching home again", "refrain", 2.5, 8.5),
                           ("Hurrah! Hurrah!", "answer", 8.5, 14.5), ("We'll give him a hearty welcome then", "verse", 14.5, 20.5),
                           ("Hurrah! Hurrah!", "answer", 20.5, 26.5),
                           ("The men will cheer … and we'll all feel gay", "verse", 26.5, 43.5),
                           ("When Johnny comes marching home", "refrain", 43.5, 50.5)])
    if demo_id == "jingle-bells":
        d = Demo("Jingle Bells", 132, 2, tune="Jingle Bells (1857), verse and the chorus as sung today")
        return d.add(_tune("jingle-bells", 0, 32), "Verse", "verse").add(_tune("jingle-bells", 32, 64), "Chorus", "chorus")
    if demo_id == "jingle-chorus":
        d = Demo("Jingle Bells, the chorus", 132, 2, tune="Jingle Bells (1857), the chorus as sung today")
        return d.add(_tune("jingle-bells", 32, 64), "Chorus", "chorus")
    if demo_id == "someday":
        d = Demo("Someday Sweetheart", 112, 4, tune="Someday Sweetheart (John and Reb Spikes), the 32-bar refrain")
        for i, (label, kind) in enumerate([("A", "a"), ("A", "a"), ("B (bridge)", "b"), ("A", "a")]):
            d.add(_tune("someday-sweetheart", 32 * i, 32 * (i + 1)), label, kind)
        return d
    if demo_id == "dallas-blues":
        d = Demo("Dallas Blues", 96, 4, tune="Dallas Blues (1912; sung version 1918), one 12-bar verse")
        d.add(_tune("dallas-blues"), "", "")
        return _blocks(d, [("a: I got the Dallas Blues…", "line", 1, 20), ("a again, over IV", "line", 20, 36),
                           ("b: the answer", "chorus", 36, 52)])
    song = lambda title, tune="A made-up song in C": Demo(title, SONG_BPM, 4, tune=tune)  # noqa: E731
    if demo_id == "song":
        d = song("Verse, pre-chorus, chorus, bridge")
        for part, label, kind in [(v, "Verse", "verse"), (p, "Pre-chorus", "prechorus"), (c, "Chorus", "chorus"),
                                  (v, "Verse", "verse"), (p, "Pre-chorus", "prechorus"), (c, "Chorus", "chorus"),
                                  (b, "Bridge", "bridge"), (c, "Chorus", "chorus")]:
            d.add(part, label, kind)
        return d
    if demo_id == "verse":
        return song("The verse").add(v, "Verse", "verse").add(p, "Pre-chorus", "prechorus", melody=False, chords=False)
    if demo_id == "chorus":
        return song("The chorus").add(c, "Chorus", "chorus")
    if demo_id == "build":
        return song("Verse, pre-chorus, chorus").add(v, "Verse", "verse").add(p, "Pre-chorus", "prechorus").add(c, "Chorus", "chorus")
    if demo_id == "verse-chorus":
        return song("Verse, then chorus").add(v, "Verse", "verse").add(c, "Chorus", "chorus")
    if demo_id == "bridge":
        return song("The bridge, then the chorus").add(b, "Bridge", "bridge").add(c, "Chorus", "chorus")
    if demo_id == "break":
        return song("Verse, then a solo over the verse's chords").add(v, "Verse", "verse").add(solo, "Solo", "break")
    if demo_id == "intro-vamp":
        vamp = (4, [], [(0, 4, "C", *chord_notes("C")), (4, 4, "Am", *chord_notes("Am"))], 8)
        return song("Vamp intro").add(vamp, "Vamp", "intro").add(v, "Verse", "verse")
    if demo_id == "intro-riff":
        return song("Riff intro").add(riff, "Riff", "intro").add(riff, "Riff", "intro").add(v, "Verse", "verse")
    if demo_id == "intro-chorus":
        return song("Chorus first").add(c, "Chorus first", "chorus").add(v, "Verse", "verse")
    if demo_id == "intro-fade":
        return song("Fade-in").add(v, "Fade-in", "intro", melody=False, fade=(12, 92)).add(v, "Verse", "verse")
    if demo_id == "end-fade":
        return song("Repeat and fade").add(c, "Chorus", "chorus").add(c, "Chorus, fading", "outro", fade=(92, 6))
    if demo_id == "end-tag":
        last = (4, [(t - 8, d, pt) for t, d, pt in SONG["chorus"][0] if t >= 8],
                [(t - 8, d, s, ps, tr) for t, d, s, ps, tr in c[2] if t >= 8], 8)
        return song("Tag").add(c, "Chorus", "chorus").add(last, "Tag", "tag").add(last, "Tag", "tag")
    if demo_id == "end-cold":
        stop = (4, [(0, .5, 72)], [(0, .5, "C", *chord_notes("C"))], 4)
        return song("Cold ending").add(c, "Chorus", "chorus").add(stop, "Stop!", "outro")
    if demo_id == "riff":
        f7 = (4, riff[1], [(0, 8, "F7", *chord_notes("F7"))], 8)
        return (song("A riff, kept over changing chords").add(riff, "Riff", "intro").add(riff, "Riff", "intro")
                .add(f7, "Riff over F7", "intro").add(riff, "Riff", "intro"))
    if demo_id in ("rhythm-plain", "rhythm-pushed"):
        sylls = [{"text": t, "stress": s} for t, s in
                 [("Car", True), ("ry", False), ("the", False), ("Lan", True), ("tern", False), ("Home", True)]]
        setting = labs.set_words(sylls, push=5 if demo_id == "rhythm-pushed" else None, goal=1, approach="down")
        mel = [(nt["t"], nt["d"], labs.pitch(nt) + 12) for nt in setting["notes"]]
        line = (4, mel, [(0, 4, "F", *chord_notes("F")), (4, 4, "C", *chord_notes("C"))], 8)
        label = "“Carry the Lantern Home”, " + ("pushed" if demo_id == "rhythm-pushed" else "on the beat")
        return song(label).add(line, "On the beat" if demo_id == "rhythm-plain" else "Pushed", "chorus").add(line, "", "chorus")
    raise KeyError(demo_id)


def demo_events(demo_id: str, style: str = "written") -> dict:
    """The demo as notes to play (seconds), the melody lit by id; the chords as
    written (held), as block chords, or in an accompaniment style."""
    from just_fantastic import accompaniment as acc
    from just_fantastic.model import Chord, Song
    d = demo(demo_id)
    sec = 60.0 / d.bpm
    events = [{"time": t * sec, "duration": dur * sec, "pitch": p, "velocity": vel, "id": f"m{i}", "part": "melody"}
              for i, (t, dur, p, vel) in enumerate(d.melody)]
    if style == "written":
        for i, (t, dur, _, pitches, _, vel) in enumerate(d.chords):
            for p in pitches:
                events.append({"time": t * sec, "duration": dur * sec * 0.98, "pitch": p, "velocity": vel,
                               "id": f"c{i}", "part": "chords"})
    else:
        chords = [Chord(start=t, duration=dur, pitches=list(pitches), triad_pcs=list(triad), name=sym, velocity=vel)
                  for t, dur, sym, pitches, triad, vel in d.chords]
        style_obj = None if style == "block" else acc.find_style(style)
        for t, dur, p, vel, i in acc.accompany_song(Song(chords=chords), style_obj):
            events.append({"time": t * sec, "duration": dur * sec, "pitch": p, "velocity": min(vel, d.chords[i][5] + 6),
                           "id": f"c{i}", "part": "chords"})
    return {"events": sorted(events, key=lambda e: e["time"]), "seconds": d.length() * sec}


def demo_data(demo_id: str) -> dict:
    d = demo(demo_id)
    return {"id": demo_id, "title": d.title, "tune": d.tune, "bpm": d.bpm, "beatsPerBar": d.beats_per_bar,
            "mode": d.mode, "length": d.length(),
            "melody": [{"t": t, "d": dur, "pitch": p, "id": f"m{i}"} for i, (t, dur, p, _) in enumerate(d.melody)],
            "chords": [{"t": t, "d": dur, "name": sym, "id": f"c{i}"} for i, (t, dur, sym, *_rest) in enumerate(d.chords)],
            "sections": [{"label": label, "kind": kind, "start": a, "end": b, "color": SECTION_COLORS.get(kind, "#8B8D98"),
                          "darkText": kind in SECTION_DARK_TEXT} for label, kind, a, b in d.sections]}


# ---------------------------------------------------------------- the pages

PAGES: list[Page] = [
    # ---- song shapes
    Page("strophic", "shapes", "Strophic", "One tune, many verses: the same music again and again, with new words each time.",
         ["A strophic song has one section, sung over and over with new words. Hymns, ballads and many folk songs "
          "work this way: the words carry the story and the tune stays out of their way.",
          "Since nothing else comes along to finish it, the tune has to be complete in itself: it starts at home and "
          "comes back home at its end. Here are the two stanzas of On Top of Old Smoky, an Appalachian folk "
          "song, on the same sixteen bars."],
         ["The second stanza is the first one again, note for note.",
          "The tune leaps to its highest note at once, then walks back down home.",
          "No part comes back with the same words: there is no chorus."],
         ["Summach (2011) calls the one section of a strophic song a strophe: the same melody and harmony each time, "
          "with new words.",
          "Covach (2005) calls the same layout simple verse form: verses only, no chorus.",
          "Summach (2011) counted 93 strophic songs among the 700 Billboard year-end top-20 hits of 1955–89."],
         demos=[("old-smoky", "Play two stanzas")], strip="old-smoky"),
    Page("verse-refrain", "shapes", "Verse with a refrain", "Every verse ends (or begins) on the same line of words.",
         ["A refrain is one line that comes back, word for word, inside every verse. It belongs to the verse; it is "
          "not a section of its own.",
          "When Johnny Comes Marching Home has the title line at both ends of the verse, and a short "
          "“Hurrah! Hurrah!” answering each of the first two lines. A refrain at the end is a tail refrain; at the "
          "start, a head refrain."],
         ["The verse's last line is the title, every time.",
          "“Hurrah! Hurrah!” is an answer, too short to be a section.",
          "The song is in minor: home is C minor, and the refrain lands there."],
         ["Summach (2011): a refrain is a passage of unchanging words inside a strophe, “part of the strophe, not a "
          "separate module”; tail refrains are more common than head refrains.",
          "Everett (2009, as reported by Ensign 2015): a verse's refrain is usually its last line, sometimes its first.",
          "Covach (as reported by Ensign 2015): a refrain works much as a chorus does, but is too short to be a section."],
         demos=[("johnny", "Play one verse")], strip="johnny"),
    Page("verse-chorus", "shapes", "Verse and chorus", "Verses tell the story; the chorus comes back the same every time.",
         ["In a verse–chorus song the verses change their words and the chorus doesn't. The chorus is the song's "
          "focus: it usually holds the title, and it is the part people sing back.",
          "Jingle Bells is a contrasting verse–chorus song: its verse and chorus have different tunes and different "
          "chords. In a simple verse–chorus song the two share their chords, and only the words and tune differ.",
          "The chorus here is the one sung today. The 1857 print had a different chorus tune; today's is first "
          "known from an 1898 recording."],
         ["The verse moves around; the chorus sits on a few repeated notes.",
          "The chorus says its first words twice: “Jingle bells! Jingle bells!”",
          "The chorus starts on the home chord and ends there."],
         ["Summach (2011): in verse–chorus songs the chorus holds the most engaging material and the unchanging words; "
          "the verses carry the story with new words.",
          "Covach (2005): in verse–chorus form the focus is “squarely on the chorus”, and the verse prepares it. He "
          "calls verse and chorus on different music contrasting, and on the same chords simple."],
         demos=[("jingle-bells", "Play the verse and chorus")], strip="jingle-bells"),
    Page("verse-prechorus-chorus-bridge", "shapes", "Verse, pre-chorus, chorus, bridge",
         "The pop shape: build, arrive, and one detour before the last chorus.",
         ["Put a section that builds between the verse and the chorus (the pre-chorus), and one contrasting section "
          "after the second chorus (the bridge), and you have a shape heard in a great many hits since the 1980s.",
          "Each verse, pre-chorus and chorus is one trip: the verse begins it, the pre-chorus builds, the chorus "
          "arrives. The bridge is the detour that makes the last chorus feel like coming home.",
          "This shape is too young for a public-domain example, so the song here is made up."],
         ["The verse sits low, on the home chord, with many short notes.",
          "The pre-chorus climbs and stops on G, the dominant: waiting.",
          "The chorus arrives on the home chord: higher, with fewer, longer notes.",
          "The bridge starts away from home and stops on G, so the chorus has to come back."],
         ["Nobile (2022) calls this the telos principle: the verse begins, the prechorus builds, the chorus arrives. "
          "Before 1991 the prechorus typically moves from the home chord toward the dominant.",
          "Summach (2011): by the late 1980s verse–chorus songs had a near monopoly of the top 20, and 60% of them "
          "had a prechorus.",
          "Ensign (2015): in the 1990–2009 top 20 the most common layout was verse–chorus–bridge (36%); with a "
          "prechorus as well, 19%."],
         demos=[("song", "Play the whole song")], strip="song"),
    Page("aaba", "shapes", "AABA: the 32-bar song", "Three times the main tune, with a contrasting bridge before the last.",
         ["Four eight-bar parts: A, A again, a contrasting B (the bridge, or “middle eight”), and A once more. "
          "The A parts close at home; the bridge ends away, on the dominant, so the last A sounds like a return.",
          "In the Tin Pan Alley era these 32 bars were printed as the song's “chorus” or “refrain”, after a verse "
          "that led into it and is seldom sung now. So in this repertoire “chorus” can mean the whole 32 bars.",
          "Here is Someday Sweetheart; its second A turns toward A minor before the bridge. I Got Rhythm (1930), "
          "now public domain too, is AABA with two extra bars at the end."],
         ["The second A starts like the first.",
          "The bridge moves to new chords and ends on G7, the dominant.",
          "The last A brings the opening back and closes at home."],
         ["Covach (2005): the A sections close in the home key and the bridge ends open, on the dominant. He calls "
          "the lead-in the sectional verse and the 32 bars the sectional refrain.",
          "Summach (as reported by Ensign 2015): in AABA songs 91% of A sections begin on the home chord, but only "
          "20% of B sections.",
          "Summach (2011): 202 of the 700 Billboard year-end top-20 hits of 1955–89 are AABA."],
         demos=[("someday", "Play the 32 bars")], strip="someday"),
    Page("twelve-bar-blues", "shapes", "The 12-bar blues", "Three four-bar lines over a set chord plan: a line, the line again, an answer.",
         ["Twelve bars in three lines: four bars on the home chord (I); two on IV and two back on I; then the "
          "dominant (V), often IV, and home. The words often go a, a again, b: a line, the same line over new "
          "chords, and an answer.",
          "The 12 bars are a plan for one section, not a whole song: a song may be all blues verses, or blues "
          "verses with a blues chorus.",
          "Here is Dallas Blues, which stays on V for two bars before coming home."],
         ["Bars 1–4 and 5–8 sing the same words; the second time, the chords under them move to IV.",
          "Bars 9–12 answer.",
          "Each sung line leaves room at its end for an answer from the band."],
         ["Covach (2005): three four-bar phrases (tonic; subdominant then tonic; dominant through subdominant to "
          "tonic), with words that often go question, question again, answer. The blues builds a verse or chorus, "
          "not the shape of a whole song.",
          "Titon (1977, as reported by Temperley 2007): the first two phrases of a blues verse are commonly the same "
          "melody, even though the chords change.",
          "Stoia (2020): the voice ends near the downbeats of bars 3, 7 and 11, and an instrument answers."],
         demos=[("dallas-blues", "Play one verse")], strip="dallas-blues"),
    Page("shapes-by-decade", "shapes", "Song shapes by decade", "How the verse–chorus song took over the charts.",
         ["Summach counted the forms of the 700 Billboard year-end top-20 hits from 1955 to 1989. Ensign continued "
          "with the same method for 1990–2009 (402 songs). In fifty years the verse–chorus song went from about a "
          "quarter of the hits to nearly all of them."],
         [],
         ["Pre-chorus: about a third of verse–chorus hits had one in 1965–69, and 60% by the late 1980s (Summach 2011).",
          "Length: typical hits grew from about 150 seconds in the early 1960s to about 250 in the late 1980s (Summach 2011).",
          "AABA: 12 of the 402 hits of 1990–2009, all from 1990–95 (Ensign 2015).",
          "Post-chorus: 13.3% of 1,335 top-40 songs from 2010–2015 (Stroud 2022)."],
         kind="decades",
         note="The first four bars count verse–chorus songs (Summach 2012, as reported by Ensign 2015); the last two count "
              "songs with a chorus (Ensign 2015). The two sets were coded by different people."),
    # ---- parts of a song
    Page("verse", "parts", "The verse", "New words to music that comes back: the verse tells the story.",
         ["The verse changes its words every time and keeps its music. It sets the scene, usually lower and thinner "
          "than the chorus, and it leads somewhere: into a pre-chorus, or straight into the chorus.",
          "Many verses are built from four phrases: a statement, the statement again, a departure, and a "
          "conclusion."],
         ["Low notes, and many of them: it talks more than it sings.",
          "It stays near the home chord.",
          "It ends without settling: something else is coming."],
         ["de Clercq (2017): a typical verse has changing words, a lower register and a thinner texture. Section "
          "labels are fuzzy categories with typical features, not strict definitions.",
          "Everett named the four-phrase pattern srdc: statement, restatement, departure, conclusion (as reported by "
          "Nobile 2011 and Summach 2011).",
          "Nobile (2022): in verse–prechorus–chorus songs the verse is static, low-to-middle in energy, and sits on "
          "the home chord."],
         demos=[("verse", "Play the verse")], strip="verse"),
    Page("chorus", "parts", "The chorus", "The part that comes back the same: the title, the focus, the part everyone sings.",
         ["The chorus returns with the same words and music. It usually holds the title and the song's most "
          "memorable line, and it is where the song arrives.",
          "A chorus often repeats one short idea, sometimes three times before a different ending, so it sticks "
          "after one listen."],
         ["It starts on the home chord.",
          "It is higher than the verse, with fewer, longer notes.",
          "Its first idea comes three times before a new ending."],
         ["Osborn (2023): the chorus is the section that delivers the song's most memorable lyrical-melodic hook, "
          "usually with the title.",
          "Nobile (2022): a chorus that arrives as the song's goal often repeats one short idea, often on the title "
          "words, and may end with one contrasting unit (a a a b).",
          "Everett (2009, as reported by Ensign 2015): the chorus is “larger-than-life”, often thicker, with more "
          "dramatic harmony, melody or rhythm than the verse."],
         demos=[("chorus", "Play the chorus")], strip="chorus"),
    Page("refrain-vs-chorus", "parts", "Refrain or chorus?", "A refrain is a line inside a verse; a chorus is a whole section.",
         ["Both come back with the same words, so they are easy to mix up. The test is size: a refrain is one line "
          "inside a section, usually its last; a chorus is a section of its own, several lines long, with its own "
          "music.",
          "Old sheet music makes it harder. Tin Pan Alley printed a song as “verse” and “refrain” (or “chorus”), and "
          "that refrain was the whole 32-bar tune after the opening verse."],
         ["When Johnny: the title line closes the verse, and never stands on its own.",
          "Jingle Bells: the chorus is a whole section, with a tune of its own."],
         ["Summach (2011): a refrain is unchanging words inside a strophe, “part of the strophe, not a separate module”.",
          "de Clercq (2017): a refrain is material within a section, not a section.",
          "Covach (2005): a Tin Pan Alley song has a sectional verse (a lead-in, now seldom performed) and a sectional "
          "refrain (the 32 bars most listeners know as the song)."],
         demos=[("johnny", "A refrain: When Johnny"), ("jingle-chorus", "A chorus: Jingle Bells")], strip="johnny"),
    Page("pre-chorus", "parts", "The pre-chorus", "A section whose whole job is to build toward the chorus.",
         ["Between verse and chorus, the pre-chorus raises the energy: the melody climbs, the chords move away from "
          "home, the phrases get shorter, the band gets louder.",
          "It grew out of the four-phrase verse: as verses grew longer, the departure phrase became a section of its "
          "own."],
         ["The melody climbs bar by bar.",
          "The chords go F, G, F, G: away from home.",
          "It stops on G, the dominant, and leaves you waiting for the chorus."],
         ["Summach (2011): the prechorus builds momentum toward the chorus through groove, phrasing, length, dynamics, "
          "register, instruments, harmony and how fast the chords change. It grew out of srdc: s and r became the "
          "verse, d the prechorus, c the chorus.",
          "Summach (2011): prechoruses started to show up consistently in the mid-to-late 1960s.",
          "Nobile (2022): prechoruses tend to break the verse's phrases into one- or two-bar units."],
         demos=[("build", "Play verse, pre-chorus, chorus")], strip="build"),
    Page("bridge", "parts", "The bridge", "One contrasting section that leads back to the main part.",
         ["A bridge brings something new, once: new chords, a new tune. In a verse–chorus song it usually comes after "
          "the second chorus; in an AABA song it is the B.",
          "Most bridges end on the dominant, the chord that pulls hardest toward home, so what follows sounds like "
          "a return."],
         ["It starts on a chord away from home (A minor here).",
          "It ends on G, stopping on the 2nd degree: a question.",
          "The chorus after it sounds like coming home."],
         ["de Clercq (2017): most bridges end on the dominant, and open on IV or I about equally. “Bridge” names two "
          "things: a single contrasting section, and the B part of an AABA layout.",
          "Covach (2005): in AABA the focus is the verse, and the bridge supplies contrast.",
          "Summach (2012, as reported by Shaffer): the bridge must be followed by the main section to do its job."],
         demos=[("bridge", "Play the bridge and chorus")], strip="bridge"),
    Page("instrumental-break", "parts", "The instrumental break", "Where the singing stops and the band takes a turn.",
         ["Not every section is sung. A solo over the verse's chords is an instrumental verse. A short passage "
          "between cycles, often the intro's riff again, is an interlude or link. A whole new passage with no voice "
          "is an instrumental bridge.",
          "Here the solo is played by the melody's sound: change it with the sound button to hear a solo instrument."],
         ["The chords are the verse's chords.",
          "A new tune on top, higher and busier than the verse.",
          "It fills a verse's length, then the singing can come back."],
         ["de Clercq (2017): a link reuses intro material and restarts the cycle, often overlapping the end of the chorus.",
          "de Clercq's 2012 dissertation sets out typical forms for each section role, the solo included."],
         demos=[("break", "Play verse, then solo")], strip="break"),
    Page("intros", "parts", "Intros", "How songs start: a few bars that set the key, the beat and the mood.",
         ["Most intros are short and wordless, built from material you will hear later. A few kinds have names."],
         [],
         ["Covach (2005) names the vamp intro, the riff intro, the drum intro, the fade-in, and the intro that holds "
          "the dominant.",
          "Nobile (as reported by Barna 2022) calls a chorus placed at the start an overture chorus.",
          "Summach (2012, as reported by Shaffer): an intro is usually short and wordless, built from material heard later."],
         kinds=[("Vamp intro", "a few bars repeating the home chord or a short chord pattern"),
                ("Riff intro", "the song's riff, stated alone"),
                ("Drum intro", "drums alone"),
                ("Fade-in", "the music rises out of silence"),
                ("Dominant intro", "holds the dominant chord, so the first verse feels like an arrival"),
                ("Overture chorus", "the chorus first, as a preview"),
                ("Sectional verse", "the Tin Pan Alley lead-in before the 32 bars")],
         demos=[("intro-vamp", "Vamp intro"), ("intro-riff", "Riff intro"), ("intro-chorus", "Chorus first"),
                ("intro-fade", "Fade-in")], strip="intro-vamp"),
    Page("endings", "parts", "Endings", "How songs finish: fade away, or stop on purpose.",
         ["An ending either winds down on music already heard (an outro) or brings something new (a coda). Rock songs "
          "almost always end on material heard earlier."],
         [],
         ["Summach (2012, as reported by Shaffer): an outro reuses earlier material; a coda is a closing section with "
          "new material.",
          "Covach (2005) names the fade on a repeating pattern, the tag (the closing cadence repeated), and a last "
          "section altered to close.",
          "Kopiez and others (2013): people tapping along to a fade-out kept tapping after the music had gone: the "
          "pulse continuity phenomenon."],
         kinds=[("Repeat and fade", "the chorus again and again, fading out"),
                ("Tag", "the last line or cadence said again, to close"),
                ("Cold ending", "a definite, arranged stop"),
                ("Section with ending", "the last verse or chorus changed so that it closes"),
                ("Outro / coda", "winding down on old material, or closing on new")],
         demos=[("end-fade", "Repeat and fade"), ("end-tag", "Tag"), ("end-cold", "Cold ending")], strip="end-tag"),
    Page("what-makes-a-chorus", "parts", "What makes a chorus a chorus", "What measurements say, and where they disagree.",
         ["Researchers have measured verses and choruses in hundreds of hit songs. The differences are small "
          "averages, and the audio studies measure the whole band, not just the singer.",
          "One result runs against what many people expect: chorus melodies have fewer notes per second, not more."],
         ["In the example: the chorus is higher, with longer notes.", "Its chords change every bar or faster."],
         [],
         demos=[("verse-chorus", "Play verse, then chorus")], strip="verse-chorus", kind="table"),
    # ---- hooks
    Page("what-is-a-hook", "hooks", "What is a hook?", "The moment of a song you can't get out of your head.",
         ["A hook is the most memorable moment of a song: the bit you hum afterward. It can be sung or played, and "
          "it can sit anywhere, though the chorus is where songs usually put their best one.",
          "Nobody has a formula. What research has found is modest: prominent singing, repetition, and familiar "
          "melodic shapes help."],
         [],
         ["Van Balen and others (2015): in a recognition game (1,715 sections of 321 songs, 973 players), a prominent "
          "vocal was the strongest sign of a quickly recognised section; repetitive melodies built from common "
          "motives were recognised faster.",
          "Van Balen and others (2015): those measures explain only about a tenth of the differences within a song, "
          "and the authors note that differences between songs depend on things outside the music."],
         kinds=[("Melodic hook", "a short tune, often on the title words"),
                ("Title hook", "the title, put where it will be remembered and repeated"),
                ("Riff", "a short figure played, not sung, that keeps coming back"),
                ("Rhythm hook", "a rhythm you could tap on a table and still know the song")],
         demos=[("chorus", "Melodic and title hook"), ("riff", "Riff"), ("rhythm-pushed", "Rhythm hook")], strip="chorus"),
    Page("riffs", "hooks", "Riffs as hooks", "A short figure, played, not sung, that comes back again and again.",
         ["A riff is a short instrumental figure, often one or two bars long, repeated through a section or a whole "
          "song. Played alone at the start, it is the intro; brought back between verses, it ties the song together.",
          "Blues and rock riffs are often made from a few stock figures of the minor pentatonic scale. The same riff "
          "can stay put while the chords change under it."],
         ["The same two bars, four times.", "Over F7 the riff does not change: the chord moves, the riff stays.",
          "Its notes are C, Eb, F, G and Bb: the minor pentatonic."],
         ["Everett (2009, as reported by Ensign 2015): a motto (sung) or tattoo (played) is a short one-phrase unit "
          "that returns through a song.",
          "Covach (2005) describes the riff intro: the song's signature riff, stated alone.",
          "Biamonte (2010): very common blues-rock figures are built from the minor third above the tonic and above "
          "the fifth, such as the falls 4–b3–1 and 1–b7–5."],
         demos=[("riff", "Play the riff")], strip="riff"),
    Page("rhythm-hooks", "hooks", "Rhythm hooks", "A rhythm you could tap on a table, and still know the song.",
         ["Some hooks live in the rhythm more than in the notes. In rock and pop, singers often push a stressed "
          "syllable ahead of its beat, an eighth note early, and hold it across the beat. The beat does not move; "
          "the voice does.",
          "Hear the same made-up line twice: first with every stress on the beat, then with “Home” arriving early."],
         ["First: every stress lands on a beat.", "Second: “Home” arrives an eighth note before the bar line.",
          "The chords stay on the beat both times."],
         ["Tan, Lustig and Temperley (2019): in 80 rock songs, 22.8% of stressed syllables are syncopated at the "
          "eighth-note level (none of 602 in ten 19th-century songs), and 77.2% of those sit just before beat 1 or "
          "3: they are anticipations.",
          "Temperley (1999): listeners hear a syncopated syllable as belonging to the beat just after it.",
          "Tan, Lustig and Temperley (2019): sixteenth-note pushes drop off sharply above about 120 beats per minute."],
         demos=[("rhythm-plain", "On the beat"), ("rhythm-pushed", "Pushed")], strip="rhythm-pushed"),
    # ---- labs
    Page("lab-motif", "labs", "Motif and operations", "Start with a few notes. Repeat it, move it, answer it, break it up: watch a hook grow.",
         ["A motif is a handful of notes with a clear rhythm, and it becomes a motif when it comes back. Change one "
          "thing at a time and keep the rest, and the ear hears one idea growing instead of new ideas.",
          "Three plans: the sentence (the idea, the idea again, then shorter pieces and a close); the period (the "
          "idea ending open, then ending closed); and the plan many choruses use, the idea three times and a new "
          "ending (a a a b)."],
         [],
         ["Schoenberg (1967, as quoted by Boss 2015): almost any short group of notes can serve as a motive; what "
          "makes it one is that it comes back.",
          "Caplin (1998, as cited by Oravitz 2012): the idea is repeated exactly, as statement and response (by far "
          "the most common), or in sequence; a continuation breaks it into shorter units.",
          "Summach (2011): more than a quarter of 700 top-20 hits contain a sentence-shaped section.",
          "Nobile (2022): many choruses repeat one short idea, often on the title, and end with a contrasting unit."],
         kind="lab-motif"),
    Page("lab-skeleton", "labs", "Skeleton, then decoration", "Pick a few important notes on the strong beats. Then fill in around them.",
         ["Under most tunes is a skeleton: a few notes on the strong beats that carry where the tune is going. The "
          "classic skeletons walk down by step to the home note: 3–2–1, or 5–4–3–2–1. Pop tunes often don't: they "
          "sit on one note, circle back, or climb home from below.",
          "Decoration fills the gaps: a passing note between two skeleton notes, a neighbor that steps away and "
          "back, another note of the chord, a note that arrives early, or one that leans on the beat before "
          "settling. A note outside the chord normally moves by step to one inside it."],
         [],
         ["Everett (2004): the standard lines descend by step to the tonic from 3, 5 or 8; some songs never descend, "
          "staying on 5 or going away and back, and the norm shows how they depart from it.",
          "Nobile (2011): early Beatles verses hold one main note (3, 5 or 1); the close may fall to 1, circle back "
          "(3–4–3) or rise to it (5–6–7–1), and a bridge typically stops on 2.",
          "Temperley (2007): verse melodies often float over the chords without resolving; choruses tend to lock "
          "back onto them."],
         kind="lab-skeleton"),
    Page("lab-expectation", "labs", "Expectation", "Listeners guess the next note. Give them what they expect, then surprise them once.",
         ["While a tune plays, you are always guessing the next note. Near notes are likely; notes of the key are "
          "likely, home notes most of all; tunes drift back toward the middle of their range; after a leap, "
          "listeners expect a turn back.",
          "A hook needs mostly expected notes so that one surprise stands out. The shading is David Temperley's "
          "model: how near the note is, how central, and how well it fits the key, multiplied together. Tap a "
          "shaded cell to see the three reasons.",
          "Researchers disagree on where expectations come from: Narmour held his rules to be innate; Huron argues "
          "they are learned from the music we hear."],
         [],
         ["Meyer (1956, as reported by Flaig and Large 2014): musical feeling comes from expectation, a tendency "
          "delayed or blocked and then resolved. Meyer (1973) named gap-fill: a leap opens a gap the listener "
          "expects to be filled.",
          "Narmour (1990): a small interval implies more of the same, a large one a change of direction.",
          "Huron (2006, as reported by Pearce and Müllensiefen): expectations are learned; listeners expect a turn "
          "after a leap, a cheap stand-in for melodies' pull back to the middle.",
          "Temperley (2008): range, proximity and key, fitted to 6,149 European folk songs.",
          "Schellenberg (1997): two factors, proximity and reversal, predict listeners as well as Narmour's five."],
         kind="lab-expectation",
         note="The model's numbers come from European folk songs, not pop hooks, and it knows nothing of rhythm, "
              "chords or a tune's own repeats. The key and the middle of the range are given, a simplification."),
    Page("lab-figures", "labs", "Stock figures", "Build a blues from the short figures every singer shares.",
         ["Blues and soul singers work from a shared stock of short figures: falls to the home note, turns around "
          "it, a note hanging below it. The craft is in choosing them, placing them, and answering one with another.",
          "A blues line is a call and an answer: sing for two bars, then let something reply for two. Over the IV "
          "chord the third turns flat. Figures marked common practice are built from the sources' principles; all "
          "the rhythms are suggestions."],
         [],
         ["van der Merwe (1989, as reported by Biamonte 2010 and Temperley and others 2017): blues melodies rest on "
          "a ladder of thirds, 6–1–b3–5–b7, and close with a dropping third, b3 down to 1.",
          "Biamonte (2010): the falls 4–b3–1 and 1–b7–5, and turns around b3–1–b7 and b7–5–4, are very common in "
          "blues-rock.",
          "Titon (1977, as reported by Temperley 2007): the first two phrases of a blues verse are commonly the same "
          "melody over different chords.",
          "Carter (2025) and Stoia (2020): each four-bar line is a call of about two bars and a reply of about two."],
         kind="lab-figures"),
    Page("lab-words", "labs", "Words first", "Type a title, mark the syllables you lean on, and hear them land on the beat.",
         ["Say the title out loud. The syllables you lean on, the meaning words and the main syllable of a long word, "
          "are the stresses. Put the stresses on strong beats and tuck the rest in just before the next stress.",
          "Then choose where the line lands. On 1 it closes; on 3 or 5 it rests; on 2, 4, 6 or 7 it stays open and "
          "asks for an answer."],
         [],
         ["Pattison: stressed syllables belong on stressed notes; a mismatch is not illegal, it just sounds unnatural "
          "and pulls attention from the words.",
          "Halle (1999, restating the Halle and Lerdahl model, as reported by Hayes 2009): stresses go one by one onto "
          "strong beats and the unstressed syllables fill in; the procedure sets “What shall we do with the drunken "
          "sailor” as the song does.",
          "Tan, Lustig and Temperley (2019): rock singers push about a fifth of their stressed syllables an eighth "
          "note early, mostly into beats 1 and 3.",
          "Pattison: a phrase that starts on or just before the downbeat feels settled; one that starts late feels "
          "restless."],
         kind="lab-words"),
    # ---- workshop
    Page("chorus-workshop", "workshop", "Chorus workshop", "Write a verse and a chorus, arrange them, and hear the difference.",
         ["This starts with the verse and chorus of Jingle Bells (the chorus as sung today), in eighth notes. Change any note, change a bar's "
          "chord, or clear it all and write your own. Then arrange the sections and play the song.",
          "The readouts measure; they don't judge."],
         [], [], kind="workshop"),
]
PAGE_BY_ID = {p.id: p for p in PAGES}

# the measured verse and chorus differences, for "What makes a chorus a chorus"
CHORUS_TABLE = [
    ("Louder and brighter", "Chorus-like sections are louder, brighter and rougher, with slightly higher pitch "
     "(649 Billboard songs).", "Van Balen and others 2013"),
    ("Higher", "Chorus pitch is more than a semitone above the verse (50 Dutch pop songs).", "Van Balen, thesis"),
    ("Less time on the home chord", "Verses spend 47% of their bars on the tonic, choruses 39%; chorus chords change "
     "faster (about 1.6 bars against 2.1).", "de Clercq 2017"),
    ("Fewer notes", "Chorus melodies average 2.15 notes per second, verses 2.38 (year-end top-five hits, 1950–2022).",
     "Hamilton and others 2024"),
    ("Closer to the chords", "Verse melodies are often pentatonic and loosely tied to the chords; chorus melodies "
     "follow them more closely.", "Temperley 2007, as reported by de Clercq 2017"),
    ("Ends at home? (disputed)", "Summach finds choruses ending on the tonic more often than verses in every era; in "
     "de Clercq's songs they are about equal.", "Summach 2012; de Clercq 2017"),
    ("Holds the title? (not counted)", "Widely said, and part of how many writers define a chorus, but no study found "
     "for these pages counts it.", ""),
]

# the share of hits, for "Song shapes by decade"
DECADES = [("1955–64", 27, "verse–chorus"), ("1965–69", 42, "verse–chorus"), ("1970–79", 73, "verse–chorus"),
           ("1980–89", 84, "verse–chorus"), ("1990–99", 90.2, "with a chorus"), ("2000–09", 100, "with a chorus")]

# the labs' starting points (the PDF prints these)
MOTIF_START = labs.cell([0, 1, 2, 4])
SKELETON_START = "3-2-1"
EXPECTATION_START = [60, 62, 64, 67]
WORDS_START = "Carry the Lantern Home"


def contents() -> dict:
    """The contents page: every chapter and its pages, in order, with page numbers in the PDF."""
    out = []
    for key, title, blurb in CHAPTERS:
        out.append({"key": key, "title": title, "blurb": blurb,
                    "pages": [{"id": p.id, "title": p.title, "summary": p.summary, "page": i + 2}
                              for i, p in enumerate(PAGES) if p.chapter == key]})
    return {"title": "Songwriting", "heading": "How songs are built",
            "intro": "A song is a few parts in an order, and something you can't forget. These pages show the usual "
                     "shapes of songs, what each part is for, and five ways writers build a hook, with labs where you "
                     "build one yourself. Nothing here judges your song: it shows how the parts work.",
            "chapters": out, "total": len(PAGES) + 1}


def page_data(page_id: str) -> dict:
    p = PAGE_BY_ID[page_id]
    n = PAGES.index(p)
    chapter = next(c for c in CHAPTERS if c[0] == p.chapter)
    data = {"id": p.id, "chapter": p.chapter, "chapterTitle": chapter[1], "title": p.title, "summary": p.summary,
            "body": p.body, "listen": p.listen, "research": p.research,
            "kinds": [{"name": a, "text": b} for a, b in p.kinds],
            "demos": [{"id": d, "label": label} for d, label in p.demos], "strip": p.strip, "kind": p.kind,
            "note": p.note, "page": n + 2, "total": len(PAGES) + 1,
            "prev": PAGES[n - 1].id if n > 0 else None, "next": PAGES[n + 1].id if n + 1 < len(PAGES) else None,
            "prevTitle": PAGES[n - 1].title if n > 0 else None,
            "nextTitle": PAGES[n + 1].title if n + 1 < len(PAGES) else None}
    if p.kind == "decades":
        data["decades"] = [{"years": y, "share": s, "measure": m} for y, s, m in DECADES]
    if p.kind == "table":
        data["table"] = [{"what": a, "finding": b, "source": c} for a, b, c in CHORUS_TABLE]
    return data


# ---------------------------------------------------------------- the PDF

def _wrap(c, text: str, x: float, y: float, width: float, font: str = "Helvetica", size: float = 9.5,
          leading: float | None = None, color=INK) -> float:
    leading = leading or size * 1.32
    c.setFont(font, size)
    c.setFillColor(color)
    for line in simpleSplit(text, font, size, width):
        c.drawString(x, y, line)
        y -= leading
    return y


def _degree_color(pitch: int, mode: str = "major"):
    steps = [0, 2, 4, 5, 7, 9, 11] if mode == "major" else [0, 2, 3, 5, 7, 8, 10]
    pc = pitch % 12
    return DEGREE_COLORS[steps.index(pc) + 1] if pc in steps else CHROMATIC


def _dark_text(pitch: int, mode: str = "major") -> bool:
    steps = [0, 2, 4, 5, 7, 9, 11] if mode == "major" else [0, 2, 3, 5, 7, 8, 10]
    pc = pitch % 12
    return pc in steps and steps.index(pc) + 1 in LIGHT_TEXT_ON


def draw_strip(c, sections: list[dict], length: float, x: float, y: float, width: float, height: float = 22) -> None:
    """The song's sections in order, as colored blocks, as long as they last."""
    for s in sections:
        x0 = x + width * s["start"] / length
        w = width * (s["end"] - s["start"]) / length
        c.setFillColor(colors.HexColor(s["color"]))
        c.roundRect(x0 + 0.8, y, max(w - 1.6, 2), height, 3, stroke=0, fill=1)
        if s["label"]:
            size = 8
            text = s["label"]
            while size > 5.5 and c.stringWidth(text, "Helvetica-Bold", size) > w - 8:
                size -= 0.5
            while text and c.stringWidth(text, "Helvetica-Bold", size) > w - 8:
                text = text[:-2] + "…" if len(text) > 2 else ""
            c.setFont("Helvetica-Bold", size)
            c.setFillColor(INK if s.get("darkText") else colors.white)
            c.drawString(x0 + 5, y + height / 2 - size * 0.35, text)


def draw_melody(c, d: dict, x: float, top: float, width: float, height: float) -> None:
    """The demo's melody as a piano roll (a lane per pitch, colored by degree) with its chord names above."""
    mel = d["melody"]
    if not mel:
        return
    lo, hi = min(n["pitch"] for n in mel), max(n["pitch"] for n in mel)
    lanes = hi - lo + 1
    names_h = 12
    lane_h = min(7.0, (height - names_h) / lanes)
    roll_top = top - names_h
    bw = width / d["length"]
    c.setStrokeColor(colors.HexColor("#e4e4e4"))
    c.setLineWidth(0.3)
    bar = d["beatsPerBar"]
    b = 0.0
    while b <= d["length"] + 1e-6:
        c.setStrokeColor(colors.HexColor("#9a9a9a") if abs(b / bar - round(b / bar)) < 1e-6 else colors.HexColor("#ececec"))
        c.line(x + b * bw, roll_top, x + b * bw, roll_top - lanes * lane_h)
        b += bar
    for n in mel:
        y = roll_top - (hi - n["pitch"] + 1) * lane_h
        c.setFillColor(_degree_color(n["pitch"], d["mode"]))
        c.roundRect(x + n["t"] * bw + 0.4, y + 0.4, max(n["d"] * bw - 0.8, 1), lane_h - 0.8, 1.2, stroke=0, fill=1)
    c.setFont("Helvetica-Bold", 7)
    c.setFillColor(INK)
    last_x = -100
    for ch in d["chords"]:
        cx = x + ch["t"] * bw
        if cx - last_x > c.stringWidth(ch["name"], "Helvetica-Bold", 7) + 3:
            c.drawString(cx + 1, top - 8, ch["name"])
            last_x = cx


def _research_box(c, items: list[str], x: float, y: float, width: float) -> float:
    if not items:
        return y
    lines = sum(len(simpleSplit(t, "Helvetica", 8, width - 26)) for t in items)
    h = 22 + lines * 10.6 + 4 * len(items)
    c.setFillColor(colors.HexColor("#f6f8fc"))
    c.roundRect(x, y - h, width, h, 6, stroke=0, fill=1)
    c.setFont("Helvetica-Bold", 9)
    c.setFillColor(colors.HexColor("#3d63dd"))
    c.drawString(x + 10, y - 14, "From the research")
    ty = y - 28
    for t in items:
        c.setFillColor(colors.HexColor("#3d63dd"))
        c.circle(x + 13, ty + 3, 1.6, stroke=0, fill=1)
        ty = _wrap(c, t, x + 20, ty, width - 26, size=8, leading=10.6) - 4
    return y - h


def notes_page(c, p: Page, number: int, total: int) -> None:
    y = draw_page_header(c, p.title, page_count_label(LABEL, number, total))
    left_w, gap = 360, 26
    right_x = MARGIN + left_w + gap
    right_w = PAGE_W - MARGIN - right_x
    c.setFont("Helvetica-Bold", 22)
    c.setFillColor(INK)
    c.drawString(MARGIN, y - 8, p.title)
    ty = _wrap(c, p.summary, MARGIN, y - 28, left_w, "Helvetica-Bold", 11, color=MUTED) - 4
    for para in p.body:
        ty = _wrap(c, para, MARGIN, ty, left_w, size=9.2) - 5
    if p.listen:
        c.setFont("Helvetica-Bold", 9)
        c.setFillColor(INK)
        c.drawString(MARGIN, ty - 4, "What to listen for")
        ty -= 17
        for item in p.listen:
            c.setFillColor(colors.HexColor("#E5484D"))
            c.circle(MARGIN + 3, ty + 3, 1.8, stroke=0, fill=1)
            ty = _wrap(c, item, MARGIN + 10, ty, left_w - 10, size=8.8) - 2
    ry = y - 4
    if p.kinds:
        c.setFont("Helvetica-Bold", 9)
        c.setFillColor(INK)
        c.drawString(right_x, ry - 6, "The kinds")
        ry -= 20
        for name, text in p.kinds:
            c.setFont("Helvetica-Bold", 8.5)
            c.setFillColor(INK)
            c.drawString(right_x, ry, name)
            ry = _wrap(c, text, right_x + 92, ry, right_w - 92, size=8.2, color=MUTED) - 3
        ry -= 8
    ry = _research_box(c, p.research, right_x, ry, right_w)
    bottom_top = min(ty, ry) - 16
    if p.kind == "decades":
        _decades_chart(c, MARGIN, bottom_top, PAGE_W - 2 * MARGIN, bottom_top - MARGIN - 20)
        _wrap(c, p.note, MARGIN, MARGIN + 6, PAGE_W - 2 * MARGIN, size=7.5, color=MUTED)
        return
    if p.kind == "table":
        bottom_top = _chorus_table(c, MARGIN, bottom_top, PAGE_W - 2 * MARGIN) - 10
    if p.kind.startswith("lab-") or p.kind == "workshop":
        _lab_rows(c, p.kind, MARGIN, bottom_top, PAGE_W - 2 * MARGIN, bottom_top - MARGIN - 18)
        if p.note:
            _wrap(c, p.note, MARGIN, MARGIN + 6, PAGE_W - 2 * MARGIN, size=7.5, color=MUTED)
        return
    if p.strip:
        d = demo_data(p.strip)
        width = PAGE_W - 2 * MARGIN
        c.setFont("Helvetica-Bold", 9.5)
        c.setFillColor(INK)
        c.drawString(MARGIN, bottom_top, d["title"])
        c.setFont("Helvetica", 7.5)
        c.setFillColor(MUTED)
        c.drawString(MARGIN + c.stringWidth(d["title"], "Helvetica-Bold", 9.5) + 8, bottom_top, d["tune"])
        draw_strip(c, d["sections"], d["length"], MARGIN, bottom_top - 30, width)
        room = bottom_top - 38 - MARGIN
        if room > 40:
            draw_melody(c, d, MARGIN, bottom_top - 38, width, min(room, 120))


def _decades_chart(c, x: float, top: float, width: float, height: float) -> None:
    n = len(DECADES)
    gap = 18
    bw = (width - gap * (n - 1)) / n
    base = top - height + 24
    h = height - 50
    for i, (years, share, measure) in enumerate(DECADES):
        bx = x + i * (bw + gap)
        color = colors.HexColor("#E5484D") if measure == "verse–chorus" else colors.HexColor("#3E63DD")
        c.setFillColor(tint(color, 0.85))
        c.roundRect(bx, base, bw, h, 4, stroke=0, fill=1)
        c.setFillColor(color)
        c.roundRect(bx, base, bw, h * share / 100, 4, stroke=0, fill=1)
        c.setFont("Helvetica-Bold", 14)
        c.setFillColor(INK)
        c.drawCentredString(bx + bw / 2, base + h * share / 100 + 6 if share < 92 else base + h - 20, f"{share:g}%")
        c.setFont("Helvetica-Bold", 9)
        c.drawCentredString(bx + bw / 2, base - 13, years)
        c.setFont("Helvetica", 7.5)
        c.setFillColor(MUTED)
        c.drawCentredString(bx + bw / 2, base - 23, measure)


def _chorus_table(c, x: float, top: float, width: float) -> float:
    y = top
    for what, finding, source in CHORUS_TABLE:
        c.setFont("Helvetica-Bold", 8.8)
        c.setFillColor(INK)
        c.drawString(x, y, what)
        ny = _wrap(c, finding, x + 160, y, width - 330, size=8.5)
        c.setFont("Helvetica", 7.5)
        c.setFillColor(MUTED)
        if source:
            c.drawRightString(x + width, y, source)
        y = min(ny, y - 11) - 6
        c.setStrokeColor(colors.HexColor("#ececec"))
        c.setLineWidth(0.5)
        c.line(x, y + 8, x + width, y + 8)
    return y


WORKSHOP_ROMANS = ["I", "ii", "iii", "IV", "V", "vi"]
_SYMBOL_ROMAN = {"C": "I", "C7": "I", "Dm": "ii", "Dm7": "ii", "D7": "ii", "Em": "iii", "E7": "iii", "F": "IV",
                 "Fm": "IV", "G": "V", "G7": "V", "Am": "vi", "Am7": "vi", "A7": "vi"}


def workshop_start() -> dict:
    """Jingle Bells' verse and chorus in 4/4, in eighth notes, a chord per bar."""
    _, _, melody, chords = TUNES["jingle-bells"]
    out = {}
    for name, start in (("verse", 0), ("chorus", 32)):
        notes = []
        for t, d, p in melody:
            if start <= t < start + 32 and abs((t * 2) - round(t * 2)) < 1e-6:
                step = [0, 2, 4, 5, 7, 9, 11].index(p % 12) + 7 * (p // 12 - 5) if p % 12 in (0, 2, 4, 5, 7, 9, 11) else None
                if step is None:
                    continue
                notes.append({"s": step, "t": t - start, "d": max(0.5, round(d * 2) / 2)})
        for i, n in enumerate(notes[:-1]):
            n["d"] = min(n["d"], notes[i + 1]["t"] - n["t"])
        bars = []
        for b in range(8):  # the chord that sounds longest in each bar; the last bar comes home
            a, z = start + 4 * b, start + 4 * b + 4
            time: dict[str, float] = {}
            for t, d, sym, *_ in chords:
                overlap = min(t + d, z) - max(t, a)
                if overlap > 1e-9:
                    roman = _SYMBOL_ROMAN.get(sym, "I")
                    time[roman] = time.get(roman, 0) + overlap
            bars.append("I" if b == 7 else max(time, key=time.get) if time else "I")
        out[name] = {"notes": notes, "chords": bars}
    return out


def lab_start_rows(kind: str) -> list[dict]:
    """What each lab starts with (as the PDF prints it)."""
    if kind == "lab-motif":
        return [labs.with_pitches(r) for r in labs.motif_recipe(MOTIF_START, "sentence")]
    if kind == "lab-skeleton":
        row = labs.skeleton(SKELETON_START)
        rows = [row]
        for op in ("repetition", "passing", "upper", "anticipation"):
            row = labs.DECORATIONS[op](row)
            rows.append(row)
        return [labs.with_pitches(r) for r in rows]
    if kind == "lab-expectation":
        tune = EXPECTATION_START
        return [{"label": "A tune, and how expected each note was", "notes": [
            {"pitch": p, "t": float(i), "d": 1.0, "s": [0, 2, 4, 5, 7, 9, 11].index(p % 12) if p % 12 in [0, 2, 4, 5, 7, 9, 11] else 0,
             "bits": b} for i, (p, b) in enumerate(zip(tune, labs.tune_bits(tune)))], "chords": [], "chordNames": [],
            "length": float(len(tune))}]
    if kind == "lab-figures":
        mel = labs.blues_melody(labs.BLUES_START)
        chords = labs.blues_chords()
        return [{"label": f"Bars {4 * k + 1}–{4 * k + 4}: {['a', 'a again, over IV', 'b'][k]}",
                 "notes": [{**n, "t": n["t"] - 16 * k} for n in mel if 16 * k <= n["t"] < 16 * k + 16],
                 "chordNames": [[b - 16 * k, labs.chord_symbol(r)] for b, r in chords if 16 * k <= b < 16 * k + 16],
                 "length": 16.0} for k in range(3)]
    if kind == "workshop":
        start = workshop_start()
        return [{"label": f"{name.title()} (Jingle Bells)", "length": 32.0,
                 "notes": [{"pitch": labs.pitch(n), "t": n["t"], "d": n["d"]} for n in start[name]["notes"]],
                 "chordNames": [[4.0 * b, labs.chord_symbol(r)] for b, r in enumerate(start[name]["chords"])]}
                for name in ("verse", "chorus")]
    if kind == "lab-words":
        r = labs.set_words(labs.syllables(WORDS_START), push=None)
        return [{"label": f"“{WORDS_START}”", "notes": [{**n, "pitch": labs.pitch(n) + 12} for n in r["notes"]],
                 "chords": [], "chordNames": [], "length": 8.0}]
    return []


def _lab_rows(c, kind: str, x: float, top: float, width: float, height: float) -> None:
    rows = lab_start_rows(kind)
    c.setFont("Helvetica-Bold", 9.5)
    c.setFillColor(INK)
    c.drawString(x, top, "An example, built step by step" if kind in ("lab-motif", "lab-skeleton") else "An example")
    y = top - 12
    each = min(64.0, (height - 12) / max(len(rows), 1))
    for r in rows:
        draw_lab_row(c, r, x, y, width, each - 6)
        y -= each


def draw_lab_row(c, r: dict, x: float, top: float, width: float, height: float) -> None:
    """One row of a lab: its name on the left, its notes as a little roll, chord names above."""
    label_w = 150
    _wrap(c, r["label"], x, top - 10, label_w - 10, "Helvetica-Bold", 8.2)
    notes = r["notes"]
    if not notes:
        return
    pitches = [n["pitch"] for n in notes]
    lo, hi = min(pitches) - 1, max(pitches) + 1
    lanes = hi - lo + 1
    names_h = 10 if r.get("chordNames") else 2
    lane_h = min(8.0, (height - names_h) / lanes)
    rx, rw = x + label_w, width - label_w
    bw = rw / max(r["length"], 1)
    c.setFillColor(colors.HexColor("#fafafa"))
    c.rect(rx, top - names_h - lanes * lane_h, rw, lanes * lane_h, stroke=0, fill=1)
    c.setStrokeColor(colors.HexColor("#d8d8d8"))
    c.setLineWidth(0.4)
    for b in range(int(r["length"]) + 1):
        c.line(rx + b * bw, top - names_h, rx + b * bw, top - names_h - lanes * lane_h)
    for n in notes:
        y = top - names_h - (hi - n["pitch"] + 1) * lane_h
        c.setFillColor(_degree_color(n["pitch"]))
        c.roundRect(rx + n["t"] * bw + 0.5, y + 0.3, max(n["d"] * bw - 1, 1), lane_h - 0.6, 1, stroke=0, fill=1)
        label = n.get("syl") or (f"{n['bits']:.1f}" if "bits" in n else "")
        if label:
            c.setFont("Helvetica-Bold", 6.5)
            c.setFillColor(INK)
            c.drawString(rx + n["t"] * bw + 1.5, y + lane_h + 1.5, label)
    c.setFont("Helvetica-Bold", 6.8)
    c.setFillColor(MUTED)
    for b, name in r.get("chordNames", []):
        c.drawString(rx + b * bw + 1.5, top - 7, name)


def write_lab_pdf(page_id: str, rows: list[dict], path: Path) -> None:
    """One lab page, with the rows the student built in place of the example."""
    p = PAGE_BY_ID[page_id]
    c = NumberedCanvas(str(path), pagesize=(PAGE_W, PAGE_H))
    c.setTitle(p.title)
    y = draw_page_header(c, p.title, "Songwriting: what you built")
    c.setFont("Helvetica-Bold", 22)
    c.setFillColor(INK)
    c.drawString(MARGIN, y - 8, p.title)
    ty = _wrap(c, p.summary, MARGIN, y - 28, PAGE_W - 2 * MARGIN, "Helvetica-Bold", 11, color=MUTED) - 10
    clean = []
    for r in rows:
        notes = [{"pitch": int(n["pitch"]), "t": float(n["t"]), "d": float(n["d"]),
                  **({"syl": str(n["syl"])[:12]} if n.get("syl") else {})} for n in r.get("notes", []) if "pitch" in n]
        clean.append({"label": str(r.get("label", ""))[:60], "notes": notes, "length": float(r.get("length", 4)),
                      "chordNames": [[float(b), str(name)[:8]] for b, name in r.get("chordNames", [])]})
    each = min(70.0, (ty - MARGIN) / max(len(clean), 1))
    for r in clean:
        draw_lab_row(c, r, MARGIN, ty, PAGE_W - 2 * MARGIN, each - 8)
        ty -= each
    c.save()


def contents_page(c, total: int) -> None:
    data = contents()
    y = draw_page_header(c, data["title"], page_count_label(LABEL, 1, total))
    c.setFont("Helvetica-Bold", 24)
    c.setFillColor(INK)
    c.drawString(MARGIN, y - 10, data["heading"])
    ty = _wrap(c, data["intro"], MARGIN, y - 32, 560, size=10, color=MUTED) - 12
    cols = len(CHAPTERS)
    gap = 14
    cw = (PAGE_W - 2 * MARGIN - gap * (cols - 1)) / cols
    for i, ch in enumerate(data["chapters"]):
        cx = MARGIN + i * (cw + gap)
        c.setFillColor(colors.HexColor(["#3E63DD", "#E5484D", "#F76B15", "#8E4EC6", "#30A46C"][i]))
        c.roundRect(cx, ty - 4, cw, 4, 2, stroke=0, fill=1)
        c.setFont("Helvetica-Bold", 11)
        c.setFillColor(INK)
        c.drawString(cx, ty - 20, ch["title"])
        py = _wrap(c, ch["blurb"], cx, ty - 33, cw, size=7.8, color=MUTED) - 6
        for pg in ch["pages"]:
            c.setFont("Helvetica", 8.8)
            c.setFillColor(INK)
            py = _wrap(c, pg["title"], cx, py, cw - 26, size=8.8) + 11.6
            c.setFont("Helvetica", 7.5)
            c.setFillColor(MUTED)
            c.drawRightString(cx + cw, py, str(pg["page"]))
            py -= 15


def write_songwriting(path: Path) -> int:
    c = NumberedCanvas(str(path), pagesize=(PAGE_W, PAGE_H))
    c.setTitle("Songwriting")
    total = len(PAGES) + 1
    contents_page(c, total)
    for i, p in enumerate(PAGES):
        c.showPage()
        notes_page(c, p, i + 2, total)
    c.save()
    return total
