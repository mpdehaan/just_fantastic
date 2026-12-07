# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The parts model (ensemble.py), the stages, and the Arrangement and Orchestration
sections: every arrangement inside its instruments' ranges, the music public domain,
the pages, the API and the PDFs."""

import json

import pytest

from just_fantastic import arranging as ar
from just_fantastic import ensemble as en
from just_fantastic import stages
from just_fantastic.arrangement_tunes import TUNES


def test_the_note_notation_reads_pitches_rests_chords_and_bar_lines():
    ns = en.notes("C4:1 D4 | r:.5 F#4:.5 [C4 E4 G4]:2 Bb3")
    assert [(n.start, n.length, n.pitch) for n in ns] == [
        (0, 1, 60), (1, 1, 62), (2.5, 0.5, 66), (3, 2, 60), (3, 2, 64), (3, 2, 67), (5, 2, 58)]
    with pytest.raises(ValueError):
        en.notes("H4:1")


def test_chord_symbols_voicings_and_bass_lines():
    assert en.parse_chord("Bbm7") == (10, (0, 3, 7, 10), 10)
    assert en.parse_chord("C/E")[2] == 4
    assert en.voicing("C", 72) == [64, 67, 72]
    assert en.voicing("G7", 72, 4) == [62, 65, 67, 71]
    cs = en.chords("C G | Am F")
    assert cs == [(0, 2, "C"), (2, 2, "G"), (4, 2, "Am"), (6, 2, "F")]
    assert [n.pitch % 12 for n in en.bass_line(cs, "roots")] == [0, 7, 9, 5]
    kick = en.bass_line(en.chords("C"), "rhythm", rhythm=[(0, 1.5), (2, 0.5), (2.5, 1.5)])
    assert [n.start for n in kick] == [0, 2, 2.5]


def test_every_arrangement_stays_inside_its_instruments_ranges():
    en.load_all()
    assert len(en.ARRANGEMENTS) >= 20
    for a in en.ARRANGEMENTS.values():
        assert en.range_problems(a) == [], a.id
        for c in a.tries:
            assert en.range_problems(en.apply_change(a, c)) == [], (a.id, c.name)
    for tune in TUNES:
        for band in ar.BANDS:
            assert en.range_problems(ar.workshop(tune, band)) == [], (tune, band)


def test_the_range_check_finds_notes_an_instrument_cannot_play():
    a = en.Arrangement("t", "T", [en.Part("Low", "flute", en.notes("C3:1 C5:1"))])
    assert en.range_problems(a) == ["Low (Flute): C3 out of range (C4–C7)"]
    assert en.outside_comfort(a) == ["Low (Flute): C3, C5"]


def test_instrument_ranges_follow_the_verified_table():
    i = en.INSTRUMENTS
    assert (i["horn"].low, i["horn"].high) == (35, 77)  # B1–F5 sounding: Rimsky-Korsakov and HyperPhysics agree
    assert i["english-horn"].low == 52  # E3 (E-flat 3 only with an optional key)
    assert i["bassoon"].high == 76  # E5, the usual top; B-flat 5 is an extreme
    assert (i["violin"].low, i["violin"].comfy[1]) == (55, 93)  # Rimsky-Korsakov's practical top A6
    for inst in i.values():
        assert inst.low <= inst.comfy[0] <= inst.comfy[1] <= inst.high, inst.id
        assert 0 <= inst.program <= 127 and inst.family in en.FAMILY_COLOR


def test_the_tunes_are_public_domain_and_credited():
    assert set(TUNES) == {"saints", "jingle-bells"}
    for t in TUNES.values():
        assert t["credit"] and t["melody"] and t["chords"]
        assert all(en.parse_chord(c) for _, _, c in t["chords"])
    # no made-up songs and no song outside these tunes in the section
    en.load_all()
    for a in en.ARRANGEMENTS.values():
        if not a.id.startswith("orch-"):
            assert any(t["credit"] in a.credit for t in TUNES.values()), a.id


def test_events_give_each_part_its_own_track_and_sound_from_its_seat():
    out = en.events(ar.find("band"), muted={"Keys"})
    tracks = {t["name"]: t for t in out["tracks"]}
    assert tracks["Guitar"]["pan"] > 0 > tracks["Keys"]["pan"]  # the band stage: guitar right, keys left
    assert tracks["Bass"]["program"] == en.INSTRUMENTS["bass-guitar"].program
    keys = list(tracks).index("Keys")
    assert not any(e.get("track") == keys for e in out["events"])
    assert any(e.get("part") == "drums" for e in out["events"])
    assert out["seconds"] == pytest.approx(ar.find("band").beats * 60 / 132, rel=1e-3)


def test_every_part_on_a_stage_has_a_seat():
    en.load_all()
    for a in en.ARRANGEMENTS.values():
        if a.layout:
            for p in a.parts:
                assert stages.seat_for(a.layout, p.name, p.instrument), (a.id, p.name)
    for layout in stages.LAYOUTS:
        assert stages.layout_json(layout)["seats"]


def test_no_part_drops_out_for_a_bar_and_backgrounds_stay_under_the_voice():
    en.load_all()
    for aid in ("band", "jobs", "comp-strum", "horns-unison", "horns-harmony", "horns-stabs"):
        a = ar.find(aid)
        for p in a.parts:
            if p.role in ("harmony", "riff", "horns", "bass"):
                bars = {b for n in p.notes for b in range(int(n.start // 4), int(-(-(n.start + n.length) // 4)))}
                first, last = min(bars), max(bars)
                assert bars == set(range(first, last + 1)), (aid, p.name)
            if p.role == "horns":
                assert max(n.velocity for n in p.notes) < min(n.velocity for n in ar.SAINTS_MEL), (aid, p.name)


def test_the_countermelody_moves_by_step_against_the_tune():
    line = ar.SAINTS_COUNTER
    leaps = [abs(b.pitch - a.pitch) for a, b in zip(line, line[1:])]
    assert max(leaps) <= 5 and sum(1 for x in leaps if x <= 2) > len(leaps) // 2


def test_every_page_and_example():
    assert {p.chapter for p in ar.PAGES} == {k for k, _, _ in ar.CHAPTERS}
    for p in ar.PAGES:
        data = ar.page_data(p.id)
        json.dumps(data)
        for e in p.examples:
            a = ar.find(e.arrangement)
            for k in [None, *range(len(a.tries))]:
                json.dumps(ar.arrangement_json(ar.Spec(e.arrangement, k)))
    assert ar.PAGES[-1].kind == "workshop"


def test_the_api(tmp_path):
    from fastapi.testclient import TestClient

    from just_fantastic.server.app import create_app
    c = TestClient(create_app(tmp_path / "lib"))
    contents = c.get("/api/arrangement").json()
    assert contents["total"] == len(ar.PAGES) + 1
    page = c.get("/api/arrangement/page/the-band").json()
    assert page["kind"] == "stage" and page["examples"][0]["arrangement"] == "band"
    assert c.get("/api/arrangement/page/nope").status_code == 404
    shown = c.post("/api/ensemble/arrangement", json={"id": "room-clash", "try": 0}).json()
    assert shown["parts"][1]["notes"][0][2] < ar.find("room-clash").parts[1].notes[0].pitch  # an octave down
    ws = c.post("/api/ensemble/arrangement", json={"id": "workshop:saints:horns", "instruments": {"Trumpet": "flute"},
                                                   "octaves": {"Bass": 1}}).json()
    assert ws["parts"][1]["instrument"]["id"] == "flute" and ws["stage"]["id"] == "horns"
    assert c.post("/api/ensemble/arrangement", json={"id": "workshop:saints:nope"}).status_code == 404
    assert c.post("/api/ensemble/arrangement", json={"id": "band", "instruments": {"Vocal": "kazoo"}}).status_code == 400
    ev = c.post("/api/ensemble/events", json={"id": "answers", "muted": ["Drums"]}).json()
    assert ev["tracks"] and not any(e.get("part") == "drums" for e in ev["events"])
    choices = c.get("/api/arrangement/workshop").json()
    assert {t["id"] for t in choices["tunes"]} == set(TUNES) and choices["bands"]
    pdf = c.get("/api/print/ensemble", params={"spec": json.dumps({"id": "workshop:jingle-bells:rock", "muted": ["Organ"]})})
    assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF"


def test_the_arrangement_pdf(tmp_path):
    out = tmp_path / "arrangement.pdf"
    assert ar.write_arrangement(out) == len(ar.PAGES) + 1
    assert out.read_bytes()[:4] == b"%PDF"


def test_backgrounds_and_the_countermelody_never_clash_with_the_tune():
    """No semitone, major seventh or tritone against the voice from the horn
    background, its inner parts, or the cello countermelody."""
    for line in (ar.HORN_TOP, ar.HORN_MID, ar.HORN_LOW, ar.SAINTS_COUNTER):
        for n in line:
            assert not ar.clashes(n.pitch, ar.SAINTS_MEL, n.start, n.start + n.length), n


def test_the_close_up_shows_the_bass_with_and_against_the_kick():
    with_ = ar.zoom_data(ar.find("bass-with-kick"))
    against = ar.zoom_data(ar.find("bass-against-kick"))
    for z in (with_, against):
        assert [r["name"] for r in z["rows"]] == ["Kick", "Snare", "Bass"]
        assert len(z["counting"]) == z["steps"] == 32
    kicks = {c["step"] for c in with_["rows"][0]["cells"]}
    assert {c["step"] for c in with_["rows"][2]["cells"]} == kicks == set(with_["together"])
    assert against["together"] == [] and "0 of" in against["summary"]
    assert ar.zoom_data(ar.find("band")) is None


def test_every_bass_style_plays_in_every_bar_of_a_long_chord():
    """The Saints opens on one chord for four bars: every bass style keeps playing."""
    for style in ("roots", "root-fifth", "walking", "pulse", "eighths"):
        line = en.bass_line(ar.SAINTS_CH, style, low=31)
        bars = {int(n.start // 4) for n in line}
        assert set(range(1, 16)) <= bars, style
    walk = [n.pitch for n in en.bass_line(ar.SAINTS_CH, "walking", low=31)]
    assert max(abs(a - b) for a, b in zip(walk, walk[1:])) <= 9


def test_no_drum_groove_is_ska_and_the_close_ups_are_where_the_drums_matter():
    for aid in ("comp-offbeats", "comp-strum", "bass-walking", "horns-stabs", "jobs"):
        assert ar.zoom_data(ar.find(aid)) is not None, aid
    assert ar.find("comp-offbeats").drums == ar.DRUMS


def test_the_full_band_clear_busy_and_chorus_by_chorus():
    clear, busy, layered = ar.find("full-clear"), ar.find("full-busy"), ar.find("full-layered")
    # clear: the tune on top of the brass and reeds that play it, loudest; at most three things moving
    tune = clear.part("Trumpets").notes
    for p in clear.parts:
        if p.role in ("harmony", "answer", "bass"):
            assert max(n.velocity for n in p.notes) < min(n.velocity for n in tune), p.name
            assert not any(ar.clashes(n.pitch, tune, n.start, n.start + n.length) for n in p.notes), p.name
    # busy: the tune is quieter than the parts around it
    assert max(n.velocity for n in busy.part("Horns").notes) < min(n.velocity for n in busy.part("Flutes").notes)
    # chorus by chorus: the brass rest the first time, the drums change, and it ends on a stinger
    assert min(n.start for n in layered.part("Trumpets").notes) >= 64
    assert [g for _, _, g in layered.drum_changes] == ["march-snare", "march-drum", "march", "march-stinger"]
    ends = {p.name: max(n.start for n in p.notes) for p in layered.parts if p.name != "Bells"}
    assert set(ends.values()) == {256}
    ev = en.events(layered)
    assert any(e["part"] == "drums" and abs(e["time"] - 256 * 60 / 120) < 0.01 for e in ev["events"] if "part" in e)


# ---------------------------------------------------------------- Orchestration

def test_orchestration_examples_are_public_domain_pieces_in_range():
    import re

    from just_fantastic import orchestration as o
    en.load_all()
    orch = [a for a in en.ARRANGEMENTS.values() if a.id.startswith("orch-")]
    assert len(orch) >= 30
    for a in orch:
        assert en.range_problems(a) == [], a.id
        if not a.shows_range:
            assert en.outside_comfort(a) == [], a.id
        years = [int(y) for y in re.findall(r"\b1[5-9]\d\d\b", a.credit)]
        assert a.credit.startswith("Made up here") or (years and max(years) < 1931), (a.id, a.credit)
        for c in a.tries:
            assert en.range_problems(en.apply_change(a, c)) == [], (a.id, c.name)
    for piece in o.PIECES:
        for ens in o.ENSEMBLES:
            a = ar.find(f"orch:{piece}:{ens}")
            assert a.parts and all(p.notes for p in a.parts), (piece, ens)
            assert en.range_problems(a) == [], (piece, ens)


def test_sections_play_on_the_string_ensemble_sound_and_solos_on_solo_sounds():
    from just_fantastic import orchestration as o
    ens = en.INSTRUMENTS["violin1"].program
    assert ens == 48 and en.INSTRUMENTS["cellos"].program == 48
    for a in (o.EKN_STRINGS, o.CHORALE_STRINGS, o.LARGO):
        assert all(en.INSTRUMENTS[p.instrument].program == 48 for p in a.parts if p.instrument in
                   ("violin1", "violin2", "violas", "cellos", "basses"))
    assert {en.INSTRUMENTS[p.instrument].program for p in o.QUARTET.parts} == {40, 41, 42}
    assert en.INSTRUMENTS[o.SWAN.part("Cello").instrument].program == 42


def test_a_pickup_starts_at_once_and_six_eight_counts_in_eighths():
    from just_fantastic import orchestration as o
    out = en.events(o.QUARTET)
    assert out["events"][0]["time"] == 0  # the pickup sounds straight away
    assert out["seconds"] == pytest.approx((o.QUARTET.beats - 5) * 60 / 150 / 2)
    chorale = en.events(o.CHORALE_STRINGS)
    assert chorale["events"][0]["time"] == 0
    assert o.MORNING.part("Answer").notes[0].start == 24  # bar 5 of 6/8, in eighths


def test_the_ode_grows_by_adding_instruments():
    from just_fantastic import orchestration as o
    a = o.ODE_STATEMENTS
    playing = [{p.name for p in a.parts if any(k * 32 <= n.start < (k + 1) * 32 for n in p.notes)} for k in range(4)]
    assert playing[0] == {"Cellos", "Basses"}
    assert len(playing[0]) < len(playing[1]) < len(playing[2]) < len(playing[3])
    assert {"Trumpets", "Timpani", "Flutes"} <= playing[3]
    king = o.KING_BUILD
    first = {p.name for p in king.parts if any(4 <= n.start < 36 for n in p.notes)}
    assert first == {"Cellos, plucked", "Basses, plucked", "Bassoons"}


def test_the_reversed_doubling_puts_the_flute_below_its_best_range():
    from just_fantastic import orchestration as o
    good, bad = o.DOUBLING["octaves"], o.DOUBLING["reversed"]
    assert en.outside_comfort(en.Arrangement("x", "x", [good.part("Flute")])) == []
    assert en.outside_comfort(en.Arrangement("x", "x", [bad.part("Flute")]))


def test_orchestration_pages_api_and_pdf(tmp_path):
    from fastapi.testclient import TestClient

    from just_fantastic import orchestration as o
    from just_fantastic.server.app import create_app
    c = TestClient(create_app(tmp_path / "lib", tmp_path / "cache"))
    contents = c.get("/api/orchestration").json()
    assert contents["title"] == "Orchestration" and contents["pdf"] == "orchestration"
    assert contents["demo"]["id"] == o.ODE_FULL.id
    ids = [p["id"] for ch in contents["chapters"] for p in ch["pages"]]
    assert ids == [p.id for p in o.PAGES]
    for pid in ids:
        page = c.get(f"/api/orchestration/page/{pid}").json()
        assert page["section"] == "orchestration" and page["pdf"] == "orchestration"
        for e in page["examples"]:
            r = c.post("/api/ensemble/arrangement", json={"id": e["arrangement"]})
            assert r.status_code == 200, e
    assert c.get("/api/arrangement/page/spacing").status_code == 404  # each section serves its own pages
    assert c.get("/api/orchestration/page/the-band").status_code == 404
    w = c.get("/api/orchestration/workshop").json()
    assert w["prefix"] == "orch" and {t["id"] for t in w["tunes"]} == set(o.PIECES)
    assert c.post("/api/ensemble/arrangement", json={"id": "orch:chorale:brass"}).status_code == 200
    zoom = c.post("/api/ensemble/arrangement", json={"id": o.K545_STRINGS.id}).json()["zoom"]
    assert zoom["against"] == "cellos" and "violas notes" in zoom["summary"]
    path = tmp_path / "orchestration.pdf"
    assert ar.write_orchestration(path) == len(o.PAGES) + 1 and path.stat().st_size > 10000
