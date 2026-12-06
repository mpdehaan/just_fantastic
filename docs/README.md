# just_fantastic documentation

The documentation site, built with [VitePress](https://vitepress.dev). From the
repository's top folder:

```sh
make docs               # build the site into web_docs/ (git-ignored)
make serve-docs         # show it at http://127.0.0.1:8798/just_fantastic/ (builds it first if needed)
make publish-docs       # publish web_docs/ to the gh-pages branch (after main is pushed)
make docs-screenshots   # retake every screenshot (installs the app and builds its pages first)
```

In `docs/`, `npm run docs:dev` previews while editing.

`make docs-screenshots` runs `screenshots.py`: it starts the app on port 8795
with a fresh library (holding only the example song) and plugins turned off,
photographs each page with headless Chrome (`CHROME=` overrides the path)
using a throwaway profile made for the run and deleted afterwards, so it never
touches your own browser and loads only the local app (127.0.0.1),
renders the example song's printed pages with pdftoppm, and writes
`public/screenshots/*.png`. Retake the screenshots whenever a page changes.

## Publishing

The site is a GitHub Pages project site under `/just_fantastic/` (`DOCS_BASE`
overrides the path). In the repository's Settings > Pages, set the source to
**Deploy from a branch**: `gh-pages` / `(root)`. `make publish-docs`
(`docs/publish.sh`) makes one fresh commit of `web_docs/` with no history and
force-pushes it to `gh-pages`; it refuses if the site isn't built or if main has
commits that origin/main doesn't.
