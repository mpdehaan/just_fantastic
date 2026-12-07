# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Regenerate the documentation's screenshots.

    python3 docs/screenshots.py          (from just_fantastic/, with just_fantastic installed)

Starts `just_fantastic serve` on a spare port with a fresh library (so it holds
just the example song), photographs each page with headless Chrome at a fixed
window size, renders the example song's printed PDFs to PNG with pdftoppm,
and stops the server. The images go in docs/public/screenshots/.

Needs Google Chrome (CHROME=/path/to/chrome to use another) and poppler's
pdftoppm. The app's pages must be built first (web/: npm run build).
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "public" / "screenshots"
PORT = int(os.environ.get("DOCS_PORT", "8795"))
BASE = f"http://127.0.0.1:{PORT}"
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
SONG = "traditional/what_shall_we_do_with_the_drunken_sailor"

# (file name, page address, window size); ?light= shows those keys and notes glowing
SHOTS = [
    ("app", "/scales/major?light=" + urllib.parse.quote("scale:C major~60,64,67"), (1440, 900)),
    ("scales", "/scales/minor?light=" + urllib.parse.quote("scale:C minor~60,63,67"), (1440, 900)),
    ("chords", "/chords?light=" + urllib.parse.quote("chord:C major:Dm~62,65,69"), (1440, 900)),
    ("circle", "/circle", (1440, 900)),
    ("circle-progressions", "/circle/progressions", (1440, 900)),
    ("circle-scales", "/circle-scales/G", (1440, 900)),
    ("accompaniment", "/accompaniment?chord=C", (1440, 900)),
    ("accompaniment-style", "/accompaniment/basics/stride?chord=C&light="
     + urllib.parse.quote("acc:basics:stride~36,48~n0-36,n0-48"), (1440, 1000)),
    ("library", "/library/traditional", (1440, 760)),
    ("library-import", "/library/traditional?import=1", (1440, 760)),
    ("library-import-urls", "/library/traditional?import=url&addresses=" + urllib.parse.quote(
        "https://example.com/songs/spanish-ladies.mid|https://example.com/songs/haul-away-joe.mid|https://example.com/about"),
     (1440, 760)),
    ("library-delete", f"/library/traditional?delete={urllib.parse.quote(SONG)}", (1440, 760)),
    ("library-search", "/library?q=sailor", (1440, 600)),
    ("sounds", "/chords?sounds=1", (1440, 900)),
    ("song", f"/library/{SONG}?view=song&light=" + urllib.parse.quote(f"song:{SONG}~69,62,65~m0,c0"), (1440, 1000)),
    ("song-sections", f"/library/{SONG}?view=pages&page=0", (1440, 1080)),
    ("song-chart", f"/library/{SONG}?view=chart", (1440, 640)),
    ("song-changes", f"/library/{SONG}?view=changes", (1440, 760)),
    ("song-sequence", f"/library/{SONG}?view=sequence", (1440, 600)),
    ("song-accompany", f"/library/{SONG}?view=song&accompany=basics:alberti-bass", (1440, 900)),
    ("accompaniment-chord", "/accompaniment/basics/alberti-bass?chord=Dm&chords=1", (1440, 1000)),
    ("songwriting", "/songwriting", (1440, 1200)),
    ("songwriting-shape", "/songwriting/verse-prechorus-chorus-bridge?light=" + urllib.parse.quote(
        "sw:song~65~m76,c17"), (1440, 1000)),
    ("songwriting-motif", "/songwriting/lab-motif?plan=sentence&key=C", (1440, 1500)),
    ("songwriting-workshop", "/songwriting/chorus-workshop?key=C", (1440, 1400)),
    ("drumming", "/drumming", (1440, 1300)),
    ("drumming-behind", "/drumming/behind-the-beat?example=2&light=" + urllib.parse.quote(
        "drum:behind-the-beat:2~38~r38s4,r38s12"), (1440, 1300)),
    ("drumming-groove", "/drumming/half-time?layer=1", (1440, 1000)),
    ("drumming-song", "/drumming/through-a-song?section=4", (1440, 1100)),
    ("drumming-workshop", "/drumming/workshop?load=sixteenth-hats", (1440, 1100)),
    ("drum-styles", "/drum-styles", (1440, 1000)),
    ("drum-styles-sheet", "/drum-styles/rock", (1440, 1100)),
    ("drum-styles-groove", "/drum-styles/rock/laid-back", (1440, 900)),
    ("arrangement", "/arrangement", (1440, 1100)),
    ("arrangement-band", "/arrangement/the-band?part=Bass", (1440, 1000)),
    ("arrangement-workshop", "/arrangement/workshop?tune=saints&band=horns", (1440, 900)),
    ("arrangement-full-band", "/arrangement/marching-band", (1440, 1400)),
    ("orchestration", "/orchestration", (1440, 1250)),
    ("orchestration-statements", "/orchestration/ode-statements", (1440, 1000)),
    ("orchestration-piano", "/orchestration/piano?example=1", (1440, 1200)),
    ("orchestration-workshop", "/orchestration/workshop?tune=chorale&band=orchestra", (1440, 1050)),
]
# (file name, PDF address): page 1 of each, as printed
PDFS = [
    ("learn-packet", f"/api/library/print?path={urllib.parse.quote(SONG)}&kind=learn"),
    ("printed-chords", "/api/print/study/chords"),
]


def wait_for_server(timeout: float = 30) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            urllib.request.urlopen(BASE + "/api/palette", timeout=2)
            return
        except OSError:
            time.sleep(0.4)
    raise SystemExit(f"the server didn't start on port {PORT}")


# Chrome runs headless with a throwaway profile (made for this run, deleted at the
# end), so it never touches your own browser: no history, cookies, extensions or sync.
PROFILE = {"dir": ""}


def shot(name: str, address: str, size: tuple[int, int]) -> None:
    out = OUT / f"{name}.png"
    url = BASE + address
    if not url.startswith("http://127.0.0.1:"):
        raise SystemExit(f"screenshots load only the local app, not {url}")
    subprocess.run([CHROME, "--headless=new", f"--user-data-dir={PROFILE['dir']}", "--no-first-run",
                    "--no-default-browser-check", "--disable-extensions", "--disable-sync", "--disable-gpu",
                    "--hide-scrollbars", f"--window-size={size[0]},{size[1]}", "--virtual-time-budget=6000",
                    f"--screenshot={out}", url],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    print(f"wrote {out.relative_to(HERE)}")


def pdf_page(name: str, address: str, tmp: Path) -> None:
    pdf = tmp / f"{name}.pdf"
    pdf.write_bytes(urllib.request.urlopen(BASE + address, timeout=300).read())
    subprocess.run(["pdftoppm", "-png", "-r", "110", "-f", "1", "-l", "1", "-singlefile", str(pdf), str(OUT / name)],
                   check=True)
    print(f"wrote {(OUT / name).with_suffix('.png').relative_to(HERE)}")


def main() -> int:
    if not Path(CHROME).exists():
        raise SystemExit(f"no Chrome at {CHROME}; set CHROME=/path/to/chrome")
    if not shutil.which("pdftoppm"):
        raise SystemExit("pdftoppm is needed (brew install poppler)")
    OUT.mkdir(parents=True, exist_ok=True)
    PROFILE["dir"] = tempfile.mkdtemp(prefix="jf_docs_chrome_")
    try:
        return take_all()
    finally:
        shutil.rmtree(PROFILE["dir"], ignore_errors=True)


def take_all() -> int:
    with tempfile.TemporaryDirectory(prefix="jf_docs_") as tmp:
        tmp = Path(tmp)
        # a fresh library, only the built-in plugin, and only the example song and its category
        # shown: the pictures show just_fantastic itself and nothing else
        env = {**os.environ, "JUST_FANTASTIC_CACHE": str(tmp / "cache")}
        server = subprocess.Popen([sys.executable, "-m", "just_fantastic", "serve", "--library", str(tmp / "library"),
                                   "--port", str(PORT), "--no-browser", "--no-plugins", "--only", SONG], env=env)
        try:
            wait_for_server()
            urllib.request.urlopen(BASE + "/api/library", timeout=30).read()  # a new library gets the example song
            for name, address, size in SHOTS:
                shot(name, address, size)
            for name, address in PDFS:
                pdf_page(name, address, tmp)
        finally:
            server.terminate()
            server.wait(timeout=20)
    return 0


if __name__ == "__main__":
    sys.exit(main())
