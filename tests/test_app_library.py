# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The song library: folders on disk, and the app's API over them."""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from just_fantastic import JustFantasticError
from just_fantastic.server.app import create_app
from just_fantastic.server.library import SEEDED_FILE, Library, folder_name


def test_folder_names():
    assert folder_name("Autumn Leaves (live)") == "autumn_leaves_live"
    assert folder_name("Café's Song") == "cafes_song"
    assert folder_name("!!!") == "untitled"


def test_categories_songs_and_renaming(tmp_path, tune_mid):
    from just_fantastic.importer import load_score_file
    lib = Library(tmp_path / "lib")
    jazz = lib.add_category("", "Jazz Standards")
    bebop = lib.add_category(jazz, "Bebop")
    assert bebop == "jazz_standards/bebop"
    assert lib.add_category(jazz, "Bebop") == "jazz_standards/bebop_2"  # a name taken gets a number
    song = lib.add_song(bebop, load_score_file(tune_mid), original=tune_mid, source="little_tune.mid")
    assert (lib.root / song / "song.json").is_file() and (lib.root / song / "original.mid").is_file()
    tree = lib.tree()
    assert tree["songCount"] == 1 and tree["categories"][0]["name"] == "Jazz Standards"
    assert tree["categories"][0]["categories"][0]["songs"][0]["title"] == "Little Tune"

    renamed = lib.rename(song, "A Better Name")
    assert renamed == "jazz_standards/bebop/a_better_name"
    assert json.loads((lib.root / renamed / "song.json").read_text())["title"] == "A Better Name"
    assert lib.rename(bebop, "Be-Bop") == "jazz_standards/be_bop"
    assert lib.tree()["categories"][0]["categories"][0]["name"] == "Be-Bop"
    assert [s["name"] for s in lib.trail("jazz_standards/be_bop/a_better_name")] == \
        ["Library", "Jazz Standards", "Be-Bop", "A Better Name"]
    assert lib.item("jazz_standards/be_bop/a_better_name")["kind"] == "song"


def test_a_category_can_be_named_print(tmp_path):
    lib = Library(tmp_path)
    lib.add_category("", "Print")
    assert [c["name"] for c in lib.tree()["categories"]] == ["Print"]


def test_nothing_outside_the_library(tmp_path):
    lib = Library(tmp_path / "lib")
    for bad in ("..", "../outside", "a/../../b", "/etc"):
        with pytest.raises(JustFantasticError):
            lib.resolve(bad, must_exist=False) if bad != "/etc" else lib.resolve("../../../../etc")
    with pytest.raises(JustFantasticError):
        lib.rename("", "New Name")  # the library itself
    with pytest.raises(JustFantasticError):
        lib.add_category("", "   ")


def test_the_example_song_is_added_once(tmp_path):
    lib = Library(tmp_path / "lib")
    assert lib.seed_once()
    tree = lib.tree()
    assert tree["categories"][0]["name"] == "Traditional"
    song = tree["categories"][0]["songs"][0]
    assert song["title"] == "What Shall We Do with the Drunken Sailor" and song["key"] == "D minor"
    assert (lib.root / SEEDED_FILE).is_file()
    # deleted, it doesn't come back
    import shutil
    shutil.rmtree(lib.root / "traditional")
    assert not lib.seed_once()
    assert lib.tree()["categories"] == []


def test_an_existing_library_is_not_seeded(tmp_path):
    lib = Library(tmp_path / "lib")
    lib.add_category("", "Mine")
    assert not lib.seed_once()
    assert [c["name"] for c in lib.tree()["categories"]] == ["Mine"]


@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(tmp_path / "lib", cache_dir=tmp_path / "cache"))


def test_api_seeds_lists_and_imports(client, tune_mid):
    tree = client.get("/api/library").json()
    assert tree["categories"][0]["name"] == "Traditional"  # seeded on first use
    assert client.post("/api/library/category", json={"name": "Practice"}).json() == {"path": "practice"}
    with open(tune_mid, "rb") as fh:
        r = client.post("/api/library/import/file", data={"category": "practice", "title": "Warm Up"},
                        files={"file": ("little_tune.mid", fh, "audio/midi")})
    assert r.status_code == 200 and r.json()["path"] == "practice/warm_up"
    item = client.get("/api/library/item", params={"path": "practice"}).json()
    assert item["songs"][0]["title"] == "Warm Up" and item["trail"][-1]["name"] == "Practice"
    assert client.post("/api/library/rename", json={"path": "practice/warm_up", "name": "Warm-Up 2"}).json() == \
        {"path": "practice/warm_up_2"}


def test_api_song_view_for_the_screen(client):
    path = client.get("/api/library").json()["categories"][0]["songs"][0]["path"]
    view = client.get("/api/library/song/view", params={"path": path}).json()
    assert view["title"] == "What Shall We Do with the Drunken Sailor" and view["tempo"] == "112 BPM"
    assert len(view["rows"]) == 4 and all(r["hi"] - r["lo"] + 1 >= 8 for r in view["rows"])
    first = view["melody"][0]
    assert (first["name"], first["degree"], first["t"]) == ("A", 5, 0.0)  # A is the 5th of D minor
    assert {c["label"] for c in view["uniqueChords"]} == {"Dm", "C", "Am"}
    assert view["melody"][1]["t"] == pytest.approx(60 / 112)  # seconds, from the tempo


def test_api_errors_are_plain(client, tmp_path):
    assert client.get("/api/library/item", params={"path": "../../etc"}).status_code == 400
    r = client.post("/api/library/import/file", data={"category": ""},
                    files={"file": ("notes.txt", b"hello", "text/plain")})
    assert r.status_code == 400 and "isn't a MIDI" in r.json()["detail"]
    r = client.post("/api/library/import/url", json={"url": "nothing here"})
    assert r.status_code == 400 and "can't read" in r.json()["detail"]
    assert client.post("/api/library/category", json={"parent": "nope", "name": "X"}).status_code == 400


def test_api_plugins_and_printing(client):
    plugins = client.get("/api/library/plugins").json()
    built_in = [p for p in plugins if p["builtIn"]]
    assert [p["name"] for p in built_in] == ["score file"] and built_in[0]["questions"] == []
    index = client.get("/api/library/print/index", params={"path": ""})
    assert index.status_code == 200 and index.content[:4] == b"%PDF"
    path = client.get("/api/library").json()["categories"][0]["songs"][0]["path"]
    pdf = client.get("/api/library/print", params={"path": path, "kind": "chords"})
    assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF"
    assert client.get("/api/library/print", params={"path": path, "kind": "nope"}).status_code == 404


def test_delete_asks_first_then_removes(tmp_path):
    from fastapi.testclient import TestClient
    from just_fantastic.server.app import create_app
    c = TestClient(create_app(tmp_path / "lib"))
    c.post("/api/library/category", json={"parent": "traditional", "name": "Shanties"})
    info = c.get("/api/library/contents", params={"path": "traditional"}).json()
    assert info == {"kind": "category", "name": "Traditional", "songs": 1, "categories": 1}
    assert c.post("/api/library/delete", json={"path": ""}).status_code == 400  # never the library itself
    assert c.post("/api/library/delete", json={"path": "../elsewhere"}).status_code == 400
    song = "traditional/what_shall_we_do_with_the_drunken_sailor"
    assert c.post("/api/library/delete", json={"path": song}).json() == {"parent": "traditional"}
    assert c.post("/api/library/delete", json={"path": "traditional"}).json() == {"parent": ""}
    assert c.get("/api/library").json()["categories"] == []
    # the example isn't seeded again in a library that already had it
    c2 = TestClient(create_app(tmp_path / "lib"))
    assert c2.get("/api/library").json()["categories"] == []


def test_a_new_library_is_seeded_before_any_request(tmp_path):
    from fastapi.testclient import TestClient
    from just_fantastic.server.app import create_app
    c = TestClient(create_app(tmp_path / "fresh"))
    assert c.get("/api/library/item", params={"path": "traditional"}).json()["name"] == "Traditional"


def test_favorites_and_search(tmp_path):
    from fastapi.testclient import TestClient
    from just_fantastic.server.app import create_app
    c = TestClient(create_app(tmp_path / "lib"))
    song = "traditional/what_shall_we_do_with_the_drunken_sailor"
    assert c.get("/api/library/search", params={"q": "drunken SAILOR"}).json()["total"] == 1
    assert c.get("/api/library/search", params={"q": "traditional d minor"}).json()["total"] == 1  # category and key too
    assert c.get("/api/library/search", params={"q": "polka"}).json()["total"] == 0
    assert c.get("/api/library/search", params={"favorites": "true"}).json()["total"] == 0
    c.post("/api/library/favorite", json={"path": song, "favorite": True})
    found = c.get("/api/library/search", params={"favorites": "true"}).json()["songs"]
    assert [s["path"] for s in found] == [song] and found[0]["favorite"] and found[0]["where"] == "Traditional"
    assert c.get("/api/library").json()["categories"][0]["songs"][0]["favorite"] is True
    c.post("/api/library/favorite", json={"path": song, "favorite": False})
    assert c.get("/api/library/search", params={"favorites": "true"}).json()["total"] == 0
    assert c.post("/api/library/favorite", json={"path": "traditional", "favorite": True}).status_code == 400


def test_the_sidebar_tree_lists_every_section():
    from just_fantastic.server.nav_api import get_nav
    sections = {s["id"]: s for s in get_nav()["sections"]}
    assert list(sections) == ["scales", "chords", "circle", "circle-scales", "accompaniment", "songwriting", "drumming",
                              "drum-styles", "arrangement", "orchestration"]
    rock = next(s for s in sections["drum-styles"]["children"] if s["title"] == "Rock")
    assert rock["children"][0] == {"title": "Contents", "to": "/drum-styles/rock"}
    assert sections["scales"]["children"][0] == {"title": "Major Scales", "to": "/scales/major"}
    assert len(sections["chords"]["children"]) == 12 and len(sections["circle-scales"]["children"]) == 12
    organ = next(s for s in sections["accompaniment"]["children"] if s["title"] == "Organ")
    assert organ["children"][1] == {"title": "How the organ is different", "to": "/accompaniment/organ/the-organ"}


def test_songs_and_categories_move_between_categories(tmp_path):
    from fastapi.testclient import TestClient
    from just_fantastic.server.app import create_app
    c = TestClient(create_app(tmp_path / "lib"))
    song = "traditional/what_shall_we_do_with_the_drunken_sailor"
    shanties = c.post("/api/library/category", json={"parent": "traditional", "name": "Shanties"}).json()["path"]
    rock = c.post("/api/library/category", json={"name": "Rock"}).json()["path"]
    moved = c.post("/api/library/move", json={"path": song, "to": shanties}).json()["path"]
    assert moved == "traditional/shanties/what_shall_we_do_with_the_drunken_sailor"
    assert c.get("/api/library/song/view", params={"path": moved}).status_code == 200
    assert c.get("/api/library/print", params={"path": moved, "kind": "chords"}).status_code == 200  # its file moved with it
    up = c.post("/api/library/move", json={"path": shanties, "to": ""}).json()["path"]  # a subcategory to the top level
    assert up == "shanties" and [x["name"] for x in c.get("/api/library").json()["categories"]] == ["Rock", "Shanties", "Traditional"]
    assert c.post("/api/library/move", json={"path": "shanties", "to": rock}).json()["path"] == "rock/shanties"
    assert c.post("/api/library/move", json={"path": "rock", "to": "rock/shanties"}).status_code == 400  # not into itself
    assert c.post("/api/library/move", json={"path": "rock", "to": "rock/shanties/what_shall_we_do_with_the_drunken_sailor"}).status_code == 400
    assert c.post("/api/library/move", json={"path": "", "to": "rock"}).status_code == 400
    assert c.post("/api/library/move", json={"path": "../x", "to": ""}).status_code == 400


def test_every_node_in_the_sidebar_tree_goes_to_a_page_that_exists():
    """The rule: everything in the sidebar is navigable. Every node has an address,
    and every address names a page whose data exists."""
    from urllib.parse import unquote
    from fastapi.testclient import TestClient
    from just_fantastic.server.app import create_app
    import tempfile
    c = TestClient(create_app(tempfile.mkdtemp()))
    nav = c.get("/api/nav").json()["sections"]
    scales = {p["id"] for p in c.get("/api/scales").json()["pages"]}
    chords = {(p["key"], p["scale"].replace(" ", "-")) for p in c.get("/api/chords").json()["pages"]}
    circle = c.get("/api/circle").json()
    circle_keys = {k["key"].replace("#", "sharp") for k in circle["keys"]}
    progressions = {(p["id"], k) for p in circle["progressions"] for k in p["keys"]}
    sheets = {s["key"]: s for s in c.get("/api/accompaniment").json()["sheets"]}
    styles = {key: {st["slug"] for st in c.get(f"/api/accompaniment/{key}").json()["styles"]} for key in sheets}
    songwriting = {p["id"] for ch in c.get("/api/songwriting").json()["chapters"] for p in ch["pages"]}
    drumming = {p["id"] for ch in c.get("/api/drumming").json()["chapters"] for p in ch["pages"]}
    arrangement = {p["id"] for ch in c.get("/api/arrangement").json()["chapters"] for p in ch["pages"]}
    orchestration = {p["id"] for ch in c.get("/api/orchestration").json()["chapters"] for p in ch["pages"]}

    def exists(to: str) -> bool:
        parts = [unquote(p) for p in to.strip("/").split("/")]
        match parts:
            case ["scales"] | ["chords"] | ["circle"] | ["circle-scales"] | ["accompaniment"] | ["songwriting"] | ["drumming"] \
                    | ["drum-styles"] | ["arrangement"] | ["orchestration"]:
                return True
            case ["scales", page]:
                return page in scales
            case ["chords", key, scale]:
                return (key, scale) in chords
            case ["circle", "circle" | "scales"]:
                return True
            case ["circle", "chords", "major" | "minor"]:
                return True
            case ["circle", "progressions", item]:
                return tuple(item.split("~")) in progressions
            case ["circle-scales", key]:
                return key in circle_keys
            case ["accompaniment", sheet]:
                return sheet in sheets
            case ["accompaniment", sheet, "the-organ"]:
                return sheet == "organ"
            case ["accompaniment", sheet, style]:
                return style in styles.get(sheet, set())
            case ["songwriting", page]:
                return page in songwriting and c.get(f"/api/songwriting/page/{page}").status_code == 200
            case ["drumming", page]:
                return page in drumming and c.get(f"/api/drumming/page/{page}").status_code == 200
            case ["drum-styles", sheet]:
                return c.get(f"/api/drum-styles/{sheet}").status_code == 200
            case ["drum-styles", sheet, page]:
                return c.get(f"/api/drum-styles/{sheet}/page/{page}").status_code == 200
            case ["arrangement", page]:
                return page in arrangement and c.get(f"/api/arrangement/page/{page}").status_code == 200
            case ["orchestration", page]:
                return page in orchestration and c.get(f"/api/orchestration/page/{page}").status_code == 200
        return False

    missing, broken = [], []

    def walk(nodes, trail):
        for n in nodes:
            here = [*trail, n["title"]]
            if not n.get("to"):
                missing.append(" > ".join(here))
            elif not exists(n["to"]):
                broken.append(f"{' > '.join(here)}: {n['to']}")
            walk(n.get("children", []), here)

    walk(nav, [])
    assert not missing, f"tree nodes with no page: {missing[:10]}"
    assert not broken, f"tree nodes whose page doesn't exist: {broken[:10]}"
