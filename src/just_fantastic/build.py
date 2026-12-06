# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Turning a Song into its files: the MIDI and WAV, the learn packet and
other PDFs, and sheet music, in <output directory>/<artist>/<song>/. Shared by
just_fantastic's own command line (songs from MIDI files and URLs) and by any
program built on it.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from just_fantastic import JustFantasticError
from just_fantastic.model import Song

PROG = {"name": "just_fantastic"}  # how messages name the program; set by programs built on this

SHEET_MUSIC_ENGINES = ["music21"]


@dataclass
class Output:
    flag: str  # command line flag, e.g. "--output-midi"
    suffix: str  # appended to "<band>__<song>", e.g. ".midi"
    help: str
    # (song, path, args) -> None; imported lazily so e.g. MIDI-only runs don't load music21
    write: Callable[[Song, Path, argparse.Namespace], None]
    # (args) -> reason this output can't run on this machine, or None
    missing: Callable[[argparse.Namespace], str | None] = lambda args: None
    aliases: tuple[str, ...] = ()  # older flag names that still work
    # (song) -> whether this song has anything to write here (e.g. no original MIDI)
    applies: Callable[[Song], bool] = lambda song: True

    @property
    def folder(self) -> str:
        """The subfolder of the song's folder this output goes in."""
        if self.suffix in (".midi", ".wav", "_orig.mid"):
            return "sound"
        if self.suffix.startswith(("__sheet", "__lead")):
            return "sheet"
        return "packet"

    @property
    def dest(self) -> str:
        return self.flag.lstrip("-").replace("-", "_")


def _midi(song, path, args):
    from just_fantastic.outputs.midi import write_midi
    write_midi(song, str(path))


def _orig_midi(song, path, args):
    from just_fantastic.outputs.midi import copy_original_midi
    copy_original_midi(song, path)


def _chord_chart(song, path, args):
    from just_fantastic.outputs.chord_chart import write_chord_chart
    write_chord_chart(song, path)


def _sheet(song, path, args):
    from just_fantastic.outputs.sheet_music import write_sheet_music
    write_sheet_music(song, path, engine=args.sheet_music_engine)


def _lead(song, path, args):
    from just_fantastic.outputs.sheet_music import write_lead_sheet
    write_lead_sheet(song, path, engine=args.sheet_music_engine)


def _lead_transposed(song, path, args):
    from just_fantastic.outputs.sheet_music import write_lead_sheet
    from just_fantastic.transpose import transpose_to
    write_lead_sheet(transpose_to(song, args.transpose_key), path, engine=args.sheet_music_engine)


def _roll(song, path, args):
    from just_fantastic.outputs.piano_roll import write_piano_roll
    write_piano_roll(song, path, style=args.piano_roll_style, note_labels=args.note_labels)


def _learn(song, path, args):
    from just_fantastic.outputs.piano_roll import write_piano_roll
    write_piano_roll(song, path, style=args.piano_roll_style, note_labels=args.note_labels, key_guide=True)


def _learn_simple(song, path, args):
    from just_fantastic.outputs.piano_roll import write_piano_roll
    write_piano_roll(song, path, style=args.piano_roll_style, note_labels=args.note_labels, key_guide=True,
                     simple=True)


def _sheet_simple(song, path, args):
    from just_fantastic.arrange import simplified
    from just_fantastic.outputs.sheet_music import write_sheet_music
    write_sheet_music(simplified(song), path, engine=args.sheet_music_engine)


def _key_guide(song, path, args):
    from just_fantastic.outputs.key_guide import write_key_guide
    write_key_guide(song, path)


def _wav(song, path, args):
    from just_fantastic.outputs.wav import write_wav
    write_wav(song, path, soundfont=args.soundfont)


SHEET_MUSIC_FLAGS = ("--output-sheet-music", "--output-lead-sheet", "--output-lead-sheet-transposed",
                     "--output-sheet-music-simple")


def _needs_musescore(args):
    from just_fantastic.outputs.sheet_music import find_musescore
    if find_musescore():
        return None
    return "sheet music needs MuseScore: install it with 'brew install --cask musescore'"


def _needs_fluidsynth(args):
    from just_fantastic.outputs.wav import missing_requirement
    return missing_requirement(args.soundfont)


OUTPUTS = [
    Output("--output-midi", ".midi", "MIDI file: chords on track 1, melody on track 2", _midi),
    Output("--output-original-midi", "_orig.mid", "the source MIDI file, unchanged (MIDI sources only)",
           _orig_midi, applies=lambda song: bool(song.source_midi) and Path(song.source_midi).is_file()),
    Output("--output-wav", ".wav", "audio, rendered from the MIDI by FluidSynth", _wav, _needs_fluidsynth),
    Output("--output-sheet-music", "__sheet.pdf", "sheet music: melody + chord voicings staff",
           _sheet, _needs_musescore),
    Output("--output-lead-sheet", "__lead.pdf", "lead sheet (fake book style): melody + chord names",
           _lead, _needs_musescore, aliases=("--output-fake-book",)),
    Output("--output-lead-sheet-transposed", "__lead_{key}.pdf",
           "the lead sheet transposed so the main key is --transpose-to (default C)",
           _lead_transposed, _needs_musescore,
           aliases=("--output-fake-book-transposed", "--output-fake-book-c", "--output-lead-sheet-c")),
    Output("--output-chord-chart", "__chords.pdf", "each chord drawn on a piano keyboard", _chord_chart),
    Output("--output-piano-roll", "__roll.pdf",
           "melody as a piano roll with counting and chord names, then the chord chart", _roll),
    Output("--output-key-guide", "__key.pdf",
           "every chord in the order it's played, with the scale shown wherever a key begins", _key_guide),
    Output("--output-learn", "__learn.pdf",
           "everything for learning in one PDF: piano roll, chord chart and chord order", _learn),
    Output("--output-learn-simple", "__learn_simple.pdf",
           "the learn PDF for beginners: plain voice-led triads, an easy left hand, and each page's "
           "chord changes along its bottom", _learn_simple),
    Output("--output-sheet-music-simple", "__sheet_simple.pdf",
           "easy piano sheet music: melody and root-and-fifth left hand, letter names in the notes",
           _sheet_simple, _needs_musescore),
]


def env_flag(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() not in ("", "0", "no", "false")


def add_output_arguments(p: argparse.ArgumentParser) -> None:
    """The output choices and options, for any command that builds songs."""
    p.add_argument("--output-directory", default=".",
                   help="where output files go (default: current directory; created if missing)")
    out = p.add_argument_group("outputs (choose at least one; files are named <band>__<song><suffix>)")
    out.add_argument("--output-all", action="store_true",
                     help="every output below; ones whose tools aren't installed are skipped with a warning")
    for o in OUTPUTS:
        out.add_argument(o.flag, *o.aliases, dest=o.dest, action="store_true", help=f"{o.help} ({o.suffix})")

    easy = p.add_argument_group("making it easier to play")
    easy.add_argument("--simplify-chords", action="store_true",
                      help="play every chord as a plain triad (matching its simple name), in the inversion "
                           "closest to the previous chord so your hand barely moves")
    easy.add_argument("--simplify-arrangement", action="store_true",
                      help="easy piano: right hand melody, left hand just the chord's root and fifth; "
                           "sheet music gets letter names inside the notes")
    easy.add_argument("--easy-key", action="store_true", default=env_flag("EASY_KEY"),
                      help="move the whole song to the key with the fewest black keys before making anything "
                           "(every output); EASY_KEY=1 in the environment does the same")
    easy.add_argument("--transpose-to", default="C", metavar="KEY",
                      help="key for --output-lead-sheet-transposed, e.g. C, G, Bb, or 'easy' for the key "
                           "with the fewest black keys (default: C)")
    easy.add_argument("--piano-roll-style", choices=["scale", "chromatic"], default="scale",
                      help="scale: one row per note of the key, out-of-key notes marked with a sharp/flat "
                           "(default); chromatic: one row per piano key")
    easy.add_argument("--note-labels", choices=["letters", "degrees", "solfege"], default="letters",
                      help="what's written on piano-roll notes: C D E (default), 1 2 3, or do re mi")

    p.add_argument("--gutter", choices=["top", "bottom", "left", "right", "none"],
                   default=(os.environ.get("GUTTER") or "top").strip().lower(),
                   help="the page edge left free for a binder's holes (default: top); GUTTER=left etc. "
                        "in the environment does the same")
    p.add_argument("--black-and-white", action="store_true", default=env_flag("BLACK_AND_WHITE"),
                   help="draw the PDFs in grays for black-and-white printers (the default is color); "
                        "BLACK_AND_WHITE=1 in the environment does the same")
    p.add_argument("--disable-sheet-music", action="store_true", default=env_flag("NO_SHEET_MUSIC"),
                   help="skip the MuseScore outputs (sheet music and lead sheets), even with --output-all; "
                        "setting NO_SHEET_MUSIC=1 in the environment does the same")
    p.add_argument("--no-artist-folder", action="store_true", default=env_flag("NO_ARTIST_FOLDER"),
                   help="put each song's folder straight in the output directory, without the band or "
                        "composer folder above it; NO_ARTIST_FOLDER=1 does the same")
    p.add_argument("--sheet-music", action="store_true", default=env_flag("SHEET"),
                   help="include the sheet music and lead sheets in --output-all (they are left out by "
                        "default, since MuseScore is slow); SHEET=1 does the same")
    p.add_argument("--no-wav", action="store_true",
                   default=os.environ.get("WAV", "").strip().lower() in ("0", "no", "false", "off"),
                   help="leave the WAV out of --output-all (it is made by default); WAV=0 does the same")
    p.add_argument("--rebuild-sheets", action="store_true", default=env_flag("REBUILD_SHEETS"),
                   help="make the sheet music and lead sheets again even if the song's sheet/ folder already "
                        "has them (they are kept by default, to save time); REBUILD_SHEETS=1 does the same")
    p.add_argument("--rebuild-sound", action="store_true", default=env_flag("REBUILD_SOUND"),
                   help="make the MIDI and WAV again even if the song's sound/ folder already has them "
                        "(they are kept by default; PDFs are always remade); REBUILD_SOUND=1 does the same")
    p.add_argument("--sheet-music-engine", choices=SHEET_MUSIC_ENGINES, default="music21",
                   help="how sheet music is produced (default: music21, rendered by MuseScore)")
    p.add_argument("--soundfont", help="General MIDI soundfont for --output-wav (default: found automatically)")


def select_outputs(args: argparse.Namespace, parser: argparse.ArgumentParser) -> list[Output]:
    """The outputs to make: those asked for, less what this machine can't make
    (skipped with a warning under --output-all; an error when asked for by name)."""
    wanted = [o for o in OUTPUTS if args.output_all or getattr(args, o.dest)]
    if not wanted:
        parser.error("choose at least one output, e.g. --output-midi, or --output-all for everything")

    if args.disable_sheet_music:
        wanted = [o for o in wanted if o.flag not in SHEET_MUSIC_FLAGS]
    # --output-all leaves out sheet music unless asked for (SHEET=1), and the WAV with WAV=0;
    # an output named on its own is always made
    if not args.sheet_music:
        wanted = [o for o in wanted if o.flag not in SHEET_MUSIC_FLAGS or getattr(args, o.dest)]
    if args.no_wav:
        wanted = [o for o in wanted if o.flag != "--output-wav" or getattr(args, o.dest)]

    # Explicitly requested outputs must be able to run; --output-all skips what can't.
    selected = []
    for o in wanted:
        problem = o.missing(args)
        if problem and not getattr(args, o.dest):
            print(f"{PROG['name']}: skipping {o.flag}: {problem}", file=sys.stderr)
            continue
        if problem:
            raise JustFantasticError(problem)
        selected.append(o)

    return selected


def _name_part(text: str) -> str:
    import unicodedata
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()  # è -> e
    text = text.lower().replace("'", "").replace("\u2019", "")
    return re.sub(r"[^a-z0-9]+", "_", text).strip("_") or "unknown"


def song_directory(base: Path, song: Song, artist_folder: bool = True) -> Path:
    """Outputs go in <output directory>/<band>/<song>/, e.g. output/joe_smith/my_song/,
    or straight in <output directory>/<song>/ without ``artist_folder`` (for
    carols and such, whose "artist" is often just "English Carol").
    Simplified versions are kept apart as if a different song: output/joe_smith/simple__my_song/."""
    folder = _name_part(song.title)
    if getattr(song, "easy_key", False):
        folder = f"easy_key__{folder}"
    if song.simplified_chords or song.arrangement == "easy":
        folder = f"simple__{folder}"
    return (base / _name_part(song.artist) / folder) if artist_folder else (base / folder)


def output_stem(song: Song) -> str:
    """'Jump' -> 'jump', plus '__chorus' for --part=chorus. The band and
    simplified-or-not are in the folder names (see song_directory)."""
    stem = _name_part(song.title)
    if song.part != "all":
        stem += f"__{_name_part(song.part)}"
    return stem


def output_name(song: Song, suffix: str) -> str:
    """The file name for one output, e.g. jump__learn.pdf or jump.midi."""
    return output_stem(song) + suffix


def _resolve_key(text: str, song: Song) -> str:
    from just_fantastic.theory import tonic_pitch_class
    from just_fantastic.transpose import easiest_key

    if text.strip().lower() == "easy":
        return easiest_key(song)
    key = text.strip()
    key = key[:1].upper() + key[1:]
    tonic_pitch_class(key)  # raises a clear error for nonsense like "H"
    return key


def build_song(song: Song, args: argparse.Namespace, selected: list[Output]) -> list[Path]:
    """Write ``selected`` outputs for ``song`` into its folder under
    --output-directory; returns the files written."""
    if not song.melody and not song.chords:
        raise JustFantasticError("no chords or melody found")
    print(f"processing {song.title}" + (f" ({song.artist})" if song.artist else ""), flush=True)
    from just_fantastic.outputs.palette import use_black_and_white
    from just_fantastic.outputs.pdf import set_gutter
    use_black_and_white(args.black_and_white)  # set every run, on or off
    set_gutter(args.gutter)
    if args.easy_key:
        from just_fantastic.transpose import easiest_key, transpose_to
        song = transpose_to(song, easiest_key(song))
        song.easy_key = True
    if args.simplify_chords:
        from just_fantastic.arrange import simplify_chords
        song = simplify_chords(song)
    if args.simplify_arrangement:
        from just_fantastic.arrange import simplify_arrangement
        song = simplify_arrangement(song)
    args.transpose_key = _resolve_key(args.transpose_to, song)

    out_dir = song_directory(Path(args.output_directory).expanduser(), song, artist_folder=not args.no_artist_folder)
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise JustFantasticError(f"could not create {out_dir}: {exc}") from exc
    from just_fantastic.outputs.sheet_music import SheetMusicError, batch_rendering

    written, rendered_later = [], []
    # sheet music PDFs are queued and rendered by one MuseScore run at the end;
    # if they fail, the error is logged and the song's other outputs still made
    try:
        with batch_rendering():
            for o in selected:
                if not o.applies(song):
                    continue
                path = out_dir / o.folder / output_name(song, o.suffix.format(key=args.transpose_key))
                # MIDI, WAV and sheet music are slow to make and rarely change:
                # keep them if already there (the packet/ PDFs are always remade)
                keep = {"sound": (args.rebuild_sound, "--rebuild-sound or REBUILD_SOUND=1"),
                        "sheet": (args.rebuild_sheets, "--rebuild-sheets or REBUILD_SHEETS=1")}
                if o.folder in keep and path.is_file() and not keep[o.folder][0]:
                    print(f"kept {path.resolve()} (already made; {keep[o.folder][1]} remakes it)", flush=True)
                    continue
                try:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    o.write(song, path, args)
                except OSError as exc:
                    raise JustFantasticError(f"could not write {path}: {exc}") from exc
                except Exception as exc:  # building a score can fail in many ways
                    if o.flag not in SHEET_MUSIC_FLAGS:
                        raise
                    log_error(song, path, exc)
                    continue
                written.append(path.resolve())
                if o.flag in SHEET_MUSIC_FLAGS:
                    rendered_later.append(path.resolve())
                else:
                    print(f"wrote {path.resolve()}", flush=True)
    except SheetMusicError as exc:
        log_error(song, out_dir / "sheet", exc)
        failed = [p for p in rendered_later if not p.is_file()]
        written = [p for p in written if p not in failed]
        rendered_later = [p for p in rendered_later if p not in failed]
    for path in rendered_later:
        print(f"wrote {path}", flush=True)
    write_play_script(out_dir, output_stem(song))
    # the song itself, so songbooks can be made from this folder later
    import json
    from just_fantastic.model import song_to_dict
    (out_dir / f"{output_stem(song)}.song.json").write_text(json.dumps(song_to_dict(song)))
    return written


def write_play_script(out_dir: Path, stem: str) -> None:
    """play.sh beside the song's folders, when it has a WAV: `sh play.sh`
    plays it (macOS afplay), for a quick listen from the command line."""
    wav = out_dir / "sound" / f"{stem}.wav"
    if not wav.is_file():
        return
    script = out_dir / "play.sh"
    script.write_text(f'#!/bin/sh\n# play this song\'s audio: sh play.sh\ncd "$(dirname "$0")" && '
                      f'afplay "sound/{stem}.wav"\n', encoding="utf-8")
    script.chmod(0o755)


def errors_file() -> Path:
    """Where failed songs and sheet music failures are logged: $JUST_FANTASTIC_ERRORS,
    or output/errors.txt (beside the outputs, from the project folder)."""
    return Path(os.environ.get("JUST_FANTASTIC_ERRORS") or "output/errors.txt").expanduser()


def log_error(song: Song, where: Path, exc: Exception) -> None:
    """Note a failed output in the errors file and say so, without stopping."""
    import datetime
    message = " ".join(str(exc).split()) or type(exc).__name__
    line = (f"{datetime.datetime.now():%Y-%m-%d %H:%M}  {song.title} ({song.artist})  "
            f"{Path(where).resolve()}: {message}\n")
    try:
        errors_file().parent.mkdir(parents=True, exist_ok=True)
        with errors_file().open("a", encoding="utf-8") as fh:
            fh.write(line)
    except OSError:
        pass
    print(f"{PROG['name']}: sheet music failed for {song.title}, logged to {errors_file()}: {message[:200]}",
          file=sys.stderr, flush=True)


