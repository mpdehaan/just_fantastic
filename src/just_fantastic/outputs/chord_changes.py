# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""A "Chord Changes" page for the learn PDF: every move from one chord to the
next that the song makes, in the order it first happens, with both chords on small
keyboards. The second chord is voiced as close to the first as possible, so
the picture shows the smallest hand movement: notes that stay are marked,
notes that move are colored."""

from __future__ import annotations

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch

from just_fantastic.arrange import _movement, _voicings
from just_fantastic.model import Song
from just_fantastic.outputs.chord_chart import _draw_keyboard
from just_fantastic.outputs.palette import INK, MUTED

PAGE_W, PAGE_H = letter
MARGIN = 0.6 * inch
STAY = colors.HexColor("#0090FF")   # notes that stay under the fingers (blue)
MOVE = colors.HexColor("#E5484D")   # notes that move
ROW_H = 1.05 * inch


def chord_changes(song: Song) -> list[tuple[object, object, int]]:
    """(from chord, to chord, times) for each change, in the order each first
    happens in the song; back-to-back chords with the same name count as one."""
    blocks = []
    for ch in song.chords:
        if blocks and blocks[-1].label == ch.label:
            continue
        blocks.append(ch)
    counts: dict[tuple[str, str], list] = {}
    for a, b in zip(blocks, blocks[1:]):
        key = (a.label, b.label)
        if key in counts:
            counts[key][2] += 1
        else:
            counts[key] = [a, b, 1]
    return [tuple(t) for t in counts.values()]  # dicts keep first-seen order


def _triad(ch) -> list[int]:
    if len(ch.triad_pcs) == 3:
        options = _voicings(ch.triad_pcs)
        return min(options, key=lambda v: abs(sum(v) / 3 - 60))
    return sorted(ch.pitches)[:3]


def _closest(ch, previous: list[int]) -> list[int]:
    if len(ch.triad_pcs) != 3:
        return sorted(ch.pitches)[:3]
    return min(_voicings(ch.triad_pcs), key=lambda v: (_movement(v, previous), abs(sum(v) / 3 - 60)))


def _names(ch, pitches: list[int]) -> list[str]:
    by_pc = dict(zip(ch.triad_pcs, ch.triad_names)) if ch.triad_names else {}
    return [by_pc.get(p % 12, "") for p in pitches]


def draw_chord_changes_page(c, song: Song) -> bool:
    """Draw the page onto ``c`` (on its current, empty page). Returns False,
    drawing nothing, when the song has fewer than two chords."""
    changes = chord_changes(song)
    if not changes:
        return False
    from just_fantastic.outputs.pdf import HEADER_HEIGHT, HEADER_MARGIN, draw_song_header, page_count_label
    content_top = PAGE_H - HEADER_MARGIN - HEADER_HEIGHT - 22
    per_page = max(1, int((content_top - MARGIN) // ROW_H))
    total = -(-len(changes) // per_page)
    page_no = [0]

    def heading(continued: bool) -> float:
        c.setPageSize(letter)
        page_no[0] += 1
        y = draw_song_header(c, song, page_count_label("Chord Changes", page_no[0], total))
        c.setFont("Helvetica", 9)
        c.setFillColor(MUTED)
        c.drawString(MARGIN, y - 8, "Each move between chords, in the order the song first makes it. Blue keys "
                                    "stay under your fingers; red keys move to the next chord.")
        return content_top

    y = heading(False)
    kb_w, kb_h = 1.9 * inch, 0.62 * inch
    for a, b, times in changes:
        if y - ROW_H < MARGIN:  # carry on over the page
            c.showPage()
            y = heading(True)
        first = _triad(a)
        second = _closest(b, first)
        stay = {p for p in second if p in first}
        moving_from = [p for p in first if p not in second]
        moving_to = [p for p in second if p not in first]
        lo = min(first + second) - (min(first + second) % 12)
        hi = lo + 23
        # chord names and count
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 13)
        c.drawString(MARGIN, y - 14, f"{a.label}  →  {b.label}")
        c.setFont("Helvetica", 9)
        c.setFillColor(MUTED)
        c.drawString(MARGIN, y - 27, f"{a.roman_label} → {b.roman_label}   ·   {times}× in the song")
        x1 = MARGIN + 2.1 * inch
        _draw_keyboard(c, x1, y - kb_h - 4, kb_w, kb_h, lo, hi,
                       {p: (STAY if p in stay else MOVE) for p in first},
                       labels=dict(zip(first, _names(a, first))), octave_labels=False)
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 16)
        c.drawCentredString(x1 + kb_w + 0.25 * inch, y - kb_h / 2 - 8, "→")
        x2 = x1 + kb_w + 0.5 * inch
        _draw_keyboard(c, x2, y - kb_h - 4, kb_w, kb_h, lo, hi,
                       {p: (STAY if p in stay else MOVE) for p in second},
                       labels=dict(zip(second, _names(b, second))), octave_labels=False)
        # in words
        names_a = dict(zip(first, _names(a, first)))
        names_b = dict(zip(second, _names(b, second)))
        kept = ", ".join(names_b[p] for p in sorted(stay)) or "none"
        moves = ", ".join(f"{names_a[f]}→{names_b[t]}" for f, t in zip(sorted(moving_from), sorted(moving_to)))
        c.setFillColor(MUTED)
        c.setFont("Helvetica", 8)
        c.drawString(MARGIN, y - 40, f"stay: {kept}")
        c.drawString(MARGIN, y - 51, f"move: {moves or 'nothing'}")
        y -= ROW_H
    return True
