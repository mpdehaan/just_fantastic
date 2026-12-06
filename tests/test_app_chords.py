# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The Chords section's API: the pages of chords.pdf."""

from fastapi.testclient import TestClient

from just_fantastic.server.app import create_app


def test_every_key_has_its_three_chord_pages(tmp_path):
    data = TestClient(create_app(tmp_path / "lib", cache_dir=tmp_path / "cache")).get("/api/chords").json()
    pages = data["pages"]
    assert len(pages) == 36
    assert [p["title"] for p in pages[:3]] == ["C Major", "C Minor", "C Harmonic Minor"]
    assert [p["printPage"] for p in pages[:3]] == [1, 2, 3]
    c_major = pages[0]
    assert [ch["name"] for ch in c_major["chords"]] == ["C", "Dm", "Em", "F", "G", "Am", "Bdim"]
    assert [ch["roman"] for ch in c_major["chords"]][-1] == "vii°"
    assert c_major["chords"][1] == {"name": "Dm", "roman": "ii", "notes": ["D", "F", "A"], "pitches": [62, 65, 69],
                                    "degree": 2}
    assert c_major["scaleBlock"]["label"] == "C major scale" and len(c_major["scaleBlock"]["keys"]) == 7
    assert c_major["hi"] - c_major["lo"] >= 23  # one keyboard range for every chord on the page, two octaves or more
    harmonic = pages[2]
    assert harmonic["chords"][4]["name"] == "G" and harmonic["chords"][2]["name"] == "Ebaug"
