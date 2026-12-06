# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The circle of fifths, drawn with the same keyboards as the other study sheets.

circle.pdf: the circle itself, large (major keys outside, their relative
minors inside, each key's sharps or flats), then one page per key in circle
order. A major key's six main chords sit together on the circle as a 3 x 2
block (IV I V on the outside, ii vi iii inside), so each key's page shows that
block highlighted on a small circle, the scale, and the six chords laid out in
the same shape, plus the vii°.

circle_poster.pdf: one page, the circle with each key's scale on a keyboard
beside it and a line to its place on the circle.

    python -m just_fantastic.study circle --output output/study/circle.pdf
    python -m just_fantastic.study circle-poster --output output/study/circle_poster.pdf
"""

from __future__ import annotations

import math
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter

from just_fantastic.outputs.chord_chart import _keyboard_range, draw_chord_cell
from just_fantastic.outputs.palette import DEGREE_COLORS, INK, MUTED, tint
from just_fantastic.outputs.pdf import HEADER_MARGIN, NumberedCanvas, draw_page_header, page_count_label
from just_fantastic.study import draw_scale, draw_scale_block, scale_chords
from just_fantastic.theory import scale_steps, spell, tonic_pitch_class

PAGE_W, PAGE_H = landscape(letter)
MARGIN = HEADER_MARGIN

# clockwise from the top: (major key, its relative minor, sharps (+) or flats (-))
CIRCLE = [("C", "A", 0), ("G", "E", 1), ("D", "B", 2), ("A", "F#", 3), ("E", "C#", 4), ("B", "G#", 5),
          ("F#", "D#", 6), ("Db", "Bb", -5), ("Ab", "F", -4), ("Eb", "C", -3), ("Bb", "G", -2), ("F", "D", -1)]
BOTTOM = 6  # the bottom of the circle, where sharps meet flats: F#/Gb and D#m/Ebm
OTHER_NAME = {"F#": "Gb", "D#": "Eb"}

SHARP = colors.HexColor("#F76B15")
FLAT = colors.HexColor("#0090FF")
NATURAL = colors.HexColor("#8B8D98")


def signature(n: int) -> str:
    return "no sharps or flats" if n == 0 else f"{abs(n)} {'sharp' if n > 0 else 'flat'}{'' if abs(n) == 1 else 's'}"


def short_signature(n: int) -> str:
    return "" if n == 0 else f"{abs(n)}{'#' if n > 0 else 'b'}"


def key_color(n: int, strength: float = 1.0):
    """Sharp keys orange, flat keys blue, deeper with more of them; C grey."""
    base = NATURAL if n == 0 else (SHARP if n > 0 else FLAT)
    depth = 0.15 + 0.1 * (6 - abs(n)) if n else 0.35
    return tint(base, 1 - (1 - depth) * strength)


def _angle(i: float) -> float:
    """Degrees (counterclockwise from 3 o'clock) of position i, with 0 at the top going clockwise."""
    return 90 - 30 * i


def draw_circle(c, cx: float, cy: float, r: float, highlight: set[int] | None = None,
                labels: bool = True) -> None:
    """The circle: 12 wedges of major keys outside, minors inside. With
    ``highlight`` (circle positions), only those wedges keep their color."""
    r_in, r_hole = r * 0.68, r * 0.40
    for ring, (outer, inner) in enumerate(((r, r_in), (r_in, r_hole))):
        for i, (_, _, n) in enumerate(CIRCLE):
            dim = highlight is not None and (i, ring) not in highlight
            fill = colors.HexColor("#F1F1F4") if dim else key_color(n, 1.0 if ring == 0 else 0.6)
            c.setFillColor(fill)
            c.setStrokeColor(colors.white)
            c.setLineWidth(1.5)
            c.wedge(cx - outer, cy - outer, cx + outer, cy + outer, _angle(i) - 15, 30, stroke=1, fill=1)
        c.setFillColor(colors.white)
        c.circle(cx, cy, inner, stroke=0, fill=1)
    if not labels:
        return
    big = r / 7.5
    for i, (major, minor, n) in enumerate(CIRCLE):
        a = math.radians(_angle(i))
        dim = highlight is not None
        # major key names, and their sharps/flats just outside
        x, y = cx + math.cos(a) * r * 0.84, cy + math.sin(a) * r * 0.84
        name = f"{major}/{OTHER_NAME[major]}" if i == BOTTOM else major
        c.setFillColor(INK if not dim or (i, 0) in highlight else MUTED)
        c.setFont("Helvetica-Bold", big * (0.75 if "/" in name else 1))
        c.drawCentredString(x, y - big * 0.35, name)
        x, y = cx + math.cos(a) * r * 0.54, cy + math.sin(a) * r * 0.54
        mname = f"{minor}m/{OTHER_NAME[minor]}m" if i == BOTTOM else f"{minor}m"
        c.setFillColor(INK if not dim or (i, 1) in highlight else MUTED)
        c.setFont("Helvetica", big * (0.48 if "/" in mname else 0.7))
        c.drawCentredString(x, y - big * 0.25, mname)
        if r > 120:
            x, y = cx + math.cos(a) * (r + big * 0.9), cy + math.sin(a) * (r + big * 0.9)
            c.setFillColor(MUTED)
            c.setFont("Helvetica", big * 0.5)
            c.drawCentredString(x, y - big * 0.18, short_signature(n) or "0")
    if r > 120:
        c.setFillColor(MUTED)
        c.setFont("Helvetica", big * 0.45)
        c.drawCentredString(cx, cy + big * 0.25, "major keys outside")
        c.drawCentredString(cx, cy - big * 0.45, "relative minors inside")


def _block(i: int) -> set[tuple[int, int]]:
    """A key's six chords on the circle: it and its two neighbours, outside and in."""
    return {((i + d) % 12, ring) for d in (-1, 0, 1) for ring in (0, 1)}


def _new_note(frm: str, to: str) -> str:
    """The one note of ``to`` major that ``frm`` major doesn't have."""
    have = {(tonic_pitch_class(frm) + s) % 12 for s in scale_steps("major")}
    steps = scale_steps("major")
    for d, s in enumerate(steps):
        if (tonic_pitch_class(to) + s) % 12 not in have:
            return spell(to, d, s)
    return ""


def circle_page(c, page: int, total: int) -> None:
    y = draw_page_header(c, "The Circle of Fifths", page_count_label("Circle of Fifths", page, total))
    c.setFont("Helvetica", 9)
    c.setFillColor(MUTED)
    c.drawString(MARGIN, y - 6, "Clockwise, each key is a fifth higher and has one more sharp (or one fewer flat). "
                                "Neighbours share all but one note.")
    text_w = 230  # a column on the left for the text and legend; the circle fills the rest
    area_x, area_w = MARGIN + text_w, PAGE_W - 2 * MARGIN - text_w
    r = min((y - 30 - MARGIN) / 2 - 18, area_w / 2.3)
    draw_circle(c, area_x + area_w / 2, MARGIN + 14 + (y - 30 - MARGIN) / 2 - 8, r)
    # how to read a key's chords off the circle, beside it
    tx = MARGIN
    ty = MARGIN + 2 * r - 40
    lines = ["A key's chords on the circle", "",
             "Find the key on the outside ring:", "its neighbours are IV (left) and V (right).",
             "The minors inside them are ii, vi and iii.", "", "For C major:",
             "     F    C    G      IV   I   V", "     Dm  Am  Em     ii   vi  iii",
             "", "The vii° (B° in C) is the one left over.", "The pages that follow show this for every key."]
    for k, line in enumerate(lines):
        c.setFont("Helvetica-Bold" if k == 0 else "Helvetica", 10 if k == 0 else 9)
        c.setFillColor(INK if k == 0 else MUTED)
        c.drawString(tx, ty - k * 13, line)
    legend = [(key_color(3), "sharp keys"), (key_color(-3), "flat keys"), (key_color(0), "no sharps or flats")]
    for k, (col, text) in enumerate(legend):
        c.setFillColor(col)
        c.rect(MARGIN, MARGIN + 40 - k * 16, 10, 10, stroke=0, fill=1)
        c.setFillColor(MUTED)
        c.setFont("Helvetica", 9)
        c.drawString(MARGIN + 15, MARGIN + 41 - k * 16, text)


def key_page(c, i: int, page: int, total: int) -> None:
    major, minor, n = CIRCLE[i]
    title = f"{major} Major" + (f" / {OTHER_NAME[major]} Major" if i == BOTTOM else "")
    y = draw_page_header(c, title, page_count_label("Circle of Fifths", page, total))
    left, right = CIRCLE[(i - 1) % 12][0], CIRCLE[(i + 1) % 12][0]
    c.setFont("Helvetica", 9)
    c.setFillColor(MUTED)
    c.drawString(MARGIN, y - 6, f"{signature(n).capitalize()}. Relative minor: {minor}m. "
                                f"Its six main chords sit together on the circle (highlighted).")
    # the small circle, with this key's block highlighted
    r = 78
    draw_circle(c, MARGIN + r, y - 30 - r, r, highlight=_block(i))
    # the scale beside it
    sx = MARGIN + 2 * r + 40
    draw_scale(c, sx, y - 34, major, "major", f"{major} major scale", 125)
    c.setFont("Helvetica", 9)
    c.setFillColor(INK)
    c.drawString(sx, y - 100, f"Next clockwise: {right} major, which adds {_new_note(major, right)}.")
    c.drawString(sx, y - 114, f"Next counter-clockwise: {left} major, which adds {_new_note(major, left)}.")
    c.setFillColor(MUTED)
    c.drawString(sx, y - 128, "Neighbouring keys share six of their seven notes.")
    # the six chords in the circle's shape, and the vii° beside them
    chords = scale_chords(major, "major")
    lo, hi = _keyboard_range(chords)
    columns, gap = 4, 16
    cell_w = (PAGE_W - 2 * MARGIN - gap * (columns - 1)) / columns
    top = y - 30 - 2 * r - 26
    cell_h = (top - MARGIN) / 2
    kb_h = cell_h - 52
    layout = [(3, 0, 0), (0, 0, 1), (4, 0, 2), (6, 0, 3), (1, 1, 0), (5, 1, 1), (2, 1, 2)]
    for degree, row, col in layout:
        entry = chords[degree]
        x = MARGIN + col * (cell_w + gap)
        y_top = top - row * cell_h
        draw_chord_cell(c, entry, x, y_top, cell_w, lo, hi, keyboard_h=kb_h,
                        pressed={p: DEGREE_COLORS[degree + 1] for p in entry.pitches})
    c.setFont("Helvetica", 8.5)
    c.setFillColor(MUTED)
    x = MARGIN + 3 * (cell_w + gap)
    for k, line in enumerate(["Top row: the key and its neighbours", "on the outside of the circle.",
                              "Bottom row: the minors inside them.", "",
                              "Above: the vii°, the one chord", "that isn't on the circle."]):
        c.drawString(x, top - cell_h - 18 - k * 12, line)


def write_circle(path: Path) -> int:
    c = NumberedCanvas(str(path), pagesize=(PAGE_W, PAGE_H))
    c.setTitle("The circle of fifths")
    total = 1 + len(CIRCLE)
    circle_page(c, 1, total)
    for i in range(len(CIRCLE)):
        c.showPage()
        key_page(c, i, i + 2, total)
    c.save()
    return total


def write_poster(path: Path) -> int:
    """One page: the circle, and each key's scale on a keyboard beside it
    with a line to its wedge."""
    c = NumberedCanvas(str(path), pagesize=(PAGE_W, PAGE_H))
    c.setTitle("The circle of fifths, with scales")
    y = draw_page_header(c, "The Circle of Fifths", "every major scale")
    r = 150
    cx, cy = PAGE_W / 2, MARGIN + (y - MARGIN) / 2 - 6
    draw_circle(c, cx, cy, r)
    kb_w, rows = 150, 6
    row_h = (y - 14 - MARGIN) / rows
    # right side: C at the top down to B; left side: F at the top down to F#
    right = [0, 1, 2, 3, 4, 5]
    left = [11, 10, 9, 8, 7, 6]
    for side, positions in (("right", right), ("left", left)):
        x = PAGE_W - MARGIN - kb_w if side == "right" else MARGIN
        for row, i in enumerate(positions):
            major, _, n = CIRCLE[i]
            top = y - 10 - row * row_h
            draw_scale_block(c, x, top, kb_w, major, "major", f"{major} major", kb_h=row_h - 34)
            c.setFont("Helvetica", 7.5)
            c.setFillColor(MUTED)
            c.drawRightString(x + kb_w, top - 11, short_signature(n) and signature(n))
            # a line from the keyboard to the key's wedge, ending in a dot
            a = math.radians(_angle(i))
            ex, ey = cx + math.cos(a) * (r + 3), cy + math.sin(a) * (r + 3)
            sx = x if side == "right" else x + kb_w
            sy = top - 22 - (row_h - 34) / 2
            c.setStrokeColor(key_color(n, 1.0))
            c.setLineWidth(1)
            c.line(sx + (-4 if side == "right" else 4), sy, ex, ey)
            c.setFillColor(key_color(n, 1.0))
            c.circle(ex, ey, 2.5, stroke=0, fill=1)
    c.save()
    return 1



# ---------------------------------------------------------------- chords on the circle

def _chord_notes(root: str, minor: bool) -> tuple[list[int], list[str]]:
    """A root-position triad near middle C, and its spelled names."""
    r = 60 + tonic_pitch_class(root)
    third = 3 if minor else 4
    return [r, r + third, r + 7], [spell(root, 0, 0), spell(root, 2, third), spell(root, 4, 7)]


def _draw_chord_keyboard(c, x: float, top: float, width: float, kb_h: float, name: str,
                         pitches: list[int], names: list[str], fill, note: str = "") -> None:
    """A chord's name (and notes) above a keyboard from C4 with its keys pressed."""
    from just_fantastic.outputs.chord_chart import _draw_keyboard
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(x, top - 11, name)
    c.setFont("Helvetica", 8)
    c.setFillColor(MUTED)
    c.drawString(x + c.stringWidth(name, "Helvetica-Bold", 11) + 6, top - 11, " ".join(names))
    if note:
        c.drawRightString(x + width, top - 11, note)
    lo, hi = 60, 79
    _draw_keyboard(c, x, top - 18 - kb_h, width, kb_h, lo, hi, {p: fill for p in pitches},
                   labels=dict(zip(pitches, names)), octave_labels=False, dark_text=set(pitches), label_size=7)


def _around_circle(c, title: str, detail: str, ring: int, items) -> None:
    """The circle in the middle and a keyboard for each wedge down both sides,
    with a line from each keyboard to its wedge on ``ring`` (0 outside, 1 inside).
    ``items`` gives, for each circle position, a function drawing its keyboard."""
    y = draw_page_header(c, title, detail)
    r = 150
    cx, cy = PAGE_W / 2, MARGIN + (y - MARGIN) / 2 - 6
    draw_circle(c, cx, cy, r, highlight={(i, ring) for i in range(12)} if ring else None)
    kb_w, rows = 150, 6
    row_h = (y - 14 - MARGIN) / rows
    for side, positions in (("right", [0, 1, 2, 3, 4, 5]), ("left", [11, 10, 9, 8, 7, 6])):
        x = PAGE_W - MARGIN - kb_w if side == "right" else MARGIN
        for row, i in enumerate(positions):
            top = y - 10 - row * row_h
            kb_h = row_h - 34
            items[i](x, top, kb_w, kb_h)
            a = math.radians(_angle(i))
            reach = r + 3  # the line stops at the circle's edge, above the wedge (minors sit just inside)
            ex, ey = cx + math.cos(a) * reach, cy + math.sin(a) * reach
            sx = x - 4 if side == "right" else x + kb_w + 4
            sy = top - 18 - kb_h / 2
            col = key_color(CIRCLE[i][2], 1.0)
            c.setStrokeColor(col)
            c.setLineWidth(1)
            c.line(sx, sy, ex, ey)
            c.setFillColor(col)
            c.circle(ex, ey, 2.5, stroke=0, fill=1)


def write_chord_wheel(path: Path) -> int:
    """Two pages: the twelve major chords around the circle, then the twelve
    minor chords around it."""
    c = NumberedCanvas(str(path), pagesize=(PAGE_W, PAGE_H))
    c.setTitle("Chords on the circle of fifths")

    def major_item(i):
        root, _, n = CIRCLE[i]
        pitches, names = _chord_notes(root, False)
        name = f"{root}/{OTHER_NAME[root]}" if i == BOTTOM else root
        return lambda x, top, w, h: _draw_chord_keyboard(c, x, top, w, h, name, pitches, names,
                                                         key_color(n, 1.0), short_signature(n))

    def minor_item(i):
        _, root, n = CIRCLE[i]
        pitches, names = _chord_notes(root, True)
        name = f"{root}m/{OTHER_NAME[root]}m" if i == BOTTOM else f"{root}m"
        return lambda x, top, w, h: _draw_chord_keyboard(c, x, top, w, h, name, pitches, names,
                                                         key_color(n, 1.0), f"relative of {CIRCLE[i][0]}")

    _around_circle(c, "Major Chords on the Circle", page_count_label("Chord Wheel", 1, 2), 0,
                   [major_item(i) for i in range(12)])
    c.showPage()
    _around_circle(c, "Minor Chords on the Circle", page_count_label("Chord Wheel", 2, 2), 1,
                   [minor_item(i) for i in range(12)])
    c.save()
    return 2


# ---------------------------------------------------------------- progressions on the circle

PROGRESSION_KEYS = ["C", "G", "D", "A", "E", "F", "Bb"]
# (name, roman numerals, steps as scale degrees 1-7 or "b7", what it is)
PROGRESSIONS = [
    ("I - IV - V - I", ["I", "IV", "V", "I"], [1, 4, 5, 1],
     "The backbone of rock, folk and country (\"La Bamba\", \"Twist and Shout\"); the blues uses "
     "the same three chords. The key and its two neighbours on the circle."),
    ("ii - V - I", ["ii", "V", "I"], [2, 5, 1],
     "Jazz's basic move: three neighbours, stepping counter-clockwise around the circle to home."),
    ("vi - ii - V - I", ["vi", "ii", "V", "I"], [6, 2, 5, 1],
     "The circle progression: four steps in a row counter-clockwise, each a fifth down, "
     "pulling toward home (the turnaround of \"I Got Rhythm\")."),
    ("I - vi - IV - V", ["I", "vi", "IV", "V"], [1, 6, 4, 5],
     "The '50s progression (\"Stand By Me\", \"Heart and Soul\"): out to the relative minor "
     "and back around through IV and V."),
    ("I - V - vi - IV", ["I", "V", "vi", "IV"], [1, 5, 6, 4],
     "The modern pop progression (\"Let It Be\", \"Don't Stop Believin'\"): all four chords "
     "sit inside the key's block on the circle."),
    ("I - bVII - IV - I", ["I", "bVII", "IV", "I"], [1, "b7", 4, 1],
     "Rock's borrowed chord (\"Sweet Home Alabama\", Van Halen's \"Jump\"): bVII isn't in the key, "
     "but on the circle it's just two steps counter-clockwise, next to IV."),
]


def _progression_chord(key: str, step) -> tuple[str, list[int], bool]:
    """(name, pitch classes, minor?) of a scale degree (1-7, or "b7") in a major key."""
    steps = scale_steps("major")
    if step == "b7":
        root = spell(key, 6, 10)
        return root, [(tonic_pitch_class(key) + s) % 12 for s in (10, 14, 17)], False
    entry = scale_chords(key, "major")[step - 1]
    del steps
    return entry.name, [p % 12 for p in entry.pitches], entry.name.endswith("m")


def _circle_position(root_pc: int, minor: bool) -> tuple[int, int]:
    """Where a major or minor chord sits on the circle: (position, ring)."""
    for i, (major, rel_minor, _) in enumerate(CIRCLE):
        if tonic_pitch_class(rel_minor if minor else major) == root_pc:
            return i, 1 if minor else 0
    return 0, 0


def _draw_path(c, cx: float, cy: float, r: float, points: list[tuple[int, int]]) -> None:
    """Numbered dots on the wedges, joined by arrows, in order."""
    def where(pos):
        i, ring = pos
        a = math.radians(_angle(i))
        rad = r * (0.84 if ring == 0 else 0.54)
        return cx + math.cos(a) * rad, cy + math.sin(a) * rad

    c.setStrokeColor(INK)
    c.setFillColor(INK)
    c.setLineWidth(1.6)
    for a, b in zip(points, points[1:]):
        (x1, y1), (x2, y2) = where(a), where(b)
        if (x1, y1) == (x2, y2):
            continue
        ang = math.atan2(y2 - y1, x2 - x1)
        sx, sy = x1 + math.cos(ang) * 11, y1 + math.sin(ang) * 11
        ex, ey = x2 - math.cos(ang) * 12, y2 - math.sin(ang) * 12
        c.line(sx, sy, ex, ey)
        head = c.beginPath()
        head.moveTo(ex, ey)
        head.lineTo(ex - math.cos(ang - 0.4) * 7, ey - math.sin(ang - 0.4) * 7)
        head.lineTo(ex - math.cos(ang + 0.4) * 7, ey - math.sin(ang + 0.4) * 7)
        head.close()
        c.drawPath(head, stroke=0, fill=1)
    labels: dict[tuple[float, float], list[str]] = {}
    for n, pos in enumerate(points, start=1):
        labels.setdefault(where(pos), []).append(str(n))
    for (x, y), nums in labels.items():
        c.setFillColor(INK)
        c.circle(x, y, 9, stroke=0, fill=1)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 8 if len(nums) == 1 else 6.5)
        c.drawCentredString(x, y - 2.8, ",".join(nums))


def progression_page(c, prog, key: str, page: int, total: int) -> None:
    from just_fantastic.arrange import _movement, _voicings
    from just_fantastic.outputs.chord_changes import MOVE, STAY
    from just_fantastic.outputs.chord_chart import ChartEntry
    name, romans, steps, about = prog
    chords = [_progression_chord(key, s) for s in steps]
    y = draw_page_header(c, f"{name} in {key}", page_count_label("Progressions", page, total))
    # the path on the circle
    r = 105
    cx, cy = MARGIN + r + 8, y - 26 - r
    draw_circle(c, cx, cy, r, highlight={_circle_position(pcs[0], minor) for _, pcs, minor in chords})
    _draw_path(c, cx, cy, r, [_circle_position(pcs[0], minor) for _, pcs, minor in chords])
    # what it is, beside the circle
    tx = cx + r + 40
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 22)
    c.drawString(tx, y - 40, "   ".join(n for n, _, _ in chords))
    c.setFont("Times-Bold", 16)
    c.setFillColor(MUTED)
    c.drawString(tx, y - 62, "   ".join(romans))
    c.setFont("Helvetica", 10)
    c.setFillColor(INK)
    line, ly = "", y - 88
    for word in about.split(" "):
        if line and c.stringWidth(f"{line} {word}", "Helvetica", 10) > PAGE_W - MARGIN - tx:
            c.drawString(tx, ly, line)
            line, ly = word, ly - 14
        else:
            line = f"{line} {word}".strip()
    c.drawString(tx, ly, line)
    c.setFont("Helvetica", 8.5)
    c.setFillColor(MUTED)
    c.drawString(tx, ly - 24, "On the circle: the numbered dots are the chords in order. A step counter-clockwise "
                              "is a fifth down,")
    c.drawString(tx, ly - 36, "the strongest pull toward home. The same pattern works in every key: "
                              "turn the circle.")
    c.drawString(tx, ly - 54, "Below, each chord is played as close as possible to the one before: "
                              "blue keys stay, red keys move.")
    # the chords in order, each voiced near the one before
    columns, gap = 4, 16
    cell_w = (PAGE_W - 2 * MARGIN - gap * (columns - 1)) / columns
    top = cy - r - 30
    kb_h = top - MARGIN - 60
    previous = None
    voiced = []
    for (cname, pcs, minor), roman in zip(chords, romans):
        options = _voicings(pcs)
        if previous is None:  # start in root position, near middle C
            v = min((o for o in options if o[0] % 12 == pcs[0]), key=lambda o: abs(sum(o) / 3 - 62))
        else:
            v = min(options, key=lambda o: (_movement(o, previous), abs(sum(o) / 3 - 62)))
        voiced.append((cname, roman, v, previous))
        previous = v
    # two octaves from the C below the lowest note, as on the chord charts
    lo = 12 * (min(min(v) for _, _, v, _ in voiced) // 12)
    hi = max(lo + 23, 12 * (max(max(v) for _, _, v, _ in voiced) // 12) + 11)
    kb_h = min(kb_h, 115)
    for k, (cname, roman, v, before) in enumerate(voiced):
        names = []
        for p in v:  # spell each note from the chord's own letters
            for letter_step, semis in ((0, 0), (2, 3), (2, 4), (4, 7)):
                if (p - (60 + tonic_pitch_class(cname.rstrip("m")))) % 12 == semis:
                    names.append(spell(cname.rstrip("m"), letter_step, semis))
                    break
        entry = ChartEntry(name=cname, roman=roman, key=key, pitches=v, note_names=names, label=cname,
                           roman_label=roman)
        stay = set(before or []) & set(v)
        fill = {p: (STAY if (before is None or p in stay) else MOVE) for p in v}
        draw_chord_cell(c, entry, MARGIN + k * (cell_w + gap), top, cell_w, lo, hi, keyboard_h=kb_h, pressed=fill)


def write_progressions(path: Path) -> int:
    c = NumberedCanvas(str(path), pagesize=(PAGE_W, PAGE_H))
    c.setTitle("Chord progressions on the circle of fifths")
    total, page = len(PROGRESSIONS) * len(PROGRESSION_KEYS), 0
    for prog in PROGRESSIONS:
        for key in PROGRESSION_KEYS:
            if page:
                c.showPage()
            page += 1
            progression_page(c, prog, key, page, total)
    c.save()
    return total
