# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The Drum Styles sheets: one sheet per style (Rock, Funk, Jazz, ...), each a
contents page (what the style is, where it came from, the drummers known for it,
and a card per page) and then a page per groove and the style's typical fill,
on the same drum grid and page layout as the Drumming section.

Each sheet is a module beside this one named ``drum_<sheet>.py`` that registers
its grooves (``drums.register``) and its sheet (``add_sheet``); ``sheets()``
imports them all. The pages teach each style's generic grooves: no song or record
is named or copied. A groove that no source confirmed step by step is marked
``simplified`` ("check with a teacher or a recording").

    python -m just_fantastic.study drum-styles-rock --output output/study/drum_styles_rock.pdf
    python -m just_fantastic.study drum-styles --output output/study/drum_styles.pdf
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from reportlab.lib.utils import simpleSplit

from just_fantastic import drums as d
from just_fantastic import drumming as dr
from just_fantastic.drumming import MARGIN, PAGE_H, PAGE_W, Example, Page, _hex, _mix, _research_box, _wrap
from just_fantastic.outputs.palette import INK, MUTED
from just_fantastic.outputs.pdf import NumberedCanvas, draw_page_header, page_count_label

LABEL = "Drum Styles"

__all__ = ["Example", "Page", "Sheet", "add_sheet", "sheets", "sheet", "overview", "sheet_contents", "page_data"]


@dataclass
class Sheet:
    """One style: its contents page and its pages (a groove each, and the fill)."""
    id: str  # "rock": the address and the PDF's name (drum-styles-rock)
    title: str
    order: int  # its place in the sidebar and on the overview
    color: str
    blurb: str  # one line for the overview card
    intro: list[str]  # the contents page's words
    pages: list[Page]
    where: list[str] = field(default_factory=list)  # "Where it came from"
    drummers: list[tuple[str, str]] = field(default_factory=list)  # (name, what they're known for)
    research: list[str] = field(default_factory=list)  # "From the research", verified findings only
    first: str = ""  # the groove on the contents page (default: the first page's first example)

    def first_groove(self) -> str:
        return self.first or next(e.groove for p in self.pages for e in p.examples)


SHEETS: dict[str, Sheet] = {}


def add_sheet(s: Sheet) -> Sheet:
    if s.id in SHEETS and SHEETS[s.id] is not s:
        raise ValueError(f"two drum style sheets called {s.id}")
    for p in s.pages:
        p.chapter = s.id
    SHEETS[s.id] = s
    return s


def sheets() -> list[Sheet]:
    """Every sheet, in order (importing every drum_*.py module registers them)."""
    d.load_all()
    return sorted(SHEETS.values(), key=lambda s: (s.order, s.title))


def sheet(sheet_id: str) -> Sheet:
    sheets()
    if sheet_id not in SHEETS:
        raise KeyError(sheet_id)
    return SHEETS[sheet_id]


def page(sheet_id: str, page_id: str) -> Page:
    s = sheet(sheet_id)
    for p in s.pages:
        if p.id == page_id:
            return p
    raise KeyError(page_id)


def pdf_name(s: Sheet) -> str:
    return f"drum-styles-{s.id}"


# ---------------------------------------------------------------- for the browser

INTRO = ("Each style is a handful of grooves a drummer would recognise, written as generic teaching patterns on the "
         "drum grid, with the fill the style leans on. Press play, use Build it up to hear the parts arrive, and "
         "Try this to change one thing. Grooves marked simplified are a fair outline; check them with a teacher or a "
         "recording.")


def overview() -> dict:
    out = []
    for s in sheets():
        grooves = {e.groove for p in s.pages for e in p.examples}
        out.append({"id": s.id, "title": s.title, "blurb": s.blurb, "color": s.color, "pages": len(s.pages),
                    "grooves": len(grooves), "first": s.first_groove()})
    return {"title": LABEL, "heading": "Drum styles", "intro": INTRO, "sheets": out}


def sheet_contents(sheet_id: str) -> dict:
    s = sheet(sheet_id)
    total = len(s.pages) + 1
    return {"id": s.id, "title": s.title, "heading": s.title, "blurb": s.blurb, "intro": s.intro, "where": s.where,
            "research": s.research, "drummers": [{"name": a, "text": b} for a, b in s.drummers], "color": s.color,
            "first": s.first_groove(), "total": total, "pdf": pdf_name(s),
            "pages": [{"id": p.id, "title": p.title, "summary": p.summary, "page": i + 2,
                       "simplified": any(d.find(e.groove).simplified for e in p.examples)}
                      for i, p in enumerate(s.pages)]}


def page_data(sheet_id: str, page_id: str) -> dict:
    """A page in the same shape as drumming.page_data, so the same component draws it."""
    s = sheet(sheet_id)
    p = page(sheet_id, page_id)
    n = s.pages.index(p)
    pages = s.pages
    return {"id": p.id, "chapter": s.id, "chapterTitle": s.title, "color": s.color, "title": p.title,
            "summary": p.summary, "body": p.body, "listen": p.listen, "research": p.research,
            "kinds": [{"name": a, "text": b} for a, b in p.kinds], "history": p.history,
            "drummers": [{"name": a, "text": b} for a, b in p.drummers], "kind": p.kind, "note": p.note,
            "examples": [{"label": e.label, "groove": e.groove, "swing": e.swing,
                          "offsets": {str(k): v for k, v in e.offsets.items()}, "humanize": e.humanize, "bpm": e.bpm,
                          "note": e.note} for e in p.examples],
            "page": n + 2, "total": len(pages) + 1, "label": s.title, "pdf": pdf_name(s), "sheet": s.id,
            "prev": pages[n - 1].id if n > 0 else None, "next": pages[n + 1].id if n + 1 < len(pages) else None,
            "prevTitle": pages[n - 1].title if n > 0 else None,
            "nextTitle": pages[n + 1].title if n + 1 < len(pages) else None}


# ---------------------------------------------------------------- the PDFs

def _cards(c, items: list[tuple[str, str, int]], color: str, x: float, top: float, width: float, floor: float) -> float:
    """The page cards in two columns: title, summary, page number."""
    gap = 14
    cw = (width - gap) / 2
    col_y = [top, top]
    for i, (title, summary, number) in enumerate(items):
        k = 0 if col_y[0] >= col_y[1] else 1
        y = col_y[k]
        cx = x + k * (cw + gap)
        lines = simpleSplit(summary, "Helvetica", 7.4, cw - 16)
        h = 18 + len(lines) * 9.2 + 4
        c.setFillColor(_mix(color, 0.06))
        c.roundRect(cx, y - h, cw, h, 5, stroke=0, fill=1)
        c.setFillColor(_hex(color))
        c.rect(cx, y - h, 3, h, stroke=0, fill=1)
        c.setFont("Helvetica-Bold", 8.6)
        c.setFillColor(INK)
        c.drawString(cx + 9, y - 12, title)
        c.setFont("Helvetica", 7.2)
        c.setFillColor(MUTED)
        c.drawRightString(cx + cw - 6, y - 12, str(number))
        ty = y - 23
        c.setFont("Helvetica", 7.4)
        for line in lines:
            c.drawString(cx + 9, ty, line)
            ty -= 9.2
        col_y[k] = y - h - 6
    return min(col_y)


def sheet_contents_page(c, s: Sheet, number: int, total: int, label: str) -> None:
    """A sheet's contents page as in the app: what the style is, where it came from,
    the drummers known for it, a card per page, and the first groove's grid."""
    y = draw_page_header(c, s.title, page_count_label(label, number, total))
    gap = 22
    col_w = (PAGE_W - 2 * MARGIN - gap) / 2
    right_x = MARGIN + col_w + gap
    c.setFillColor(_hex(s.color))
    c.setFont("Helvetica-Bold", 7.5)
    c.drawString(MARGIN, y - 2, LABEL.upper())
    c.setFont("Helvetica-Bold", 22)
    c.setFillColor(INK)
    c.drawString(MARGIN, y - 25, s.title)
    ty = _wrap(c, s.blurb, MARGIN, y - 43, col_w, "Helvetica-Bold", 10.5, color=MUTED) - 3
    for para in s.intro:
        ty = _wrap(c, para, MARGIN, ty, col_w, size=8.6) - 4
    ty -= 4
    ty = _research_box(c, "From the research", s.research, MARGIN, ty, col_w, size=7.4)
    ty = _research_box(c, "Where it came from", s.where, MARGIN, ty, col_w, color="#AD7F58", size=7.4)
    if s.drummers:
        ty = _research_box(c, "Drummers known for it", ["; ".join(f"{a}: {b}" for a, b in s.drummers)], MARGIN, ty,
                           col_w, color="#30A46C", size=7.4)
    band = 140.0
    _cards(c, [(p.title, p.summary, i + number + 1) for i, p in enumerate(s.pages)], s.color, right_x, y - 2, col_w,
           MARGIN + band)
    g = d.find(s.first_groove())
    dr.draw_grid(c, g, MARGIN, MARGIN + 18 + band - 6, PAGE_W - 2 * MARGIN, band - 22, title=g.name)
    dr.draw_legend(c, MARGIN, MARGIN + 2)


def _write_sheet(c, s: Sheet, start: int, total: int, label: str) -> int:
    sheet_contents_page(c, s, start, total, label)
    for i, p in enumerate(s.pages):
        c.showPage()
        dr.notes_page(c, p, start + 1 + i, total, label=label, chapter_title=s.title, color=s.color)
    return start + len(s.pages) + 1


def write_sheet_pdf(sheet_id: str, path: Path) -> int:
    """One style's PDF: its contents page, then its pages (the same pages the app shows)."""
    s = sheet(sheet_id)
    c = NumberedCanvas(str(path), pagesize=(PAGE_W, PAGE_H))
    c.setTitle(f"Drum Styles: {s.title}")
    total = len(s.pages) + 1
    _write_sheet(c, s, 1, total, s.title)
    c.save()
    return total


def overview_page(c, total: int) -> None:
    data = overview()
    y = draw_page_header(c, LABEL, page_count_label(LABEL, 1, total))
    c.setFont("Helvetica-Bold", 24)
    c.setFillColor(INK)
    c.drawString(MARGIN, y - 10, data["heading"])
    ty = _wrap(c, data["intro"], MARGIN, y - 32, 640, size=10, color=MUTED) - 14
    cols = 4
    gap = 12
    cw = (PAGE_W - 2 * MARGIN - gap * (cols - 1)) / cols
    page_no = 2
    rows = (len(data["sheets"]) + cols - 1) // cols
    row_h = min(78.0, (ty - MARGIN - 10) / max(1, rows))
    for i, sh in enumerate(data["sheets"]):
        r, k = divmod(i, cols)
        cx, cy = MARGIN + k * (cw + gap), ty - r * row_h
        c.setFillColor(_hex(sh["color"]))
        c.roundRect(cx, cy - 4, cw, 4, 2, stroke=0, fill=1)
        c.setFont("Helvetica-Bold", 11)
        c.setFillColor(INK)
        c.drawString(cx, cy - 19, sh["title"])
        c.setFont("Helvetica", 7.4)
        c.setFillColor(MUTED)
        c.drawRightString(cx + cw, cy - 19, str(page_no))
        _wrap(c, sh["blurb"], cx, cy - 31, cw, size=7.6, color=MUTED)
        page_no += sh["pages"] + 1


def write_all(path: Path) -> int:
    """Every style in one PDF: the overview, then each sheet."""
    all_sheets = sheets()
    total = 1 + sum(len(s.pages) + 1 for s in all_sheets)
    c = NumberedCanvas(str(path), pagesize=(PAGE_W, PAGE_H))
    c.setTitle(LABEL)
    overview_page(c, total)
    at = 2
    for s in all_sheets:
        c.showPage()
        at = _write_sheet(c, s, at, total, LABEL)
    c.save()
    return total
