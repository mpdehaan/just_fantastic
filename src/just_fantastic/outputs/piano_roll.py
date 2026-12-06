# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Piano-roll PDF: the melody drawn as colored bars on a pitch grid (one color
per scale degree), with counting and a lane of chord names underneath,
followed by the chord chart.

Styles:
  scale      (default) one row per letter name, C to B (the white keys).
             Sharps and flats share their letter's row (F and F# are both on
             F) and are written on the note; notes outside the key have a
             dashed outline.
  chromatic  one row per semitone, black-key rows shaded

Note labels: letters (C, D#), scale degrees (1, #2) or solfege (do, ri).
Back-to-back repeats are drawn once with "play N×".
"""

from __future__ import annotations

import re

import os

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.pdfgen import canvas

from just_fantastic.outputs.pdf import NumberedCanvas

from just_fantastic.model import Note, Song
from just_fantastic.outputs.chord_chart import _draw_keyboard, draw_chord_pages
from just_fantastic.outputs.palette import CHROMATIC, DEGREE_COLORS, INK, LIGHT_TEXT_ON, MUTED, degree_of, tint
from just_fantastic.repeats import condense
from just_fantastic.theory import scale_steps, spell, tonic_pitch_class

STYLES = ["scale", "chromatic"]
NOTE_LABELS = ["letters", "degrees", "solfege"]

PAGE_W, PAGE_H = landscape(letter)
MARGIN = 32
LABEL_W = 34  # pitch labels on the left
BARS_PER_ROW = 4
KEY_ROW_H = 46  # header row per key: a labelled one-octave keyboard
KEY_WHITE_W = 22  # width of a white key in the header keyboards
_BLACK = (1, 3, 6, 8, 10)
KEY_SLOT_GAP = 28  # space between keyboards sharing a header line
TOP_H = 24  # bar numbers, sections, key changes and repeat brackets above each row
COUNT_H = 11  # "1 & 2 &" under each row
CHORD_LANE_H = 30
ROW_GAP = 14
CHORD_STRIP_H = 52  # the chords used on a page, drawn on small keyboards along the bottom
CHORD_CELL_MAX_W = 104

GRID = colors.HexColor("#e4e4e4")
BAR_LINE = colors.HexColor("#9a9a9a")
BLACK_ROW = colors.HexColor("#f4f4f6")
TONIC_ROW = colors.HexColor("#fbf0f0")
REPEAT = colors.HexColor("#3d63dd")

_LETTERS = "CDEFGAB"
_NATURAL = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
_PC_SHARPS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
_PC_FLATS = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
_SOLFEGE = ["do", "re", "mi", "fa", "sol", "la", "ti"]
_SOLFEGE_RAISED = {1: "di", 2: "ri", 4: "fi", 5: "si", 6: "li"}
_SOLFEGE_LOWERED = {2: "ra", 3: "me", 5: "se", 6: "le", 7: "te"}

# ---------------------------------------------------------------- note math

def _flat_key(tonic: str) -> bool:
    return "b" in tonic[1:] or tonic == "F"


def _spelled(n: Note, flats: bool) -> str:
    return n.name or (_PC_FLATS if flats else _PC_SHARPS)[n.pitch % 12]


def _accidental(name: str) -> int:
    return name.count("#") - name.count("b")


def _diatonic_index(name: str, pitch: int) -> int:
    """Rows in scale view are letter names: 7 per octave, C4 -> 35, D4 -> 36 ..."""
    letter = name[0].upper()
    natural_pitch = pitch - _accidental(name)
    octave = (natural_pitch - _NATURAL[letter]) // 12
    return octave * 7 + _LETTERS.index(letter)


def _scale_note(tonic: str, scale: str, letter: str) -> tuple[int, str]:
    """(degree, spelled name) of the key's scale note with this letter."""
    d = (_LETTERS.index(letter) - _LETTERS.index(tonic[0].upper())) % 7 + 1
    steps = scale_steps(scale)
    return d, spell(tonic, d - 1, steps[d - 1])


def note_label(n: Note, tonic: str, scale: str, mode: str) -> str:
    name = _spelled(n, _flat_key(tonic))
    if mode == "letters":
        return name
    d, scale_name = _scale_note(tonic, scale, name[0].upper())
    diff = _accidental(name) - _accidental(scale_name)
    if mode == "degrees":
        return ("#" * diff if diff > 0 else "b" * -diff) + str(d)
    if diff == 0:
        return _SOLFEGE[d - 1]
    if diff == 1 and d in _SOLFEGE_RAISED:
        return _SOLFEGE_RAISED[d]
    if diff == -1 and d in _SOLFEGE_LOWERED:
        return _SOLFEGE_LOWERED[d]
    return _SOLFEGE[d - 1] + ("#" if diff > 0 else "b")


def _fit_text(c: canvas.Canvas, text: str, font: str, size: float, width: float) -> float | None:
    """Largest font size <= size that fits, or None if it won't fit at 5.5pt."""
    while size >= 5.5:
        if c.stringWidth(text, font, size) <= width:
            return size
        size -= 0.5
    return None


# ---------------------------------------------------------------- drawing

def _key_chips(c: canvas.Canvas, x: float, y: float, tonic: str, scale: str, size: float = 8,
               label_w: float | None = None) -> float:
    """Draw 'C major scale: [C][D]...' as colored chips; returns the x after
    them. ``label_w`` reserves a fixed width for the label so chips for
    several keys line up."""
    c.setFont("Helvetica-Bold", size)
    c.setFillColor(INK)
    label = f"{tonic} {scale} scale:"
    c.drawString(x, y, label)
    x += (label_w if label_w is not None else c.stringWidth(label, "Helvetica-Bold", size)) + 5
    steps = scale_steps(scale)
    for d in range(1, 8):
        text = spell(tonic, d - 1, steps[d - 1])
        w = max(c.stringWidth(text, "Helvetica-Bold", size), c.stringWidth("C#", "Helvetica-Bold", size)) + 6
        c.setFillColor(DEGREE_COLORS[d])
        c.roundRect(x, y - 2.5, w, size + 3, 2, stroke=0, fill=1)
        c.setFillColor(INK if d in LIGHT_TEXT_ON else colors.white)
        c.drawCentredString(x + w / 2, y, text)
        x += w + 2
    return x


def _keyboard_span(keys: list[tuple[str, str]]) -> tuple[int, int, int]:
    """(lo, hi, white keys): one stretch of keys that holds an octave from
    every key's tonic, so all the keyboards on a page are the same width and
    line up key for key."""
    tonics = [60 + tonic_pitch_class(t) for t, _ in keys]
    lo = min(tonics)
    while lo % 12 in _BLACK:
        lo -= 1
    hi = max(tonics) + 11
    while hi % 12 in _BLACK:
        hi += 1
    return lo, hi, sum(1 for p in range(lo, hi + 1) if p % 12 not in _BLACK)


def _keyboard_slot(c: canvas.Canvas, keys: list[tuple[str, str]]) -> tuple[float, float]:
    """(label width, slot width) for one key's labelled keyboard."""
    label_w = max(c.stringWidth(f"{t} {s}", "Helvetica-Bold", 10) for t, s in keys)
    return label_w, label_w + 10 + KEY_WHITE_W * _keyboard_span(keys)[2] + KEY_SLOT_GAP


def _keyboard_lines(c: canvas.Canvas, keys: list[tuple[str, str]]) -> list[list[tuple[str, str]]]:
    """Keys grouped into header lines, as many side by side as fit."""
    _, slot = _keyboard_slot(c, keys)
    per_line = max(1, int((PAGE_W - 2 * MARGIN + KEY_SLOT_GAP) // slot))
    return [keys[i:i + per_line] for i in range(0, len(keys), per_line)]


def _draw_keyboards(c: canvas.Canvas, x: float, top: float, keys: list[tuple[str, str]],
                    outside: dict[tuple[str, str], dict[int, str]] | None = None) -> None:
    """A labelled one-octave keyboard for each key, starting at its tonic:
    scale notes in their degree color with letter and number. ``outside``
    maps a key to the out-of-key notes played in it (pitch class -> name);
    those keys are grey and named, the rest are left plain."""
    outside = outside or {}
    lo, hi, whites = _keyboard_span(keys)
    label_w, slot = _keyboard_slot(c, keys)
    kb_h = KEY_ROW_H - 8
    for line_no, line in enumerate(_keyboard_lines(c, keys)):
        kb_top = top - line_no * KEY_ROW_H
        for col, (tonic, scale) in enumerate(line):
            sx = x + col * slot
            t = 60 + tonic_pitch_class(tonic)
            steps = scale_steps(scale)
            played_outside = outside.get((tonic, scale), {})
            fills, labels, dark = {}, {}, set()
            for p in range(t, t + 12):
                rel = (p - t) % 12
                if rel in steps:
                    d = steps.index(rel) + 1
                    fills[p] = DEGREE_COLORS[d]
                    labels[p] = f"{spell(tonic, d - 1, rel)}\n{d}"
                    if d in LIGHT_TEXT_ON:
                        dark.add(p)
                elif p % 12 in played_outside:
                    fills[p] = tint(CHROMATIC, 0.5)
                    labels[p] = played_outside[p % 12]
                    dark.add(p)
            c.setFillColor(INK)
            c.setFont("Helvetica-Bold", 10)
            c.drawString(sx, kb_top - kb_h / 2, f"{tonic} {scale}")
            c.setFont("Helvetica", 7)
            c.setFillColor(MUTED)
            c.drawString(sx, kb_top - kb_h / 2 - 10, "scale")
            _draw_keyboard(c, sx + label_w + 10, kb_top - kb_h, KEY_WHITE_W * whites, kb_h, lo, hi, fills,
                           labels=labels, octave_labels=False, visible=(t, t + 11), dark_text=dark,
                           label_size=7.5)


def chord_strip_items(song: Song, start: float, end: float) -> list[dict]:
    """The chords along the bottom of a learn page from ``start`` to ``end``:
    each chord played there, in order of first use, voiced and colored as the
    page draws it: {chord, pitches, names, fill}."""
    from just_fantastic.outputs.key_guide import _chord_color, _voice

    seen: dict[tuple, object] = {}
    for ch in song.chords:
        if ch.start < end - 1e-6 and ch.start + ch.duration > start + 1e-6:
            seen.setdefault((ch.label, ch.roman_label, ch.key), ch)
    triads_by_key: dict = {}
    items = []
    for ch in seen.values():
        if len(ch.triad_pcs) == 3:
            pitches, names = _voice(ch.triad_pcs), ch.triad_names
        else:
            pitches, names = sorted(ch.pitches), ch.note_names
        items.append({"chord": ch, "pitches": pitches, "names": list(names), "fill": _chord_color(ch, triads_by_key)})
    return items


def _draw_chord_strip(c: canvas.Canvas, song: Song, start: float, end: float) -> None:
    """Along the bottom of a page: each chord played on it, in order of first
    use, on a small keyboard with the chord symbol and its notes below."""
    items = chord_strip_items(song, start, end)
    if not items:
        return
    chords = [it["chord"] for it in items]
    avail = PAGE_W - 2 * MARGIN - 70
    gap = 10
    cell_w = min(CHORD_CELL_MAX_W, (avail - gap * (len(chords) - 1)) / len(chords))
    kb_h = 22
    kb_top = MARGIN + CHORD_STRIP_H - 6
    c.setFillColor(MUTED)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(MARGIN, kb_top - 10, "Chords on")
    c.drawString(MARGIN, kb_top - 20, "this page")
    c.setStrokeColor(GRID)
    c.setLineWidth(0.6)
    c.line(MARGIN, kb_top + 5, PAGE_W - MARGIN, kb_top + 5)
    for i, item in enumerate(items):
        ch, pitches, names, fill = item["chord"], item["pitches"], item["names"], item["fill"]
        x = MARGIN + 70 + i * (cell_w + gap)
        lo = 60 if min(pitches) >= 60 else 48
        _draw_keyboard(c, x, kb_top - kb_h, cell_w, kb_h, lo, lo + 23, {p: fill for p in pitches},
                       octave_labels=False)
        c.setFillColor(INK)
        size = _fit_text(c, ch.label, "Helvetica-Bold", 12, cell_w) or 6
        c.setFont("Helvetica-Bold", size)
        c.drawCentredString(x + cell_w / 2, kb_top - kb_h - 14, ch.label)
        notes = " ".join(n for n in names if n)
        nsize = _fit_text(c, notes, "Helvetica", 8, cell_w)
        if nsize:
            c.setFillColor(MUTED)
            c.setFont("Helvetica", nsize)
            c.drawCentredString(x + cell_w / 2, kb_top - kb_h - 25, notes)


def change_strip_items(song: Song, start: float, end: float) -> list[tuple]:
    """The chord changes along the bottom of a simple learn page from ``start``
    to ``end``, in the order they're played: (chord, the chord before it or
    None). A change already shown isn't repeated."""
    played = []  # chords sounding on this page, back-to-back repeats merged
    for ch in song.chords:
        if ch.start < end - 1e-6 and ch.start + ch.duration > start + 1e-6:
            if not played or played[-1].label != ch.label:
                played.append(ch)
    if not played:
        return []
    items, shown, previous = [], set(), None  # (chord, chord before it or None, starts a run)
    for ch in played:
        change = (previous.label, ch.label) if previous is not None else None
        if change is None:
            items.append((ch, None))
        elif change not in shown:
            if items and items[-1][0] is not previous:
                items.append((previous, None))  # pick up again after skipping repeats
            items.append((ch, previous))
            shown.add(change)
        previous = ch
    return items


def _draw_change_strip(c: canvas.Canvas, song: Song, start: float, end: float) -> None:
    """For the simple learn PDF, along the bottom of a page: the chord changes
    on it, in the order they're played, each chord on a small keyboard as it
    is voiced (blue keys stay from the chord before, red keys move). A change
    already shown on the page isn't repeated."""
    from just_fantastic.outputs.chord_changes import MOVE, STAY
    from just_fantastic.outputs.key_guide import _chord_color

    items = change_strip_items(song, start, end)
    if not items:
        return
    avail = PAGE_W - 2 * MARGIN - 70 - 46  # leaves the corner free for the page number
    arrow_w = 14
    cell_w = min(CHORD_CELL_MAX_W, (avail - arrow_w * (len(items) - 1)) / len(items))
    if cell_w < 46:  # too many changes for one row at a readable size: show the first ones
        fit = int((avail + arrow_w) // (46 + arrow_w))
        items, cell_w = items[:fit], 46
    kb_h = 22
    kb_top = MARGIN + CHORD_STRIP_H - 6
    c.setFillColor(MUTED)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(MARGIN, kb_top - 10, "Chord changes")
    c.drawString(MARGIN, kb_top - 20, "on this page")
    c.setFont("Helvetica", 6.5)
    c.drawString(MARGIN, kb_top - 30, "blue stays, red moves")
    c.setStrokeColor(GRID)
    c.setLineWidth(0.6)
    c.line(MARGIN, kb_top + 5, PAGE_W - MARGIN, kb_top + 5)
    triads_by_key: dict = {}
    x = MARGIN + 70
    for k, (ch, before) in enumerate(items):
        pitches = sorted(ch.pitches)
        if before is None:
            fills = {p: _chord_color(ch, triads_by_key) for p in pitches}
            if k:  # a fresh start after skipped repeats: a gap instead of an arrow
                x += arrow_w
        else:
            stay = set(before.pitches)
            fills = {p: (STAY if p in stay else MOVE) for p in pitches}
            c.setFillColor(MUTED)
            c.setFont("Helvetica-Bold", 10)
            c.drawCentredString(x + arrow_w / 2 - arrow_w, kb_top - kb_h / 2 - 3, "→")
        lo = 48 if min(pitches) < 60 else 60
        _draw_keyboard(c, x, kb_top - kb_h, cell_w, kb_h, lo, lo + 23, fills, octave_labels=False)
        c.setFillColor(INK)
        size = _fit_text(c, ch.label, "Helvetica-Bold", 12, cell_w) or 6
        c.setFont("Helvetica-Bold", size)
        c.drawCentredString(x + cell_w / 2, kb_top - kb_h - 14, ch.label)
        names = " ".join(n for n in (ch.note_names or []) if n)
        nsize = _fit_text(c, names, "Helvetica", 8, cell_w)
        if nsize:
            c.setFillColor(MUTED)
            c.setFont("Helvetica", nsize)
            c.drawCentredString(x + cell_w / 2, kb_top - kb_h - 25, names)
        x += cell_w + arrow_w


def write_piano_roll(song: Song, path: str | os.PathLike, style: str = "scale",
                     note_labels: str = "letters", key_guide: bool = False, simple: bool = False) -> None:
    """The piano roll, then the chord chart. With ``key_guide`` the key guide
    follows too (portrait pages), making the all-in-one "learn" PDF."""
    c = NumberedCanvas(str(path), pagesize=(PAGE_W, PAGE_H))
    c.setTitle(f"{song.display_title} - {'learn' if key_guide else 'piano roll'}{' (simple)' if simple else ''}")
    c.setAuthor(song.artist)
    draw_learn_pages(c, song, style=style, note_labels=note_labels, key_guide=key_guide, simple=simple)
    c.save()


def draw_learn_pages(c: canvas.Canvas, song: Song, style: str = "scale", note_labels: str = "letters",
                     key_guide: bool = True, simple: bool = False, plan: list | None = None) -> None:
    """Draw the piano roll and chord chart (and with ``key_guide`` the chord
    sequence page) onto ``c``, starting on its current, empty page. Used for
    single files and for songbooks that hold many songs. With ``simple`` the
    song is simplified first (plain voice-led triads, easy left hand), and
    each page shows its chord changes along the bottom instead of separate
    Chord Changes pages at the end.

    With ``plan`` (a list), nothing is drawn: the piano-roll pages are worked
    out exactly as they would be, and appended to it as {label, first, keys,
    rows: [(bars, start, end, lo, hi)], start, end}, after a first item
    {"song": the printed song}; the app draws its song pages from this."""
    if simple:
        from just_fantastic.arrange import simplified
        song = simplified(song)
    c.setPageSize((PAGE_W, PAGE_H))
    printed = condense(song)
    scale_view = style == "scale"
    lane_h = 10.0 if scale_view else 8.0
    min_lanes = 8 if scale_view else 13

    bars = printed.bar_starts()
    rows = [bars[i:i + BARS_PER_ROW] for i in range(0, len(bars), BARS_PER_ROW)]
    row_beats = max(sum(printed.beats_per_bar(b) for b in row) for row in rows)
    beat_w = (PAGE_W - 2 * MARGIN - LABEL_W) / row_beats

    def lane_of(n: Note) -> int:
        if not scale_view:
            return n.pitch
        k = printed.key_at(n.start)
        return _diatonic_index(_spelled(n, _flat_key(k.tonic)), n.pitch)

    def row_range(start: float, end: float, fallback: tuple[int, int]) -> tuple[int, int]:
        lanes = [lane_of(n) for n in printed.melody if n.start < end and n.start + n.duration > start]
        if not lanes:
            return fallback
        lo, hi = min(lanes) - 1, max(lanes) + 1
        while hi - lo + 1 < min_lanes:
            if (hi - lo) % 2:
                lo -= 1
            else:
                hi += 1
        return lo, hi


    def keys_between(start: float, end: float) -> list[tuple[str, str]]:
        k0 = printed.key_at(start)
        found = [(k0.tonic, k0.scale)] + [(k.tonic, k.scale) for k in printed.keys if start < k.beat < end - 1e-6]
        return list(dict.fromkeys(found))

    def header_height(first: bool, keys: list[tuple[str, str]]) -> float:
        lines = _keyboard_lines(c, keys)
        return (58 if first else 44) + KEY_ROW_H * len(lines)

    def draw_header(first: bool, keys: list[tuple[str, str]], start: float, end: float,
                    page_label: str) -> float:
        from just_fantastic.outputs.pdf import draw_song_header
        top = PAGE_H - MARGIN
        draw_song_header(c, song, page_label, margin=MARGIN)
        if first:  # artist and tempo on the left of the first page
            bpms = sorted({round(t.bpm) for t in printed.tempos})
            tempo = f"{bpms[0]} BPM" if len(bpms) == 1 else (f"{bpms[0]}–{bpms[-1]} BPM" if bpms else "")
            c.setFont("Helvetica", 11)
            c.setFillColor(MUTED)
            c.drawString(MARGIN, top - 12,
                         "   ·   ".join(x for x in (song.artist, f"Tempo {tempo}" if tempo else "",
                                                   "estimated chords" if song.chords_estimated else "") if x))
            y = top - 48
        else:
            y = top - 34
        # out-of-key melody notes played on this page, per key
        outside: dict[tuple[str, str], dict[int, str]] = {}
        for n in printed.melody:
            if start - 1e-6 <= n.start < end - 1e-6:
                k = printed.key_at(n.start)
                if degree_of(n.pitch % 12, k.tonic, k.scale) is None:
                    outside.setdefault((k.tonic, k.scale), {}).setdefault(
                        n.pitch % 12, _spelled(n, _flat_key(k.tonic)))
        _draw_keyboards(c, MARGIN, y, keys, outside)
        return top - header_height(first, keys)

    # lay out every row first, then fill pages, so each page's header can
    # show just the keys used on that page
    def make_plan(rows):
        plan = []
        prev_range = (35, 42) if scale_view else (59, 72)
        for row in rows:
            row_start = row[0]
            row_end = row_start + sum(printed.beats_per_bar(b) for b in row)
            lo, hi = prev_range = row_range(row_start, row_end, prev_range)
            row_h = TOP_H + lane_h * (hi - lo + 1) + COUNT_H + CHORD_LANE_H + ROW_GAP
            plan.append((row, row_start, row_end, lo, hi, row_h, keys_between(row_start, row_end)))
        return plan

    def _draw_row(row, row_start, row_end, lo, hi, row_h, y_cursor):
        roll_h = lane_h * (hi - lo + 1)
        key = printed.key_at(row_start)
        x0 = MARGIN + LABEL_W
        roll_top = y_cursor - TOP_H
        roll_bottom = roll_top - roll_h
        count_y = roll_bottom - 8
        chord_top = roll_bottom - COUNT_H - 2
        chord_bottom = chord_top - CHORD_LANE_H + 6

        def bx(beat: float) -> float:
            return x0 + (beat - row_start) * beat_w

        # ---- lanes and their labels
        for lane in range(lo, hi + 1):
            y = roll_bottom + (lane - lo) * lane_h
            if scale_view:
                d, _ = _scale_note(key.tonic, key.scale, _LETTERS[lane % 7])
                name = _LETTERS[lane % 7]  # rows are plain letters; the notes carry their sharps/flats
                if d == 1:
                    c.setFillColor(TONIC_ROW)
                    c.rect(x0, y, bx(row_end) - x0, lane_h, stroke=0, fill=1)
                c.setFont("Helvetica-Bold" if d == 1 else "Helvetica", 7)
                c.setFillColor(INK if d == 1 else MUTED)
                c.drawRightString(x0 - 12, y + lane_h / 2 - 2.5, name)
                c.setFillColor(DEGREE_COLORS[d])
                c.setFont("Helvetica-Bold", 6.5)
                c.drawRightString(x0 - 4, y + lane_h / 2 - 2.3, str(d))
            else:
                p = lane
                if p % 12 in (1, 3, 6, 8, 10):
                    c.setFillColor(BLACK_ROW)
                    c.rect(x0, y, bx(row_end) - x0, lane_h, stroke=0, fill=1)
                if p % 12 == 0:
                    c.setStrokeColor(GRID)
                    c.setLineWidth(0.6)
                    c.line(x0, y, bx(row_end), y)
                if p % 12 == 0 or lane_h >= 7:
                    names = _PC_FLATS if _flat_key(key.tonic) else _PC_SHARPS
                    c.setFont("Helvetica", 6)
                    c.setFillColor(INK if p % 12 == 0 else MUTED)
                    c.drawRightString(x0 - 4, y + lane_h / 2 - 2,
                                      f"C{p // 12 - 1}" if p % 12 == 0 else names[p % 12])

        # ---- beat and bar lines, bar numbers, counting
        b = row_start
        while b <= row_end + 1e-6:
            is_bar = any(abs(b - s) < 1e-6 for s in row) or abs(b - row_end) < 1e-6
            c.setStrokeColor(BAR_LINE if is_bar else GRID)
            c.setLineWidth(0.8 if is_bar else 0.4)
            c.line(bx(b), roll_bottom, bx(b), roll_top)
            b += 1
        c.setFont("Helvetica", 7)
        c.setFillColor(MUTED)
        for s in row:
            c.drawString(bx(s) + 2, roll_top + 2, str(bars.index(s) + 1))
        c.setFont("Helvetica", 6.5)
        for s in row:
            for i in range(int(printed.beats_per_bar(s))):
                c.drawString(bx(s + i) + 2, count_y, str(i + 1))
                c.drawString(bx(s + i + 0.5) + 2, count_y, "&")

        # ---- sections, key changes, repeats (above the grid)
        for sec in printed.sections:
            if row_start <= sec.beat < row_end and len(printed.sections) > 1:
                c.setFont("Helvetica-Bold", 9)
                c.setFillColor(INK)
                c.drawString(bx(sec.beat) + 14, roll_top + 2, sec.name)
        for prev, k in zip(printed.keys, printed.keys[1:]):
            if row_start <= k.beat < row_end and (k.tonic, k.scale) != (prev.tonic, prev.scale):
                section_here = any(abs(s.beat - k.beat) < 1e-6 for s in printed.sections)
                kx = bx(k.beat) + (60 if section_here else 14)
                c.setFont("Helvetica-Oblique", 8)
                c.setFillColor(MUTED)
                c.drawString(kx, roll_top + 2, "key change →")
                _key_chips(c, kx + 54, roll_top + 2, k.tonic, k.scale, size=7)
        for r in printed.repeats:
            if r.end <= row_start or r.start >= row_end:
                continue
            x1, x2 = bx(max(r.start, row_start)), bx(min(r.end, row_end))
            yb = roll_top + 15
            c.setStrokeColor(REPEAT)
            c.setFillColor(REPEAT)
            c.setLineWidth(1.2)
            c.line(x1 + 1, yb, x2 - 1, yb)
            c.line(x1 + 1, yb, x1 + 1, yb - 4)
            c.line(x2 - 1, yb, x2 - 1, yb - 4)
            c.setFont("Helvetica-Bold", 8)
            c.drawString(x1 + 5, yb + 2, f"repeat: play these bars {r.times}×")
            # repeat signs: thick line plus two dots at each end of the repeated bars
            for edge, direction in ((r.start, 1), (r.end, -1)):
                if row_start - 1e-6 <= edge <= row_end + 1e-6:
                    ex = bx(edge)
                    c.setLineWidth(2.2)
                    c.line(ex, roll_bottom, ex, roll_top)
                    mid = (roll_top + roll_bottom) / 2
                    for dy in (-5, 5):
                        c.circle(ex + 4.5 * direction, mid + dy, 1.5, stroke=0, fill=1)

        # ---- melody
        for n in printed.melody:
            start, stop = max(n.start, row_start), min(n.start + n.duration, row_end)
            if stop <= start:
                continue
            lane = lane_of(n)
            if not lo <= lane <= hi:
                continue
            k = printed.key_at(n.start)
            name = _spelled(n, _flat_key(k.tonic))
            degree = degree_of(n.pitch % 12, k.tonic, k.scale)
            out_of_key = degree is None
            y = roll_bottom + (lane - lo) * lane_h
            w = bx(stop) - bx(start)
            x = bx(start) + 0.6
            radius = min(2.5, lane_h / 3)
            if out_of_key and scale_view:
                c.setFillColor(tint(CHROMATIC, 0.5))
                c.setStrokeColor(INK)
                c.setLineWidth(0.8)
                c.setDash(1.5, 1.2)
                c.roundRect(x, y + 0.5, max(w - 1.2, 1.5), lane_h - 1, radius, stroke=1, fill=1)
                c.setDash()
            else:
                c.setFillColor(CHROMATIC if out_of_key else DEGREE_COLORS[degree])
                c.roundRect(x, y + 0.5, max(w - 1.2, 1.5), lane_h - 1, radius, stroke=0, fill=1)
            label_x = x + 2
            label = note_label(n, k.tonic, k.scale, note_labels)
            size = _fit_text(c, label, "Helvetica-Bold", min(lane_h - 1, 9), (x + w - 2) - label_x)
            if not size:
                # too short for its letter: show it anyway, smallest size, on a
                # tab of the note's own color that may spill past the box
                size = min(5.5, lane_h - 1)
                tab_w = c.stringWidth(label, "Helvetica-Bold", size) + 3
                c.setFillColor(tint(CHROMATIC, 0.5) if out_of_key and scale_view
                               else CHROMATIC if out_of_key else DEGREE_COLORS[degree])
                c.roundRect(x, y + 0.5, tab_w, lane_h - 1, radius, stroke=0, fill=1)
                label_x = x + 1.5
            dark = (out_of_key and scale_view) or degree in LIGHT_TEXT_ON
            c.setFillColor(INK if dark else colors.white)
            c.setFont("Helvetica-Bold", size)
            c.drawString(label_x, y + (lane_h - size) / 2 + 1, label)

        # ---- chord lane: back-to-back chords with the same simple name are one block
        blocks: list[list] = []
        for ch in printed.chords:
            start, stop = max(ch.start, row_start), min(ch.start + ch.duration, row_end)
            if stop <= start:
                continue
            if blocks and blocks[-1][2] == ch.label and abs(blocks[-1][1] - start) < 1e-6:
                blocks[-1][1] = stop
                blocks[-1][4].add(ch.name)
            else:
                blocks.append([start, stop, ch.label, ch, {ch.name}, ch.start < row_start])
        c.setStrokeColor(colors.white)
        for start, stop, label, ch, full_names, continued in blocks:
            k = printed.key_at(ch.start)
            degree = degree_of(ch.triad_pcs[0], k.tonic, k.scale) if ch.triad_pcs else None
            base = DEGREE_COLORS[degree] if degree else CHROMATIC
            w = bx(stop) - bx(start)
            c.setFillColor(tint(base, 0.72))
            c.setLineWidth(1.5)
            c.roundRect(bx(start) + 0.75, chord_bottom, w - 1.5, chord_top - chord_bottom, 3, stroke=1, fill=1)
            text = f"({label})" if continued else label
            size = _fit_text(c, text, "Helvetica-Bold", 11, w - 6)
            if size:
                c.setFillColor(INK)
                c.setFont("Helvetica-Bold", size)
                c.drawString(bx(start) + 4, chord_bottom + 11, text)
            detail = ch.roman_label
            if len(full_names) == 1 and ch.name != label:
                detail += f"   (full chord: {ch.name})"
            rsize = _fit_text(c, detail, "Times-Roman", 8, w - 6) if detail else None
            if rsize:
                c.setFillColor(MUTED)
                c.setFont("Times-Roman", rsize)
                c.drawString(bx(start) + 4, chord_bottom + 3, detail)


    def paginate(plan, breaks: set) -> list[list]:
        """Fill pages with rows; a row starting at one of ``breaks`` begins a new page."""
        pages: list[list] = []
        for item in plan:
            if pages and not any(abs(item[1] - b) < 1e-6 for b in breaks):
                page = pages[-1]
                keys = list(dict.fromkeys(k for it in page + [item] for k in it[6]))
                used = (header_height(len(pages) == 1, keys) + sum(it[5] for it in page) + item[5]
                        + CHORD_STRIP_H)
                if used <= PAGE_H - 2 * MARGIN + ROW_GAP:
                    page.append(item)
                    continue
            pages.append([item])
        return pages

    # Rows of four bars, filled page by page. When the song has obvious
    # sections (intro, verse, chorus...), each section starts its own row and
    # its own page instead, as long as that costs no more than 2 extra pages.
    pages = paginate(make_plan(rows), set())
    section_starts = sorted({sec.beat for sec in printed.sections if sec.beat > 1e-6})
    obvious = len(printed.sections) > 1 and any(
        re.search(r"intro|verse|chorus|bridge|solo|outro", sec.name, re.I) for sec in printed.sections)
    if obvious and section_starts:
        section_rows, current = [], []
        for b in bars:
            if current and (len(current) == BARS_PER_ROW or any(abs(b - st) < 1e-6 for st in section_starts)):
                section_rows.append(current)
                current = []
            current.append(b)
        if current:
            section_rows.append(current)
        by_section = paginate(make_plan(section_rows), set(section_starts))
        if len(by_section) - len(pages) <= 2:
            pages = by_section

    # each page is labelled by the section it starts in, counted within that
    # section ("Chorus (2 of 3)"); songs without sections are "Main (2 of 4)"
    def section_at(beat: float) -> str:
        if len(printed.sections) < 2:
            return "Main"
        current = "Main"
        for sec in printed.sections:
            if sec.beat <= beat + 1e-6:
                current = sec.name
        return current
    names = [section_at(page[0][1]) for page in pages]
    labels = []
    for i, name in enumerate(names):
        run_start = i
        while run_start > 0 and names[run_start - 1] == name:
            run_start -= 1
        run_end = i
        while run_end + 1 < len(names) and names[run_end + 1] == name:
            run_end += 1
        labels.append(f"{name} ({i - run_start + 1} of {run_end - run_start + 1})")

    if plan is not None:
        plan.append({"song": printed})
        for page_no, page in enumerate(pages):
            plan.append({"label": labels[page_no], "first": page_no == 0,
                         "keys": list(dict.fromkeys(k for it in page for k in it[6])) or [("C", "major")],
                         "rows": [(row, row_start, row_end, lo, hi) for row, row_start, row_end, lo, hi, _, _ in page],
                         "start": page[0][1], "end": page[-1][2]})
        return

    for page_no, page in enumerate(pages):
        if page_no:
            c.showPage()
        keys = list(dict.fromkeys(k for it in page for k in it[6])) or [("C", "major")]
        y_cursor = draw_header(page_no == 0, keys, page[0][1], page[-1][2], labels[page_no])
        for row, row_start, row_end, lo, hi, row_h, _ in page:
            _draw_row(row, row_start, row_end, lo, hi, row_h, y_cursor)
            y_cursor -= row_h
        (_draw_change_strip if simple else _draw_chord_strip)(c, printed, page[0][1], page[-1][2])

    # the chord chart follows on its own pages, chords in the order first played
    if song.chords:
        c.showPage()
        draw_chord_pages(c, song, (PAGE_W, PAGE_H), columns=3, name="Chord Order", details=False)
    if key_guide:  # the learn PDF: chord changes, then the chord sequence
        from just_fantastic.outputs.chord_changes import draw_chord_changes_page
        from just_fantastic.outputs.key_guide import draw_key_guide_pages
        if len(song.chords) > 1 and not simple:  # the simple version shows them on each page
            c.showPage()
            draw_chord_changes_page(c, song)
        c.showPage()
        c.setPageSize(letter)
        draw_key_guide_pages(c, song, key_pages=False)
