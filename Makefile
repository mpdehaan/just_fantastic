# just_fantastic: learn music at the keyboard
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

# make install                 a virtual environment in .venv with just_fantastic and its tools
# make app                     build the web pages (needs Node.js) and open the app in your browser
# make song SONG=file.mid      one song's learning material (PDFs, MIDI, WAV) in output/
# make study                   every study sheet as a PDF in output/study/
# make test                    the test suite (offline)
# make docs                    build the documentation site; make docs-screenshots retakes its pictures

PYTHON ?= python3
VENV   := .venv
BIN    := $(VENV)/bin
LIBRARY ?=
PORT    ?=
SONG    ?=
OUTPUT  ?= output

.PHONY: help install test web app song study docs docs-screenshots soundfont

help:
	@echo "make install            create $(VENV) and install just_fantastic with its test tools"
	@echo "make soundfont          download the GeneralUser GS SoundFont into ~/soundfonts (once)"
	@echo "make app [LIBRARY=dir] [PORT=n]   build the web pages and start the app (songs in ~/just_fantastic_library)"
	@echo "make song SONG=file.mid one song's learn packet, chord chart, MIDI and WAV in $(OUTPUT)/ (a file or a URL)"
	@echo "make study              every study sheet (scales, chords, circle of fifths, accompaniment) in $(OUTPUT)/study/"
	@echo "make test               run the tests"
	@echo "make docs               build the documentation site into docs/.vitepress/dist"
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

web/node_modules/.package-lock.json: web/package.json web/package-lock.json
	cd web && npm ci

web: web/node_modules/.package-lock.json
	cd web && npm run build

app: install web
	$(BIN)/just_fantastic serve $(if $(LIBRARY),--library="$(LIBRARY)") $(if $(PORT),--port=$(PORT))

song: install
	@test -n "$(SONG)" || (echo 'usage: make song SONG=path/to/song.mid  (or a URL)'; exit 2)
	$(BIN)/just_fantastic "$(SONG)" --output-directory "$(OUTPUT)" --output-all

study: install
	$(MAKE) -f Makefile.study study PYTHON=$(BIN)/python STUDY_DIR=$(OUTPUT)/study

docs/node_modules/.package-lock.json: docs/package.json docs/package-lock.json
	cd docs && npm ci

docs: docs/node_modules/.package-lock.json
	cd docs && npm run docs:build

docs-screenshots: install web
	$(BIN)/python docs/screenshots.py
