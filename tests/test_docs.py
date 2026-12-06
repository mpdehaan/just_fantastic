# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Every picture the documentation shows exists (docs/screenshots.py makes them)."""

import re
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"


def test_every_referenced_screenshot_exists():
    missing = []
    for page in [*DOCS.glob("*.md"), *DOCS.joinpath("guide").glob("*.md")]:
        for name in re.findall(r"\(/(screenshots/[^)\s]+\.png)\)", page.read_text()):
            if not (DOCS / "public" / name).is_file():
                missing.append(f"{page.relative_to(DOCS)}: {name}")
    assert not missing, f"retake the screenshots (make docs-screenshots) or fix the references: {missing}"


def test_every_screenshot_the_script_takes_is_used():
    script = (DOCS / "screenshots.py").read_text()
    taken = set(re.findall(r'^\s*\("([a-z0-9-]+)",', script, flags=re.M))
    pages = " ".join(p.read_text() for p in [*DOCS.glob("*.md"), *DOCS.joinpath("guide").glob("*.md")])
    unused = sorted(t for t in taken if f"/screenshots/{t}.png" not in pages)
    assert not unused, f"screenshots taken but shown nowhere: {unused}"
