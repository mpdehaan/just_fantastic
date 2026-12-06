# just_fantastic documentation

The documentation site, built with [VitePress](https://vitepress.dev).

```sh
npm ci                      # once
npm run docs:dev            # preview while editing
npm run docs:build          # build into .vitepress/dist
npm run docs:screenshots    # retake every screenshot (needs the app installed and its pages built)
```

`docs:screenshots` runs `screenshots.py`: it starts the app on port 8795 with
a fresh library (holding only the example song), photographs each page with
headless Chrome (`CHROME=` overrides the path), renders the example song's
printed pages with pdftoppm, and writes `public/screenshots/*.png`. Retake the
screenshots whenever a page changes.

The site deploys to GitHub Pages from `.github/workflows/docs.yml` once
just_fantastic is in its own repository (`DOCS_BASE` sets the site's path).
