# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Chord chart PDF: each chord the song uses, in order of first appearance,
drawn on a piano keyboard with its chord name and roman numeral."""

from __future__ import annotations

import os
from dataclasses import dataclass

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

from just_fantastic.outputs.pdf import HEADER_HEIGHT, HEADER_MARGIN, NumberedCanvas, draw_song_header, page_count_label

from just_fantastic.model import Chord, Song

_PC_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
_PC_NAMES_FLAT = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
_BLACK_PCS = {1, 3, 6, 8, 10}

MARGIN = 0.6 * inch
COLUMNS = 2
GUTTER = 0.35 * inch
CELL_H = 2.05 * inch
KEYBOARD_H = 1.0 * inch

PRESSED_WHITE = colors.HexColor("#4f8ef7")
PRESSED_BLACK = colors.HexColor("#1d4fb8")
INK = colors.HexColor("#1a1a1a")
MUTED = colors.HexColor("#666666")


@dataclass
class ChartEntry:
    name: str  # full chord symbol, e.g. "Am9"
    roman: str
    key: str
    pitches: list[int]
    note_names: list[str]
    label: str = ""  # simple name shown big, e.g. "Am"
    roman_label: str = ""  # simple numeral, e.g. "vi"


def unique_chords(song: Song) -> list[ChartEntry]:
    """Distinct chords in the order they are first played (shown with the
    voicing of their first appearance)."""
    seen: dict[tuple, ChartEntry] = {}
    for c in song.chords:
        name = c.name or _fallback_name(c)
        ident = (name, c.roman, c.key)
        if ident not in seen:
            seen[ident] = ChartEntry(name, c.roman, c.key, list(c.pitches), list(c.note_names),
                                     label=c.label or name, roman_label=c.roman_label)
    return list(seen.values())


def _fallback_name(c: Chord) -> str:
    return " ".join(_PC_NAMES[p % 12] for p in c.pitches)


def _prefers_flats(entry: ChartEntry) -> bool:
    tonic = entry.key.split(" ")[0] if entry.key else "C"
    return "b" in tonic or tonic == "F" or "b" in entry.name[1:2]


def _note_names(entry: ChartEntry) -> str:
    if len(entry.note_names) == len(entry.pitches):
        return " ".join(entry.note_names)
    names = _PC_NAMES_FLAT if _prefers_flats(entry) else _PC_NAMES
    return " ".join(names[p % 12] for p in entry.pitches)


def _tempo_text(song: Song) -> str:
    bpms = sorted({round(t.bpm) for t in song.tempos})
    if not bpms:
        return ""
    return f"Tempo: {bpms[0]} BPM" if len(bpms) == 1 else f"Tempo: {bpms[0]}–{bpms[-1]} BPM"


def _key_text(song: Song) -> str:
    keys: list[str] = []
    for k in song.keys:
        label = f"{k.tonic} {k.scale}"
        if label not in keys:
            keys.append(label)
    return ("Key: " if len(keys) == 1 else "Keys: ") + ", ".join(keys) if keys else ""


def _keyboard_range(entries: list[ChartEntry]) -> tuple[int, int]:
    pitches = [p for e in entries for p in e.pitches] or [60]
    lo = (min(pitches) // 12) * 12  # C at or below the lowest note
    hi = (max(pitches) // 12) * 12 + 11  # B at or above the highest note
    if hi - lo < 23:  # always show at least two octaves
        hi = lo + 23
    return lo, hi


def _draw_keyboard(c: canvas.Canvas, x: float, y: float, width: float, height: float,
                   lo: int, hi: int, pressed, labels: dict[int, str] | None = None,
                   octave_labels: bool = True, visible: tuple[int, int] | None = None,
                   dark_text: set[int] | frozenset = frozenset(), label_size: float | None = None) -> None:
    """Draw a keyboard from ``lo`` to ``hi``. ``pressed`` is a set of MIDI
    notes (drawn blue) or a dict of note -> fill color. ``labels`` puts a
    note name on pressed keys (several lines with "\\n"; ``dark_text`` lists
    keys whose label should be dark instead of white). With ``visible`` (first, last) only those keys
    are drawn, but at the positions they'd have on the full lo..hi keyboard,
    so keyboards drawn on the same lo..hi line up key for key."""
    shown = (lambda p: visible[0] <= p <= visible[1]) if visible else (lambda p: True)
    colors_by_pitch = pressed if isinstance(pressed, dict) else {}
    pressed_set = set(pressed)
    labels = labels or {}
    whites = [p for p in range(lo, hi + 1) if p % 12 not in _BLACK_PCS]
    ww = width / len(whites)
    bw, bh = ww * 0.6, height * 0.62
    white_x: dict[int, float] = {}

    c.setLineWidth(0.6)
    c.setStrokeColor(INK)
    for i, p in enumerate(whites):
        wx = x + i * ww
        white_x[p] = wx
        if not shown(p):
            continue
        c.setFillColor(colors_by_pitch.get(p, PRESSED_WHITE) if p in pressed_set else colors.white)
        c.rect(wx, y, ww, height, stroke=1, fill=1)
        if p % 12 == 0 and octave_labels:  # label each C with its octave (C4 = middle C)
            c.setFillColor(MUTED)
            c.setFont("Helvetica", 6)
            c.drawCentredString(wx + ww / 2, y - 8, f"C{p // 12 - 1}")
        if p in labels:
            size = label_size or min(8.0, ww * 0.55)
            _key_label(c, wx + ww / 2, y + 4, labels[p], size, p in dark_text)

    for p in range(lo, hi + 1):
        if p % 12 in _BLACK_PCS and (p - 1) in white_x and shown(p):
            bx = white_x[p - 1] + ww - bw / 2
            c.setFillColor(colors_by_pitch.get(p, PRESSED_BLACK) if p in pressed_set else INK)
            c.rect(bx, y + height - bh, bw, bh, stroke=1, fill=1)
            if p in labels:
                size = (label_size * 0.85) if label_size else min(6.5, bw * 0.5)
                _key_label(c, bx + bw / 2, y + height - bh + 4, labels[p], size, p in dark_text)


def _key_label(c: canvas.Canvas, x: float, y: float, text: str, size: float, dark: bool) -> None:
    """Centered label at the bottom of a key; extra lines stack upward."""
    c.setFillColor(INK if dark else colors.white)
    c.setFont("Helvetica-Bold", size)
    for i, line in enumerate(reversed(text.split("\n"))):
        c.drawCentredString(x, y + i * (size + 1.5), line)


def write_chord_chart(song: Song, path: str | os.PathLike) -> None:
    c = NumberedCanvas(str(path), pagesize=letter)
    c.setTitle(f"{song.display_title} - chords")
    c.setAuthor(song.artist)
    draw_chord_pages(c, song, letter)
    c.save()


def draw_chord_cell(c: canvas.Canvas, entry: ChartEntry, x: float, y_top: float, cell_w: float,
                    lo: int, hi: int, show_key: bool = False, keyboard_h: float = KEYBOARD_H,
                    pressed=None) -> None:
    """One chord: its name and roman numeral, its notes, and a keyboard from
    ``lo`` to ``hi`` with the notes pressed and named. ``pressed`` can give
    the keys' colors (note -> color); they are blue otherwise."""
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(x, y_top - 16, entry.label)
    c.setFont("Times-Bold", 15)
    c.drawRightString(x + cell_w, y_top - 16, entry.roman_label or entry.roman)
    c.setFont("Helvetica", 8.5)
    c.setFillColor(MUTED)
    parts = [_note_names(entry)]
    if entry.name != entry.label:
        parts.append(f"full chord: {entry.name}")
    if show_key and entry.key:
        parts.append(f"in {entry.key}")
    c.drawString(x, y_top - 30, "    ".join(parts))
    names = entry.note_names if len(entry.note_names) == len(entry.pitches) else []
    _draw_keyboard(c, x, y_top - 40 - keyboard_h, cell_w, keyboard_h, lo, hi,
                   pressed if pressed is not None else set(entry.pitches),
                   labels=dict(zip(entry.pitches, names)))


def draw_chord_pages(c: canvas.Canvas, song: Song, pagesize: tuple[float, float],
                     columns: int = COLUMNS, name: str = "Chord Chart", details: bool = True) -> None:
    """Draw the chord chart onto ``c`` starting at the current (empty) page.
    Every page gets the song header ("Jump" / "Chord Chart (1 of 2)"); with
    ``details`` the first page also lists artist, tempo and key on the left."""
    page_w, page_h = pagesize
    entries = unique_chords(song)
    lo, hi = _keyboard_range(entries)
    multi_key = len({e.key for e in entries}) > 1
    content_top = page_h - HEADER_MARGIN - HEADER_HEIGHT - 10
    rows_per_page = max(1, int((content_top - MARGIN) // CELL_H))
    total_pages = max(1, -(-len(entries) // (rows_per_page * columns)))
    page_no = [0]

    def header(first: bool) -> float:
        page_no[0] += 1
        draw_song_header(c, song, page_count_label(name, page_no[0], total_pages))
        if first and details:
            c.setFillColor(MUTED)
            c.setFont("Helvetica", 11)
            meta = "    ".join(t for t in (song.artist, _tempo_text(song), _key_text(song),
                                          "estimated chords" if song.chords_estimated else "") if t)
            c.drawString(MARGIN, page_h - HEADER_MARGIN - 12, meta)
        return content_top

    cell_w = (page_w - 2 * MARGIN - GUTTER * (columns - 1)) / columns
    top = header(True)
    row = col = 0
    for entry in entries:
        y_top = top - row * CELL_H
        if y_top - CELL_H < MARGIN:
            c.showPage()
            top = header(False)
            row, col = 0, 0
            y_top = top
        x = MARGIN + col * (cell_w + GUTTER)
        draw_chord_cell(c, entry, x, y_top, cell_w, lo, hi, show_key=multi_key)

        col += 1
        if col == columns:
            col = 0
            row += 1
