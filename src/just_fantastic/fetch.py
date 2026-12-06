# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""HTTP access plus an on-disk download cache.

Plugins never talk to the network directly: they ask a ``DiskCache`` for a URL
together with a cache-relative path (e.g. ``files/example-com/songs/tune.mid``).
If the file exists it is reused; otherwise it is downloaded once and saved.
"""

from __future__ import annotations

import os
from contextlib import contextmanager
import random
import re
import tempfile
import time
from pathlib import Path
from typing import Protocol
from urllib.parse import urlparse

import requests

from just_fantastic import JustFantasticError, __version__

USER_AGENT = f"just_fantastic/{__version__}"
TIMEOUT_SECONDS = 30


class Fetcher(Protocol):
    def get_text(self, url: str) -> str: ...

    def get_bytes(self, url: str) -> bytes: ...


# Sites that get their requests spaced out: (fixed seconds, extra random seconds)
# between one request and the next. Cached pages make no request and no wait.
# Plugins add the sites they read, e.g. POLITE_HOSTS["example.com"] = (10.0, (5.0, 10.0)).
POLITE_HOSTS: dict[str, tuple[float, tuple[float, float]]] = {}
_last_request: dict[str, float] = {}

# Called as on_wait(host, seconds) before a polite wait (the app shows it as progress).
ON_WAIT: dict = {"callback": None}


def default_cache_dir() -> Path:
    """Where downloads are kept for good, so nothing is downloaded twice:
    $JUST_FANTASTIC_CACHE, or ~/.cache/just_fantastic/downloads."""
    return Path(os.environ.get("JUST_FANTASTIC_CACHE") or "~/.cache/just_fantastic/downloads").expanduser()


# When True, nothing is downloaded: anything not already cached is an error.
# Songbooks set this, because they are made only from songs already built.
OFFLINE = {"on": False}


# Which song is being read (one_song() sets it): the requests one song needs are
# not spaced out among themselves; the pause comes after a song's downloads, before
# the next song's first request to the same site.
_song = {"token": None}
_last_song: dict[str, object] = {}  # site -> the song its last request belonged to


@contextmanager
def one_song():
    """Every request inside belongs to one song: a site's polite pause is taken
    once, after the song's downloads, not between them."""
    previous = _song["token"]
    _song["token"] = object()
    try:
        yield
    finally:
        _song["token"] = previous


def _polite_key(url: str) -> str | None:
    host = (urlparse(url).hostname or "").lower()
    return next((h for h in POLITE_HOSTS if host == h or host.endswith("." + h)), None)


def _wait_for(url: str) -> None:
    if OFFLINE["on"]:
        raise JustFantasticError(f"{url} has not been downloaded yet; build it first (offline mode)")
    key = _polite_key(url)
    if key is None or key not in _last_request:
        return
    same_song = _song["token"] is not None and _last_song.get(key) is _song["token"]
    if same_song:
        return
    fixed, (lo, hi) = POLITE_HOSTS[key]
    remaining = _last_request[key] + fixed + random.uniform(lo, hi) - time.monotonic()
    if remaining > 0:
        print(f"(waiting {remaining:.0f} seconds before the next request to {key})", flush=True)
        if ON_WAIT["callback"]:
            ON_WAIT["callback"](key, remaining)
        time.sleep(remaining)


def _done(url: str) -> None:
    """A request to ``url`` finished: the site's pause is counted from now."""
    key = _polite_key(url)
    if key is not None:
        _last_request[key] = time.monotonic()
        _last_song[key] = _song["token"]


def _mark_download() -> None:
    """Touch the file named by $JUST_FANTASTIC_DOWNLOAD_MARKER (if set) whenever
    something is really fetched, so a script building many songs knows whether
    one downloaded anything and should pause before the next."""
    marker = os.environ.get("JUST_FANTASTIC_DOWNLOAD_MARKER")
    if marker:
        try:
            Path(marker).parent.mkdir(parents=True, exist_ok=True)
            Path(marker).touch()
        except OSError:
            pass


class HttpFetcher:
    """Fetches live from the network, spacing out requests to POLITE_HOSTS."""

    def __init__(self) -> None:
        self.session = requests.Session()
        self.session.headers["User-Agent"] = USER_AGENT

    def get_text(self, url: str) -> str:
        _wait_for(url)
        _mark_download()
        print(f"downloading {url}", flush=True)
        try:
            resp = self.session.get(url, timeout=TIMEOUT_SECONDS)
        except requests.RequestException as exc:
            _done(url)
            raise JustFantasticError(f"could not fetch {url}: {exc}") from exc
        _done(url)
        if resp.status_code != 200:
            raise JustFantasticError(f"fetching {url} returned HTTP {resp.status_code}")
        return resp.text

    def get_bytes(self, url: str, headers: dict[str, str] | None = None) -> bytes:
        """The file at ``url``; ``headers`` adds HTTP headers to the request."""
        _wait_for(url)
        _mark_download()
        print(f"downloading {url}", flush=True)
        try:
            resp = self.session.get(url, timeout=TIMEOUT_SECONDS, headers=headers)
        except requests.RequestException as exc:
            _done(url)
            raise JustFantasticError(f"could not fetch {url}: {exc}") from exc
        _done(url)
        if resp.status_code != 200:
            raise JustFantasticError(f"fetching {url} returned HTTP {resp.status_code}")
        return resp.content


def download(url: str, limit_mb: int = 150, timeout: int = 120) -> bytes:
    """A whole file, streamed, refusing anything much larger than ``limit_mb``
    (the collections script's archives). Spaced out like other requests."""
    _wait_for(url)
    _mark_download()
    print(f"downloading {url}", flush=True)
    try:
        resp = requests.get(url, timeout=timeout, stream=True, headers={"User-Agent": USER_AGENT})
        resp.raise_for_status()
        data = bytearray()
        for chunk in resp.iter_content(1 << 16):
            data.extend(chunk)
            if len(data) > limit_mb * 1_000_000:
                raise JustFantasticError(f"refused: {url} is much larger than expected")
    except requests.RequestException as exc:
        raise JustFantasticError(f"could not fetch {url}: {exc}") from exc
    finally:
        _done(url)
    return bytes(data)


def slug(text: str) -> str:
    """Make a safe single path component: 'Joe Smith' -> 'joe-smith'."""
    s = re.sub(r"[^a-z0-9._-]+", "-", text.strip().lower()).strip("-.")
    return s or "unknown"


class DiskCache:
    def __init__(self, root: str | os.PathLike, fetcher: Fetcher, force: bool = False) -> None:
        self.root = Path(root).expanduser()
        self.fetcher = fetcher
        self.force = force  # re-download and overwrite even if cached

    def path_for(self, relpath: str) -> Path:
        # sanitize each component but keep case (section hashes are case-sensitive)
        parts = [re.sub(r"[^A-Za-z0-9._-]+", "-", p).strip("-.") or "unknown"
                 for p in relpath.split("/") if p]
        return self.root.joinpath(*parts)

    def get_text(self, url: str, relpath: str) -> str:
        path = self.path_for(relpath)
        if path.is_file() and not self.force:
            return path.read_text(encoding="utf-8")
        text = self.fetcher.get_text(url)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            # write atomically so an interrupted run never leaves a half file
            fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".partial-")
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(text)
            os.replace(tmp, path)
        except OSError as exc:
            raise JustFantasticError(f"could not write cache file {path}: {exc}") from exc
        return text

    def get_file(self, url: str, relpath: str, headers: dict[str, str] | None = None) -> Path:
        """Like get_text, for binary files (MIDI, compressed MusicXML): returns
        the cached file's path, downloading it only the first time (with any
        extra HTTP ``headers``)."""
        path = self.path_for(relpath)
        if path.is_file() and not self.force:
            return path
        data = self.fetcher.get_bytes(url, headers=headers) if headers else self.fetcher.get_bytes(url)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".partial-")
            with os.fdopen(fd, "wb") as fh:
                fh.write(data)
            os.replace(tmp, path)
        except OSError as exc:
            raise JustFantasticError(f"could not write cache file {path}: {exc}") from exc
        return path
