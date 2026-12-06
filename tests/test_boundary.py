# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Only just_fantastic's download cache may use the network (plugins fetch
through it), and every source file carries the license header."""

import ast
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent.parent / "src" / "just_fantastic"
NETWORK = {"requests", "urllib.request", "http", "http.client", "socket", "httpx", "aiohttp", "ftplib"}
MAY_USE_NETWORK = {"fetch.py"}  # the download cache; plugins fetch only through it


def imports(path: Path) -> set[str]:
    found = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            found |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            found.add(node.module)
    return found


def test_only_the_download_cache_touches_the_network():
    for path in PACKAGE.rglob("*.py"):
        if path.name in MAY_USE_NETWORK:
            continue
        bad = {m for m in imports(path) if m in NETWORK or m.split(".")[0] in {"requests", "httpx", "aiohttp"}}
        assert not bad, f"{path.relative_to(PACKAGE)} imports {bad}"


def test_only_the_built_in_url_plugin_ships():
    from just_fantastic.plugins import find_plugin, is_builtin
    shipped = [p.name for p in (PACKAGE / "plugins" / "builtin").glob("*.py") if not p.name.startswith("_")]
    assert shipped == ["file_by_url.py"]
    plugin = find_plugin("https://example.com/a/tune.mid")
    assert is_builtin(plugin) and plugin.name == "score file"
    assert not plugin.matches("https://example.com/search?q=tune")

def test_every_source_file_carries_the_license_header():
    root = PACKAGE.parent.parent
    missing = []
    for path in [*root.joinpath("src").rglob("*.py"), *root.joinpath("web", "src").rglob("*.ts"),
                 *root.joinpath("web", "src").rglob("*.vue"), *root.joinpath("tests").rglob("*.py"),
                 *root.joinpath("user_scripts").glob("*.sh")]:
        if "SPDX-License-Identifier: GPL-3.0-or-later" not in path.read_text()[:400]:
            missing.append(str(path.relative_to(root)))
    assert not missing, f"add the GPLv3 header to: {missing}"
    assert "GNU GENERAL PUBLIC LICENSE" in root.joinpath("LICENSE").read_text()[:200]
