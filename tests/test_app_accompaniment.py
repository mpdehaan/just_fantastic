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
