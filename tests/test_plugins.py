# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Plugins from JUST_FANTASTIC_PLUGINS folders."""

import textwrap

import pytest

from just_fantastic import fetch, plugins as registry


@pytest.fixture
def fresh(monkeypatch, tmp_path):
    """An empty registry for each test (and a home folder of our own, so no
    plugins installed on this computer are picked up)."""
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setattr(registry, "_settings", {"builtin_only": False})
    monkeypatch.setattr(registry, "_registered", [])
    monkeypatch.setattr(registry, "_problems", [])
    monkeypatch.setattr(registry, "_loaded", {"done": False})
    monkeypatch.setattr(fetch, "POLITE_HOSTS", {})
    return registry


def write(folder, name, text):
    folder.mkdir(exist_ok=True)
    (folder / name).write_text(textwrap.dedent(text))


EXAMPLE = '''
    from just_fantastic.plugins import Plugin, PluginError
    from _shared import HOST

    class ExamplePlugin(Plugin):
        name = "example"
        polite = {HOST: (10.0, (5.0, 10.0))}

        def matches(self, url):
            return HOST in url

        def load(self, url, cache, part=None):
            raise PluginError("this page has no melody")

    def plugins():
        return [ExamplePlugin()]
'''


def test_plugins_load_from_the_folders_in_the_environment(fresh, tmp_path, monkeypatch):
    folder = tmp_path / "mine"
    write(folder, "_shared.py", "HOST = 'example.com'\n")  # a helper: shared, not loaded as a plugin
    write(folder, "example.py", EXAMPLE)
    monkeypatch.setenv("JUST_FANTASTIC_PLUGINS", str(folder))
    names = [p.name for p in fresh.plugins()]
    assert names == ["example", "score file"]  # registered ones are asked before the built-in one
    assert fetch.POLITE_HOSTS["example.com"] == (10.0, (5.0, 10.0))  # its spacing is honored
    with pytest.raises(fresh.PluginError, match="no melody"):
        fresh.load_song("https://example.com/song", fetch.DiskCache(tmp_path / "cache", None))
    assert fresh.problems() == []


def test_a_broken_plugin_is_reported_and_skipped(fresh, tmp_path, monkeypatch):
    folder = tmp_path / "broken"
    write(folder, "bad.py", "raise RuntimeError('oops')\n")
    monkeypatch.setenv("JUST_FANTASTIC_PLUGINS", f"{folder}{__import__('os').pathsep}{tmp_path / 'missing'}")
    assert [p.name for p in fresh.plugins()] == ["score file"]
    problems = fresh.problems()
    assert any("bad.py" in p and "oops" in p for p in problems) and any("no such folder" in p for p in problems)


def test_a_plugin_for_a_newer_api_is_refused(fresh):
    class Future(fresh.Plugin):
        api_version = fresh.API_VERSION + 1
        def matches(self, url): return True
        def load(self, url, cache, part=None): return None
    fresh.register(Future())
    assert "newer just_fantastic" in fresh.problems()[0]


def test_polite_pause_comes_after_a_song_not_between_its_requests(monkeypatch):
    """A site that asks for spacing is paused once per song: not between the
    requests one song needs, and not before the very first request."""
    waits = []
    clock = {"now": 1000.0}
    monkeypatch.setattr(fetch, "POLITE_HOSTS", {"example.com": (10.0, (0.0, 0.0))})
    monkeypatch.setattr(fetch, "_last_request", {})
    monkeypatch.setattr(fetch, "_last_song", {})
    monkeypatch.setattr(fetch.time, "monotonic", lambda: clock["now"])
    monkeypatch.setattr(fetch.time, "sleep", lambda s: (waits.append(round(s)), clock.__setitem__("now", clock["now"] + s)))

    def request(url):
        fetch._wait_for(url)
        clock["now"] += 2  # the download takes 2 seconds
        fetch._done(url)

    with fetch.one_song():  # the first song: a page, then its data
        request("https://example.com/song/1")
        request("https://example.com/song/1/data")
    assert waits == []  # no pause before the first request or between one song's requests
    with fetch.one_song():  # the next song waits 10 s after the last download ended
        request("https://example.com/song/2")
        request("https://example.com/song/2/data")
    assert waits == [10]
