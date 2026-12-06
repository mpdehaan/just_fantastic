# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

# make install                 a virtual environment in .venv with just_fantastic and its tools
# make app                     build the web pages (needs Node.js) and open the app in your browser
# make song SONG=file.mid      one song's learning material (PDFs, MIDI, WAV) in output/
# make study                   every study sheet as a PDF in output/study/
# make test                    the test suite (offline)
# make import CATEGORY=… URLS=… songs from addresses into the library
# make docs                    build the documentation site into web_docs/; make serve-docs shows it,
#                              make publish-docs puts it on the gh-pages branch, make docs-screenshots retakes its pictures

PYTHON ?= python3
VENV   := .venv
BIN    := $(VENV)/bin
LIBRARY ?=
PORT    ?=
NO_PLUGINS ?=
SONG    ?=
URLS    ?=
CATEGORY ?=
DOCS_PORT ?= 8798
OUTPUT  ?= output

.PHONY: help install test collections collections-list check-nav web app song study import docs serve-docs publish-docs docs-screenshots soundfont

help:
	@echo "make install            create $(VENV) and install just_fantastic with its test tools"
	@echo "make soundfont          download the GeneralUser GS SoundFont into ~/soundfonts (once)"
	@echo "make app [LIBRARY=dir] [PORT=n] [NO_PLUGINS=1]   build the web pages and start the app (songs in ~/just_fantastic_library)"
	@echo "make song SONG=file.mid one song's learn packet, chord chart, MIDI and WAV in $(OUTPUT)/ (a file or a URL)"
	@echo "make study              every study sheet (scales, chords, circle of fifths, accompaniment) in $(OUTPUT)/study/"
	@echo "make test               run the tests"
	@echo "make check-nav          click every node of the app's sidebar in a real browser (Chrome) and check each opens its page"
	@echo "make import CATEGORY='Rock/1980s' URLS='url url…'   songs from addresses into the library"
	@echo "make collections [NAMES='joplin nottingham'] [COMPOSER=x] [YES=1] [FORCE_REDOWNLOAD=1] [LIBRARY=dir]"
	@echo "                         download public-domain collections (asks before each) and add their songs to the library"
	@echo "make collections-list    the collections, their sources and licenses, and which are downloaded"
	@echo "make docs               build the documentation site into web_docs/"
	@echo "make serve-docs         show the built site in your browser (builds it first if needed; port $(DOCS_PORT))"
	@echo "make publish-docs       publish web_docs/ to the gh-pages branch (after main is pushed)"
	@echo "make docs-screenshots   retake the documentation's screenshots (needs Google Chrome and pdftoppm)"
	@echo "make -f Makefile.study help   the study sheets one at a time"

$(BIN)/python:
	$(PYTHON) -m venv $(VENV)
	$(BIN)/pip install --upgrade pip

$(VENV)/.installed: $(BIN)/python pyproject.toml
	$(BIN)/pip install -e '.[dev]'
	touch $@

install: $(VENV)/.installed

soundfont:
	sh user_scripts/install_soundfont.sh

test: install
	$(BIN)/pytest -q

check-nav: install web
	node web/scripts/check-nav.mjs

web/node_modules/.package-lock.json: web/package.json web/package-lock.json
	cd web && npm ci

web: web/node_modules/.package-lock.json
	cd web && npm run build

app: install web
	$(BIN)/just_fantastic serve $(if $(LIBRARY),--library="$(LIBRARY)") $(if $(PORT),--port=$(PORT)) $(if $(NO_PLUGINS),--no-plugins)

song: install
	@test -n "$(SONG)" || (echo 'usage: make song SONG=path/to/song.mid  (or a URL)'; exit 2)
	$(BIN)/just_fantastic "$(SONG)" --output-directory "$(OUTPUT)" --output-all

study: install
	$(MAKE) -f Makefile.study study PYTHON=$(BIN)/python STUDY_DIR=$(OUTPUT)/study

docs/node_modules/.package-lock.json: docs/package.json docs/package-lock.json
	cd docs && npm ci

DOCS_PAGES := $(shell find docs -path docs/node_modules -prune -o -type f \( -name '*.md' -o -name '*.mts' -o -name '*.png' -o -name '*.svg' \) -print 2>/dev/null) ABOUT.md

web_docs/index.html: docs/node_modules/.package-lock.json $(DOCS_PAGES)
	cd docs && npm run docs:build

docs: docs/node_modules/.package-lock.json
	cd docs && npm run docs:build

serve-docs: web_docs/index.html
	@echo "the documentation at http://127.0.0.1:$(DOCS_PORT)/just_fantastic/ (Ctrl-C stops it)"
	@(sleep 2; $(PYTHON) -m webbrowser -t "http://127.0.0.1:$(DOCS_PORT)/just_fantastic/" >/dev/null 2>&1) &
	cd docs && npx vitepress preview --port $(DOCS_PORT)

publish-docs:
	sh docs/publish.sh

import: install
	@test -n "$(URLS)" || (echo "usage: make import CATEGORY='Rock/1980s' URLS='https://… https://…'"; exit 2)
	$(BIN)/just_fantastic import $(URLS) --category "$(CATEGORY)" $(if $(LIBRARY),--library="$(LIBRARY)")

collections: install
	$(BIN)/just_fantastic collections download $(NAMES) $(if $(COMPOSER),--composer "$(COMPOSER)") \
		$(if $(YES),--yes) $(if $(FORCE_REDOWNLOAD),--force-redownload)
	$(BIN)/just_fantastic collections add $(NAMES) \
		$(if $(COMPOSER),--composer "$(COMPOSER)") $(if $(LIBRARY),--library="$(LIBRARY)")

collections-list: install
	$(BIN)/just_fantastic collections list

docs-screenshots: install web
	$(BIN)/python docs/screenshots.py
