# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""The sidebar's tree: every study section's pages, by name and address, so the
sidebar shows what is in each section. (The song library's part comes from
/api/library, which changes as songs are added.)"""

from __future__ import annotations

from functools import lru_cache

from fastapi import APIRouter

router = APIRouter(prefix="/api")


def node(title: str, to: str | None = None, children: list | None = None) -> dict:
    out: dict = {"title": title}
    if to:
        out["to"] = to
    if children:
        out["children"] = children
    return out


def _scales() -> list:
    from just_fantastic.server.study_api import get_scales
    pages = get_scales()["pages"]
    main = [node(p["title"], f"/scales/{p['id']}") for p in pages if not p.get("group")]
    modes = [node(p["title"].replace("Modes in ", ""), f"/scales/{p['id']}") for p in pages if p.get("group") == "Modes"]
    return [*main, node("Modes", None, modes)]


def _chords() -> list:
    from urllib.parse import quote

    from just_fantastic.server.chords_api import get_chords
    pages = get_chords()["pages"]
    keys = []
    for i in range(0, len(pages), 3):  # three pages per key: major, natural minor, harmonic minor
        trio = pages[i:i + 3]
        names = list(dict.fromkeys(p["key"] for p in trio))
        keys.append(node(" / ".join(names), None, [
            node(p["title"], f"/chords/{quote(p['key'], safe='')}/{p['scale'].replace(' ', '-')}") for p in trio]))
    return keys


def _circle() -> tuple[list, list]:
    from just_fantastic.server.circle_api import get_circle
    data = get_circle()
    slug = lambda key: key.replace("#", "sharp")  # noqa: E731
    progressions = [node(p["name"], None, [node(f"in {k}", f"/circle/progressions/{p['id']}~{k}")
                                           for k in data["progressionKeys"] if k in p["keys"]])
                    for p in data["progressions"]]
    circle = [node("The circle", "/circle/circle"), node("Scales around the circle", "/circle/scales"),
              node("Chord wheel", None, [node("Major chords", "/circle/chords/major"),
                                         node("Minor chords", "/circle/chords/minor")]),
              node("Progressions", None, progressions)]
    keys = [node(k["title"], f"/circle-scales/{slug(k['key'])}") for k in data["keys"]]
    return circle, keys


def _accompaniment() -> list:
    from just_fantastic import accompaniment as acc
    from just_fantastic.server.accompaniment_api import sheet_key, tab_name
    sheets = []
    for name in acc.available_sheets():
        sheet = acc.load_sheet(name)
        key = sheet_key(name)
        children = [node("Contents", f"/accompaniment/{key}")]
        if sheet.extra_pages:
            children.append(node("How the organ is different", f"/accompaniment/{key}/the-organ"))
        children += [node(s.name, f"/accompaniment/{key}/{acc.slug(s).replace('_', '-')}") for s in sheet.styles]
        sheets.append(node(tab_name(name, sheet), None, children))
    return sheets


def _songwriting() -> list:
    from just_fantastic import songwriting as sw
    out = [node("Contents", "/songwriting")]
    for key, title, _ in sw.CHAPTERS:
        pages = [node(p.title, f"/songwriting/{p.id}") for p in sw.PAGES if p.chapter == key]
        out.append(node(title, None, pages) if len(pages) > 1 else pages[0])
    return out


def _drumming() -> list:
    from just_fantastic import drumming as dr
    out = [node("Contents", "/drumming")]
    for key, title, _ in dr.CHAPTERS:
        pages = [node(p.title, f"/drumming/{p.id}") for p in dr.PAGES if p.chapter == key]
        out.append(node(title, None, pages) if len(pages) > 1 else pages[0])
    return out


def _drum_styles() -> list:
    from just_fantastic import drum_styles as ds
    out = [node("Contents", "/drum-styles")]
    for sh in ds.sheets():
        pages = [node("Contents", f"/drum-styles/{sh.id}")] + [node(p.title, f"/drum-styles/{sh.id}/{p.id}")
                                                               for p in sh.pages]
        out.append(node(sh.title, None, pages))
    return out


def _arrangement(section: str = "arrangement") -> list:
    from just_fantastic import arranging as ar
    b = ar.book(section)
    out = [node("Contents", f"/{section}")]
    for key, title, _ in b.chapters:
        pages = [node(p.title, f"/{section}/{p.id}") for p in b.pages if p.chapter == key]
        out.append(node(title, None, pages) if len(pages) > 1 else pages[0])
    return out


def _every_node_navigates(nodes: list) -> list:
    """Every node of the tree goes to a page: a group with no page of its own goes
    to its first page (and still opens its branch in the sidebar)."""
    for n in nodes:
        if n.get("children"):
            _every_node_navigates(n["children"])
            n.setdefault("to", n["children"][0]["to"])
    return nodes


@lru_cache(maxsize=1)
def _study() -> list:
    return _every_node_navigates(_sections())


def _sections() -> list:
    circle, keys = _circle()
    return [
        {"id": "scales", "title": "Scales", "to": "/scales", "children": _scales()},
        {"id": "chords", "title": "Chords", "to": "/chords", "children": _chords()},
        {"id": "circle", "title": "Circle of 5ths", "to": "/circle", "children": circle},
        {"id": "circle-scales", "title": "Circle of 5ths Scales", "to": "/circle-scales", "children": keys},
        {"id": "accompaniment", "title": "Accompaniment", "to": "/accompaniment", "children": _accompaniment()},
        {"id": "songwriting", "title": "Songwriting", "to": "/songwriting", "children": _songwriting()},
        {"id": "drumming", "title": "Drumming", "to": "/drumming", "children": _drumming()},
        {"id": "drum-styles", "title": "Drum Styles", "to": "/drum-styles", "children": _drum_styles()},
        {"id": "arrangement", "title": "Arrangement", "to": "/arrangement", "children": _arrangement()},
        {"id": "orchestration", "title": "Orchestration", "to": "/orchestration",
         "children": _arrangement("orchestration")},
    ]


@router.get("/nav")
def get_nav() -> dict:
    return {"sections": _study()}
