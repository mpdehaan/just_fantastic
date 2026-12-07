# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The FastAPI app: the API under /api, the SoundFont, and the built frontend."""

from __future__ import annotations

import tempfile
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from just_fantastic import JustFantasticError, __version__

import os

# the built frontend (web/, `npm run build`); JUST_FANTASTIC_STATIC points elsewhere (a test build)
STATIC = Path(os.environ.get("JUST_FANTASTIC_STATIC") or Path(__file__).resolve().parent / "static").resolve()


def create_app(library_dir: str | Path, cache_dir: str | Path | None = None, soundfont: str | None = None,
               only: list[str] | None = None) -> FastAPI:
    from just_fantastic.server import library_api, study_api
    from just_fantastic.server.library import Library

    app = FastAPI(title="just_fantastic", version=__version__)
    app.state.library = Library(library_dir, only=only)
    app.state.library.seed_once()  # a new library starts with the example song (once), before any request
    cache = Path(cache_dir) if cache_dir else Path(tempfile.mkdtemp(prefix="just_fantastic_"))
    from just_fantastic.fetch import default_cache_dir
    app.state.download_cache = default_cache_dir()  # kept for good: nothing is downloaded twice
    from just_fantastic.server.imports import ImportJobs
    app.state.imports = ImportJobs(app.state.library, app.state.download_cache)
    app.state.soundfont = soundfont

    @app.exception_handler(JustFantasticError)
    def plain_error(request: Request, exc: JustFantasticError):
        return JSONResponse({"detail": str(exc)}, status_code=400)

    app.include_router(study_api.router)
    app.include_router(library_api.router)
    study_api.add_print_route(app, cache / "print")
    from just_fantastic.server import songwriting_api
    songwriting_api.add_print_route(app, cache / "print")
    from just_fantastic.server import drums_api
    drums_api.add_print_route(app, cache / "print")
    from just_fantastic.server import arrange_api
    arrange_api.add_print_route(app, cache / "print")
    for name in ("chords_api", "circle_api", "accompaniment_api", "songwriting_api", "drums_api", "arrange_api", "nav_api",
                 "learn_api"):  # each study section's own data, when present
        try:
            module = __import__(f"just_fantastic.server.{name}", fromlist=["router"])
        except ModuleNotFoundError:
            continue
        app.include_router(module.router)

    @app.get("/api/soundfont")
    def get_soundfont():
        """The General MIDI SoundFont the browser plays with (the same one the WAVs use)."""
        from just_fantastic.outputs.wav import find_soundfont
        path = find_soundfont(app.state.soundfont)
        if not path or not Path(path).is_file():
            raise HTTPException(404, "no SoundFont found: run user_scripts/install_soundfont.sh")
        return FileResponse(path, media_type="application/octet-stream")

    if STATIC.is_dir():
        app.mount("/assets", StaticFiles(directory=STATIC / "assets"), name="assets")

        @app.get("/{rest:path}")
        def frontend(rest: str):
            """The app's files, and index.html for every page address (the router runs in the browser)."""
            target = (STATIC / rest).resolve()
            if rest and STATIC in target.parents and target.is_file():
                return FileResponse(target)
            return FileResponse(STATIC / "index.html")
    return app


def serve(library_dir: str, host: str = "127.0.0.1", port: int = 8765, soundfont: str | None = None,
          open_browser: bool = True, only: list[str] | None = None) -> None:
    import threading
    import webbrowser

    import uvicorn
    app = create_app(library_dir, soundfont=soundfont, only=only)
    url = f"http://{host}:{port}/"
    print(f"just_fantastic is at {url} (library: {app.state.library.root}); Ctrl-C stops it", flush=True)
    if open_browser:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    uvicorn.run(app, host=host, port=port, log_level="warning")
