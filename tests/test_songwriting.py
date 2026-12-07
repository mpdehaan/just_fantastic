# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The Songwriting section: the labs' music (songwriting_labs) against the
worked examples of the research behind it, the pages, the examples and the API."""

import json
import tempfile

import pytest

from just_fantastic import songwriting as sw
from just_fantastic import songwriting_labs as labs


def degrees(row):
    return [n["s"] % 7 + 1 for n in row["notes"]]


# ---------------------------------------------------------------- expectation (Temperley 2008)

def test_expectation_after_g4_in_c_matches_the_worked_example():
    cands = {x["pitch"]: x for x in labs.expectation([67])}  # C major, range C4..E5, central pitch 68
    assert round(cands[67]["prob"], 3) == 0.434  # repeating G4 is the most expected
    assert round(cands[64]["prob"], 3) == 0.160  # E4
    assert round(cands[66]["prob"], 3) == 0.009  # F#4: near, but outside the key
    assert abs(sum(x["prob"] for x in cands.values()) - 1) < 1e-9
    assert max(cands.values(), key=lambda x: x["prob"])["shade"] == 1


def test_whole_tunes_score_by_adding_bits():
    bits = labs.tune_bits([60, 62, 64, 67])
    assert [round(b, 1) for b in bits] == [4.1, 1.6, 1.6, 2.0] and round(sum(bits), 1) == 9.3


def test_range_and_proximity_turn_a_leap_back_without_a_reversal_rule():
    after_leap = {x["pitch"]: x["prob"] for x in labs.expectation([67, 76])}  # G4 up to E5, the top of the range
    assert after_leap[74] > after_leap[69] and after_leap[72] > 0.2
    assert labs.leap_hint([67, 76]).startswith("You just leapt") and labs.leap_hint([60, 62]) == ""


def test_breaking_one_expectation_breaks_only_that_one():
    near = labs.break_one([60, 62, 64, 65], "near")
    assert near["pitch"] == 72 and round(near["now"], 1) == 8.1  # a leap to C5
    key = labs.break_one([60, 62, 64, 65], "key")
    assert key["pitch"] == 66 and key["now"] > 6  # F#4: near, outside the key
    out = labs.break_one([60, 62, 64, 65], "range")
    assert out["pitch"] > 67
    with pytest.raises(ValueError):
        labs.break_one([60], "near")


# ---------------------------------------------------------------- motif and operations

def test_the_operations_on_a_small_cell():
    idea = labs.cell([0, 1, 2, 4])  # 1-2-3-5
    assert degrees(labs.op_repeat(idea)) == [1, 2, 3, 5]
    assert degrees(labs.op_sequence(idea, 1)) == [2, 3, 4, 6] and labs.op_sequence(idea, 1)["chords"] == [[0.0, "ii"]]
    assert degrees(labs.op_answer(labs.cell([0, 1, 2]))) == [7, 1, 2]  # moves a step to fit V
    assert degrees(labs.op_answer(labs.cell([4, 5, 4]))) == [5, 6, 5]  # circles 5: stays
    assert degrees(labs.op_fragment(idea, "head")) == [1, 2, 1, 2]
    assert degrees(labs.op_fragment(idea, "tail")) == [3, 5, 3, 5]
    assert degrees(labs.op_liquidate(labs.op_liquidate(labs.op_liquidate(idea)))) == [1, 1]
    assert degrees(labs.op_change_ending(idea, True))[-1] == 1
    assert degrees(labs.op_change_ending(idea, False))[-1] in (2, 5)
    assert degrees(labs.op_decorate(labs.cell([0, 2, 4]))) == [1, 2, 3, 4, 5]
    assert [n["d"] for n in labs.op_change_rhythm(idea)["notes"]] == [1.5, 0.5, 1, 1]
    assert labs.op_reharmonize(idea)["chords"] == [[0.0, "vi"]]
    assert labs.op_displace(idea)["notes"][0]["t"] == 0.5
    for op in labs.MOTIF_OPS.values():  # none changes its input
        before = json.dumps(idea, sort_keys=True)
        op(idea)
        assert json.dumps(idea, sort_keys=True) == before


def test_the_sentence_period_and_aaab_plans():
    idea = labs.cell([0, 1, 2, 4])
    sentence = labs.motif_recipe(idea, "sentence")
    assert [degrees(r) for r in sentence] == [[1, 2, 3, 5], [7, 1, 2, 4], [3, 5, 3, 5], [2, 4, 2, 4], [3, 2, 1]]
    period = labs.motif_recipe(idea, "period")
    assert degrees(period[1])[-1] in (2, 5) and degrees(period[3])[-1] == 1
    aaab = labs.motif_recipe(idea, "aaab")
    assert [degrees(r) for r in aaab[:3]] == [[1, 2, 3, 5]] * 3 and degrees(aaab[3]) != [1, 2, 3, 5]


# ---------------------------------------------------------------- skeleton, then decoration

def test_decorations_add_notes_and_the_skeleton_comes_back():
    row = labs.skeleton("3-2-1")
    assert degrees(row) == [3, 3, 3, 3, 2, 2, 1] and all(n["sk"] for n in row["notes"])
    assert labs.deco_passing(row).get("nothing")  # only steps: no room for a passing note yet
    for op in ("repetition", "arpeggio", "passing", "upper", "lower", "appoggiatura", "anticipation"):
        new = labs.DECORATIONS[op](row)
        assert not new.get("nothing"), op
        assert len(new["notes"]) >= len(row["notes"])
        row = new
    bare = labs.skeleton_only(row)
    assert [(n["t"], n["s"]) for n in bare["notes"]] == [(n["t"], n["s"]) for n in labs.skeleton("3-2-1")["notes"]]
    for name in labs.SKELETONS:
        assert labs.skeleton(name)["notes"][0]["t"] == 0


# ---------------------------------------------------------------- stock figures

def test_figures_fill_the_twelve_bars_and_the_third_turns_flat_over_iv():
    mel = labs.blues_melody(labs.BLUES_START)
    assert {n["slot"] for n in mel} == set(range(6)) and max(n["t"] + n["d"] for n in mel) <= 48
    major_rise = labs.blues_melody([None, None, "major-rise", None, None, None])  # over IV in bars 5-6
    assert 64 not in [n["pitch"] for n in major_rise] and 63 in [n["pitch"] for n in major_rise]
    kept = labs.blues_melody([None, None, "major-rise", None, None, None], flat_three_over_iv=False)
    assert 64 in [n["pitch"] for n in kept]
    assert labs.blues_chords(True)[-1] == [44, "V7"] and labs.blues_chords()[4] == [16, "IV7"]
    assert all(f["status"] in ("named", "common") and f["source"] for f in labs.FIGURES)


# ---------------------------------------------------------------- words first

def line(text, stresses):
    return [{"text": t, "stress": s == "S"} for t, s in zip(text.split(), stresses.split())]


def test_the_drunken_sailor_is_set_as_the_song_does():
    """Halle and Lerdahl's procedure, as Hayes reports it, gives the familiar setting."""
    r = labs.set_words(line("What shall we do with the drunk en sail or", "S w w S w w S w S w"), pace="quick", sixteenths=True)
    assert [n["slot"] for n in r["notes"]] == [0, 2, 3, 4, 6, 7, 8, 10, 12, 14]
    r = labs.set_words(line("Stick on his back a mus tard plas ter", "S w w S w S w S w"), pace="quick", sixteenths=True)
    assert [n["slot"] for n in r["notes"]] == [0, 2, 3, 4, 6, 8, 10, 12, 14]


def test_pushes_pickups_and_the_goal_note():
    r = labs.set_words(line("Car ry the Lan tern Home", "S w w S w S"), push=5)
    assert [(n["syl"], n["slot"]) for n in r["notes"]][-1] == ("Home", 14)  # an eighth before bar 2
    assert [n["s"] + 1 for n in r["notes"]] == [5, 5, 4, 3, 2, 1]  # stepping down to 1
    r = labs.set_words(line("Lav en der Sky", "S w w S"), push=3)  # room is made by moving 'en der' earlier
    assert [n["slot"] for n in r["notes"]] == [0, 2, 4, 6] and not r["messages"]
    r = labs.set_words(line("The Riv er Knows My Name", "w S w S w S"))
    assert r["notes"][0]["slot"] < 0  # 'The' is a pickup
    r = labs.set_words(line("Pa per Lan terns", "S w S w"), goal=2, approach="up")
    assert [n["s"] + 1 for n in r["notes"]][2] == 2
    assert labs.set_words(line("la la", "w w"))["messages"]


def test_a_first_guess_at_syllables_and_stress():
    s = labs.syllables("Carry the Lantern Home")
    assert [x["text"] for x in s] == ["Car", "ry", "the", "Lan", "tern", "Home"]
    assert [x["stress"] for x in s] == [True, False, False, True, False, True]
    assert [x["text"] for x in labs.syllables("Pa-per moon")] == ["Pa", "per", "moon"]


# ---------------------------------------------------------------- the workshop's readouts

def test_readouts_measure_and_never_judge():
    verse = [{"pitch": 60, "t": i * 0.5, "d": 0.5} for i in range(16)]
    chorus = [{"pitch": 64, "t": i * 1.0, "d": 1.0} for i in range(8)]
    out = labs.readouts({"verse": verse, "chorus": chorus}, ["verse", "chorus", "chorus"], bpm=120)
    assert out[0] == "The chorus sits 4 semitones above the verse, on average."
    assert any("first line is heard 2 times" in r for r in out)
    assert not any(word in " ".join(out).lower() for word in ("good", "bad", "better", "worse", "should"))


# ---------------------------------------------------------------- pages, examples, printing, API

def test_every_page_has_its_text_and_every_example_plays():
    assert len({p.id for p in sw.PAGES}) == len(sw.PAGES)
    for p in sw.PAGES:
        assert p.title and p.summary and p.chapter in {c[0] for c in sw.CHAPTERS}
        for demo_id, _ in p.demos:
            d = sw.demo_data(demo_id)
            assert d["melody"] and d["sections"] and d["length"] > 0
            assert all(0 <= s["start"] < s["end"] <= d["length"] + 1e-9 for s in d["sections"])
            for style in ("written", "block", "basics:boom-chick"):
                ev = sw.demo_events(demo_id, style)["events"]
                assert {e["part"] for e in ev} >= {"melody"} and all(e["duration"] > 0 for e in ev)


def test_the_public_domain_examples_have_the_forms_the_pages_say():
    aaba = sw.demo("someday")
    assert [s[1] for s in aaba.sections] == ["a", "a", "b", "a"] and aaba.length() == 128
    bridge = [c for c in aaba.chords if 88 <= c[0] < 96]  # the bridge's last bars end on the dominant
    assert bridge[-1][2] == "G7"
    smoky = sw.demo("old-smoky")  # strophic: two stanzas, the same tune note for note
    first = [(round(t, 2), p) for t, _, p, _ in smoky.melody if t < 48]
    second = [(round(t - 48, 2), p) for t, _, p, _ in smoky.melody if t >= 48]
    assert first == second and len(first) > 20 and [s[1] for s in smoky.sections] == ["strophe", "strophe"]
    johnny = sw.demo("johnny")
    assert johnny.sections[0][1] == "refrain" and johnny.sections[-1][1] == "refrain"
    assert [s[1] for s in sw.demo("jingle-bells").sections] == ["verse", "chorus"]
    blues = sw.demo("dallas-blues")
    assert [round(s[3] - s[2]) for s in blues.sections[1:]] == [16, 16]  # four-bar lines


def test_research_lines_name_their_source():
    for p in sw.PAGES:
        for line_ in p.research:
            assert any(ch.isdigit() for ch in line_) or line_.startswith(("Pattison", "de Clercq's")), line_


def test_the_pdf_and_a_printed_lab(tmp_path):
    assert sw.write_songwriting(tmp_path / "songwriting.pdf") == len(sw.PAGES) + 1
    rows = sw.lab_start_rows("lab-motif")
    sw.write_lab_pdf("lab-motif", rows, tmp_path / "lab.pdf")
    assert (tmp_path / "lab.pdf").read_bytes().startswith(b"%PDF")


def test_the_api():
    from fastapi.testclient import TestClient
    from just_fantastic.server.app import create_app
    c = TestClient(create_app(tempfile.mkdtemp()))
    assert [ch["key"] for ch in c.get("/api/songwriting").json()["chapters"]] == [k for k, _, _ in sw.CHAPTERS]
    assert c.get("/api/songwriting/page/nope").status_code == 404
    row = c.get("/api/songwriting/motif/start").json()["row"]
    answer = c.post("/api/songwriting/motif", json={"row": row, "op": "answer", "tonic": 7}).json()["row"]
    assert [n["pitch"] for n in answer["notes"]] == [66, 67, 69, 72] and answer["chordNames"] == [[0.0, "D"]]
    assert c.post("/api/songwriting/motif", json={"row": row, "op": "explode"}).status_code == 400
    e = c.post("/api/songwriting/expectation", json={"tune": [60, 67], "tonic": 0}).json()
    assert len(e["candidates"]) == 17 and len(e["bits"]) == 2
    words = c.post("/api/songwriting/words/syllables", json={"text": "Lavender Sky"}).json()["syllables"]
    assert [w["text"] for w in words] == ["La", "ven", "der", "Sky"]
    shop = c.get("/api/songwriting/workshop").json()
    assert len(shop["sections"]["verse"]["chords"]) == 8 and shop["sections"]["chorus"]["chords"][-1] == "I"
    assert c.post("/api/songwriting/workshop/readouts", json={"sections": shop["sections"], "order": shop["order"]}).json()["readouts"]
    assert c.post("/api/songwriting/backing", json={"chords": [[0, 4, "C"]], "style": "no:such"}).status_code == 400
    state = json.dumps({"page": "lab-words", "rows": [{"label": "x", "notes": [{"pitch": 60, "t": 0, "d": 1, "syl": "la"}], "length": 4}]})
    assert c.get("/api/print/songwriting-lab", params={"state": state}).content.startswith(b"%PDF")
    assert c.get("/api/print/songwriting-lab", params={"state": "{"}).status_code == 400
