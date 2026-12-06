// just_fantastic: learn music at the keyboard
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

import { defineConfig } from 'vitepress'

// DOCS_BASE is the site's path on GitHub Pages (e.g. /just_fantastic/); "/" locally.
export default defineConfig({
  title: 'just_fantastic',
  description: 'Learn music at the keyboard from your own MIDI files: piano rolls, chord charts, study pages and playback.',
  base: process.env.DOCS_BASE || '/',
  cleanUrls: true,
  lastUpdated: false,
  head: [['link', { rel: 'icon', type: 'image/svg+xml', href: `${process.env.DOCS_BASE || '/'}favicon.svg` }]],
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
          { text: 'Song Library', link: '/guide/library' },
          { text: 'The example song', link: '/guide/example-song' },
          { text: 'Printing', link: '/guide/printing' },
        ],
      },
      {
        text: 'More',
        items: [
          { text: 'Command line', link: '/guide/command-line' },
          { text: 'Plugins', link: '/guide/plugins' },
        ],
      },
    ],
    footer: { message: 'Released under the GNU General Public License, version 3 or later.' },
    search: { provider: 'local' },
  },
})
