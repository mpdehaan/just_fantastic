# just_fantastic

A music theory and song explorer: a Python package (src/just_fantastic/),
a Vue web app (web/), and VitePress docs (docs/). See README.md and ARCHITECTURE.md.

## Rules
- At the start of a session, read QUEUE.md (the local to-do list, not in git), the
  plans in notes/*/PLAN.md, and notes/README.md, the index of every research note; keep
  QUEUE.md current as work starts, finishes or arrives.
- Before writing or changing a section's pages, read that topic's notes in notes/<topic>/;
  a verify-*.md verdict wins over the topic file, and only verified claims are attributed
  on pages. New research and plans go into notes/ (and the README's index) as they arrive.
- `make test` (offline) must pass before committing. Tests never touch the network.
- Network access only in src/just_fantastic/fetch.py; plugins download only through the cache,
  and nothing is downloaded twice.
- Name no specific music websites or other projects in code, docs or rules; support for a
  site belongs in an external plugin. The one exception is the public-domain collections
  script (src/just_fantastic/collections/, command line only, never the app or server),
  which names its collections, asks before each download, and credits each license in
  ABOUT.md and docs/guide/collections.md.
- Teach generic styles; never name or reproduce a copyrighted song or record. Examples are
  public domain (US, published before 1931) or made up.
- Every source file starts with the GPLv3 header (tests/test_boundary.py checks it).
- Screen and paper match: app pages follow the printed PDFs' look and colors. A design change
  to one PDF page applies to every PDF containing that page.
- Check visual changes by looking: render the PDF, or screenshot the app with headless Chrome
  (throwaway profile, local app only, never port 8765).
- After a visible change, update the docs pages (professional, concise) and retake the
  screenshots (make docs-screenshots, make docs).
- Every node in the sidebar tree navigates to a page. `make test` checks every address;
  after changing navigation, pages or routes, also run `make check-nav` (clicks every node
  in a real browser).
- Keep ARCHITECTURE.md current with structural changes.
- Git: work on main and commit freely; push and `make publish-docs` only when told "push".
