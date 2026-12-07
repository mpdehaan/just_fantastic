# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The drum grid (drums.py), the Drumming pages (drumming.py), the Drum Styles
sheets (drum_styles.py and the drum_*.py sheets) and their API."""

import json

import pytest

from just_fantastic import drum_styles as ds
from just_fantastic import drumming
from just_fantastic import drums as d

ROCK = """
steps=16 bpm=100-140
Closed Hi-Hat (42)    RH | a.n. a.n. a.n. a.n.
Acoustic Snare (38)   LH | .... a... .... a...
Bass Drum 1 (36)      RF | n... .... n.n. ....
"""


def test_a_grid_in_the_notes_notation_reads_into_hits():
    g = d.groove("t", "Rock", ROCK)
    assert (g.steps, g.beats, g.bars, g.tempo, g.bpm) == (16, 4, 1, (100.0, 140.0), 120)
    snare = sorted(h.step for h in g.hits if h.note == 38)
    assert snare == [4, 12]
    assert {h.velocity for h in g.hits if h.note == 42} == {d.LEVELS["a"], d.LEVELS["n"]}
    assert g.notes() == [42, 38, 36]  # cymbals and hats on top, kick at the bottom


def test_alternating_hands_rolls_flams_chokes_and_several_bars():
    g = d.groove("t", "", """
steps=16
Acoustic Snare (38)   R/L | .... .... nnnn fF..  .... .... .... ....
Crash Cymbal 1 (49)   RH  | .... .... .... ..x.  .... .... .... ....
repeat: 38 9 ×3
""")
    assert g.bars == 2
    hands = [h.limb for h in sorted(g.hits, key=lambda h: h.step) if h.note == 38]
    assert hands == ["RH", "LH", "RH", "LH", "RH", "LH"]
    assert next(h for h in g.hits if h.note == 38 and h.step == 8).repeat == 3
    assert [h.flam for h in g.hits if h.note == 38 and h.step in (12, 13)] == [True, True]
    assert next(h for h in g.hits if h.note == 49).choke


def test_every_groove_and_every_try_this_is_playable_by_one_drummer():
    grooves = d.load_all()
    assert len(grooves) >= 40
    problems = {}
    for gid, g in grooves.items():
        for variant in [g, *(d.apply_try(g, t) for t in g.tries)]:
            if found := d.playability(variant):
                problems[gid] = found
    assert problems == {}


def test_the_playability_check_finds_three_hands():
    g = d.groove("t", "", """
Closed Hi-Hat (42)    RH | n...
Ride Cymbal 1 (51)    RH | n...
Acoustic Snare (38)   LH | n...
""")
    assert d.playability(g) == ["bar 1, 1: the right hand plays Hi-hat and Ride at once"]
    machine = d.groove("t", "", "Closed Hi-Hat (42) -- | nnnn\nRide Cymbal 1 (51) -- | nnnn")
    assert d.playability(machine) == []  # nobody plays a machine part


def test_swing_moves_the_second_sixteenth_of_each_pair():
    g = d.groove("t", "", "Closed Hi-Hat (42) RH | nnnn nnnn nnnn nnnn", bpm=90)
    step = d.step_seconds(g, 90)
    assert step == pytest.approx(60 / 90 / 4)
    # 62% at 90 bpm delays the even sixteenths by 40 ms (groove-and-feel.md 2.1)
    assert d.swing_delay(g, 1, 90, 62) == pytest.approx(0.040, abs=0.001)
    assert d.swing_delay(g, 0, 90, 62) == 0 and d.swing_delay(g, 2, 90, 62) == 0
    assert d.swing_delay(g, 1, 90, 54) == pytest.approx(0.0133, abs=0.0005)
    times = [e["time"] for e in d.events(g, swing=66.7)][:2]
    assert times[1] - times[0] == pytest.approx(2 * step * 0.667, abs=0.002)  # long-short: a triplet
    shuffle = d.find("shuffle")
    assert d.swing_delay(shuffle, 2, 100, 62) == 0  # a triplet grid takes no swing setting


def test_offsets_flams_rolls_and_chokes_in_the_notes_played():
    g = d.groove("t", "", """
Acoustic Snare (38)   LH | f... n...
Crash Cymbal 1 (49)   RH | .... x...
Closed Hi-Hat (42)    RH | n... ....
repeat: 42 1 ×4
""", bpm=120)
    ev = d.events(g, offsets={38: 20})
    snare = [e for e in ev if e["pitch"] == 38]
    grace, main, backbeat = sorted(snare, key=lambda e: e["time"])
    assert main["time"] - grace["time"] == pytest.approx(0.025, abs=0.001) and grace["velocity"] < main["velocity"]
    hats = [e for e in ev if e["pitch"] == 42]
    assert backbeat["time"] - hats[0]["time"] == pytest.approx(4 * 0.125 + 0.020, abs=0.001)  # 20 ms late
    assert len(hats) == 4 and hats[1]["time"] - hats[0]["time"] == pytest.approx(0.125 / 4, abs=0.001)
    crash = next(e for e in ev if e["pitch"] == 49)
    assert crash["ring"] < 0.2  # choked: cut at the end of its step, not rung for seconds
    assert all(e["part"] == "drums" for e in ev)


def test_humanize_stays_inside_its_bounds_and_is_off_by_default():
    g = d.find("humanize-groove")
    exact = d.events(g)
    assert exact == d.events(g, humanize="off")
    loose = d.events(g, humanize="light")
    for a, b in zip(sorted(exact, key=lambda e: (e["id"], e["time"])), sorted(loose, key=lambda e: (e["id"], e["time"]))):
        assert abs(a["time"] - b["time"]) <= 0.0031 and abs(a["velocity"] - b["velocity"]) <= 4


def test_a_ritardando_slows_the_last_bars_and_a_fade_softens_them():
    rit = d.find("end-ritardando")
    straight = d.seconds(d.Groove(**{**rit.__dict__, "tempo_ramp": None}))
    assert d.seconds(rit) > straight * 1.05
    fade = d.events(d.find("end-fade"))
    first, last = fade[0]["velocity"], max(e["velocity"] for e in fade if e["time"] > fade[-1]["time"] - 1)
    assert last < first / 3


def test_the_pages_examples_name_grooves_that_exist():
    d.load_all()
    for p in drumming.PAGES:
        for e in p.examples:
            assert e.groove in d.GROOVES, (p.id, e.groove)
    assert [c[0] for c in drumming.CHAPTERS] == ["kit", "feel", "first", "fills", "song", "workshop"]
    song = d.find("through-a-song")
    assert [s["name"] for s in song.sections][:3] == ["Count-in", "Intro", "Verse"]
    assert sum(s["bars"] for s in song.sections) == song.bars


# Drummers the verify files list as safe to publish (notes/drumming/verify-drummers-*.md).
SAFE_DRUMMERS = {"Ringo Starr", "Keith Moon", "Mitch Mitchell", "Ginger Baker", "Hal Blaine", "Dino Danelli", "Levon Helm",
            "John Densmore", "John Bonham", "Bill Ward", "Alex Van Halen", "Neil Peart", "Phil Collins", "Tony Williams",
            "Billy Cobham", "Steve Gadd", "Lars Ulrich", "Dave Lombardo", "Vinnie Paul", "Stewart Copeland",
            "Stephen Morris", "Klaus Dinger", "Kenny Aronoff", "Sheila E.", "Meg White", "Buddy Harman", "W.S. Holland",
            "Larrie Londin", "Al Jackson Jr.", "Benny Benjamin", "Elvin Jones", "Roy Haynes", "Jo Jones", "Art Blakey",
            "Max Roach", "Buddy Rich", "Tito Puente", "Earl Palmer", "Clyde Stubblefield", "Roger Hawkins", "Sly Dunbar",
            "J Dilla", "Questlove", "Jimmy Cobb", "Ed Thigpen", "Giovanni Hidalgo", "Harvey Mason", "Carlton \"Santa\" Davis"}


def test_only_verified_drummers_are_named():
    """Drummer lines name only drummers the verify files list as safe to publish."""
    named = {name for p in drumming.PAGES for name, _ in p.drummers}
    assert named <= SAFE_DRUMMERS, named - SAFE_DRUMMERS
    assert len(named) >= 30  # many drummers, not a few
    styles = {name for s in ds.sheets() for name, _ in s.drummers}
    styles |= {name for s in ds.sheets() for p in s.pages for name, _ in p.drummers}
    assert styles <= SAFE_DRUMMERS, styles - SAFE_DRUMMERS


def test_every_drum_style_sheet_has_pages_whose_grooves_exist():
    sheets = ds.sheets()
    assert sheets and [s.order for s in sheets] == sorted(s.order for s in sheets)
    for s in sheets:
        assert s.pages and s.intro and s.blurb, s.id
        assert len({p.id for p in s.pages}) == len(s.pages), s.id
        assert d.find(s.first_groove())
        for p in s.pages:
            assert p.chapter == s.id and p.examples, (s.id, p.id)
            for e in p.examples:
                assert e.groove in d.GROOVES, (s.id, p.id, e.groove)


def test_the_api_serves_the_drum_styles(tmp_path):
    from fastapi.testclient import TestClient

    from just_fantastic.server.app import create_app
    c = TestClient(create_app(tmp_path / "lib"))
    overview = c.get("/api/drum-styles").json()
    assert overview["sheets"][0]["id"] == ds.sheets()[0].id
    rock = c.get("/api/drum-styles/rock").json()
    assert rock["pages"][0]["page"] == 2 and rock["total"] == len(rock["pages"]) + 1 and rock["pdf"] == "drum-styles-rock"
    page = c.get(f"/api/drum-styles/rock/page/{rock['pages'][1]['id']}").json()
    assert page["label"] == "Rock" and page["page"] == 3 and page["prev"] == rock["pages"][0]["id"]
    assert c.get("/api/drum-styles/nope").status_code == 404
    assert c.get("/api/drum-styles/rock/page/nope").status_code == 404


def test_the_drum_style_pdfs(tmp_path):
    rock = tmp_path / "rock.pdf"
    assert ds.write_sheet_pdf("rock", rock) == len(ds.sheet("rock").pages) + 1
    every = tmp_path / "all.pdf"
    assert ds.write_all(every) == 1 + sum(len(s.pages) + 1 for s in ds.sheets())
    assert rock.read_bytes()[:4] == every.read_bytes()[:4] == b"%PDF"


def test_grid_bar_lines_are_ignored():
    g = d.parse_grid("Bass Drum 1 (36) RF | n... .... .... .... | n... .... .... ....")
    assert g["bars"] == 2 and [h.step for h in g["hits"]] == [0, 16]


def test_the_api_serves_pages_grooves_and_the_notes_a_grid_plays(tmp_path):
    from fastapi.testclient import TestClient

    from just_fantastic.server.app import create_app
    c = TestClient(create_app(tmp_path / "lib"))
    contents = c.get("/api/drumming").json()
    assert contents["title"] == "Drumming" and contents["total"] == len(drumming.PAGES) + 1
    page = c.get("/api/drumming/page/behind-the-beat").json()
    assert page["examples"][2]["offsets"] == {"38": 25} and page["drummers"][0]["name"] == "Levon Helm"
    assert c.get("/api/drumming/page/nope").status_code == 404
    kit = c.get("/api/drumming/page/the-kit").json()
    assert sum(len(gr["pieces"]) for gr in kit["pieces"]) == len(d.PIECES)
    rock = c.get("/api/drums/groove/rock-eighths").json()
    assert rock["rows"][0]["limb"] == "RH" and rock["counting"][:4] == ["1", "e", "&", "a"]
    assert rock["tries"][0]["rows"][0]["note"] == 36
    played = c.post("/api/drums/events", json={"groove": rock, "bpm": 120, "loops": 2}).json()
    assert len(played["events"]) == 2 * len(rock["hits"]) and played["seconds"] == pytest.approx(2.0)
    late = c.post("/api/drums/events", json={"groove": rock, "bpm": 120, "offsets": {"38": 25}}).json()["events"]
    snare = min(e["time"] for e in late if e["pitch"] == 38)
    assert snare == pytest.approx(0.5 + 0.025, abs=0.001)
    backed = c.post("/api/drums/events", json={"groove": rock, "backing": "block"}).json()["events"]
    assert any(e["part"] == "chords" for e in backed)
    muted = c.post("/api/drums/events", json={"groove": rock, "muted": [42]}).json()["events"]
    assert all(e["pitch"] != 42 for e in muted)
    assert c.post("/api/drums/events", json={"groove": {**rock, "steps": 7}}).status_code == 400
    names = {g["id"] for g in c.get("/api/drums/grooves").json()["grooves"]}
    assert {"rock-eighths", "shuffle", "fill-f6"} <= names
    pdf = c.get("/api/print/drum-grid", params={"state": json.dumps(rock), "title": "Mine"})
    assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF"


def test_the_drumming_pdf_has_a_page_per_topic(tmp_path):
    out = tmp_path / "drumming.pdf"
    assert drumming.write_drumming(out) == len(drumming.PAGES) + 1
    assert out.read_bytes()[:4] == b"%PDF"
