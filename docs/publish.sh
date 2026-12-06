#!/bin/sh
# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

# Publish the documentation site, as built into web_docs/ (make docs), to the
# gh-pages branch, which GitHub Pages serves at https://mpdehaan.github.io/just_fantastic/
# once the repository's Settings > Pages > Source is "Deploy from a branch",
# branch gh-pages, folder / (root).
#
# The gh-pages branch holds one commit, made fresh each time from web_docs/ with
# no history, and is pushed with --force; main never holds the built site.
# Nothing is built here. The site never goes up ahead of the code it describes:
# this refuses while main has commits that origin/main doesn't.

set -eu
cd "$(dirname "$0")/.."

SITE='web_docs'
if [ ! -f "$SITE/index.html" ]; then
    echo "$SITE/index.html isn't built: run make docs first" >&2
    exit 1
fi
git fetch --quiet origin main 2>/dev/null || true
waiting=$(git rev-list --count origin/main..HEAD 2>/dev/null || echo unknown)
if [ "$waiting" != "0" ]; then
    echo "not published: $waiting commits here are not on origin/main yet; push main first," >&2
    echo "so the site never describes code nobody can get" >&2
    exit 1
fi
touch "$SITE/.nojekyll"  # serve VitePress's files as they are (no Jekyll processing)
# The site's files go into a tree of their own through an index of their own, so
# main's index and history are never touched; that tree is the whole of gh-pages.
index="$(git rev-parse --absolute-git-dir)/publish_docs_index"
rm -f "$index"
GIT_INDEX_FILE="$index" git --work-tree="$SITE" add -A .
tree=$(GIT_INDEX_FILE="$index" git write-tree)
rm -f "$index"
commit=$(git commit-tree "$tree" -m "The documentation site, built from main at $(git rev-parse --short HEAD)")
git push --force origin "$commit:refs/heads/gh-pages"
echo "published web_docs/ to the gh-pages branch: https://mpdehaan.github.io/just_fantastic/ in a minute or two"
