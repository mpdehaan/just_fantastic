# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Write a Song to a Standard MIDI File (type 1) using mido.

Track 1: chords, MIDI channel 1, plus tempo / time-signature / key meta events.
         With the easy arrangement this is the left hand: root + fifth.
Track 2: melody, MIDI channel 2.
The chords use General MIDI program 0 (Acoustic Grand Piano). The melody uses
the instrument it plays in the source when that was a MIDI file
(Song.melody_program), and piano otherwise.
"""

from __future__ import annotations

import mido

from just_fantastic.model import Song

TICKS_PER_BEAT = 480
PIANO = 0
CHORD_CHANNEL = 0  # mido channels are 0-based: 0 == MIDI channel 1
MELODY_CHANNEL = 1  # MIDI channel 2

# mido spells key signatures with these names.
_MIDO_KEYS = {
    "major": {"C", "G", "D", "A", "E", "B", "F#", "C#", "F", "Bb", "Eb", "Ab", "Db", "Gb", "Cb"},
    "minor": {"A", "E", "B", "F#", "C#", "G#", "D#", "A#", "D", "G", "C", "F", "Bb", "Eb", "Ab"},
}


def _ticks(beats: float) -> int:
    return int(round(beats * TICKS_PER_BEAT))


def _to_track(name: str, timed: list[tuple[int, int, mido.Message]]) -> mido.MidiTrack:
    """``timed`` is (absolute_tick, sort_order, message); order puts meta
    first, then note_offs before note_ons at the same tick."""
    track = mido.MidiTrack()
    track.append(mido.MetaMessage("track_name", name=name, time=0))
    now = 0
    for tick, _, msg in sorted(timed, key=lambda t: (t[0], t[1])):
        track.append(msg.copy(time=tick - now))
        now = tick
    track.append(mido.MetaMessage("end_of_track", time=0))
    return track


def _key_meta(tonic: str, scale: str) -> mido.MetaMessage | None:
    scale = scale.lower()
    if scale in ("major", "ionian") and tonic in _MIDO_KEYS["major"]:
        return mido.MetaMessage("key_signature", key=tonic)
    if scale in ("minor", "aeolian") and tonic in _MIDO_KEYS["minor"]:
        return mido.MetaMessage("key_signature", key=tonic + "m")
    return None  # modes and odd spellings: no key signature event


def song_to_midi(song: Song) -> mido.MidiFile:
    mid = mido.MidiFile(type=1, ticks_per_beat=TICKS_PER_BEAT)

    chord_events: list[tuple[int, int, mido.Message]] = []
    last_tempo = None
    for t in song.tempos:
        if t.bpm != last_tempo:
            chord_events.append((_ticks(t.beat), 0, mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(t.bpm))))
            last_tempo = t.bpm
    last_ts = None
    for ts in song.time_signatures:
        if (ts.numerator, ts.denominator) != last_ts:
            chord_events.append((_ticks(ts.beat), 0, mido.MetaMessage(
                "time_signature", numerator=ts.numerator, denominator=ts.denominator)))
            last_ts = (ts.numerator, ts.denominator)
    last_key = None
    for k in song.keys:
        meta = _key_meta(k.tonic, k.scale)
        if meta is not None and meta.key != last_key:
            chord_events.append((_ticks(k.beat), 0, meta))
            last_key = meta.key

    chord_events.append((0, 1, mido.Message("program_change", channel=CHORD_CHANNEL, program=PIANO)))
    if song.arrangement == "easy":
        from just_fantastic.arrange import left_hand
    for c in song.chords:
        start, end = _ticks(c.start), _ticks(c.start + c.duration)
        pitches = left_hand(c)[0] if song.arrangement == "easy" else c.pitches
        for p in pitches:
            chord_events.append((start, 3, mido.Message("note_on", channel=CHORD_CHANNEL, note=p, velocity=c.velocity)))
            chord_events.append((end, 2, mido.Message("note_off", channel=CHORD_CHANNEL, note=p, velocity=0)))

    melody_events: list[tuple[int, int, mido.Message]] = [
        (0, 1, mido.Message("program_change", channel=MELODY_CHANNEL,
                            program=PIANO if song.melody_program is None else song.melody_program))
    ]
    for n in song.melody:
        start, end = _ticks(n.start), _ticks(n.start + n.duration)
        melody_events.append((start, 3, mido.Message("note_on", channel=MELODY_CHANNEL, note=n.pitch, velocity=n.velocity)))
        melody_events.append((end, 2, mido.Message("note_off", channel=MELODY_CHANNEL, note=n.pitch, velocity=0)))

    mid.tracks.append(_to_track("Left hand" if song.arrangement == "easy" else "Chords", chord_events))
    mid.tracks.append(_to_track("Melody", melody_events))
    return mid


def write_midi(song: Song, path: str) -> None:
    song_to_midi(song).save(path)


def copy_original_midi(song: Song, path) -> None:
    """Copy the MIDI file the song was read from, untouched, to ``path``."""
    import shutil
    shutil.copyfile(song.source_midi, path)
