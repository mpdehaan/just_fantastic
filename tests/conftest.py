# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""just_fantastic's tests never touch the network and never write outside tmp_path."""

import pytest

from just_fantastic import fetch


class NoNetwork:
    def get_text(self, url: str) -> str:
        raise AssertionError(f"test tried to download {url}")

    def get_bytes(self, url: str) -> bytes:
        raise AssertionError(f"test tried to download {url}")


@pytest.fixture(autouse=True)
def _isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(fetch.HttpFetcher, "get_text", NoNetwork.get_text)
    monkeypatch.setattr(fetch.HttpFetcher, "get_bytes", NoNetwork.get_bytes)
    monkeypatch.setattr(fetch, "download", lambda url, *a, **k: NoNetwork.get_bytes(None, url))
    monkeypatch.setenv("JUST_FANTASTIC_ERRORS", str(tmp_path / "errors.txt"))
    for name in ("SHEET", "WAV", "NO_SHEET_MUSIC", "REBUILD_SOUND", "REBUILD_SHEETS", "NO_ARTIST_FOLDER",
                 "JUST_FANTASTIC_PLUGINS"):
        monkeypatch.delenv(name, raising=False)
    from just_fantastic import plugins as registry
    monkeypatch.setattr(registry, "_settings", {"builtin_only": False})


@pytest.fixture
def tune_mid(tmp_path):
    """A small MIDI file written here (no fixture file needed): a C major tune
    on track 1 over held chords C F G C on track 2, 4/4 at 100 BPM."""
    import mido
    mid = mido.MidiFile(type=1, ticks_per_beat=480)
    meta = mido.MidiTrack([mido.MetaMessage("track_name", name="Melody"),
                           mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(100)),
                           mido.MetaMessage("time_signature", numerator=4, denominator=4)])
    tune = [72, 74, 76, 77, 79, 77, 76, 74, 72, 76, 79, 84, 79, 76, 74, 72]
    for p in tune:
        meta += [mido.Message("note_on", note=p, velocity=80, time=0),
                 mido.Message("note_off", note=p, velocity=0, time=480)]
    chords = mido.MidiTrack([mido.MetaMessage("track_name", name="Chords")])
    for triad in ([48, 52, 55], [53, 57, 60], [55, 59, 62], [48, 52, 55]):
        chords += [mido.Message("note_on", channel=1, note=p, velocity=60, time=0) for p in triad]
        chords += [mido.Message("note_off", channel=1, note=p, velocity=0, time=1920 if i == 0 else 0)
                   for i, p in enumerate(triad)]
    mid.tracks += [meta, chords]
    path = tmp_path / "little_tune.mid"
    mid.save(str(path))
    return path
