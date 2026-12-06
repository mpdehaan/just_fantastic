# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

from just_fantastic import cli
from just_fantastic.importer import load_score_file


def test_a_midi_file_becomes_a_song(tune_mid):
    song = load_score_file(tune_mid)
    assert song.title == "Little Tune"  # from the file's name
    assert len(song.melody) >= 16
    assert song.melody[0].pitch == 72
    assert song.chords and song.chords[0].name.startswith("C")


def test_the_command_line_builds_the_learning_material(tune_mid, tmp_path):
    out = tmp_path / "out"
    written = cli.run([str(tune_mid), "--output-directory", str(out), "--output-all", "--no-wav",
                       "--title", "Little Tune", "--artist", "Me"])
    names = {p.name for p in written}
    assert {"little_tune.midi", "little_tune__learn.pdf", "little_tune__learn_simple.pdf",
            "little_tune__chords.pdf", "little_tune__key.pdf", "little_tune__roll.pdf",
            "little_tune_orig.mid"} <= names
    assert (out / "me" / "little_tune" / "little_tune.song.json").is_file()


def test_errors_are_reported_plainly(tmp_path, capsys):
    assert cli.main([str(tmp_path / "missing.mid"), "--output-midi"]) == 1
    assert "no such file" in capsys.readouterr().err
    (tmp_path / "notes.txt").write_text("hello")
    assert cli.main([str(tmp_path / "notes.txt"), "--output-midi"]) == 1
