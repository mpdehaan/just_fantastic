# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Adding the downloaded collections to the song library, offline, from the
small collections in tests/data/collections/."""

import json
import shutil

import pytest
from just_fantastic import JustFantasticError
from just_fantastic.collections import to_library
from just_fantastic.server.library import Library
from test_collections import DATA


@pytest.fixture
def corpus(tmp_path):
    dest = tmp_path / "collections"
    shutil.copytree(DATA, dest)
    return dest


def names(tree):
    return [c["name"] for c in tree["categories"]]


def test_everything_but_the_session_goes_in_a_tree(corpus, tmp_path):
    lib = tmp_path / "lib"
    counts = to_library.add_to_library(corpus, lib)
    tree = Library(lib).tree()
    assert names(tree) == ["Collections"]
    collections = tree["categories"][0]
    assert "The Session" not in names(collections)  # only when named
    notts = next(c for c in collections["categories"] if c["name"] == "Nottingham Music Database")
    assert notts["categories"] and all(c["songs"] for c in notts["categories"])  # by tune type, then songs
    assert counts["added"] > 0
    song = notts["categories"][0]["songs"][0]
    data = json.loads((lib / song["path"] / "song.json").read_text())
    assert data["source"].startswith("collection:nottingham:")
    assert "plugin" not in data  # shown always, whatever plugins are loaded
    assert (lib / song["path"] / "original.abc").read_text().startswith("X:")  # a copy of the song's own tune
    assert data["source_midi"].endswith("original.abc")


def test_a_rerun_skips_what_was_added_and_downloads_nothing(corpus, tmp_path, monkeypatch):
    lib = tmp_path / "lib"
    first = to_library.add_to_library(corpus, lib)
    assert first["failed"] == 2  # the Mutopia pieces: their MIDI can't be downloaded in tests
    assert "could not be added" in to_library.errors_file(corpus).read_text()
    import just_fantastic.collections.readers as readers
    real, read = readers.load_entry, []
    monkeypatch.setattr(readers, "load_entry", lambda d, e: read.append(e.corpus) or real(d, e))
    second = to_library.add_to_library(corpus, lib)
    assert second["added"] == 0 and second["skipped"] == first["added"]
    assert set(read) == {"mutopia"}  # only the ones that failed are tried again


def test_the_session_when_named_with_a_tune_type(corpus, tmp_path):
    lib = tmp_path / "lib"
    to_library.add_to_library(corpus, lib, corpus="thesession")
    collections = Library(lib).tree()["categories"][0]
    assert names(collections) == ["The Session"]
    with pytest.raises(JustFantasticError):
        to_library.add_to_library(corpus, lib, corpus="no-such-collection")


def test_display_names():
    assert to_library.collection_name("beethoven-piano-sonatas") == "Beethoven Piano Sonatas"
    assert to_library.collection_name("openewld") == "OpenEWLD"
    assert to_library.nice("jigs") == "Jigs"
    assert to_library.nice("Ludwig van Beethoven") == "Ludwig van Beethoven"  # names already capitalized stay
