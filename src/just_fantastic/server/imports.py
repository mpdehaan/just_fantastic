# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Bringing songs into the library from addresses, many at a time.

``import_one`` reads one address through whichever plugin recognizes it and
saves the song in a category, skipping an address already in the library. The
app runs lists of addresses as background jobs (``ImportJobs``: one worker,
one job at a time, a status per address); the command line uses
``import_one`` directly. Downloads go through the permanent cache, so nothing
is downloaded twice, and plugins' polite spacing shows up as "waiting".
"""

from __future__ import annotations

import threading
import time
import uuid
from pathlib import Path

from just_fantastic import JustFantasticError
from just_fantastic.server.library import Library

QUEUED, WAITING, DOWNLOADING, ADDED, SKIPPED, FAILED, CANCELLED = (
    "queued", "waiting", "downloading", "added", "skipped", "failed", "cancelled")
FINISHED = {ADDED, SKIPPED, FAILED, CANCELLED}


def readable(url: str) -> bool:
    """Whether some installed plugin can read this address (no names given)."""
    from just_fantastic.plugins import plugins
    url = url.strip()
    if not url.lower().startswith(("http://", "https://")):
        return False
    return any(p.matches(url) for p in plugins())


def import_one(library: Library, url: str, category: str, cache_dir: Path,
               title: str = "", artist: str = "") -> tuple[str, str]:
    """Import one address into ``category`` (a library path). Returns (status,
    detail): (ADDED, song path), (SKIPPED, path of the song already there) or
    (FAILED, a plain message)."""
    from just_fantastic.fetch import DiskCache, HttpFetcher
    from just_fantastic.plugins import PluginError, find_plugin, is_builtin
    url = url.strip()
    existing = library.find_by_source(url)
    if existing:
        return SKIPPED, existing
    try:
        from just_fantastic.fetch import one_song
        plugin = find_plugin(url)
        with one_song():  # a site's pause comes after the song's downloads, not between them
            song = plugin.load(url, DiskCache(cache_dir, HttpFetcher()), part=None)
    except PluginError as exc:
        return FAILED, str(exc)
    except JustFantasticError as exc:
        return FAILED, str(exc)
    except Exception as exc:  # a plugin's bug: reported, never fatal
        return FAILED, f"couldn't import: {type(exc).__name__}: {exc}"
    if title:
        song.title = title
    if artist:
        song.artist = artist
    original = Path(song.source_midi) if song.source_midi and Path(song.source_midi).is_file() else None
    try:
        return ADDED, library.add_song(category, song, original=original, source=url, plugin=None if is_builtin(plugin) else plugin.name)
    except JustFantasticError as exc:
        return FAILED, str(exc)


class ImportJobs:
    """Lists of addresses imported in the background, one job at a time."""

    KEEP = 20  # finished jobs remembered for the app

    def __init__(self, library: Library, cache_dir: Path):
        self.library = library
        self.cache_dir = Path(cache_dir)
        self.jobs: dict[str, dict] = {}
        self.order: list[str] = []
        self.lock = threading.Lock()
        self.wake = threading.Condition(self.lock)
        self.worker: threading.Thread | None = None

    # ---- starting and watching

    def start(self, category: str, urls: list[str], title: str = "", artist: str = "") -> str:
        urls = [u.strip() for u in urls if u.strip()]
        if not urls:
            raise JustFantasticError("give at least one address")
        self.library.resolve(category)  # the category must exist
        job_id = uuid.uuid4().hex[:12]
        one = len(urls) == 1
        job = {"id": job_id, "category": category, "created": time.time(), "cancelled": False,
               "title": title if one else "", "artist": artist if one else "",
               "items": [{"url": u, "status": QUEUED, "detail": "", "until": None} for u in urls]}
        with self.wake:
            self.jobs[job_id] = job
            self.order.append(job_id)
            self._forget_old()
            self.wake.notify()
        self._ensure_worker()
        return job_id

    def cancel(self, job_id: str) -> None:
        with self.lock:
            job = self._job(job_id)
            job["cancelled"] = True
            for item in job["items"]:
                if item["status"] in (QUEUED,):
                    item["status"] = CANCELLED

    def view(self, job_id: str) -> dict:
        with self.lock:
            return self._view(self._job(job_id))

    def views(self) -> list[dict]:
        with self.lock:
            return [self._view(self.jobs[j]) for j in reversed(self.order)]

    # ---- inside

    def _job(self, job_id: str) -> dict:
        if job_id not in self.jobs:
            raise JustFantasticError(f"no such import: {job_id}")
        return self.jobs[job_id]

    def _view(self, job: dict) -> dict:
        now = time.time()
        items = []
        for item in job["items"]:
            out = {"url": item["url"], "status": item["status"], "detail": item["detail"]}
            if item["status"] == WAITING:
                if item["until"] and item["until"] > now:
                    out["seconds"] = max(1, round(item["until"] - now))
                else:
                    out["status"] = DOWNLOADING  # the wait is over: it's downloading now
            items.append(out)
        done = sum(1 for i in job["items"] if i["status"] in FINISHED)
        return {"id": job["id"], "category": job["category"], "items": items, "total": len(items), "done": done,
                "finished": done == len(items), "cancelled": job["cancelled"],
                "added": sum(1 for i in job["items"] if i["status"] == ADDED)}

    def _forget_old(self) -> None:
        finished = [j for j in self.order if all(i["status"] in FINISHED for i in self.jobs[j]["items"])]
        for j in finished[:-self.KEEP] if len(finished) > self.KEEP else []:
            self.order.remove(j)
            del self.jobs[j]

    def _ensure_worker(self) -> None:
        if self.worker is None or not self.worker.is_alive():
            self.worker = threading.Thread(target=self._run, name="just_fantastic-imports", daemon=True)
            self.worker.start()

    def _next(self) -> tuple[dict, dict] | None:
        for j in self.order:
            job = self.jobs[j]
            for item in job["items"]:
                if item["status"] == QUEUED and not job["cancelled"]:
                    return job, item
        return None

    def _run(self) -> None:
        from just_fantastic import fetch
        while True:
            with self.wake:
                found = self._next()
                if found is None:
                    if not self.wake.wait(timeout=30):  # nothing to do for a while: the thread ends
                        if self._next() is None:
                            self.worker = None
                            return
                    continue
                job, item = found
                item["status"] = DOWNLOADING

            def waiting(host: str, seconds: float, item=item) -> None:
                with self.lock:
                    item["status"], item["until"] = WAITING, time.time() + seconds

            fetch.ON_WAIT["callback"] = waiting
            try:
                status, detail = import_one(self.library, item["url"], job["category"], self.cache_dir,
                                            job["title"], job["artist"])
            finally:
                fetch.ON_WAIT["callback"] = None
            with self.lock:
                item["status"], item["detail"], item["until"] = status, detail, None
