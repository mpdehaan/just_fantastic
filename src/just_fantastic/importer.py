# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Turn a music21 score (from ABC, MusicXML, Humdrum or MIDI) into a Song.

The melody is the top line of the part holding the chord symbols, or of the
highest part. Chords come from the score's chord symbols; a score without
any (most classical scores, some folk tunes) gets chords estimated from its
notes, one per bar or half bar, and the Song is marked ``chords_estimated``.
"""

from __future__ import annotations

import re

from just_fantastic.model import Chord, KeyChange, Note, Song, TempoChange, TimeSignature
from just_fantastic.theory import roman_numeral, scale_steps, spell, tonic_pitch_class, triad_quality

DEFAULT_BPM = 100.0
_LETTERS = "CDEFGAB"
_SHARP_NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]


def _name(m21_name: str) -> str:
    """music21 spells flats with '-': 'B-' -> 'Bb'."""
    return m21_name.replace("-", "b")


def _key_change(beat: float, k) -> KeyChange:
    mode = k.mode if k.mode in ("major", "minor", "dorian", "mixolydian", "lydian", "phrygian", "locrian") else "major"
    return KeyChange(beat, _name(k.tonic.name), mode)


def roman_for(root: str, quality: str, key: KeyChange, extension: str = "") -> str:
    """Roman numeral of a chord root in a key, with b/# for roots outside the
    scale: Bb in C major -> 'bVII', D major in C -> 'II'."""
    try:
        steps = scale_steps(key.scale)
    except Exception:
        steps = scale_steps("major")
    offset = (_LETTERS.index(root[0].upper()) - _LETTERS.index(key.tonic[0].upper())) % 7
    expected = (tonic_pitch_class(key.tonic) + steps[offset]) % 12
    diff = (tonic_pitch_class(root) - expected + 6) % 12 - 6
    prefix = "#" * diff if diff > 0 else "b" * -diff
    numeral = roman_numeral(offset + 1, quality, 5, None, 0)
    return prefix + numeral + extension


def _voicing(pcs: list[int]) -> list[int]:
    """Close voicing, root position, root between C3 and B3."""
    out = [48 + pcs[0]]
    for pc in pcs[1:]:
        nxt = out[-1] + 1
        while nxt % 12 != pc:
            nxt += 1
        out.append(nxt)
    return out


def make_chord(start: float, duration: float, root: str, intervals: list[int], name: str,
               key: KeyChange, extension: str = "") -> Chord:
    """A Chord from a spelled root and the semitones above it (0 first)."""
    root_pc = tonic_pitch_class(root)
    third = next((i for i in intervals if i in (3, 4)), None)
    fifth = next((i for i in intervals if i in (6, 7, 8)), None)
    quality = triad_quality(third, fifth)
    pcs = [(root_pc + i) % 12 for i in sorted(set(intervals))]
    pitches = _voicing(pcs)
    triad = [0, third if third is not None else 4, fifth if fifth is not None else 7]
    triad_pcs = [(root_pc + i) % 12 for i in triad]
    letter = _LETTERS.index(root[0].upper())

    def spelled(semis: int, letter_steps: int) -> str:
        return spell(root, letter_steps, semis) if root else _SHARP_NAMES[(root_pc + semis) % 12]
    triad_names = [spelled(0, 0), spelled(triad[1], 2), spelled(triad[2], 4)]
    names_by_pc = dict(zip(triad_pcs, triad_names))
    note_names = [names_by_pc.get(p % 12) or _SHARP_NAMES[p % 12] for p in pitches]
    simple = root + {"m": "m", "dim": "dim", "aug": "aug"}.get(quality, "")
    simple_roman = roman_for(root, quality, key)
    del letter
    return Chord(start=start, duration=duration, pitches=pitches, note_names=note_names, name=name or simple,
                 roman=simple_roman + extension, key=f"{key.tonic} {key.scale}", simple_name=simple,
                 simple_roman=simple_roman, root=root, triad_pcs=triad_pcs, triad_names=triad_names)


def _chord_from_symbol(cs, start: float, duration: float, key: KeyChange) -> Chord | None:
    try:
        root = _name(cs.root().name)
    except Exception:
        return None
    root_pc = tonic_pitch_class(root)
    intervals = sorted({(p.pitchClass - root_pc) % 12 for p in cs.pitches})
    if 0 not in intervals:
        intervals = [0] + intervals
    figure = cs.figure or ""
    name = re.sub(r"^([A-G])-", r"\1b", figure).replace("/B-", "/Bb").replace("/E-", "/Eb")
    name = re.sub(r"/([A-G])-", r"/\1b", name)
    seventh = next((i for i in intervals if i in (10, 11)), None)
    extension = "7" if seventh is not None else ""
    return make_chord(start, duration, root, intervals, name, key, extension)


def _skyline(notes: list[tuple[float, float, int, str]]) -> list[Note]:
    """Top line: at each start keep the highest note, and cut a note short
    when the next one starts."""
    by_start: dict[float, tuple[float, float, int, str]] = {}
    for n in notes:
        if n[0] not in by_start or n[2] > by_start[n[0]][2]:
            by_start[n[0]] = n
    ordered = [by_start[s] for s in sorted(by_start)]
    out = []
    for i, (start, dur, pitch, name) in enumerate(ordered):
        if i + 1 < len(ordered):
            dur = min(dur, ordered[i + 1][0] - start)
        if dur > 1e-6:
            out.append(Note(start=start, duration=dur, pitch=pitch, name=name))
    return out


def _bass_cutoff(melody: list[Note]) -> int | None:
    """MIDI melody tracks sometimes carry a bass line that plays whenever the
    tune rests, so the top line jumps down into it. If the pitches split into
    the tune and a separate low cluster (a gap of a fourth or more, the
    cluster at least an octave under the tune's middle, holding a minority of
    the notes), return the lowest pitch to keep; otherwise None."""
    pitches = sorted(n.pitch for n in melody)
    if len(pitches) < 16:
        return None
    middle = pitches[len(pitches) // 2]
    distinct = sorted(set(pitches))
    cutoff = None
    for low, high in zip(distinct, distinct[1:]):
        if high > middle:
            break
        if high - low >= 5 and low <= middle - 12:
            cutoff = high
    if cutoff is None:
        return None
    below = sum(1 for p in pitches if p < cutoff)
    return cutoff if 4 <= below <= 0.4 * len(pitches) else None


_TRIADS = [(q, ivs) for q, ivs in (("", [0, 4, 7]), ("m", [0, 3, 7]), ("dim", [0, 3, 6]))]


def estimate_chords(notes: list[tuple[float, float, int]], bars: list[tuple[float, float]],
                    key_at) -> list[Chord]:
    """One triad per bar (or per half bar when the halves clearly differ),
    the one whose notes cover the most sounding time, with a small preference
    for chords of the key and for the bass note being the root."""

    def best(start: float, end: float) -> tuple[float, int, str] | None:
        weights = [0.0] * 12
        lowest: dict[float, int] = {}
        for s, d, p in notes:
            overlap = min(s + d, end) - max(s, start)
            if overlap > 1e-6:
                weights[p % 12] += overlap
                if s >= start - 1e-6 and (s not in lowest or p < lowest[s]):
                    lowest[s] = p
        total = sum(weights)
        if total <= 0:
            return None
        bass = lowest[min(lowest)] % 12 if lowest else None
        key = key_at(start)
        try:
            steps = scale_steps(key.scale)
        except Exception:
            steps = scale_steps("major")
        scale_pcs = {(tonic_pitch_class(key.tonic) + s) % 12 for s in steps}
        choice = None
        for root in range(12):
            for quality, ivs in _TRIADS:
                pcs = {(root + i) % 12 for i in ivs}
                score = sum(weights[p] for p in pcs) - 0.6 * sum(weights[p] for p in range(12) if p not in pcs)
                if pcs <= scale_pcs:
                    score += 0.15 * total
                    # the home chord, then IV and V, are the likeliest guesses
                    rel = (root - tonic_pitch_class(key.tonic)) % 12
                    if rel == 0:
                        score += 0.12 * total
                    elif rel in (5, 7) and quality == "":  # IV and V are normally major
                        score += 0.05 * total
                if quality == "dim":
                    score -= 0.1 * total
                if bass == root:
                    score += 0.1 * total
                if choice is None or score > choice[0]:
                    choice = (score, root, quality)
        return choice

    chords: list[Chord] = []
    for start, end in bars:
        whole = best(start, end)
        if whole is None:
            continue
        pieces = [(start, end, whole)]
        if end - start >= 4 - 1e-6:  # long bars may change chord halfway
            mid = start + (end - start) / 2
            a, b = best(start, mid), best(mid, end)
            if a and b and (a[1], a[2]) != (b[1], b[2]) and a[0] + b[0] > whole[0] * 1.25:
                pieces = [(start, mid, a), (mid, end, b)]
        for s, e, (_, root_pc, quality) in pieces:
            key = key_at(s)
            root = _spell_root(root_pc, key)
            ivs = dict(_TRIADS)[quality]
            chord = make_chord(s, e - s, root, ivs, "", key)
            if chords and chords[-1].name == chord.name and abs(chords[-1].start + chords[-1].duration - s) < 1e-6:
                chords[-1].duration += e - s
            else:
                chords.append(chord)
    return chords


def _spell_root(pc: int, key: KeyChange) -> str:
    """Spell a root pitch class the way the key would: as a scale note when it
    is one, otherwise flat in flat keys and sharp in sharp keys."""
    try:
        steps = scale_steps(key.scale)
    except Exception:
        steps = scale_steps("major")
    tonic_pc = tonic_pitch_class(key.tonic)
    for i, s in enumerate(steps):
        if (tonic_pc + s) % 12 == pc:
            return spell(key.tonic, i, s)
    flats = "b" in key.tonic or key.tonic == "F"
    return ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"][pc] if flats else _SHARP_NAMES[pc].replace("Eb", "D#").replace("Ab", "G#").replace("Bb", "A#")


def _respell(melody: list[Note], key_at) -> None:
    """MIDI has no note names. Spell each note from the key: scale notes by
    the scale; others as a raised scale note in sharp keys (E# in B minor) or
    a lowered one in flat keys (Db in F major)."""
    for n in melody:
        key = key_at(n.start)
        try:
            steps = scale_steps(key.scale)
        except Exception:
            steps = scale_steps("major")
        tonic_pc = tonic_pitch_class(key.tonic)
        rel = (n.pitch - tonic_pc) % 12
        if rel in steps:
            n.name = spell(key.tonic, steps.index(rel), rel)
            continue
        flats = "b" in key.tonic or key.tonic == "F" or (key.scale == "minor" and key.tonic in ("D", "G", "C", "F"))
        if flats and (rel + 1) % 12 in steps:
            i = steps.index((rel + 1) % 12)
            n.name = spell(key.tonic, i, rel)
        elif (rel - 1) % 12 in steps:
            i = steps.index((rel - 1) % 12)
            n.name = spell(key.tonic, i, rel)


def _legato(melody: list[Note], gap: float = 0.5) -> None:
    """MIDI holds notes for as long as they sound, so a staccato 8th is a 16th
    and a 16th rest. Stretch a note over a short gap to the next note, which
    reads far better on paper (performance files can't be read without it)."""
    for a, b in zip(melody, melody[1:]):
        space = b.start - (a.start + a.duration)
        if 0 < space <= gap + 1e-6 and space <= a.duration * 2 + 1e-6:
            a.duration = b.start - a.start


_MODES_BY_DEGREE = {0: "major", 2: "dorian", 4: "phrygian", 5: "lydian", 7: "mixolydian", 9: "minor"}


def _key_from_signature(ks, melody: list[Note], analysed):
    """A key from a bare key signature. Tunes nearly always end on their home
    note, so the last melody note picks the tonic and its place in the
    signature's scale picks the mode: D with no sharps or flats is D dorian."""
    from music21 import key as m21key

    major = ks.asKey("major")
    if melody:
        rel = (melody[-1].pitch - major.tonic.pitchClass) % 12
        mode = _MODES_BY_DEGREE.get(rel)
        if mode:
            if mode == "major":
                return major
            tonic = next(p for p in major.pitches if p.pitchClass == melody[-1].pitch % 12)
            return m21key.Key(tonic.name, mode)
    if analysed is not None and analysed.sharps == ks.sharps:
        return ks.asKey(analysed.mode)
    return major


def _is_drums(part) -> bool:
    """Drum tracks (MIDI channel 10) have no melody or harmony to offer."""
    from music21 import instrument
    inst = part.getInstrument(returnDefault=False)
    if inst is not None and (isinstance(inst, instrument.UnpitchedPercussion)
                             or getattr(inst, "midiChannel", None) == 9):
        return True
    notes = list(part.recurse().notes)
    unpitched = sum(1 for n in notes if not getattr(n, "pitches", ()))
    return bool(notes) and unpitched > len(notes) / 2


def melody_program(midi_path, melody: list[tuple[float, float, int, str]]) -> int | None:
    """The General MIDI program the melody plays on in the original file.

    music21's instrument objects are partly guessed from track names, so the
    file is read again with mido: each note is tagged with its channel's
    program at that moment, and the (channel, program) whose note onsets and
    pitches match the most melody notes wins. None when nothing matches well
    (fewer than a third of the melody's notes)."""
    import mido

    try:
        mid = mido.MidiFile(str(midi_path))
    except Exception:  # an unreadable file just keeps the piano default
        return None
    grid = 4  # compare onsets on a sixteenth-note grid
    played: dict[tuple[int, int], set[tuple[int, int]]] = {}
    programs: dict[int, int] = {}
    tick = 0
    for msg in mido.merge_tracks(mid.tracks):  # program changes apply to a channel across all tracks
        tick += msg.time
        if msg.type == "program_change":
            programs[msg.channel] = msg.program
        elif msg.type == "note_on" and msg.velocity > 0 and msg.channel != 9:
            onset = round(tick / mid.ticks_per_beat * grid)
            played.setdefault((msg.channel, programs.get(msg.channel, 0)), set()).add((onset, msg.note))
    wanted = {(round(start * grid), pitch) for start, _, pitch, _ in melody}
    if not wanted or not played:
        return None

    def hits(notes: set[tuple[int, int]]) -> int:
        return sum(1 for onset, pitch in wanted
                   if any((onset + d, pitch) in notes for d in (-1, 0, 1)))

    (_, program), notes = max(played.items(), key=lambda kv: hits(kv[1]))
    return program if hits(notes) * 3 >= len(wanted) else None


def score_to_song(score, title: str, artist: str, from_midi: bool = False, midi_path=None) -> Song:
    """``midi_path``: the MIDI file ``score`` was read from, if any; its melody
    instrument is kept and the file is copied out beside the MIDI output."""
    from music21 import harmony, key as m21key, meter, tempo

    try:
        score = score.expandRepeats()
    except Exception:
        pass
    parts = [p for p in score.parts if not _is_drums(p)] or list(score.parts) or [score]

    def has_symbols(p) -> bool:
        return any(True for _ in p.recurse().getElementsByClass(harmony.ChordSymbol))

    def mean_pitch(p) -> float:
        ps = [max(x.midi for x in n.pitches) for n in p.recurse().notes
              if not isinstance(n, harmony.ChordSymbol) and getattr(n, "pitches", ())]
        return sum(ps) / len(ps) if ps else -1
    def named_melody(p) -> bool:  # band MIDI files often label the tune's track
        name = " ".join(filter(None, [p.partName or "", getattr(p.getInstrument(returnDefault=False), "partName", "") or ""]))
        return bool(re.search(r"vocal|voice|melody|lead|sing|vox", name, re.I)) and mean_pitch(p) > 0
    melody_part = (next((p for p in parts if has_symbols(p)), None)
                   or next((p for p in parts if named_melody(p)), None)
                   or max(parts, key=mean_pitch))

    # a pickup bar: shift everything so the first full bar starts on a bar line
    shift = 0.0
    measures = list(melody_part.getElementsByClass("Measure"))
    first_ts = melody_part.recurse().getElementsByClass(meter.TimeSignature).first()
    bar_len = first_ts.barDuration.quarterLength if first_ts else 4.0
    if measures and measures[0].duration.quarterLength < bar_len - 1e-6:
        shift = bar_len - measures[0].duration.quarterLength

    flat = melody_part.flatten()
    raw = []
    for n in flat.notes:
        if isinstance(n, harmony.ChordSymbol) or not getattr(n, "pitches", ()):
            continue
        p = n.pitch if n.isNote else max(n.pitches, key=lambda x: x.midi)
        if n.duration.quarterLength <= 0:
            continue  # grace notes
        raw.append((float(n.offset) + shift, float(n.duration.quarterLength), p.midi, _name(p.name)))
    melody = _skyline(raw)
    if from_midi and (cutoff := _bass_cutoff(melody)) is not None:
        melody = _skyline([n for n in raw if n[2] >= cutoff])  # leave out the bass line

    song = Song(title=title, artist=artist)
    if midi_path is not None:
        song.source_midi = str(midi_path)
        song.melody_program = melody_program(midi_path, [(start - shift, d, pitch, name)
                                                         for start, d, pitch, name in raw])
    for ts in flat.getElementsByClass(meter.TimeSignature):
        beat = float(ts.offset) + (shift if ts.offset > 0 else 0)
        if not song.time_signatures or (song.time_signatures[-1].numerator, song.time_signatures[-1].denominator) != (ts.numerator, ts.denominator):
            song.time_signatures.append(TimeSignature(beat, ts.numerator, ts.denominator))
    if not song.time_signatures:
        song.time_signatures.append(TimeSignature(0, 4, 4))
    song.time_signatures[0].beat = 0

    marks = list(score.flatten().getElementsByClass(tempo.MetronomeMark))
    bpm = marks[0].getQuarterBPM() if marks and marks[0].number else DEFAULT_BPM
    song.tempos.append(TempoChange(0, float(bpm or DEFAULT_BPM)))

    # keys: explicit Key objects, else key signatures read with the mode the
    # notes suggest
    keys = list(flat.getElementsByClass(m21key.Key))
    if keys:
        if len(keys) == 1 and melody and keys[0].mode == "major" \
                and melody[-1].pitch % 12 != keys[0].tonic.pitchClass:
            # a stated key the tune doesn't end in (lead sheets often say
            # "major" for minor or modal tunes): go by where it ends
            keys = [_key_from_signature(m21key.KeySignature(keys[0].sharps), melody, None)]
        for k in keys:
            beat = float(k.offset) + (shift if k.offset > 0 else 0)
            song.keys.append(_key_change(beat, k))
    else:
        sigs = list(flat.getElementsByClass(m21key.KeySignature))
        try:
            analysed = score.analyze("key")
        except Exception:
            analysed = None
        for ks in sigs or [None]:
            beat = float(ks.offset) + (shift if ks.offset > 0 else 0) if ks is not None else 0.0
            if ks is None:
                k = analysed or m21key.Key("C")
            else:
                k = _key_from_signature(ks, melody, analysed)
            song.keys.append(_key_change(beat, k))
    if song.keys:
        song.keys[0].beat = 0
        deduped = [song.keys[0]]
        for k in song.keys[1:]:
            if (k.tonic, k.scale) != (deduped[-1].tonic, deduped[-1].scale):
                deduped.append(k)
        song.keys = deduped
    else:
        song.keys.append(KeyChange(0, "C", "major"))

    if from_midi:
        _legato(melody)
        song.melody = melody
        _respell(melody, song.key_at)
    song.melody = melody
    symbols = [cs for cs in melody_part.flatten().getElementsByClass(harmony.ChordSymbol)]
    end = song.end
    if symbols:
        starts = [float(cs.offset) + shift for cs in symbols]
        for i, cs in enumerate(symbols):
            stop = starts[i + 1] if i + 1 < len(symbols) else max(end, starts[i] + 1)
            if stop - starts[i] <= 1e-6:
                continue
            ch = _chord_from_symbol(cs, starts[i], stop - starts[i], song.key_at(starts[i]))
            if not ch:
                continue
            last = song.chords[-1] if song.chords else None
            if last and last.name == ch.name and abs(last.start + last.duration - ch.start) < 1e-6:
                last.duration += ch.duration  # the same chord written again in the next bar
            else:
                song.chords.append(ch)
    else:
        all_notes = []
        for p in parts:
            for n in p.flatten().notes:
                if isinstance(n, harmony.ChordSymbol) or n.duration.quarterLength <= 0 \
                        or not getattr(n, "pitches", ()):
                    continue
                for pitch in (n.pitches if not n.isNote else [n.pitch]):
                    all_notes.append((float(n.offset) + shift, float(n.duration.quarterLength), pitch.midi))
        bars = song.bar_starts()
        spans = list(zip(bars, bars[1:] + [song.end]))
        song.chords = estimate_chords(all_notes, spans, song.key_at)
        song.chords_estimated = True
    return song


SCORE_SUFFIXES = (".mid", ".midi", ".abc", ".xml", ".musicxml", ".mxl", ".krn")


def load_score_file(path, name: str | None = None, title: str | None = None, artist: str | None = None) -> Song:
    """A Song from a MIDI file on disk (or MusicXML, ABC, Humdrum). The title
    and artist come from the file when it names them, else from ``name`` (the
    file's name), else "Unknown"; ``title``/``artist`` override both."""
    from pathlib import PurePath

    from music21 import converter

    from just_fantastic import JustFantasticError

    name = name or PurePath(str(path)).name
    stem, suffix = PurePath(name).stem, PurePath(name).suffix.lower()
    try:
        score = converter.parse(str(path))
    except Exception as exc:  # music21 raises many kinds of parse errors
        raise JustFantasticError(f"could not read {name}: {exc}") from exc
    if hasattr(score, "scores"):
        score = score.scores[0]
    md = score.metadata
    title = title or (md.title if md and md.title else "") or stem.replace("_", " ").replace("-", " ").title()
    artist = artist or (md.composer if md and md.composer else "") or "Unknown"
    is_midi = suffix in (".mid", ".midi")
    return score_to_song(score, title, artist, from_midi=is_midi, midi_path=path if is_midi else None)
