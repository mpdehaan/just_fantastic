# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

import pytest
"""Study sheets: chords of every key, scales and modes."""

from just_fantastic import study


def test_chords_of_a_key():
    names = [e.name for e in study.scale_chords("C", "major")]
    assert names == ["C", "Dm", "Em", "F", "G", "Am", "Bdim"]
    assert [e.roman for e in study.scale_chords("C", "major")][-1] == "vii°"
    assert [e.name for e in study.scale_chords("C", "minor")] == ["Cm", "Ddim", "Eb", "Fm", "Gm", "Ab", "Bb"]
    harmonic = study.scale_chords("C", "harmonic minor")
    assert [e.name for e in harmonic] == ["Cm", "Ddim", "Ebaug", "Fm", "G", "Ab", "Bdim"]
    assert harmonic[2].roman == "III+"


def test_black_key_modes_use_the_simpler_name():
    assert study.simplest_tonic("Db", "phrygian") == "C#"  # not Db Ebb Fb ...
    assert study.simplest_tonic("Db", "lydian") == "Db"
    assert study.simplest_tonic("C", "dorian") == "C"


def test_both_sheets_are_written(tmp_path):
    assert study.main(["chords", "--output", str(tmp_path / "chords.pdf")]) == 0
    assert study.main(["scales", "--output", str(tmp_path / "scales.pdf")]) == 0
    assert (tmp_path / "chords.pdf").stat().st_size > 10000
    assert study.write_chords(tmp_path / "c.pdf") == 36
    assert study.write_scales(tmp_path / "s.pdf") == 15


def test_circle_of_fifths():
    from just_fantastic import circle_of_fifths as cf
    assert [k for k, _, _ in cf.CIRCLE][:4] == ["C", "G", "D", "A"]
    assert cf._block(0) == {(11, 0), (0, 0), (1, 0), (11, 1), (0, 1), (1, 1)}  # F C G over Dm Am Em
    assert cf._new_note("C", "G") == "F#" and cf._new_note("C", "F") == "Bb"
    assert cf.signature(-2) == "2 flats" and cf.signature(0) == "no sharps or flats"


def test_circle_sheets_are_written(tmp_path):
    from just_fantastic.circle_of_fifths import write_circle, write_poster
    assert write_circle(tmp_path / "circle.pdf") == 13
    assert write_poster(tmp_path / "poster.pdf") == 1


def test_progressions_on_the_circle(tmp_path):
    from just_fantastic import circle_of_fifths as cf
    assert cf._progression_chord("C", "b7")[0] == "Bb"
    assert [cf._progression_chord("C", s)[0] for s in (6, 2, 5, 1)] == ["Am", "Dm", "G", "C"]
    assert cf._circle_position(9, True) == (0, 1)   # Am sits inside C
    assert cf._circle_position(7, False) == (1, 0)  # G is one step clockwise
    assert cf.write_progressions(tmp_path / "p.pdf") == len(cf.PROGRESSIONS) * len(cf.PROGRESSION_KEYS)
    assert cf.write_chord_wheel(tmp_path / "w.pdf") == 2


def test_accompaniment(tmp_path, monkeypatch):
    monkeypatch.setenv("WAV", "0")
    from just_fantastic import accompaniment as acc
    assert len(acc.STYLES) == 8
    alberti = next(s for s in acc.STYLES if s.name == "Alberti Bass")
    assert [h.pitches[0] for h in alberti.hits[:4]] == [acc.C3, acc.G3, acc.E3, acc.G3]  # low high mid high
    shell = next(s for s in acc.STYLES if s.name == "Shell Voicings")
    assert {p % 12 for h in shell.hits for p in h.pitches} == {0, 4, 11}  # root, 3rd, 7th: no 5th
    for style in acc.STYLES:
        assert all(0 <= h.start and h.start + h.length <= style.length + 1e-9 for h in style.hits)
        lanes = acc.lanes_of(style)
        hands = [hand for hand, _ in lanes]
        assert hands == sorted(hands, key=lambda h: h != "R")  # right hand above the left
    assert study.main(["accompaniment", "--output", str(tmp_path / "a.pdf")]) == 0
    assert (tmp_path / "a.pdf").stat().st_size > 10000
    examples = sorted((tmp_path / "accompaniment_examples").glob("*.mid"))
    assert [e.name for e in examples][:2] == ["01_block_chords.mid", "02_arpeggio.mid"]
    assert len(examples) == 8 and not list((tmp_path / "accompaniment_examples").glob("*.wav"))
    mid = acc.style_midi(acc.STYLES[2])  # Alberti: 4 x 16 eighths in the left hand, then the held chord
    assert [t.name for t in mid.tracks] == ["Left hand"]  # a track only for the hands that play
    left = [m for m in mid.tracks[0] if m.type == "note_on"]
    assert len(left) == 4 * 16 + 2 + 3  # and the ending: C2 C3 under C E G
    assert mid.length == pytest.approx((4 * 8 + 4) * 60 / acc.STYLES[2].bpm, abs=1)


def test_accompaniment_organ(tmp_path, monkeypatch):
    monkeypatch.setenv("WAV", "0")
    from just_fantastic import accompaniment as acc
    from just_fantastic import accompaniment_organ as organ
    assert organ.n("C4") == 60 and organ.n("Bb3") == 58 and organ.n("F#2") == 42
    assert len(organ.STYLES) == 12
    for style in organ.STYLES:
        assert all(0 <= h.start and h.start + h.length <= style.length + 1e-9 for h in style.hits)
        lanes = acc.lanes_of(style)
        assert [hand for hand, _ in lanes] == sorted((hand for hand, _ in lanes), key=acc.HANDS.index)
    pad = organ.STYLES[0]
    assert [h for h in pad.hits if h.pitches == (60,)][0].length == 8  # the common tone C is held through C -> F
    mid = acc.style_midi(pad)
    assert [t.name for t in mid.tracks] == ["Right hand", "Pedals"]
    assert any(m.type == "control_change" and m.control == 11 for m in mid.tracks[0])  # the swell pedal
    assert any(m.type == "program_change" and m.program == organ.DRAWBAR for m in mid.tracks[0])
    assert study.main(["accompaniment-organ", "--output", str(tmp_path / "o.pdf")]) == 0
    assert len(list((tmp_path / "accompaniment_organ_examples").glob("*.mid"))) == 12


def test_every_accompaniment_sheet(tmp_path, monkeypatch):
    monkeypatch.setenv("WAV", "0")
    from just_fantastic import accompaniment as acc
    assert acc.available_sheets() == acc.SHEET_NAMES  # every listed sheet has its module
    for name in acc.SHEET_NAMES:
        sheet = acc.load_sheet(name)
        assert 1 <= len(sheet.styles) <= 12, name
        assert len({acc.slug(s) for s in sheet.styles}) == len(sheet.styles), name  # distinct audio file names
        for style in sheet.styles:
            assert style.hits and style.tips, style.name
            assert all(0 <= h.start and h.length > 0 and h.start + h.length <= style.length + 1e-9
                       for h in style.hits), style.name
            assert all(0 <= p <= 127 for h in style.hits for p in h.pitches), style.name
            assert style.meter in ("4/4", "3/4", "2/4", "12/8", "6/8", "9/8"), style.name
            acc.style_midi(style)  # the audio example can be made
    key = "accompaniment-jazz"
    assert study.main([key, "--output", str(tmp_path / "j.pdf")]) == 0


def test_swing_and_spelling():
    from just_fantastic import accompaniment as acc
    assert acc.note_name(63) == "Eb" and acc.note_name(63, spell={3: "D#"}) == "D#"
    style = acc.Style("x", "", "", "", [""], [acc.Hit("R", 0.5, 0.5, (60,))], swing=True)
    on = next(m for m in acc.style_midi(style).tracks[0] if m.type == "note_on")
    assert on.time == round(2 / 3 * acc.TICKS)  # the offbeat eighth comes two thirds through the beat
