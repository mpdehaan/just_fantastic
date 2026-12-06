# just_fantastic: learn music at the keyboard
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

# make install   a virtual environment in .venv with just_fantastic and its tools
# make app       build the web pages (needs Node.js) and open the app in your browser
# make test      the test suite (offline)
# make docs      build the documentation site; make docs-screenshots retakes its pictures
# make -f Makefile.study help    the study sheets as PDFs

PYTHON ?= python3
VENV   := .venv
BIN    := $(VENV)/bin
LIBRARY ?=

.PHONY: help install test web app docs docs-screenshots soundfont

help:
	@echo "make install            create $(VENV) and install just_fantastic with its test tools"
	@echo "make soundfont          download the GeneralUser GS SoundFont into ~/soundfonts (once)"
	@echo "make app [LIBRARY=dir]  build the web pages and start the app (songs in ~/just_fantastic_library)"
	@echo "make test               run the tests"
	@echo "make docs               build the documentation site into docs/.vitepress/dist"
	@echo "make docs-screenshots   retake the documentation's screenshots (needs Google Chrome and pdftoppm)"
	@echo "make -f Makefile.study help   the study sheets as PDFs (PYTHON=$(BIN)/python)"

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
	$(BIN)/just_fantastic serve $(if $(LIBRARY),--library="$(LIBRARY)")

docs/node_modules/.package-lock.json: docs/package.json docs/package-lock.json
	cd docs && npm ci

docs: docs/node_modules/.package-lock.json
	cd docs && npm run docs:build

docs-screenshots: install web
	$(BIN)/python docs/screenshots.py
