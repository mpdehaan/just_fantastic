# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The Circle of 5ths pages' data (/api/circle)."""

import pytest
from fastapi.testclient import TestClient

from just_fantastic.server.app import create_app


@pytest.fixture(scope="module")
def circle(tmp_path_factory):
    client = TestClient(create_app(tmp_path_factory.mktemp("library")))
    response = client.get("/api/circle")
    assert response.status_code == 200
    return response.json()


def test_the_wedges_go_round_in_fifths(circle):
    wedges = circle["wedges"]
    assert [w["major"] for w in wedges] == ["C", "G", "D", "A", "E", "B", "F#", "Db", "Ab", "Eb", "Bb", "F"]
    assert wedges[circle["bottom"]]["majorName"] == "F#/Gb"
    assert wedges[0]["minorName"] == "Am" and wedges[0]["short"] == "0"
    assert wedges[1]["majorChord"] == [67, 71, 74]  # G B D
    assert wedges[0]["minorChord"] == [69, 72, 76]  # A C E
    assert wedges[1]["outer"] != wedges[11]["outer"]  # sharp keys and flat keys differ in color


def test_a_key_page_has_its_chords_in_the_circles_shape(circle):
    c = circle["keys"][0]
    assert c["title"] == "C Major" and c["printPage"] == 2
    top = sorted((x for x in c["chords"] if x["row"] == 0), key=lambda x: x["col"])
    bottom = sorted((x for x in c["chords"] if x["row"] == 1), key=lambda x: x["col"])
    assert [x["name"] for x in top] == ["F", "C", "G", "Bdim"]
    assert [x["roman"] for x in bottom] == ["ii", "vi", "iii"]
    assert sorted(map(tuple, c["block"])) == [(0, 0), (0, 1), (1, 0), (1, 1), (11, 0), (11, 1)]
    assert "adds F#" in c["next"][0] and "adds Bb" in c["next"][1]
    assert circle["keys"][6]["title"] == "F# Major / Gb Major"


def test_poster_and_chord_wheel(circle):
    assert [p["scale"]["label"] for p in circle["poster"]][:2] == ["C major", "G major"]
    assert circle["poster"][2]["signature"] == "2 sharps"
    wheel = circle["wheel"]
    assert wheel["major"]["printPage"] == 1 and wheel["minor"]["printPage"] == 2
    assert wheel["minor"]["chords"][0]["name"] == "Am" and wheel["minor"]["chords"][0]["note"] == "relative of C"


def test_progressions_are_voiced_close_and_map_to_pdf_pages(circle):
    progs = circle["progressions"]
    assert [p["id"] for p in progs][:2] == ["i-iv-v-i", "ii-v-i"]
    c = progs[0]["keys"]["C"]
    assert [x["name"] for x in c["chords"]] == ["C", "F", "G", "C"]
    assert c["chords"][0]["pitches"] == [60, 64, 67]  # starts in root position near middle C
    assert c["chords"][1]["stay"] == [60]  # F is played C F A: the C stays
    assert [x["position"] for x in c["chords"]][:2] == [[0, 0], [11, 0]]
    keys = circle["progressionKeys"]
    assert progs[1]["keys"][keys[1]]["printPage"] == len(keys) + 2  # ii-V-I in G is the PDF's page 9
    bvii = progs[-1]["keys"]["C"]["chords"][1]
    assert bvii["name"] == "Bb" and bvii["position"] == [10, 0]  # bVII: two steps counter-clockwise
