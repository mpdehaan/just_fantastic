# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Shared reportlab helpers: page numbers, a binding gutter, and black and white."""

from __future__ import annotations

from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

from just_fantastic.outputs import palette
from just_fantastic.outputs.palette import MUTED

# Room left free along one edge of every page so pages can be hole-punched
# for a binder on a piano stand (printed one-sided, so always the same edge).
BINDING_GUTTER = 0.5 * inch
GUTTER_EDGES = ("top", "bottom", "left", "right", "none")
_GUTTER = {"edge": "top"}


def set_gutter(edge: str) -> None:
    """Which edge gets the binding gutter on every page drawn after this:
    top (the default), bottom, left, right, or none."""
    edge = (edge or "top").strip().lower()
    if edge not in GUTTER_EDGES:
        raise ValueError(f"gutter must be one of {', '.join(GUTTER_EDGES)}, not {edge!r}")
    _GUTTER["edge"] = edge


def _gray(c):
    """A color as the gray of the same lightness (for black-and-white printing)."""
    if c is None or not hasattr(c, "red"):
        return c
    level = 0.299 * c.red + 0.587 * c.green + 0.114 * c.blue
    return colors.Color(level, level, level, alpha=getattr(c, "alpha", 1))


def printable(text: str) -> str:
    """``text`` in the characters the built-in PDF fonts have: a letter they lack
    loses its accent (Dvořák prints as Dvorák), anything else they lack becomes ?."""
    import unicodedata
    out = []
    for ch in text:
        try:
            ch.encode("cp1252")
            out.append(ch)
        except UnicodeEncodeError:
            base = "".join(x for x in unicodedata.normalize("NFKD", ch) if not unicodedata.combining(x))
            out.append(base if base and base.isascii() else "?")
    return "".join(out)


class NumberedCanvas(canvas.Canvas):
    """A canvas that writes "page N of M" in the lower right corner of every
    page (pages are held back until ``save`` so the total is known), leaves a
    binding gutter, and draws in grays when black-and-white is on."""

    def drawString(self, x, y, text, *args, **kwargs):  # noqa: N802 (reportlab's names)
        return super().drawString(x, y, printable(text), *args, **kwargs)

    def drawRightString(self, x, y, text, *args, **kwargs):  # noqa: N802
        return super().drawRightString(x, y, printable(text), *args, **kwargs)

    def drawCentredString(self, x, y, text, *args, **kwargs):  # noqa: N802
        return super().drawCentredString(x, y, printable(text), *args, **kwargs)

    def __init__(self, *args, gutter: float = BINDING_GUTTER, **kwargs):
        self._gutter = gutter
        self._transform = None
        super().__init__(*args, **kwargs)
        self._held_pages: list[dict] = []
        self._apply_gutter()

    # ---- binding gutter: shrink the page's content toward the far edge
    def _apply_gutter(self) -> None:
        edge = _GUTTER["edge"]
        if not self._gutter or edge == "none":
            return
        w, h, g = self._pagesize[0], self._pagesize[1], self._gutter
        if edge in ("top", "bottom"):
            s = (h - g) / h
            dx, dy = (w - w * s) / 2, (g if edge == "bottom" else 0)
        else:
            s = (w - g) / w
            dx, dy = (g if edge == "left" else 0), (h - h * s) / 2
        self.translate(dx, dy)
        self.scale(s, s)
        self._transform = (dx, dy, s)

    def setPageSize(self, size) -> None:  # noqa: N802 (reportlab's name)
        # called on a fresh page: undo the gutter for the old size, apply the new
        if self._transform:
            dx, dy, s = self._transform
            self.scale(1 / s, 1 / s)
            self.translate(-dx, -dy)
            self._transform = None
        super().setPageSize(size)
        self._apply_gutter()

    # ---- black and white
    def setFillColor(self, aColor, alpha=None):  # noqa: N802,N803
        super().setFillColor(_gray(aColor) if palette.black_and_white() else aColor, alpha)

    def setStrokeColor(self, aColor, alpha=None):  # noqa: N802,N803
        super().setStrokeColor(_gray(aColor) if palette.black_and_white() else aColor, alpha)

    # ---- page numbers
    def showPage(self) -> None:  # noqa: N802 (reportlab's name)
        self._held_pages.append(dict(self.__dict__))
        self._startPage()
        self._transform = None
        self._apply_gutter()

    def save(self) -> None:
        if not self._held_pages or self._code:  # the current page has something on it
            self._held_pages.append(dict(self.__dict__))
        total = len(self._held_pages)
        for number, state in enumerate(self._held_pages, 1):
            self.__dict__.update(state)
            width, _ = self._pagesize
            self.saveState()
            if self._transform:  # the footer sits at the real page corner
                dx, dy, s = self._transform
                self.scale(1 / s, 1 / s)
                self.translate(-dx, -dy)
            self.setFont("Helvetica", 8)
            self.setFillColor(MUTED)
            self.drawRightString(width - 0.45 * 72, 0.35 * 72, f"page {number}/{total}")
            self.restoreState()
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)


# ---- the same header on every page: song name in the upper right, and right
# below it what the page is ("Chorus (2 of 3)", "Chord Chart (1 of 2)")

HEADER_MARGIN = 0.6 * 72
HEADER_HEIGHT = 34  # space the header takes below the top margin


def song_heading(song) -> str:
    """The song's name as headers show it: no parenthesized extras, the part
    if only one was made, and "(Simplified)" for the beginner versions."""
    title = song.display_title
    if song.part != "all":
        title += f" – {song.part.title()}"
    if song.simplified_chords or song.arrangement == "easy":
        title += " (Simplified)"
    return title


def draw_song_header(c, song, detail: str, margin: float = HEADER_MARGIN) -> float:
    """Draw the header in the upper right of the current page; returns the y
    just below it, where the page's own content can start."""
    return draw_page_header(c, song_heading(song), detail, margin)


def draw_page_header(c, title: str, detail: str, margin: float = HEADER_MARGIN) -> float:
    """The page header for any title: ``title`` in the upper right, ``detail``
    right below it. Returns the y just below the header."""
    from just_fantastic.outputs.palette import INK
    w, h = c._pagesize
    top = h - margin
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 14)
    c.drawRightString(w - margin, top - 12, title)
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 10)
    c.drawRightString(w - margin, top - 26, detail)
    return top - HEADER_HEIGHT


def page_count_label(name: str, index: int, total: int) -> str:
    return f"{name} ({index} of {total})"
