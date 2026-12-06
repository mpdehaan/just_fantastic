# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""A song's learn packet for the screen: every part of the learn PDF, worked out
by the same code that draws it, so the song page can show any of them.

    GET /api/library/song/learn?path=...&simple=0|1

- ``pages``: the piano-roll pages exactly as the PDF splits them (a page per
  section when the song has sections), each with its label ("Chorus (1 of 2)"),
  the scale keyboards at its top, its rows, and the chords (or, simplified, the
  chord changes) along its bottom;
- ``chart``: the Chord Order pages' chords;
- ``changes``: the Chord Changes page;
- ``sequence``: the Chord Sequence page (chord blocks by bar, line by section);
- ``scales``: each key the song uses, its scale and its seven chords.

``simple`` gives the simplified learn packet (plain voice-led triads, an easy
left hand), as learn_simple.pdf does.
"""

from __future__ import annotations

import io

from fastapi import APIRouter, Request

from just_fantastic import JustFantasticError
from just_fantastic.server.library_api import _fail, lib, row_view, song_view

router = APIRouter(prefix="/api/library")


def _hex(c) -> str:
    return "#{:02x}{:02x}{:02x}".format(round(c.red * 255), round(c.green * 255), round(c.blue * 255))


def _scale_keys(tonic: str, scale: str, outside: dict[int, str] | None = None) -> dict:
    """A key's one-octave scale keyboard, as the learn pages draw it at their top:
    the scale's notes by degree, and out-of-key notes the song plays in it."""
    from just_fantastic.theory import scale_steps, spell, tonic_pitch_class
    t = 60 + tonic_pitch_class(tonic)
    steps = scale_steps(scale)
    notes = []
    for p in range(t, t + 12):
        rel = (p - t) % 12
        if rel in steps:
            d = steps.index(rel) + 1
            notes.append({"pitch": p, "name": spell(tonic, d - 1, rel), "degree": d})
        elif outside and p % 12 in outside:
            notes.append({"pitch": p, "name": outside[p % 12], "degree": None})
    return {"tonic": tonic, "scale": scale, "notes": notes}


def _outside_notes(song, start: float, end: float) -> dict[tuple[str, str], dict[int, str]]:
    """Out-of-key melody notes played from ``start`` to ``end``, per key (as the page header marks them)."""
    from just_fantastic.outputs.palette import degree_of
    from just_fantastic.outputs.piano_roll import _flat_key, _spelled
    out: dict[tuple[str, str], dict[int, str]] = {}
    for n in song.melody:
        if start - 1e-6 <= n.start < end - 1e-6:
            k = song.key_at(n.start)
            if degree_of(n.pitch % 12, k.tonic, k.scale) is None:
                out.setdefault((k.tonic, k.scale), {}).setdefault(n.pitch % 12, _spelled(n, _flat_key(k.tonic)))
    return out


def _chord(ch, pitches=None, names=None) -> dict:
    return {"label": ch.label, "roman": ch.roman_label, "name": ch.name, "key": ch.key,
            "pitches": list(pitches if pitches is not None else ch.pitches),
            "names": list(names if names is not None else ch.note_names)}


def printed_song(song, simple: bool):
    """The song as the learn PDF's piano-roll pages print it (repeats condensed;
    simplified with ``simple``): what the Sections view shows and plays."""
    from reportlab.pdfgen import canvas

    from just_fantastic.outputs.piano_roll import draw_learn_pages
    plan: list = []
    draw_learn_pages(canvas.Canvas(io.BytesIO()), song, simple=simple, plan=plan)
    return plan[0]["song"]


def pages_view(song, simple: bool) -> tuple[dict, list[dict]]:
    """The piano-roll pages of the learn PDF, and the printed song they show."""
    from reportlab.pdfgen import canvas

    from just_fantastic.outputs.chord_changes import MOVE, STAY
    from just_fantastic.outputs.key_guide import _chord_color
    from just_fantastic.outputs.piano_roll import change_strip_items, chord_strip_items, draw_learn_pages

    plan: list = []
    draw_learn_pages(canvas.Canvas(io.BytesIO()), song, simple=simple, plan=plan)
    printed = plan[0]["song"]
    bars = printed.bar_starts()
    pages = []
    for page in plan[1:]:
        outside = _outside_notes(printed, page["start"], page["end"])
        rows = [row_view(printed, list(row), bars.index(row[0]) + 1, lo, hi) for row, _, _, lo, hi in page["rows"]]
        if simple:
            triads: dict = {}
            strip = []
            for ch, before in change_strip_items(printed, page["start"], page["end"]):
                pitches = sorted(ch.pitches)
                if before is None:
                    fills = {p: _hex(_chord_color(ch, triads)) for p in pitches}
                else:
                    fills = {p: _hex(STAY if p in set(before.pitches) else MOVE) for p in pitches}
                strip.append({**_chord(ch, pitches, [n for n in ch.note_names]), "fills": fills,
                              "change": before is not None})
        else:
            strip = [{**_chord(it["chord"], it["pitches"], it["names"]),
                      "fills": {p: _hex(it["fill"]) for p in it["pitches"]}, "change": False}
                     for it in chord_strip_items(printed, page["start"], page["end"])]
        pages.append({"label": page["label"], "first": page["first"],
                      "keys": [_scale_keys(t, s, outside.get((t, s))) for t, s in page["keys"]],
                      "rows": rows, "start": page["start"], "end": page["end"], "strip": strip,
                      "stripKind": "changes" if simple else "chords"})
    return song_view(printed), pages


def chart_view(song) -> dict:
    """The Chord Order pages: each chord in the order first played, on a keyboard
    spanning all of them (blue keys, as the PDF draws them)."""
    from just_fantastic.outputs.chord_chart import _keyboard_range, _note_names, unique_chords
    entries = unique_chords(song)
    lo, hi = _keyboard_range(entries) if entries else (48, 71)
    multi_key = len({e.key for e in entries}) > 1
    return {"lo": lo, "hi": hi, "showKey": multi_key, "chords": [
        {"label": e.label, "roman": e.roman_label or e.roman, "name": e.name, "key": e.key, "pitches": list(e.pitches),
         "names": list(e.note_names) if len(e.note_names) == len(e.pitches) else [], "notes": _note_names(e)}
        for e in entries]}


def changes_view(song) -> list[dict]:
    """The Chord Changes page: each move between chords, in the order first made,
    with the keys that stay (blue) and the keys that move (red)."""
    from just_fantastic.outputs.chord_changes import MOVE, STAY, _closest, _names, _triad, chord_changes
    out = []
    for a, b, times in chord_changes(song):
        first = _triad(a)
        second = _closest(b, first)
        stay = {p for p in second if p in first}
        moving_from = sorted(p for p in first if p not in second)
        moving_to = sorted(p for p in second if p not in first)
        names_a, names_b = dict(zip(first, _names(a, first))), dict(zip(second, _names(b, second)))
        lo = min(first + second) - (min(first + second) % 12)
        out.append({
            "from": _chord(a, first, _names(a, first)), "to": _chord(b, second, _names(b, second)), "times": times,
            "lo": lo, "hi": lo + 23, "stay": sorted(stay),
            "fromFills": {p: _hex(STAY if p in stay else MOVE) for p in first},
            "toFills": {p: _hex(STAY if p in stay else MOVE) for p in second},
            "kept": ", ".join(names_b[p] for p in sorted(stay)) or "none",
            "moves": ", ".join(f"{names_a[f]}→{names_b[t]}" for f, t in zip(moving_from, moving_to)),
        })
    return out


def sequence_view(song) -> dict | None:
    """The Chord Sequence page: one block per chord change across the bars, a
    line per section (and every 8 bars), a scale keyboard wherever a key begins."""
    from just_fantastic.outputs.key_guide import _chord_color, chord_timeline_layout
    from just_fantastic.outputs.palette import DEGREE_COLORS
    layout = chord_timeline_layout(song)
    if layout is None:
        return None
    printed, bars, ends, spans, key_starts, lines = layout
    triads: dict = {}
    out_lines = []
    for name, idxs in lines:
        start, end = bars[idxs[0]], ends[idxs[-1]]
        blocks = []
        for ch, cs, ce in spans:
            s, e = max(cs, start), min(ce, end)
            if e <= s + 1e-6:
                continue
            fill = _chord_color(ch, triads)
            blocks.append({**_chord(ch), "start": s, "end": e, "continued": cs < start - 1e-6,
                           "fill": _hex(fill), "dark": fill == DEGREE_COLORS[3],
                           "playStart": cs, "playEnd": ce})
        repeats = []
        for r in printed.repeats:
            if r.end <= start + 1e-6 or r.start >= end - 1e-6:
                continue
            col1 = next(k for k, i in enumerate(idxs) if ends[i] > r.start + 1e-6)
            col2 = max(k for k, i in enumerate(idxs) if bars[i] < r.end - 1e-6)
            repeats.append({"from": col1, "to": col2, "times": r.times})
        out_lines.append({
            "name": name, "bars": [{"number": i + 1, "start": bars[i], "end": ends[i],
                                    "empty": not any(cs < ends[i] - 1e-6 and ce > bars[i] + 1e-6 for _, cs, ce in spans)}
                                   for i in idxs],
            "blocks": blocks, "repeats": repeats,
            "keys": [{"beat": b, **_scale_keys(t, s)} for b, t, s in key_starts if start - 1e-6 <= b < end - 1e-6],
        })
    return {"lines": out_lines, "estimated": song.chords_estimated}


def scales_view(song) -> list[dict]:
    """Each key the song uses: its scale (with the out-of-key notes the song plays
    in it) and the seven chords built on it, with how often each is played, and
    any chords borrowed from outside the key (key_guide's key pages)."""
    from just_fantastic.outputs.key_guide import BORROWED, UNUSED, _voice, diatonic_triads
    from just_fantastic.outputs.palette import DEGREE_COLORS, tint
    outside = _outside_notes(song, 0, song.end + 1)
    out = []
    for tonic, scale in dict.fromkeys((k.tonic, k.scale) for k in song.keys) or [("C", "major")]:
        in_key = [ch for ch in song.chords if ch.key == f"{tonic} {scale}"]
        used: dict[str, int] = {}
        for ch in in_key:
            used[ch.roman_label] = used.get(ch.roman_label, 0) + 1
        triads = []
        for t in diatonic_triads(tonic, scale):
            count = used.get(t["roman"], 0)
            pitches = _voice(t["pcs"])
            fill = _hex(DEGREE_COLORS[t["degree"]] if count else UNUSED)
            triads.append({"roman": t["roman"], "label": t["name"], "names": t["names"], "pitches": pitches,
                           "count": count, "fills": {p: fill for p in pitches}})
        diatonic = {t["roman"] for t in triads}
        borrowed = {}
        for ch in in_key:
            if ch.roman_label not in diatonic and ch.roman_label not in borrowed:
                pitches = _voice(ch.triad_pcs) if len(ch.triad_pcs) == 3 else list(ch.pitches)
                fill = _hex(tint(BORROWED, 0.1))
                borrowed[ch.roman_label] = {"roman": ch.roman_label, "label": ch.label,
                                            "names": list(ch.triad_names or ch.note_names), "pitches": pitches,
                                            "count": sum(1 for o in in_key if o.roman_label == ch.roman_label),
                                            "fills": {p: fill for p in pitches}}
        out.append({**_scale_keys(tonic, scale, outside.get((tonic, scale))), "triads": triads,
                    "borrowed": list(borrowed.values())})
    return out


def learn_view(song, simple: bool = False) -> dict:
    from just_fantastic.arrange import simplified
    base = simplified(song) if simple else song
    printed_view, pages = pages_view(song, simple)
    return {"simple": simple, "printed": printed_view, "pages": pages, "chart": chart_view(base),
            "changes": changes_view(base) if len(base.chords) > 1 else [],
            "sequence": sequence_view(base), "scales": scales_view(base)}


@router.get("/song/learn")
def song_learn(path: str, request: Request, simple: bool = False) -> dict:
    try:
        return learn_view(lib(request).load_song(path), simple)
    except JustFantasticError as exc:
        _fail(exc)
