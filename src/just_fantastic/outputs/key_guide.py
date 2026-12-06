# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Key guide PDF: for each key the song uses, the scale on a keyboard and the
seven chords built from it, highlighting the ones the song plays. Chords
from outside the key (borrowed chords like bVII) are listed after them."""

from __future__ import annotations

import os

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

from just_fantastic.outputs.pdf import NumberedCanvas

from just_fantastic.model import Song
from just_fantastic.outputs.chord_chart import _draw_keyboard
from just_fantastic.outputs.palette import DEGREE_COLORS, INK, MUTED, tint
from just_fantastic.theory import roman_numeral, scale_steps, spell, tonic_pitch_class, triad_quality

PAGE_W, PAGE_H = letter
MARGIN = 0.6 * inch
UNUSED = colors.HexColor("#c9c9cf")
BORROWED = colors.HexColor("#8B8D98")
REPEAT = colors.HexColor("#3d63dd")


def diatonic_triads(tonic: str, scale: str) -> list[dict]:
    """The seven triads of a key: roman numeral, name, notes."""
    steps = scale_steps(scale)
    pc0 = tonic_pitch_class(tonic)

    def semis(d: int) -> int:
        return steps[(d - 1) % 7] + 12 * ((d - 1) // 7)

    out = []
    for d in range(1, 8):
        root, third, fifth = semis(d), semis(d + 2), semis(d + 4)
        quality = triad_quality(third - root, fifth - root)
        root_name = spell(tonic, d - 1, root)
        out.append({
            "degree": d,
            "roman": roman_numeral(d, quality, 5, None, 0),
            "name": root_name + {"m": "m", "dim": "dim", "aug": "aug"}.get(quality, ""),
            "names": [spell(tonic, d - 1 + 2 * i, s) for i, s in enumerate((root, third, fifth))],
            "pcs": [(pc0 + s) % 12 for s in (root, third, fifth)],
        })
    return out


def _voice(pcs: list[int], low: int = 60) -> list[int]:
    """Root-position triad with the root at or above ``low``."""
    root = next(p for p in range(low, low + 12) if p % 12 == pcs[0])
    out = [root]
    for pc in pcs[1:]:
        nxt = out[-1] + 1
        while nxt % 12 != pc:
            nxt += 1
        out.append(nxt)
    return out


def write_key_guide(song: Song, path: str | os.PathLike) -> None:
    c = NumberedCanvas(str(path), pagesize=letter)
    c.setTitle(f"{song.display_title} - key guide")
    c.setAuthor(song.artist)
    draw_key_guide_pages(c, song)
    c.save()


def draw_key_guide_pages(c: canvas.Canvas, song: Song, key_pages: bool = False) -> None:
    """Draw the key guide onto ``c`` starting at the current (empty) page,
    which should be letter-sized and portrait."""
    keys = list(dict.fromkeys((k.tonic, k.scale) for k in song.keys)) or [("C", "major")]
    if not key_pages:  # just the chord order page
        keys = []
    for page, (tonic, scale) in enumerate(keys):
        if page:
            c.showPage()
        y = PAGE_H - MARGIN
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 20)
        c.drawString(MARGIN, y - 18, f"{song.display_title}: chords used in {tonic} {scale}")
        y -= 46

        # the scale
        triads = diatonic_triads(tonic, scale)
        scale_names = [t["names"][0] for t in triads]
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 13)
        c.drawString(MARGIN, y, f"The {tonic} {scale} scale:  " + "  ".join(scale_names))
        y -= 14
        c.setFont("Helvetica", 9)
        c.setFillColor(MUTED)
        c.drawString(MARGIN, y, "Each note's number is its scale degree. The colors match the piano roll.")
        y -= 12
        tonic_midi = 60 + tonic_pitch_class(tonic)
        steps = scale_steps(scale)
        scale_pitches = [tonic_midi + s for s in steps] + [tonic_midi + 12]
        fills = {p: DEGREE_COLORS[(i % 7) + 1] for i, p in enumerate(scale_pitches)}
        labels = {p: f"{(i % 7) + 1}" for i, p in enumerate(scale_pitches)}
        kb_h = 1.15 * inch
        _draw_keyboard(c, MARGIN, y - kb_h, PAGE_W - 2 * MARGIN, kb_h, 60, 60 + 23, fills, labels=labels)
        y -= kb_h + 30

        # the seven chords
        in_key = [ch for ch in song.chords if ch.key == f"{tonic} {scale}"]
        used = {}
        for ch in in_key:
            used[ch.roman_label] = used.get(ch.roman_label, 0) + 1
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 13)
        c.drawString(MARGIN, y, f"The seven chords of {tonic} {scale}")
        y -= 14
        c.setFont("Helvetica", 9)
        c.setFillColor(MUTED)
        c.drawString(MARGIN, y, "Built by stacking every other note of the scale. Colored = played in this song; grey = not used.")
        y -= 16

        cols, gutter = 4, 0.25 * inch
        cell_w = (PAGE_W - 2 * MARGIN - gutter * (cols - 1)) / cols
        cell_h = 1.45 * inch
        small_h = 0.62 * inch

        def cell(x: float, top: float, roman: str, name: str, notes: list[str], pitches: list[int],
                 fill, note: str) -> None:
            c.setFillColor(INK)
            c.setFont("Times-Bold", 15)
            c.drawString(x, top - 14, roman)
            c.setFont("Helvetica-Bold", 13)
            c.drawRightString(x + cell_w, top - 14, name)
            c.setFont("Helvetica", 8)
            c.setFillColor(MUTED)
            c.drawString(x, top - 26, "  ".join(notes) + (f"   ·   {note}" if note else ""))
            _draw_keyboard(c, x, top - 34 - small_h, cell_w, small_h, 60, 60 + 23,
                           {p: fill for p in pitches}, labels=dict(zip(pitches, notes)))

        for i, t in enumerate(triads):
            x = MARGIN + (i % cols) * (cell_w + gutter)
            top = y - (i // cols) * cell_h
            count = used.get(t["roman"], 0)
            fill = DEGREE_COLORS[t["degree"]] if count else UNUSED
            note = (f"played {count}×" if count else "not used")
            cell(x, top, t["roman"], t["name"], t["names"], _voice(t["pcs"]), fill, note)
        y -= 2 * cell_h + 10

        # chords from outside the key
        diatonic = {t["roman"] for t in triads}
        others: dict[str, object] = {}
        for ch in in_key:
            if ch.roman_label not in diatonic and ch.roman_label not in others:
                others[ch.roman_label] = ch
        if others:
            c.setFillColor(INK)
            c.setFont("Helvetica-Bold", 13)
            c.drawString(MARGIN, y, "Chords borrowed from outside the key")
            y -= 14
            c.setFont("Helvetica", 9)
            c.setFillColor(MUTED)
            c.drawString(MARGIN, y, "These add color: they use notes that aren't in the scale above.")
            y -= 16
            for i, (roman, ch) in enumerate(others.items()):
                if i and i % cols == 0:
                    y -= cell_h
                if y - cell_h < MARGIN:
                    c.showPage()
                    y = PAGE_H - MARGIN
                x = MARGIN + (i % cols) * (cell_w + gutter)
                names = ch.triad_names or ch.note_names
                pitches = _voice(ch.triad_pcs) if len(ch.triad_pcs) == 3 else ch.pitches
                count = sum(1 for o in in_key if o.roman_label == roman)
                cell(x, y, roman, ch.label, names, pitches, tint(BORROWED, 0.1), f"played {count}×")
            y -= cell_h

    if keys:
        c.showPage()  # the chord timeline gets its own page
    draw_chord_timeline(c, song, PAGE_H - MARGIN - 10)


# ---------------------------------------------------------------- chord timeline

TL_NAME_H = 22  # a section's name, on its own line above the section
TL_BARS_PER_LINE = 8
TL_BAR_H = 22
TL_LINE_GAP = 7
TL_KEY_BAND = 34  # room above a line for the scale keyboard where a key begins
TL_SECTION_GAP = 14  # extra space before each new section
MINI_WHITE_W = 10


def _mini_scale(c: canvas.Canvas, x: float, bottom: float, tonic: str, scale: str) -> None:
    """A small keyboard of one scale (root to 7th) colored by degree and
    lettered, with the key's name after it."""
    t = 60 + tonic_pitch_class(tonic)
    steps = scale_steps(scale)
    lo, hi = t, t + 11
    while lo % 12 in (1, 3, 6, 8, 10):
        lo -= 1
    while hi % 12 in (1, 3, 6, 8, 10):
        hi += 1
    whites = sum(1 for p in range(lo, hi + 1) if p % 12 not in (1, 3, 6, 8, 10))
    fills, labels, dark = {}, {}, set()
    for d, step in enumerate(steps, 1):
        fills[t + step] = DEGREE_COLORS[d]
        labels[t + step] = spell(tonic, d - 1, step)
        if d == 3:
            dark.add(t + step)
    width = MINI_WHITE_W * whites
    _draw_keyboard(c, x, bottom, width, 20, lo, hi, fills, labels=labels, octave_labels=False,
                   visible=(t, t + 11), dark_text=dark, label_size=5.5)
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 9)
    c.drawString(x + width + 5, bottom + 6, f"{tonic} {scale}")


def _chord_color(ch, triads_by_key: dict) -> colors.Color:
    """Degree color for chords that belong to their key, grey for borrowed ones."""
    tonic, _, scale = ch.key.partition(" ")
    if ch.key not in triads_by_key:
        try:
            triads_by_key[ch.key] = {t["roman"]: t["degree"] for t in diatonic_triads(tonic, scale or "major")}
        except Exception:
            triads_by_key[ch.key] = {}
    degree = triads_by_key[ch.key].get(ch.roman_label)
    return DEGREE_COLORS[degree] if degree else BORROWED


def chord_timeline_layout(song: Song):
    """The chord sequence page's layout, shared by the PDF and the app: the
    printed (repeats condensed) song, its bar starts and ends, one span per
    chord change [chord, start, end], where each key begins (beat, tonic,
    scale), and the lines [(section name or "", bar indexes)]: a new line at
    every section and every 8 bars. None when the song has no chords."""
    from just_fantastic.repeats import condense

    printed = condense(song)
    bars = printed.bar_starts()
    if not printed.chords or not bars:
        return None
    ends = bars[1:] + [printed.end]
    # one block per chord change: back-to-back chords with the same simple
    # name (C, Csus2, C/E all read "C") become one block
    spans: list[list] = []  # [chord, start, end]
    for ch in printed.chords:
        last = spans[-1] if spans else None
        if (last and abs(last[2] - ch.start) < 1e-6 and last[0].label == ch.label
                and last[0].roman_label == ch.roman_label and last[0].key == ch.key):
            last[2] = ch.start + ch.duration
        else:
            spans.append([ch, ch.start, ch.start + ch.duration])
    # where each key begins: the start of the song and every real key change
    key_starts: list[tuple[float, str, str]] = []
    for k in printed.keys:
        if not key_starts or (k.tonic, k.scale) != key_starts[-1][1:]:
            key_starts.append((max(k.beat, bars[0]) if not key_starts else k.beat, k.tonic, k.scale))

    # split the bars into lines: a new line at every section, and every 8 bars
    section_at = {s.beat: s.name for s in printed.sections} if len(printed.sections) > 1 else {}
    lines: list[tuple[str, list[int]]] = []
    for i, b in enumerate(bars):
        name = next((n for beat, n in section_at.items() if abs(beat - b) < 1e-6), None)
        if not lines or name is not None or len(lines[-1][1]) == TL_BARS_PER_LINE:
            lines.append((name or "", []))
        lines[-1][1].append(i)

    return printed, bars, ends, spans, key_starts, lines


def draw_chord_timeline(c: canvas.Canvas, song: Song, y: float) -> None:
    """Just the chords, in the order they're played: one box per bar, a new
    line for each section, back-to-back repeats written once with ×N."""
    layout = chord_timeline_layout(song)
    if layout is None:
        return
    printed, bars, ends, spans, key_starts, lines = layout
    bar_w = (PAGE_W - 2 * MARGIN) / TL_BARS_PER_LINE

    from just_fantastic.outputs.pdf import HEADER_HEIGHT, HEADER_MARGIN, draw_song_header, page_count_label
    content_top = PAGE_H - HEADER_MARGIN - HEADER_HEIGHT - 26

    def line_need(line_no: int, name: str, idxs: list[int]) -> float:
        has_repeat = any(r.start < ends[idxs[-1]] - 1e-6 and r.end > bars[idxs[0]] + 1e-6 for r in printed.repeats)
        new_keys = any(bars[idxs[0]] - 1e-6 <= ks[0] < ends[idxs[-1]] - 1e-6 for ks in key_starts)
        need = TL_BAR_H + TL_LINE_GAP + (11 if has_repeat else 2) + (TL_KEY_BAND if new_keys else 0)
        if name:
            need += TL_NAME_H + (TL_SECTION_GAP if line_no else 0)
        return need

    # count the pages first, for "Chord Sequence (1 of 2)"
    total, room = 1, content_top - MARGIN
    for line_no, (name, idxs) in enumerate(lines):
        need = line_need(line_no, name, idxs)
        if need > room:
            total, room = total + 1, content_top - MARGIN
        room -= need
    page_no = [0]

    def heading() -> float:
        page_no[0] += 1
        y = draw_song_header(c, song, page_count_label("Chord Sequence", page_no[0], total))
        c.setFont("Helvetica", 9)
        c.setFillColor(MUTED)
        legend = "Colors are scale degrees of the current key. Grey indicates borrowed chords. Blue brackets repeat."
        if song.chords_estimated:
            legend = "Chords estimated from the notes. " + legend
        c.drawString(MARGIN, y - 8, legend)
        return content_top

    y = heading()

    triads_by_key: dict = {}
    for line_no, (name, idxs) in enumerate(lines):
        has_repeat = any(r.start < ends[idxs[-1]] - 1e-6 and r.end > bars[idxs[0]] + 1e-6 for r in printed.repeats)
        new_keys = [ks for ks in key_starts if bars[idxs[0]] - 1e-6 <= ks[0] < ends[idxs[-1]] - 1e-6]
        need = line_need(line_no, name, idxs)
        if y - need < MARGIN:
            c.showPage()
            y = heading()
        if name:  # the section's name on its own line above it
            c.setFillColor(INK)
            c.setFont("Helvetica-Bold", 10)
            c.drawString(MARGIN, y - (TL_SECTION_GAP if line_no else 0) - 10, name)
        y -= need - TL_LINE_GAP
        top, bottom = y + TL_BAR_H, y
        x0 = MARGIN

        line_start, line_end = bars[idxs[0]], ends[idxs[-1]]

        def x_of(beat: float) -> float:
            for col, i in enumerate(idxs):
                if beat <= ends[i] + 1e-6:
                    return x0 + col * bar_w + (max(beat, bars[i]) - bars[i]) / (ends[i] - bars[i]) * bar_w
            return x0 + len(idxs) * bar_w

        # a small scale keyboard above the line wherever a key begins
        band_bottom = top + (22 if has_repeat else 7)
        for beat, tonic, scale in new_keys:
            _mini_scale(c, x_of(beat) + 1, band_bottom, tonic, scale)

        # bars with no chord at all: a dashed outline
        for col, i in enumerate(idxs):
            if not any(cs < ends[i] - 1e-6 and ce > bars[i] + 1e-6 for _, cs, ce in spans):
                c.setStrokeColor(UNUSED)
                c.setLineWidth(0.6)
                c.setDash(2, 2)
                c.roundRect(x0 + col * bar_w + 1, bottom, bar_w - 2, TL_BAR_H, 3, stroke=1, fill=0)
                c.setDash()

        # one block per chord, running across bar lines
        for ch, cs, ce in spans:
            s, e = max(cs, line_start), min(ce, line_end)
            if e <= s + 1e-6:
                continue
            fill = _chord_color(ch, triads_by_key)
            text_color = INK if fill == DEGREE_COLORS[3] else colors.white
            x1, x2 = x_of(s) + 0.75, x_of(e) - 0.75
            c.setFillColor(fill)
            c.roundRect(x1, bottom, x2 - x1, TL_BAR_H, 3, stroke=0, fill=1)
            label = ch.label if cs >= line_start - 1e-6 else f"({ch.label})"
            size = 10.0
            while size > 5 and c.stringWidth(label, "Helvetica-Bold", size) > x2 - x1 - 4:
                size -= 0.5
            if size > 5:
                c.setFillColor(text_color)
                c.setFont("Helvetica-Bold", size)
                c.drawString(x1 + 3, bottom + 11, label)
            rsize = 7.0
            while rsize > 4.5 and c.stringWidth(ch.roman_label, "Times-Roman", rsize) > x2 - x1 - 4:
                rsize -= 0.5
            if rsize > 4.5:
                c.setFillColor(text_color)
                c.setFont("Times-Roman", rsize)
                c.drawString(x1 + 3, bottom + 3, ch.roman_label)

        # bar lines (ticks above and below the blocks) and bar numbers
        c.setStrokeColor(MUTED)
        c.setLineWidth(0.6)
        for col, i in enumerate(idxs):
            bx = x0 + col * bar_w
            c.line(bx, top + 1, bx, top + 5)
            c.line(bx, bottom - 1, bx, bottom - 4)
            c.setFillColor(MUTED)
            c.setFont("Helvetica", 5.5)
            c.drawString(bx + 2, top + 1.5, str(i + 1))
        end_x = x0 + len(idxs) * bar_w
        c.line(end_x, top + 1, end_x, top + 5)
        c.line(end_x, bottom - 1, end_x, bottom - 4)

        for r in printed.repeats:
            first, last = bars[idxs[0]], ends[idxs[-1]]
            if r.end <= first + 1e-6 or r.start >= last - 1e-6:
                continue
            col1 = next(k for k, i in enumerate(idxs) if ends[i] > r.start + 1e-6)
            col2 = max(k for k, i in enumerate(idxs) if bars[i] < r.end - 1e-6)
            x1, x2 = x0 + col1 * bar_w + 1, x0 + (col2 + 1) * bar_w - 1
            yb = top + 9
            c.setStrokeColor(REPEAT)
            c.setLineWidth(1.2)
            c.line(x1, yb, x2, yb)
            c.line(x1, yb, x1, yb - 4)
            c.line(x2, yb, x2, yb - 4)
            c.setFillColor(REPEAT)
            c.setFont("Helvetica-Bold", 8)
            c.drawString(x1 + 3, yb + 2, f"play {r.times}×")
        y -= TL_LINE_GAP
