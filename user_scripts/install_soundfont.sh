#!/bin/sh
# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later
# Download the free GeneralUser GS SoundFont (by S. Christian Collins, about 32 MB), the set of
# sounds just_fantastic plays its examples with (piano, organ, guitar and the rest of General MIDI):
#
#     sh user_scripts/install_soundfont.sh
#
# just_fantastic itself never downloads anything; this is a setup step you run yourself. It puts the
# SoundFont in ~/soundfonts (SOUNDFONT_DIR puts it elsewhere; then tell just_fantastic with
# --soundfont or JUST_FANTASTIC_SOUNDFONT). If it is already there, nothing happens. It is plain sh
# and needs only curl.

set -eu

SOUNDFONT_URL='https://github.com/mrbumpy409/GeneralUser-GS/raw/main/GeneralUser-GS.sf2'
SOUNDFONT_DIR="${SOUNDFONT_DIR:-$HOME/soundfonts}"
SOUNDFONT="$SOUNDFONT_DIR/GeneralUser-GS.sf2"

if [ -s "$SOUNDFONT" ]; then
    echo "The SoundFont is already in place: $SOUNDFONT"
    exit 0
fi
echo "Downloading the GeneralUser GS SoundFont into $SOUNDFONT_DIR"
mkdir -p "$SOUNDFONT_DIR"
curl --fail --location --progress-bar --output "$SOUNDFONT.part" "$SOUNDFONT_URL"
mv "$SOUNDFONT.part" "$SOUNDFONT"
echo "Done: $SOUNDFONT"
