# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Collections: catalog, lookup, reading songs, and the download script's
questions. All offline, using the small hand-written collections in
tests/data/collections/."""

import io
import shutil
import tarfile
from pathlib import Path

import pytest

from just_fantastic import JustFantasticError
from just_fantastic.collections import catalog as cat
from just_fantastic.collections import cli, sources
from just_fantastic.collections.readers import load_entry, original_file
from just_fantastic.collections.sources import BY_NAME, DONE_MARKER, _safe, fetch

DATA = Path(__file__).resolve().parent / "data" / "collections"


@pytest.fixture
def corpus(tmp_path):
    """A copy of tests/data/collections, so cached .index.json files land in tmp."""
    dest = tmp_path / "collections"
    shutil.copytree(DATA, dest)
    return dest

def test_catalogs(corpus):
    notts = cat.catalog(corpus, "nottingham")
    assert [(e.title, e.composer, e.composer_key, e.key) for e in notts] == [
        ("Drunken Sailor", "Hornpipes", "hornpipes", "D dorian"),
        ("Sailor's Hornpipe", "Hornpipes", "hornpipes", "G major")]
    session = cat.catalog(corpus, "thesession")
    assert [(e.title, e.composer_key, e.key) for e in session] == [
        ("Wellerman, The", "polkas", "A minor"), ("Drunken Sailor", "reels", "D dorian"),
        ("Planxty Test", "carolan", "G major")]  # one row per tune, not per setting
    kern = cat.catalog(corpus, "joplin")
    assert [(e.title, e.composer, e.composer_key, e.key) for e in kern] == [
        ("Little Piece", "Anne Tester", "tester", "C major")]
    assert (corpus / "nottingham" / cat.INDEX_FILE).exists()  # cached for next time


def test_find(corpus):
    assert cat.find(corpus, "thesession", "the wellerman").locator == "1"  # ", The" moved to the front
    assert cat.find(corpus, "nottingham", "drunken sailor", "hornpipes").title == "Drunken Sailor"
    with pytest.raises(JustFantasticError, match="2 songs match"):
        cat.find(corpus, "nottingham", "sailor")
    with pytest.raises(JustFantasticError, match="no composer"):
        cat.find(corpus, "nottingham", "sailor", "grieg")
    with pytest.raises(JustFantasticError, match="not downloaded"):
        cat.find(corpus, "mozart-piano-sonatas", "anything")


def test_composer_keys_stay_short_and_unique():
    entries = [cat.Entry("x", c, "t", "", "p") for c in ("Ira Gershwin", "George Gershwin", "Edvard Grieg")]
    cat.assign_composer_keys(entries)
    assert [e.composer_key for e in entries] == ["ira_gershwin", "george_gershwin", "grieg"]


def test_abc_with_chords(corpus):
    song = load_entry(corpus, cat.find(corpus, "nottingham", "Drunken Sailor"))
    assert (song.title, song.artist) == ("Drunken Sailor", "Traditional")
    assert (song.keys[0].tonic, song.keys[0].scale) == ("D", "dorian")
    assert not song.chords_estimated
    names = [c.name for c in song.chords]
    assert names[:3] == ["Dm", "C", "Dm"]  # the same chord in consecutive bars is one chord
    assert [c.roman for c in song.chords[:2]] == ["i", "VII"]
    assert song.melody[0].pitch == 69 and song.melody[0].name == "A"


def test_session_prefers_setting_with_chords(corpus):
    song = load_entry(corpus, cat.find(corpus, "thesession", "Wellerman"))
    assert song.title == "The Wellerman"
    assert [c.name for c in song.chords][:3] == ["Am", "Dm", "Am"]
    assert song.melody[0].start == pytest.approx(1.5)  # the pickup sits at the end of an empty first bar
    assert song.time_signatures[0].numerator == 2


def test_estimated_chords_when_source_has_none(corpus):
    song = load_entry(corpus, cat.find(corpus, "joplin", "Little Piece"))
    assert song.chords_estimated
    assert [c.name for c in song.chords] == ["C"]
    assert song.melody[0].pitch == 64  # the top line


def test_fetch_is_offline_once_downloaded(corpus, monkeypatch):
    assert fetch(BY_NAME["thesession"], corpus) == 1  # .complete marker: nothing fetched
    assert (corpus / "thesession" / DONE_MARKER).exists()


def test_archive_members_cannot_escape():
    assert str(_safe("repo-main/kern/a.krn")) == "kern/a.krn"
    assert _safe("repo-main/../../etc/passwd") is None
    assert _safe("/abs/path") is None


def test_mutopia_listing_and_piece_downloaded_once(corpus, monkeypatch):
    import mido

    from just_fantastic import fetch as fetch_module
    entries = cat.catalog(corpus, "mutopia")
    assert [(e.title, e.composer, e.composer_key) for e in entries] == [
        ("Little March (Op. 1, No. 2)", "A. Tester", "tester"),
        ("Small Waltz", "A. Tester", "tester")]  # the zipped suite is left out; SVG preview rows skipped

    mid = mido.MidiFile(ticks_per_beat=480)
    track = mido.MidiTrack()
    mid.tracks.append(track)
    for pitch in (60, 64, 67, 72):
        track.append(mido.Message("note_on", note=pitch, velocity=80, time=0))
        track.append(mido.Message("note_off", note=pitch, velocity=0, time=480))
    buf = io.BytesIO()
    mid.save(file=buf)
    calls = []
    monkeypatch.setattr(fetch_module.HttpFetcher, "get_bytes", lambda self, url: calls.append(url) or buf.getvalue())
    entry = cat.find(corpus, "mutopia", "little march", "tester")
    song = load_entry(corpus, entry)
    assert (song.title, song.artist) == ("Little March (Op. 1, No. 2)", "A. Tester")
    assert [n.pitch for n in song.melody] == [60, 64, 67, 72]
    load_entry(corpus, entry)
    assert calls == ["https://www.mutopiaproject.org/ftp/TesterA/O1/march/march.mid"]  # once only


def test_original_files_are_the_songs_own():
    name, data = original_file(DATA, cat.Entry("joplin", "Anne Tester", "Little Piece", "", "kern/little.krn"))
    assert name == "original.krn" and data == (DATA / "joplin" / "kern" / "little.krn").read_bytes()


def test_original_abc_is_one_tune_cut_from_the_book(corpus):
    name, data = original_file(corpus, cat.find(corpus, "nottingham", "Drunken Sailor"))
    assert name == "original.abc"
    text = data.decode()
    assert text.startswith("X: 1") and "Drunken Sailor" in text and "Sailor's Hornpipe" not in text
    name, data = original_file(corpus, cat.find(corpus, "thesession", "Wellerman"))
    assert name == "original.abc" and b"T:Wellerman, The" in data


def tarball(files: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as archive:
        for name, data in files.items():
            info = tarfile.TarInfo(f"repo-main/{name}")
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
    return buf.getvalue()


def fake_web(monkeypatch, files):
    from just_fantastic import fetch as fetch_module
    calls = []
    monkeypatch.setattr(fetch_module, "download", lambda url, *a, **k: calls.append(url) or tarball(files))
    return calls


def test_asks_before_each_download_showing_source_and_license(tmp_path, monkeypatch):
    calls = fake_web(monkeypatch, {"kern/a.krn": b"**kern\n"})
    said, asked = [], []
    answers = iter(["y", "n"])
    cli.download(tmp_path, ["joplin", "chopin-mazurkas"], [], interactive=True,
                 read=lambda q: asked.append(q) or next(answers), say=said.append)
    assert asked == ["  Download it? [y/N] "] * 2
    text = "\n".join(said)
    assert BY_NAME["joplin"].license in text and BY_NAME["joplin"].url in text
    assert calls == [BY_NAME["joplin"].url]  # the "no" was not downloaded
    assert (tmp_path / "joplin" / "kern" / "a.krn").exists() and not (tmp_path / "chopin-mazurkas").exists()


def test_already_downloaded_is_not_asked_again(corpus, monkeypatch):
    calls = fake_web(monkeypatch, {})
    said = []
    cli.download(corpus, ["joplin"], [], interactive=True, read=lambda q: pytest.fail("asked"), say=said.append)
    assert calls == [] and "already downloaded" in said[0]


def test_without_a_terminal_it_skips_unless_yes(tmp_path, monkeypatch):
    calls = fake_web(monkeypatch, {"kern/a.krn": b"**kern\n"})
    said = []
    cli.download(tmp_path, ["joplin"], [], interactive=False, read=lambda q: pytest.fail("asked"), say=said.append)
    assert calls == [] and any("--yes" in s for s in said)
    cli.download(tmp_path, ["joplin"], [], yes=True, interactive=False, read=lambda q: pytest.fail("asked"),
                 say=said.append)
    assert calls == [BY_NAME["joplin"].url]


def test_force_redownload_replaces_only_after_success(corpus, monkeypatch):
    old = (corpus / "joplin" / "kern" / "little.krn").read_bytes()
    from just_fantastic import fetch as fetch_module

    def broken(url, *a, **k):
        raise JustFantasticError("network down")
    monkeypatch.setattr(fetch_module, "download", broken)
    with pytest.raises(JustFantasticError):
        cli.download(corpus, ["joplin"], [], yes=True, force=True, say=lambda s: None)
    assert (corpus / "joplin" / "kern" / "little.krn").read_bytes() == old  # the old copy is kept
    assert not list(corpus.glob(".*.partial"))
    fake_web(monkeypatch, {"kern/new.krn": b"**kern\n"})
    cli.download(corpus, ["joplin"], [], yes=True, force=True, say=lambda s: None)
    assert sorted(p.name for p in (corpus / "joplin").rglob("*.krn")) == ["new.krn"]
    assert (corpus / "joplin" / DONE_MARKER).exists()


def test_unknown_names_and_mutopia_needs_a_composer(tmp_path):
    with pytest.raises(JustFantasticError, match="no collection"):
        cli.download(tmp_path, ["nope"], [], yes=True, say=lambda s: None)
    said = []
    cli.download(tmp_path, ["mutopia"], [], yes=True, say=said.append)
    assert "--composer" in said[0]
