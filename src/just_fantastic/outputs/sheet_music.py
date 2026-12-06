# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Sheet music PDF output.

Two layouts, both built with music21 and engraved to PDF by MuseScore
(music21 itself cannot draw notation):

  full score  melody staff with chord names above, plus a staff of chord voicings
  lead sheet  fake-book style: one melody staff, bold chord names above,
              section labels, four bars per line

Title, artist and tempo appear at the top of both.
"""

from __future__ import annotations

import contextlib
import json
import os
import shutil
import subprocess
import tempfile
from fractions import Fraction
from pathlib import Path

from just_fantastic import JustFantasticError


class SheetMusicError(JustFantasticError):
    """MuseScore couldn't make a sheet music PDF. The CLI logs these and
    carries on with the song's other outputs."""
from just_fantastic.model import Song

ENGINES = ["music21"]
LEAD_SHEET_BARS_PER_LINE = 4

# Places MuseScore is commonly installed, newest first.
_MUSESCORE_CANDIDATES = [
    "/Applications/MuseScore 4.app/Contents/MacOS/mscore",
    "/Applications/MuseScore 3.app/Contents/MacOS/mscore",
    "mscore4portable",
    "mscore4",
    "mscore",
    "musescore4",
    "musescore",
    "MuseScore4",
    "MuseScore3",
]


def find_musescore() -> str | None:
    env = os.environ.get("MUSESCORE_PATH")
    if env:
        return env
    for candidate in _MUSESCORE_CANDIDATES:
        if os.path.isabs(candidate):
            if os.access(candidate, os.X_OK):
                return candidate
        elif found := shutil.which(candidate):
            return found
    return None


def _q(beats: float) -> Fraction:
    """Snap float beat values to exact fractions so music21 can notate
    triplets and dotted values cleanly."""
    return Fraction(beats).limit_denominator(12)


def _mode(scale: str) -> str:
    s = scale.lower().replace(" ", "")
    return {"ionian": "major", "aeolian": "minor"}.get(s, s if s in (
        "major", "minor", "dorian", "phrygian", "lydian", "mixolydian", "locrian") else "major")


def _pitch(midi: int, name: str):
    """A music21 Pitch for a MIDI number, spelled as ``name`` when given."""
    from music21 import pitch

    if not name:
        return pitch.Pitch(midi=midi)
    # music21 writes flats as "-" ("Abb" -> "A--", "Eb" -> "E-")
    m21_name = name[0] + name[1:].replace("b", "-")
    try:
        p = pitch.Pitch(m21_name)
    except Exception:  # an odd spelling: fall back to the plain pitch
        return pitch.Pitch(midi=midi)
    p.octave = 4
    p.octave += (midi - p.midi) // 12
    if p.midi != midi:  # spelling didn't match the pitch; trust the number
        return pitch.Pitch(midi=midi)
    return p


def _changes(items, key):
    """Drop entries that repeat the previous value (e.g. 4/4 at every section)."""
    last = object()
    for item in items:
        if key(item) != last:
            last = key(item)
            yield item


def _title(song: Song, lead_sheet: bool = False) -> str:
    """'Jump' for sheet music; 'Jump: Lead Sheet', or 'Jump: Lead Sheet (C)'
    when transposed, for lead sheets (the song always comes first). Parenthesized parts of the song's own
    title are left off so it fits on the page."""
    title = song.display_title + (f" – {song.part.title()}" if song.part != "all" else "")
    if lead_sheet:
        title += ": Lead Sheet"
    if song.transposed_to:
        title += f" ({song.transposed_to})"
    return title


def _follow_register(measures) -> None:
    """Bass clef while the melody is low, treble when it climbs, so a tune
    like Grieg's Mountain King isn't buried in ledger lines. A bar switches
    only when it is clearly in the other range."""
    from music21 import clef

    current = "treble"
    for m in measures:
        pitches = [p.midi for n in m.notes for p in n.pitches]
        if not pitches:
            continue
        avg = sum(pitches) / len(pitches)
        want = "bass" if avg < 53 else ("treble" if avg > 59 else current)
        if want != current:
            for c in m.getElementsByClass(clef.Clef):
                m.remove(c)
            m.insert(0, clef.BassClef() if want == "bass" else clef.TrebleClef())
            current = want


def tidy_rhythm(song: Song) -> Song:
    """A copy of the song with each beat's notes snapped to one simple grid,
    sixteenths or eighth-note triplets, whichever fits that beat best. MIDI
    files often mix the two inside a beat (a sixteenth, then a note 5/12 of a
    beat long), which music21 can only write as tuplets inside tuplets, and
    MuseScore won't open those. Only the sheet music uses this; the MIDI and
    piano roll keep the original timing."""
    import math
    from dataclasses import replace

    def boundaries_in(beat: int) -> list[float]:
        return [t for n in song.melody for t in (n.start, n.start + n.duration) if beat <= t < beat + 1]

    grid: dict[int, int] = {}

    def snap(t: float) -> float:
        beat = math.floor(t + 1e-9)
        if beat not in grid:
            times = boundaries_in(beat)
            err = {d: sum(abs(x - round(x * d) / d) for x in times) for d in (4, 3)}
            grid[beat] = 4 if err[4] <= err[3] + 1e-9 else 3
        d = grid[beat]
        return round(t * d) / d

    melody = []
    for n in song.melody:
        start, end = snap(n.start), snap(n.start + n.duration)
        if end - start > 1e-9:
            melody.append(replace(n, start=start, duration=end - start))
    return replace(song, melody=melody)


def beat_pieces(start: float, length: float) -> list[tuple[float, float]]:
    """``(start, length)`` as it can be written: unchanged when it sits on the
    sixteenth-note grid or stays inside one beat, otherwise split at each beat
    it crosses (a triplet length across a beat would need nested tuplets,
    which MuseScore can't open)."""
    end = start + length

    def on_sixteenths(t: float) -> bool:
        return abs(t * 4 - round(t * 4)) < 1e-6

    if (on_sixteenths(start) and on_sixteenths(end)) or int(start + 1e-6) == int(end - 1e-6):
        return [(start, length)]
    pieces, t = [], start
    while t < end - 1e-6:
        nxt = min(end, float(int(t + 1e-6) + 1))
        pieces.append((t, nxt - t))
        t = nxt
    return pieces


def build_score(song: Song, lead_sheet: bool = False):
    """Build a music21 Score from a Song (no rendering). Pass a condensed song
    (see just_fantastic.repeats) to get repeat signs.

    lead_sheet=False, full arrangement: melody staff + chord-voicing staff
    lead_sheet=False, easy arrangement: piano grand staff, right hand melody,
                                        left hand root + fifth
    lead_sheet=True: melody only, bold chord names, section labels,
                     four bars per line
    """
    from music21 import (bar, chord, clef, expressions, instrument, key, layout, metadata,
                         meter, note, stream, tempo)

    from just_fantastic.arrange import left_hand

    song = tidy_rhythm(song)
    easy = song.arrangement == "easy"
    score = stream.Score()
    score.metadata = metadata.Metadata()
    score.metadata.title = _title(song, lead_sheet)
    score.metadata.composer = song.artist

    def make_part(name: str, abbreviation: str) -> stream.Part:
        part = stream.Part(id=(name or "melody").lower().replace(" ", "-"))
        inst = instrument.Piano()
        inst.partName, inst.partAbbreviation = name, abbreviation
        inst.instrumentName, inst.instrumentAbbreviation = name, abbreviation
        part.insert(0, inst)
        part.partName, part.partAbbreviation = name, abbreviation
        return part

    if lead_sheet:
        melody = make_part("", "")
        parts = [melody]
    elif easy:
        melody = make_part("Right hand", "R.H.")
        chords = make_part("Left hand", "L.H.")
        parts = [melody, chords]
    else:
        melody = make_part("Melody", "Mel.")
        chords = make_part("Chords", "Ch.")
        parts = [melody, chords]

    for part in parts:
        for ts in _changes(song.time_signatures, lambda t: (t.numerator, t.denominator)):
            part.insert(_q(ts.beat), meter.TimeSignature(f"{ts.numerator}/{ts.denominator}"))
        for k in _changes(song.keys, lambda k: (k.tonic, _mode(k.scale))):
            try:
                part.insert(_q(k.beat), key.Key(k.tonic, _mode(k.scale)))
            except Exception:  # odd spellings: skip the key signature, notes are still right
                pass

    for t in _changes(song.tempos, lambda t: t.bpm):
        melody.insert(_q(t.beat), tempo.MetronomeMark(number=t.bpm))

    if len(song.sections) > 1:
        for s in song.sections:
            melody.insert(_q(s.beat), expressions.RehearsalMark(s.name))

    # notes, and the rests between them, split at the beat where a triplet
    # length would otherwise cross it (written as tied notes, as on paper)
    from music21 import tie as m21tie
    cursor = 0.0
    for n in song.melody:
        if n.start > cursor + 1e-6:
            for start, length in beat_pieces(cursor, n.start - cursor):
                melody.insert(_q(start), note.Rest(quarterLength=_q(length)))
        pieces = beat_pieces(n.start, n.duration)
        for i, (start, length) in enumerate(pieces):
            m21 = note.Note(_pitch(n.pitch, n.name))
            m21.quarterLength = _q(length)
            if len(pieces) > 1:
                m21.tie = m21tie.Tie("start" if i == 0 else "stop" if i == len(pieces) - 1 else "continue")
            melody.insert(_q(start), m21)
        cursor = max(cursor, n.start + n.duration)

    previous_label = None
    previous_end = None
    for c in song.chords:
        # don't repeat a chord name that's still sounding (e.g. C, Cmaj7sus2, C are all "C")
        same_as_before = (c.label == previous_label and previous_end is not None
                          and abs(previous_end - c.start) < 1e-6)
        previous_label, previous_end = c.label, c.start + c.duration
        if not lead_sheet:
            if easy:
                pitches, names = left_hand(c)
            else:
                pitches = c.pitches
                names = c.note_names if len(c.note_names) == len(c.pitches) else [""] * len(c.pitches)
            pieces = beat_pieces(c.start, c.duration)  # split at the beat like the melody's notes
            for i, (start, length) in enumerate(pieces):
                m21 = chord.Chord([_pitch(p, nm) for p, nm in zip(pitches, names)])
                m21.quarterLength = _q(length)
                if len(pieces) > 1:
                    m21.tie = m21tie.Tie("start" if i == 0 else "stop" if i == len(pieces) - 1 else "continue")
                chords.insert(_q(start), m21)
        if c.label and not same_as_before:
            label = expressions.TextExpression(c.label)
            label.placement = "above"
            if lead_sheet or easy:
                label.style.fontWeight = "bold"
                label.style.fontSize = 13
            melody.insert(_q(c.start), label)

    melody.insert(0, clef.TrebleClef())
    if not lead_sheet:
        chords.insert(0, clef.BassClef() if (easy or _mostly_low(song)) else clef.TrebleClef())

    end = _q(song.end)
    # every staff must run to the same final bar line, or MuseScore gives up
    # (chords often stop before the melody's last notes)
    bars = song.bar_starts()
    full_end = _q(bars[-1] + song.beats_per_bar(bars[-1]))
    for part in parts:
        if part.highestTime < full_end:
            for start, length in beat_pieces(float(part.highestTime), float(full_end - part.highestTime)):
                part.insert(_q(start), note.Rest(quarterLength=_q(length)))
    end = full_end
    for part in parts:
        # measures, ties across barlines, rests in the gaps, and accidentals
        # relative to the key signature
        part.makeNotation(inPlace=True)
        part.makeRests(fillGaps=True, inPlace=True, timeRangeFromBarDuration=True, refStreamOrTimeRange=[0, end])
        measures = list(part.getElementsByClass(stream.Measure))
        if part is melody:
            _follow_register(measures)
        for r in song.repeats:
            for m in measures:
                if abs(float(m.offset) - r.start) < 1e-6:
                    m.leftBarline = bar.Repeat(direction="start")
                    if part is melody:
                        text = expressions.TextExpression(f"Play {r.times}×")
                        text.placement = "above"
                        text.style.fontStyle = "italic"
                        m.insert(0, text)
                if abs(float(m.offset + m.barDuration.quarterLength) - r.end) < 1e-6:
                    m.rightBarline = bar.Repeat(direction="end", times=r.times)
        if lead_sheet:
            for i, m in enumerate(measures):
                if i and i % LEAD_SHEET_BARS_PER_LINE == 0:
                    m.insert(0, layout.SystemLayout(isNew=True))
        score.insert(0, part)

    if easy and not lead_sheet:
        score.insert(0, layout.StaffGroup(parts, name="Piano", abbreviation="Pno.", symbol="brace", barTogether=True))
    return score


def _mostly_low(song: Song) -> bool:
    pitches = [p for c in song.chords for p in c.pitches]
    return bool(pitches) and sum(pitches) / len(pitches) < 60


# Elements that come before <notehead> inside a MusicXML <note>.
_BEFORE_NOTEHEAD = {"grace", "chord", "pitch", "unpitched", "rest", "duration", "tie", "cue", "instrument",
                    "footnote", "level", "voice", "type", "dot", "accidental", "time-modification", "stem"}


def add_letter_noteheads(xml_path: Path) -> None:
    """Write each note's letter name inside its notehead ("EZ Play" style)."""
    import xml.etree.ElementTree as ET

    tree = ET.parse(xml_path)
    for n in tree.iter("note"):
        p = n.find("pitch")
        if p is None:
            continue
        alter = int(float(p.findtext("alter", "0")))
        text = p.findtext("step", "") + ("#" * alter if alter > 0 else "b" * -alter)
        children = list(n)
        pos = 0
        for i, child in enumerate(children):
            if child.tag in _BEFORE_NOTEHEAD:
                pos = i + 1
        head = n.find("notehead")
        if head is None:
            head = ET.Element("notehead")
            head.text = "normal"
            n.insert(pos, head)
        nt = ET.Element("notehead-text")
        ET.SubElement(nt, "display-text").text = text
        n.insert(list(n).index(head) + 1, nt)
    tree.write(xml_path, encoding="UTF-8", xml_declaration=True)


# MuseScore style for every PDF it renders: titles in Helvetica Bold at 18pt
# (MuseScore's default is 22pt serif, too big for long song names), matching
# the PDFs just_fantastic draws itself, and a smaller composer line.
MUSESCORE_STYLE = """<?xml version="1.0" encoding="UTF-8"?>
<museScore version="4.40">
  <Style>
    <titleFontFace>Arial</titleFontFace>
    <titleFontSize>18</titleFontSize>
    <titleFontStyle>1</titleFontStyle>
    <subTitleFontFace>Arial</subTitleFontFace>
    <subTitleFontSize>12</subTitleFontSize>
    <composerFontFace>Arial</composerFontFace>
    <composerFontSize>10</composerFontSize>
  </Style>
</museScore>
"""


def _style_file(folder: Path) -> Path:
    path = Path(folder) / "just_fantastic.mss"
    if not path.exists():
        path.write_text(MUSESCORE_STYLE, encoding="utf-8")
    return path


# While batch_rendering() is active, PDFs are queued and rendered together in
# one MuseScore run (one launch, so its Dock icon appears once, not per file).
_queue: list[tuple[Path, Path]] | None = None
_queue_dir: Path | None = None


@contextlib.contextmanager
def batch_rendering():
    """Queue every sheet music PDF written inside the block, then render them
    all with a single MuseScore run when the block ends."""
    global _queue, _queue_dir
    if _queue is not None:  # already batching
        yield
        return
    with tempfile.TemporaryDirectory(prefix="just_fantastic_") as tmp:
        _queue, _queue_dir = [], Path(tmp)
        try:
            yield
            _flush()
        finally:
            _queue, _queue_dir = None, None


def _run_musescore(args: list[str]) -> subprocess.CompletedProcess:
    musescore = find_musescore()
    if not musescore:
        raise JustFantasticError(
            "rendering sheet music to PDF needs MuseScore. Install it with "
            "'brew install --cask musescore' (or from musescore.org), or set MUSESCORE_PATH "
            "to the mscore executable"
        )
    try:
        return subprocess.run([musescore, *args], capture_output=True, text=True, timeout=600)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise JustFantasticError(f"could not run MuseScore ({musescore}): {exc}") from exc


def _flush() -> None:
    if not _queue:
        return
    job = _queue_dir / "job.json"
    job.write_text(json.dumps([{"in": str(xml), "out": str(pdf)} for xml, pdf in _queue]))
    for _, pdf in _queue:
        if pdf.exists():
            pdf.unlink()  # so a stale file can't hide a failure
    result = _run_musescore(["-S", str(_style_file(_queue_dir)), "-j", str(job)])
    missing = [str(pdf) for _, pdf in _queue if not pdf.is_file()]
    if result.returncode != 0 or missing:
        detail = (result.stderr or result.stdout).strip().splitlines()[-5:]
        raise SheetMusicError(f"MuseScore failed to write {', '.join(missing) or 'the PDFs'}: " + " | ".join(detail))


def _render(score, path: str | os.PathLike, engine: str, letter_noteheads: bool = False) -> None:
    if _queue is not None:  # inside batch_rendering(): write the MusicXML now, render later
        if engine not in ENGINES:
            raise JustFantasticError(f"sheet music engine {engine!r} is not supported (available: {', '.join(ENGINES)})")
        xml = _queue_dir / f"score{len(_queue)}.musicxml"
        score.write("musicxml", fp=str(xml))
        if letter_noteheads:
            add_letter_noteheads(xml)
        _queue.append((xml, Path(path).resolve()))
        return
    if engine not in ENGINES:
        raise JustFantasticError(f"sheet music engine {engine!r} is not supported (available: {', '.join(ENGINES)})")

    musescore = find_musescore()
    if not musescore:
        raise JustFantasticError(
            "rendering sheet music to PDF needs MuseScore. Install it with "
            "'brew install --cask musescore' (or from musescore.org), or set MUSESCORE_PATH "
            "to the mscore executable"
        )

    with tempfile.TemporaryDirectory(prefix="just_fantastic_") as tmp:
        xml = Path(tmp) / "score.musicxml"
        score.write("musicxml", fp=str(xml))
        if letter_noteheads:
            add_letter_noteheads(xml)
        try:
            result = subprocess.run(
                [musescore, "-S", str(_style_file(Path(tmp))), "-o", str(path), str(xml)],
                capture_output=True, text=True, timeout=300,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise JustFantasticError(f"could not run MuseScore ({musescore}): {exc}") from exc
        if result.returncode != 0 or not Path(path).is_file():
            detail = (result.stderr or result.stdout).strip().splitlines()[-5:]
            raise SheetMusicError("MuseScore failed to write the PDF: " + " | ".join(detail))


def _check_engine(engine: str) -> None:
    if engine not in ENGINES:
        raise JustFantasticError(f"sheet music engine {engine!r} is not supported (available: {', '.join(ENGINES)})")


def write_sheet_music(song: Song, path: str | os.PathLike, engine: str = "music21") -> None:
    """Full score (melody + chord voicings), or the easy piano arrangement.
    Back-to-back repeats are written once with repeat signs."""
    from just_fantastic.repeats import condense

    _check_engine(engine)
    _render(build_score(condense(song)), path, engine, letter_noteheads=song.arrangement == "easy")


def write_lead_sheet(song: Song, path: str | os.PathLike, engine: str = "music21") -> None:
    """Fake-book style lead sheet: melody + chord names, repeats written once."""
    from just_fantastic.repeats import condense

    _check_engine(engine)
    _render(build_score(condense(song), lead_sheet=True), path, engine,
            letter_noteheads=song.arrangement == "easy")
