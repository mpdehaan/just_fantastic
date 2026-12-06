# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The Accompaniment section's API: every sheet and style, as the app draws and plays them."""

import pytest
from fastapi.testclient import TestClient

from just_fantastic import accompaniment as acc
from just_fantastic.server.app import create_app


@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(tmp_path / "library", cache_dir=tmp_path / "cache"))


def test_every_sheet_is_listed_in_order(client):
    sheets = client.get("/api/accompaniment").json()["sheets"]
    assert [s["key"] for s in sheets][:3] == ["basics", "organ", "blues-and-boogie"]
    assert len(sheets) == len(acc.available_sheets())
    assert sheets[0]["tab"] == "Basics" and sheets[1]["tab"] == "Organ"


def test_a_sheet_has_every_style_with_its_pdf_page(client):
    basics = client.get("/api/accompaniment/basics").json()
    assert basics["pdf"] == "accompaniment" and basics["total"] == 9
    assert [s["page"] for s in basics["styles"]] == list(range(2, 10))
    stride = next(s for s in basics["styles"] if s["slug"] == "stride")
    assert stride["meter"] == "4/4" and stride["length"] == 8 and stride["hands"] == ["L"]
    assert stride["hits"][0] == {"hand": "L", "start": 0.0, "length": 1.0, "pitches": [36, 48]}
    assert stride["lanes"][0] == ["L", 60]  # lanes top to bottom, as the roll draws them
    assert stride["onOrgan"] and stride["tips"] and stride["say"]


def test_the_organ_sheet_has_its_instrument_page(client):
    organ = client.get("/api/accompaniment/organ").json()
    assert organ["pdf"] == "accompaniment-organ" and organ["instrument"]["page"] == 2
    assert organ["styles"][0]["page"] == 3  # styles start after the instrument page
    assert organ["instrument"]["registrations"][0]["setting"] == "888000000"
    pad = organ["styles"][0]
    assert pad["swell"] and pad["swellLabel"] == "swell pedal" and "P" in pad["hands"]


def test_meters_spellings_and_filter_labels_come_through(client):
    slow = next(s for s in client.get("/api/accompaniment/blues-and-boogie").json()["styles"] if "12-8" in s["slug"])
    assert slow["meter"] == "12/8" and slow["split"] == 3
    vamps = client.get("/api/accompaniment/vamps").json()["styles"]
    assert any(s["spell"] == {"8": "G#"} for s in vamps)
    synth = client.get("/api/accompaniment/synth").json()["styles"]
    assert any(s["swellLabel"] == "filter" for s in synth)


def test_unknown_sheet(client):
    assert client.get("/api/accompaniment/nope").status_code == 404


def test_the_print_icon_gets_the_sheets_pdf(client):
    r = client.get("/api/print/study/accompaniment-organ")
    assert r.status_code == 200 and r.content[:4] == b"%PDF"


# ---- every style over any chord (accompaniment.fit_to_chord)

def _style(name):
    return next(s for sheet in acc.available_sheets() for s in acc.load_sheet(sheet).styles if s.name == name)


def _names(style, hits=None):
    return [acc.note_name(h.pitches[0], spell=style.spell) for h in (hits or style.hits)]


def test_alberti_bass_over_d_minor():
    dm = acc.fit_to_chord(_style("Alberti Bass"), 2, "minor")
    assert _names(dm)[:4] == ["D", "A", "F", "A"]
    assert dm.chord_marks()[0][1] == "Dm"


def test_shell_voicings_over_d_minor_keep_root_third_and_seventh():
    shell = acc.fit_to_chord(_style("Shell Voicings"), 2, "minor")
    assert {acc.note_name(p, spell=shell.spell) for h in shell.hits for p in h.pitches} == {"D", "F", "C"}
    assert {m for _, m in shell.chord_marks()} == {"Dm7"}


def test_notes_stay_in_their_register():
    alberti = _style("Alberti Bass")
    for pc in range(12):
        for q in ("major", "minor"):
            moved = acc.fit_to_chord(alberti, pc, q)
            for a, b in zip(alberti.hits, moved.hits):
                assert all(abs(x - y) <= 7 for x, y in zip(a.pitches, b.pitches))


def test_chord_symbols_follow_the_same_rule():
    assert acc.fit_symbol("C", 2, "minor") == "Dm"
    assert acc.fit_symbol("F/C", 0, "minor") == "Fm/C"
    assert acc.fit_symbol("G7/C", 0, "minor") == "Gm7/C"
    assert acc.fit_symbol("Cmaj7", 0, "minor") == "Cm7"
    assert acc.fit_symbol("C7", 10, "major") == "Bb7"  # flats for a flat key
    assert acc.fit_symbol("F/C", 10, "major") == "Eb/Bb"
    assert acc.fit_symbol("Cm", 0, "major", home="minor") == "C"  # a minor style (tango) moved to major
    tango = acc.fit_to_chord(_style("Tango and Milonga"), 7, "major")
    assert tango.chord_marks()[0][1] == "G"


def test_every_style_moves_to_every_chord():
    for sheet in acc.available_sheets():
        for style in acc.load_sheet(sheet).styles:
            for pc in range(12):
                for q in ("major", "minor"):
                    moved = acc.fit_to_chord(style, pc, q)
                    assert len(moved.hits) == len(style.hits) and moved.chord_marks()


def test_the_api_moves_a_sheet_to_the_chosen_chord(client):
    dm = client.get("/api/accompaniment/basics", params={"chord": "Dm"}).json()
    assert dm["chord"]["symbol"] == "Dm" and dm["chord"]["name"] == "D minor"
    assert "D minor chord (D F A)" in dm["intro"]
    alberti = next(s for s in dm["styles"] if s["slug"] == "alberti-bass")
    assert [h["pitches"][0] % 12 for h in alberti["hits"][:4]] == [2, 9, 5, 9]
    assert alberti["chordMarks"][0][1] == "Dm"
    bb = client.get("/api/accompaniment/organ", params={"chord": "Bb"}).json()
    assert bb["chord"]["tones"] == {"1": "Bb", "3": "D", "5": "F", "7": "A"}
    assert client.get("/api/accompaniment/basics").json()["chord"]["symbol"] == "C"  # the default
    assert client.get("/api/accompaniment/basics", params={"chord": "H"}).status_code == 400


def test_the_styles_listing_for_the_song_picker(client):
    sheets = client.get("/api/accompaniment/styles").json()["sheets"]
    assert sheets[0]["key"] == "basics"
    assert any(s["id"] == "basics:alberti-bass" for s in sheets[0]["styles"])
    assert sum(len(s["styles"]) for s in sheets) == sum(len(acc.load_sheet(n).styles) for n in acc.available_sheets())
