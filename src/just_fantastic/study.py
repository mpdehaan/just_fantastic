# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Study sheets that aren't about one song: the chords of every key, and the
scales and modes, drawn with the same keyboards as the song PDFs.

    python -m just_fantastic.study chords --output output/study/chords.pdf
    python -m just_fantastic.study scales --output output/study/scales.pdf

chords.pdf (portrait, two keyboards wide): three pages per key, going up the
keyboard from C: the major key's scale and its seven chords (I ii iii IV V
vi vii°), then the natural minor's, then the harmonic minor's.

scales.pdf (portrait, two keyboards wide): all twelve major scales on one
page, the natural minor scales on the next, the harmonic minor scales on the
next, then a page per key with the seven modes starting on that note; notes
that differ from the major scale are flagged.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter

from just_fantastic.outputs import palette
from just_fantastic.outputs.chord_chart import ChartEntry, _draw_keyboard, _keyboard_range, draw_chord_cell
from just_fantastic.outputs.palette import DEGREE_COLORS, INK, LIGHT_TEXT_ON, MUTED
from just_fantastic.outputs.pdf import HEADER_MARGIN, NumberedCanvas, draw_page_header, page_count_label, set_gutter
from just_fantastic.theory import roman_numeral, scale_steps, spell, tonic_pitch_class, triad_quality

PAGE_W, PAGE_H = landscape(letter)  # chords.pdf
PORTRAIT_W, PORTRAIT_H = letter  # scales.pdf: two keyboards wide
MARGIN = HEADER_MARGIN

# every key going up the keyboard from C, spelled the usual way
MAJOR_KEYS = ["C", "Db", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
MINOR_KEYS = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "G#", "A", "Bb", "B"]
MODES = ["Ionian", "Dorian", "Phrygian", "Lydian", "Mixolydian", "Aeolian", "Locrian"]
MODE_NOTES = {"Ionian": "the major scale", "Dorian": "minor, with a raised 6th",
              "Phrygian": "minor, with a lowered 2nd", "Lydian": "major, with a raised 4th",
              "Mixolydian": "major, with a lowered 7th", "Aeolian": "the natural minor scale",
              "Locrian": "lowered 2nd and 5th"}

ENHARMONIC = {"Db": "C#", "Eb": "D#", "F#": "Gb", "Ab": "G#", "Bb": "A#"}


def simplest_tonic(tonic: str, scale: str) -> str:
    """For a black-key tonic, whichever of its two names spells the scale
    with fewer sharps and flats (no double flats): C# Phrygian, Db Lydian."""
    other = ENHARMONIC.get(tonic)
    if not other:
        return tonic

    def accidentals(t: str) -> int:
        return sum(len(spell(t, d, s)) - 1 for d, s in enumerate(scale_steps(scale)))

    return other if accidentals(other) < accidentals(tonic) else tonic


SCALE_ROW_H = 40  # one labelled one-octave scale keyboard
WHITE_W = 21  # a white key on the scale keyboards
CHORD_KEYBOARD_H = 44
FLAG = colors.HexColor("#E5484D")  # notes of a mode that differ from the major scale


def pretty(name: str) -> str:
    """A note name as printed: 'Eb', 'F#' (the PDF fonts have no ♭/♯ signs,
    so the same spelling as the rest of just_fantastic's pages)."""
    return name


# ---------------------------------------------------------------- music

def scale_notes(tonic: str, scale: str) -> list[tuple[int, str]]:
    """(pitch from middle C up, spelled name) for each degree of the scale."""
    steps = scale_steps(scale)
    t = 60 + tonic_pitch_class(tonic)
    return [(t + s, spell(tonic, d, s)) for d, s in enumerate(steps)]


def scale_chords(tonic: str, scale: str) -> list[ChartEntry]:
    """The seven triads built on the scale's degrees, in order."""
    steps = scale_steps(scale)
    out = []
    for i in range(7):
        idx = [i, (i + 2) % 7, (i + 4) % 7]
        root_pc = (tonic_pitch_class(tonic) + steps[i]) % 12
        root = 60 + root_pc if root_pc < 7 else 48 + root_pc  # keep the chords near middle C
        third, fifth = (steps[idx[1]] - steps[i]) % 12, (steps[idx[2]] - steps[i]) % 12
        quality = triad_quality(third, fifth)
        names = [spell(tonic, j, steps[j]) for j in idx]
        symbol = names[0] + {"": "", "m": "m", "dim": "dim", "aug": "aug"}.get(quality, quality)
        out.append(ChartEntry(name=symbol, roman=roman_numeral(i + 1, quality, 5, None, 0), key=f"{tonic} {scale}",
                              pitches=[root, root + third, root + fifth], note_names=names,
                              label=pretty(symbol), roman_label=roman_numeral(i + 1, quality, 5, None, 0)))
    return out


# ---------------------------------------------------------------- drawing

_BLACK = (1, 3, 6, 8, 10)


def draw_scale(c, x: float, top: float, tonic: str, scale: str, label: str, label_w: float,
               compare_with: str | None = None, flag_text: bool = False) -> None:
    """A one-octave keyboard from the tonic, each scale note in its degree
    color with its name and degree. With ``compare_with`` (e.g. "major"),
    degrees that differ from that scale are numbered b3/#4, marked with a red
    dot above the key, and listed."""
    steps = scale_steps(scale)
    base = scale_steps(compare_with) if compare_with else steps
    t = 60 + tonic_pitch_class(tonic)
    lo, hi = t, t + 11
    while lo % 12 in _BLACK:
        lo -= 1
    while hi % 12 in _BLACK:
        hi += 1
    fills, labels, dark, changed, flagged = {}, {}, set(), [], []
    for d, s in enumerate(steps, start=1):
        p = t + s
        name = pretty(spell(tonic, d - 1, s))
        shift = s - base[d - 1]
        number = ("b" * -shift if shift < 0 else "#" * shift) + str(d)
        if shift:
            changed.append(f"{name} ({number})")
            flagged.append(p)
        fills[p] = DEGREE_COLORS[d]
        labels[p] = f"{name}\n{number}"
        if d in LIGHT_TEXT_ON:
            dark.add(p)
    white_keys = [p for p in range(lo, hi + 1) if p % 12 not in _BLACK]
    kb_h = SCALE_ROW_H - 8
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(x, top - kb_h / 2 + 1, label)
    kx = x + label_w
    _draw_keyboard(c, kx, top - kb_h, WHITE_W * len(white_keys), kb_h, lo, hi, fills, labels=labels,
                   octave_labels=False, visible=(t, t + 11), dark_text=dark, label_size=7)
    if flagged:  # a red dot above each key that differs from the major scale
        c.setFillColor(FLAG)
        for p in flagged:
            if p % 12 in _BLACK:
                cx = kx + white_keys.index(p - 1) * WHITE_W + WHITE_W
            else:
                cx = kx + white_keys.index(p) * WHITE_W + WHITE_W / 2
            c.circle(cx, top + 4, 2.6, stroke=0, fill=1)
    if compare_with and flag_text:
        c.setFont("Helvetica", 8.5)
        tx = kx + WHITE_W * len(white_keys) + 12
        if changed:
            c.setFillColor(FLAG)
            c.drawString(tx, top - kb_h / 2 + 4, f"differs from {pretty(tonic)} major: " + ", ".join(changed))
        else:
            c.setFillColor(MUTED)
            c.drawString(tx, top - kb_h / 2 + 4, f"the same notes as {pretty(tonic)} major")


def draw_scale_block(c, x: float, top: float, width: float, tonic: str, scale: str, label: str,
                     note: str = "", compare_with: str | None = None, kb_h: float = 52) -> float:
    """The portrait version of draw_scale: the name (and a short note) above,
    a one-octave keyboard as wide as ``width`` below, and, with
    ``compare_with``, the notes that differ from that scale listed under it.
    Returns the height used."""
    steps = scale_steps(scale)
    base = scale_steps(compare_with) if compare_with else steps
    t = 60 + tonic_pitch_class(tonic)
    lo, hi = t, t + 11
    while lo % 12 in _BLACK:
        lo -= 1
    while hi % 12 in _BLACK:
        hi += 1
    fills, labels, dark, changed, flagged = {}, {}, set(), [], []
    for d, st in enumerate(steps, start=1):
        p = t + st
        name = spell(tonic, d - 1, st)
        shift = st - base[d - 1]
        number = ("b" * -shift if shift < 0 else "#" * shift) + str(d)
        if shift:
            changed.append(f"{name} ({number})")
            flagged.append(p)
        fills[p] = DEGREE_COLORS[d]
        labels[p] = f"{name}\n{number}"
        if d in LIGHT_TEXT_ON:
            dark.add(p)
    white_keys = [p for p in range(lo, hi + 1) if p % 12 not in _BLACK]
    white_w = width / len(white_keys)
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(x, top - 11, label)
    if note:
        c.setFont("Helvetica", 8)
        c.setFillColor(MUTED)
        c.drawString(x + c.stringWidth(label, "Helvetica-Bold", 11) + 8, top - 11, note)
    kb_top = top - 22
    _draw_keyboard(c, x, kb_top - kb_h, width, kb_h, lo, hi, fills, labels=labels, octave_labels=False,
                   visible=(t, t + 11), dark_text=dark, label_size=8.5)
    if flagged:  # a red dot above each key that differs
        c.setFillColor(FLAG)
        for p in flagged:
            i = white_keys.index(p - 1) + 1 if p % 12 in _BLACK else white_keys.index(p) + 0.5
            c.circle(x + i * white_w, kb_top + 4, 2.8, stroke=0, fill=1)
    used = 22 + kb_h + 6
    if compare_with:
        c.setFont("Helvetica", 8)
        text = (f"differs from {tonic} major: " + ", ".join(changed)) if changed \
            else f"the same notes as {tonic} major"
        c.setFillColor(FLAG if changed else MUTED)
        line, y = "", top - used - 8
        for word in text.split(" "):  # wrap to the column
            if line and c.stringWidth(f"{line} {word}", "Helvetica", 8) > width:
                c.drawString(x, y, line)
                line, y = word, y - 10
            else:
                line = f"{line} {word}".strip()
        c.drawString(x, y, line)
        used = top - y + 4
    return used


def _caption(c, y: float, text: str) -> None:
    c.setFont("Helvetica", 9)
    c.setFillColor(MUTED)
    c.drawString(MARGIN, y, text)


CHORD_PAGES = [("major", "Major", "major", "The major scale, then the chord built on each of its notes, in order."),
               ("minor", "Minor", "natural minor", "The natural minor scale, then the chord built on each of its "
                                                  "notes, in order."),
               ("harmonic minor", "Harmonic Minor", "harmonic minor",
                "The harmonic minor: the natural minor with its 7th raised, which makes the V major "
                "and the III augmented.")]


def chords_page(c, tonic: str, scale: str, heading: str, scale_name: str, caption: str,
                page: int, total: int) -> None:
    """Portrait, two keyboards wide: the scale, then its seven chords."""
    y = draw_page_header(c, f"{tonic} {heading}", page_count_label("Chords", page, total))
    _caption(c, y - 6, caption)
    gap = 26
    col_w = (PORTRAIT_W - 2 * MARGIN - gap) / 2
    top = y - 24
    top -= draw_scale_block(c, MARGIN, top, col_w, tonic, scale, f"{tonic} {scale_name} scale", kb_h=56) + 8
    chords = scale_chords(tonic, scale)
    lo, hi = _keyboard_range(chords)
    cell_h = (top - MARGIN) / 4
    for i, entry in enumerate(chords):
        row, col = divmod(i, 2)
        draw_chord_cell(c, entry, MARGIN + col * (col_w + gap), top - row * cell_h, col_w, lo, hi,
                        keyboard_h=cell_h - 56, pressed={p: DEGREE_COLORS[i + 1] for p in entry.pitches})


def write_chords(path: Path) -> int:
    """Three portrait pages per key, going up the keyboard from C: the major
    key, the natural minor, the harmonic minor."""
    c = NumberedCanvas(str(path), pagesize=(PORTRAIT_W, PORTRAIT_H))
    c.setTitle("Chords in every key")
    total, page = len(CHORD_PAGES) * len(MAJOR_KEYS), 0
    for major, minor in zip(MAJOR_KEYS, MINOR_KEYS):
        for scale, heading, scale_name, caption in CHORD_PAGES:
            if page:
                c.showPage()
            page += 1
            chords_page(c, major if scale == "major" else minor, scale, heading, scale_name, caption, page, total)
    c.save()
    return total


def write_scales(path: Path) -> int:
    """Portrait, two keyboards wide: the major scales, the minor scales, then
    the modes on each note."""
    c = NumberedCanvas(str(path), pagesize=(PORTRAIT_W, PORTRAIT_H))
    c.setTitle("Scales and modes")
    total = 3 + len(MAJOR_KEYS)
    gap = 26
    col_w = (PORTRAIT_W - 2 * MARGIN - gap) / 2

    def columns(items, y_start: float, rows: int):
        """Each item into a two-column grid, down the left column first."""
        row_h = (y_start - MARGIN - 6) / rows
        for i, item in enumerate(items):
            col, row = divmod(i, rows)
            yield MARGIN + col * (col_w + gap), y_start - row * row_h, row_h, item

    # all the major scales, down two columns
    y = draw_page_header(c, "Major Scales", page_count_label("Scales", 1, total))
    _caption(c, y - 6, "Every major scale, going up the keyboard from C. Colors and numbers are the scale degrees.")
    for x, top, row_h, tonic in columns(MAJOR_KEYS, y - 22, 6):
        draw_scale_block(c, x, top, col_w, tonic, "major", f"{tonic} major", kb_h=min(64, row_h - 34))
    # the minor scales: the natural minor, then the harmonic minor
    for n, (title, scale, caption) in enumerate((
            ("Minor Scales", "minor", "Every natural minor scale, going up the keyboard from C."),
            ("Harmonic Minor Scales", "harmonic minor",
             "Every harmonic minor scale: the natural minor with its 7th raised a half step.")), start=2):
        c.showPage()
        y = draw_page_header(c, title, page_count_label("Scales", n, total))
        _caption(c, y - 6, caption)
        for x, top, row_h, tonic in columns(MINOR_KEYS, y - 22, 6):
            draw_scale_block(c, x, top, col_w, tonic, scale, f"{tonic} {scale}", kb_h=min(64, row_h - 34))
    # the modes on each note, down two columns
    for n, tonic in enumerate(MAJOR_KEYS, start=4):
        c.showPage()
        names = f"{tonic} / {ENHARMONIC[tonic]}" if tonic in ENHARMONIC else tonic
        y = draw_page_header(c, f"Modes in {names}", page_count_label("Scales", n, total))
        _caption(c, y - 6, f"The seven modes starting on {names}. Notes marked b or # (red dots) "
                           f"differ from the major scale on the same note.")
        for x, top, row_h, mode in columns(MODES, y - 22, 4):
            t = simplest_tonic(tonic, mode)  # each mode under the name that reads most simply
            draw_scale_block(c, x, top, col_w, t, mode, f"{t} {mode}", note=MODE_NOTES[mode],
                             compare_with="major", kb_h=min(70, row_h - 60))
    c.save()
    return total


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    from just_fantastic.accompaniment import available_sheets, load_sheet, write_sheet
    accompaniments = {("accompaniment-" + name.replace("_", "-")).rstrip("-"): name for name in available_sheets()}
    from just_fantastic import drum_styles
    styles = {drum_styles.pdf_name(s): s.id for s in drum_styles.sheets()}
    p.add_argument("sheet", choices=["chords", "scales", "circle", "circle-poster", "circle-chords",
                                     "circle-progressions", "songwriting", "drumming", "drum-styles", *styles, "arrangement",
                                     "orchestration", *accompaniments])
    p.add_argument("--output", required=True, help="the PDF to write")
    p.add_argument("--black-and-white", action="store_true",
                   default=os.environ.get("BLACK_AND_WHITE", "").strip().lower() not in ("", "0", "no", "false"))
    p.add_argument("--gutter", default=os.environ.get("GUTTER") or "top")
    args = p.parse_args(argv)
    palette.use_black_and_white(args.black_and_white)
    set_gutter(args.gutter)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    from just_fantastic.circle_of_fifths import write_chord_wheel, write_circle, write_poster, write_progressions
    from just_fantastic.songwriting import write_songwriting
    from just_fantastic.arranging import write_arrangement, write_orchestration
    from just_fantastic.drumming import write_drumming
    writers = {"chords": write_chords, "scales": write_scales, "circle": write_circle, "circle-poster": write_poster,
               "circle-chords": write_chord_wheel, "circle-progressions": write_progressions,
               "songwriting": write_songwriting, "drumming": write_drumming, "drum-styles": drum_styles.write_all,
               "arrangement": write_arrangement, "orchestration": write_orchestration,
               **{key: (lambda path, sid=sid: drum_styles.write_sheet_pdf(sid, path)) for key, sid in styles.items()},
               **{key: (lambda path, name=name: write_sheet(load_sheet(name), path))
                  for key, name in accompaniments.items()}}
    pages = writers[args.sheet](out)
    print(f"wrote {out.resolve()} ({pages} pages)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
