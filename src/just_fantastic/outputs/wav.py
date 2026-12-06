# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""WAV audio output: render the MIDI file through FluidSynth.

FluidSynth needs a General MIDI soundfont (.sf2/.sf3). We look for one in
the usual places, including the one that ships with MuseScore.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from just_fantastic import JustFantasticError
from just_fantastic.model import Song
from just_fantastic.outputs.midi import write_midi

SAMPLE_RATE = 44100

_SOUNDFONT_CANDIDATES = [
    "~/soundfonts/GeneralUser-GS.sf2",  # user_scripts/install_soundfont.sh puts it here
    "~/.fluidsynth/default_sound_font.sf2",
    "/opt/homebrew/share/soundfonts/default.sf2",
    "/usr/local/share/soundfonts/default.sf2",
    "/usr/share/sounds/sf2/FluidR3_GM.sf2",
    "/usr/share/soundfonts/FluidR3_GM.sf2",
    "/usr/share/sounds/sf2/default-GM.sf2",
    "/Applications/MuseScore 4.app/Contents/Resources/sound/MS Basic.sf3",
    "/Applications/MuseScore 3.app/Contents/Resources/sound/MuseScore_General.sf3",
]


def find_fluidsynth() -> str | None:
    return os.environ.get("FLUIDSYNTH_PATH") or shutil.which("fluidsynth")


def find_soundfont(explicit: str | None = None) -> str | None:
    if explicit:
        return str(Path(explicit).expanduser())
    env = os.environ.get("JUST_FANTASTIC_SOUNDFONT")
    if env:
        return str(Path(env).expanduser())
    for candidate in _SOUNDFONT_CANDIDATES:
        p = Path(candidate).expanduser()
        if p.is_file():
            return str(p)
    return None


def missing_requirement(soundfont: str | None = None) -> str | None:
    """Why WAV output can't run here, or None if it can."""
    if not find_fluidsynth():
        return "WAV output needs FluidSynth: install it with 'brew install fluid-synth'"
    if not find_soundfont(soundfont):
        return ("WAV output needs a General MIDI soundfont (.sf2/.sf3): pass --soundfont=FILE, "
                "set JUST_FANTASTIC_SOUNDFONT, or run user_scripts/install_soundfont.sh")
    return None


def write_wav(song: Song, path: str | os.PathLike, soundfont: str | None = None) -> None:
    with tempfile.TemporaryDirectory(prefix="just_fantastic_") as tmp:
        midi = Path(tmp) / "song.mid"
        write_midi(song, str(midi))
        render_midi(midi, path, soundfont)


def render_midi(midi: str | os.PathLike, path: str | os.PathLike, soundfont: str | None = None) -> None:
    """Render a MIDI file to a WAV with FluidSynth."""
    problem = missing_requirement(soundfont)
    if problem:
        raise JustFantasticError(problem)
    sf = find_soundfont(soundfont)
    if not Path(sf).is_file():
        raise JustFantasticError(f"soundfont not found: {sf}")
    cmd = [find_fluidsynth(), "-ni", "-q", "-g", "1.5", "-r", str(SAMPLE_RATE),
           "-F", str(path), sf, str(midi)]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise JustFantasticError(f"could not run FluidSynth: {exc}") from exc
    if result.returncode != 0 or not Path(path).is_file():
        detail = (result.stderr or result.stdout).strip().splitlines()[-5:]
        raise JustFantasticError("FluidSynth failed to write the WAV: " + " | ".join(detail))
