# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The song page's views: the learn packet for the screen (/api/library/song/learn)."""

from pathlib import Path

from fastapi.testclient import TestClient

from just_fantastic.server.app import create_app
from just_fantastic.server.library import Library

SAILOR = "traditional/what_shall_we_do_with_the_drunken_sailor"
EXAMPLE = Path(__file__).resolve().parents[1] / "src" / "just_fantastic" / "examples" / "drunken_sailor.abc"


def learn(client, path, simple=False):
    r = client.get("/api/library/song/learn", params={"path": path, "simple": int(simple)})
    assert r.status_code == 200
    return r.json()


def test_the_example_songs_learn_packet(tmp_path):
    client = TestClient(create_app(tmp_path / "lib"))
    d = learn(client, SAILOR)
    # the piano-roll pages, split and labelled as the learn PDF splits them
    assert [p["label"] for p in d["pages"]] == ["Main (1 of 2)", "Main (2 of 2)"]
    first = d["pages"][0]
    assert len(first["rows"]) == 2 and first["rows"][0]["barNumber"] == 1 and d["pages"][1]["rows"][0]["barNumber"] == 9
    assert [(k["tonic"], k["scale"]) for k in first["keys"]] == [("D", "minor")]
    assert [n["degree"] for n in first["keys"][0]["notes"] if n["degree"]] == [1, 2, 3, 4, 5, 6, 7]
    assert first["stripKind"] == "chords" and [c["label"] for c in first["strip"]] == ["Dm", "C", "Am"]
    assert all(c["fills"] for c in first["strip"])
    # the printed song (repeats once) supplies the notes the rows show
    assert d["printed"]["melody"] and d["printed"]["chords"][0]["id"] == "c0"
    # the other parts of the packet
    assert [c["label"] for c in d["chart"]["chords"]] == ["Dm", "C", "Am"]
    assert [(c["from"]["label"], c["to"]["label"], c["times"]) for c in d["changes"]][0] == ("Dm", "C", 4)
    am_dm = next(c for c in d["changes"] if c["from"]["label"] == "Am")
    assert am_dm["kept"] == "A" and set(am_dm["toFills"].values()) == {"#0090ff", "#e5484d"}  # blue stays, red moves
    seq = d["sequence"]
    assert len(seq["lines"]) == 2 and seq["lines"][0]["keys"][0]["tonic"] == "D"
    assert seq["lines"][0]["blocks"][0]["label"] == "Dm"
    (scale,) = d["scales"]
    assert [t["roman"] for t in scale["triads"]][0] == "i" and scale["triads"][0]["count"] == 5


def test_the_simplified_packet(tmp_path):
    client = TestClient(create_app(tmp_path / "lib"))
    d = learn(client, SAILOR, simple=True)
    assert d["simple"] and d["pages"][0]["stripKind"] == "changes"
    strip = d["pages"][0]["strip"]
    assert [c["label"] for c in strip][:3] == ["Dm", "C", "Dm"] and not strip[0]["change"] and strip[1]["change"]
    assert client.get("/api/library/song/view", params={"path": SAILOR, "simple": 1}).status_code == 200


def test_a_song_with_sections_gets_a_page_for_each(tmp_path):
    from just_fantastic.importer import load_score_file
    from just_fantastic.model import SectionMarker
    lib = Library(tmp_path / "lib")
    song = load_score_file(EXAMPLE)
    song.title = "Sections"
    song.sections = [SectionMarker(0, "Verse"), SectionMarker(32, "Chorus")]
    path = lib.add_song(lib.add_category("", "Tests"), song)
    d = learn(TestClient(create_app(tmp_path / "lib")), path)
    assert [p["label"] for p in d["pages"]] == ["Verse (1 of 1)", "Chorus (1 of 1)"]
    chorus = d["pages"][1]
    assert chorus["start"] == 32 and chorus["rows"][0]["barNumber"] == 9
    assert [line["name"] for line in d["sequence"]["lines"]] == ["Verse", "Chorus"]


def test_an_unknown_song(tmp_path):
    client = TestClient(create_app(tmp_path / "lib"))
    assert client.get("/api/library/song/learn", params={"path": "nope/none"}).status_code in (400, 404)


# ---- a song's chords played in an accompaniment style

def accompany(client, style, **params):
    r = client.get("/api/library/song/accompany", params={"path": SAILOR, "style": style, **params})
    assert r.status_code == 200, r.text
    return r.json()["events"]


def test_a_song_in_an_accompaniment_style(tmp_path):
    client = TestClient(create_app(tmp_path / "lib"))
    view = client.get("/api/library/song/view", params={"path": SAILOR}).json()
    chords = {c["id"]: c for c in view["chords"]}
    events = accompany(client, "basics:alberti-bass")
    assert events and all(e["part"] == "chords" and e["id"] in chords for e in events)
    for e in events:  # every note sits inside its chord, and is one of its chord's notes
        c = chords[e["id"]]
        assert c["t"] - 1e-6 <= e["time"] < c["t"] + c["dur"]
        assert e["pitch"] % 12 in {p % 12 for p in c["pitches"]}
    first = [e["pitch"] for e in events if e["id"] == "c0"][:4]  # Drunken Sailor opens on Dm: D A F A
    assert [p % 12 for p in first] == [2, 9, 5, 9]
    block = accompany(client, "block")
    assert {e["id"] for e in block} == set(chords)
    assert accompany(client, "basics:alberti-bass", printed=True)
    assert accompany(client, "jazz:walking-with-shells", simple=True)
    assert client.get("/api/library/song/accompany", params={"path": SAILOR, "style": "nope:none"}).status_code == 400
