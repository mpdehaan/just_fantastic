# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Importing songs from addresses: the check, background jobs, the command
line, the plugin flag and hiding, the default plugin folder and turning plugins
off. A fake plugin stands in for a site; nothing touches the network."""

import json
import textwrap
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from just_fantastic import cli, fetch, plugins as registry
from just_fantastic.server.app import create_app

EXAMPLE_SONG = Path(registry.__file__).resolve().parent.parent / "examples" / "drunken_sailor.abc"

PLUGIN = f'''
    import time
    from just_fantastic import fetch
    from just_fantastic.importer import load_score_file
    from just_fantastic.plugins import Plugin, PluginError

    class FakeSite(Plugin):
        name = "fake site"

        def matches(self, url):
            return url.startswith("https://example.com/songs/")

        def load(self, url, cache, part=None):
            if url.endswith("/missing"):
                raise PluginError("that page has no song")
            if url.endswith("/slow"):
                if fetch.ON_WAIT["callback"]:
                    fetch.ON_WAIT["callback"]("example.com", 0.4)
                time.sleep(0.4)
            if url.endswith("/broken"):
                raise ValueError("unexpected page")
            song = load_score_file({str(EXAMPLE_SONG)!r})
            song.title = url.rsplit("/", 1)[-1].title()
            return song

    def plugins():
        return [FakeSite()]
'''


@pytest.fixture
def fresh(monkeypatch, tmp_path):
    """An empty plugin registry, a home folder of our own, no plugin switches."""
    monkeypatch.setattr(registry, "_registered", [])
    monkeypatch.setattr(registry, "_problems", [])
    monkeypatch.setattr(registry, "_loaded", {"done": False})
    monkeypatch.setattr(fetch, "POLITE_HOSTS", {})
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.delenv("JUST_FANTASTIC_PLUGINS", raising=False)
    monkeypatch.setattr(registry, "_settings", {"builtin_only": False})
    monkeypatch.setenv("JUST_FANTASTIC_CACHE", str(tmp_path / "cache"))
    return registry


def plugin_folder(folder: Path, text: str = PLUGIN, name: str = "fake.py") -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(textwrap.dedent(text))
    return folder


@pytest.fixture
def app(fresh, tmp_path, monkeypatch):
    monkeypatch.setenv("JUST_FANTASTIC_PLUGINS", str(plugin_folder(tmp_path / "plugins")))
    return TestClient(create_app(tmp_path / "lib"))


def wait_for(c, job, timeout=10):
    end = time.time() + timeout
    while time.time() < end:
        view = c.get(f"/api/library/import/jobs/{job}").json()
        if view["finished"]:
            return view
        time.sleep(0.05)
    raise AssertionError("the import didn't finish")


def test_check_says_which_addresses_can_be_read(app):
    r = app.post("/api/library/import/check", json={"urls": [
        "https://example.com/songs/one", "https://elsewhere.org/page", "https://example.com/tune.mid", "not a url"]}).json()
    assert [x["readable"] for x in r] == [True, False, True, False]
    assert all(set(x) == {"url", "readable"} for x in r)  # no plugin is named


def test_a_job_imports_skips_and_reports(app):
    c = app
    c.post("/api/library/category", json={"name": "Shanties"})
    job = c.post("/api/library/import/urls", json={"category": "shanties", "urls": [
        "https://example.com/songs/one", "https://example.com/songs/missing", "https://example.com/songs/broken", ""]}).json()["job"]
    view = wait_for(c, job)
    statuses = [(i["status"], i["detail"]) for i in view["items"]]
    assert statuses[0] == ("added", "shanties/one")
    assert statuses[1] == ("failed", "that page has no song")  # a plugin's message, as is
    assert statuses[2][0] == "failed" and statuses[2][1].startswith("couldn't import: ValueError")
    assert view["total"] == 3 and view["added"] == 1
    song = json.loads((Path(c.app.state.library.root) / "shanties/one/song.json").read_text())
    assert song["plugin"] == "fake site" and song["source"] == "https://example.com/songs/one"
    again = wait_for(c, c.post("/api/library/import/urls", json={"category": "shanties", "urls": ["https://example.com/songs/one"]}).json()["job"])
    assert again["items"][0] == {"url": "https://example.com/songs/one", "status": "skipped", "detail": "shanties/one"}
    assert [j["id"] for j in c.get("/api/library/import/jobs").json()][:2] == [again["id"], view["id"]]
    assert c.post("/api/library/import/urls", json={"category": "nowhere", "urls": ["x"]}).status_code == 400


def test_waiting_shows_and_cancel_stops_the_rest(app):
    c = app
    job = c.post("/api/library/import/urls", json={"category": "traditional", "urls": [
        "https://example.com/songs/slow", "https://example.com/songs/two", "https://example.com/songs/three"]}).json()["job"]
    seen_wait = False
    for _ in range(40):
        first = c.get(f"/api/library/import/jobs/{job}").json()["items"][0]
        if first["status"] == "waiting":
            seen_wait = first["seconds"] >= 1
            break
        time.sleep(0.02)
    c.post(f"/api/library/import/jobs/{job}/cancel")
    view = wait_for(c, job)
    assert seen_wait
    assert [i["status"] for i in view["items"]] == ["added", "cancelled", "cancelled"] and view["cancelled"]


def test_songs_show_only_while_their_plugin_is_loaded(app, monkeypatch):
    c = app
    view = wait_for(c, c.post("/api/library/import/urls", json={"category": "traditional", "urls": ["https://example.com/songs/one"]}).json()["job"])
    path = view["items"][0]["detail"]
    assert "fake site" not in json.dumps(c.get("/api/library").json())  # where it came from stays internal
    assert len(c.get("/api/library").json()["categories"][0]["songs"]) == 2
    registry.builtin_only(True)  # as `serve --no-plugins` does
    titles = [s["title"] for s in c.get("/api/library").json()["categories"][0]["songs"]]
    assert titles == ["What Shall We Do with the Drunken Sailor"]  # the example (built in) stays
    assert c.get("/api/library/search", params={"q": "one"}).json()["total"] == 0
    assert c.get("/api/library/item", params={"path": path}).status_code == 400
    assert c.get("/api/library/song", params={"path": path}).status_code == 400
    registry.builtin_only(False)
    assert len(c.get("/api/library").json()["categories"][0]["songs"]) == 2  # back when the plugin is


def test_only_shows_just_the_songs_and_categories_named(tmp_path):
    song = "traditional/what_shall_we_do_with_the_drunken_sailor"
    lib = create_app(tmp_path / "lib").state.library
    lib.add_category("traditional", "Shanties")
    lib.add_category("", "Rock")
    c = TestClient(create_app(tmp_path / "lib", only=[song]))
    tree = c.get("/api/library").json()
    assert [cat["name"] for cat in tree["categories"]] == ["Traditional"]
    assert tree["categories"][0]["categories"] == [] and [s["path"] for s in tree["categories"][0]["songs"]] == [song]
    assert c.get("/api/library/item", params={"path": "rock"}).status_code == 400
    assert [s["path"] for s in c.get("/api/library/search", params={"q": "sailor"}).json()["songs"]] == [song]
def test_the_command_line_imports_into_a_named_category(fresh, tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("JUST_FANTASTIC_PLUGINS", str(plugin_folder(tmp_path / "plugins")))
    lib = tmp_path / "lib"
    args = ["import", "https://example.com/songs/one", "https://example.com/songs/missing",
            "--category", "Rock/1980s", "--library", str(lib)]
    assert cli.main(args) == 1  # one failed
    out = capsys.readouterr().out
    assert "added: https://example.com/songs/one -> rock/1980s/one" in out and "failed: https://example.com/songs/missing: that page has no song" in out
    assert json.loads((lib / "rock" / ".category.json").read_text())["name"] == "Rock"
    assert cli.main(["import", "https://example.com/songs/one", "--category", "rock/1980S", "--library", str(lib)]) == 0
    assert "already in the library: https://example.com/songs/one -> rock/1980s/one" in capsys.readouterr().out


def test_the_default_folder_and_names_count_once(fresh, tmp_path, monkeypatch):
    default = plugin_folder(Path(fresh.default_folder()))
    other = plugin_folder(tmp_path / "other")  # the same plugin file, in a second folder
    monkeypatch.setenv("JUST_FANTASTIC_PLUGINS", str(other))
    assert [p.name for p in fresh.plugins()] == ["fake site", "score file"]
    assert default.is_dir() and fresh.problems() == []


def test_a_missing_default_folder_is_no_problem(fresh):
    assert [p.name for p in fresh.plugins()] == ["score file"] and fresh.problems() == []


def test_plugins_can_be_turned_off(fresh, tmp_path, monkeypatch):
    monkeypatch.setenv("JUST_FANTASTIC_PLUGINS", str(plugin_folder(tmp_path / "plugins")))
    fresh.builtin_only(True)
    assert [p.name for p in fresh.plugins()] == ["score file"]
    c = TestClient(create_app(tmp_path / "lib"))
    assert c.post("/api/library/import/check", json={"urls": ["https://example.com/songs/one"]}).json()[0]["readable"] is False
