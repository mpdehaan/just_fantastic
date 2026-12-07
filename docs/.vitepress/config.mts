// just_fantastic: music theory and song explorer
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

import { withMermaid } from 'vitepress-plugin-mermaid'

// The site is built into ../web_docs (make docs) and served on GitHub Pages as a
// project site, under /just_fantastic/; DOCS_BASE overrides the path.
const BASE = process.env.DOCS_BASE || '/just_fantastic/'

// withMermaid draws ```mermaid blocks (the architecture page's diagrams)
export default withMermaid({
  outDir: '../web_docs',
  srcExclude: ['README.md'],  // notes for maintainers, not a page of the site
  title: 'just_fantastic',
  description: 'A music theory and song explorer: study pages, your own songs as piano rolls and chord charts, playback and printing.',
  base: BASE,
  cleanUrls: true,
  lastUpdated: false,
  head: [['link', { rel: 'icon', type: 'image/svg+xml', href: `${BASE}favicon.svg` }]],
  themeConfig: {
    nav: [
      { text: 'Guide', link: '/guide/setup' },
      { text: 'Plugins', link: '/guide/plugins' },
    ],
    sidebar: [
      { text: 'Introduction', items: [{ text: 'About', link: '/' }, { text: 'Setup', link: '/guide/setup' }] },
      {
        text: 'The app',
        items: [
          { text: 'Overview', link: '/guide/app' },
          { text: 'Scales', link: '/guide/scales' },
          { text: 'Chords', link: '/guide/chords' },
          { text: 'Circle of 5ths', link: '/guide/circle' },
          { text: 'Circle of 5ths Scales', link: '/guide/circle-scales' },
          { text: 'Accompaniment', link: '/guide/accompaniment' },
          { text: 'Songwriting', link: '/guide/songwriting' },
          { text: 'Drumming', link: '/guide/drumming' },
          { text: 'Drum Styles', link: '/guide/drum-styles' },
          { text: 'Arrangement', link: '/guide/arrangement' },
          { text: 'Orchestration', link: '/guide/orchestration' },
          { text: 'Song Library', link: '/guide/library' },
          { text: 'Collections', link: '/guide/collections' },
          { text: 'The example song', link: '/guide/example-song' },
          { text: 'Printing', link: '/guide/printing' },
        ],
      },
      {
        text: 'More',
        items: [
          { text: 'Command line', link: '/guide/command-line' },
          { text: 'Plugins', link: '/guide/plugins' },
          { text: 'Architecture', link: '/guide/architecture' },
        ],
      },
    ],
    footer: { message: 'Released under the GNU General Public License, version 3 or later.' },
    search: { provider: 'local' },
  },
})
