// just_fantastic: music theory and song explorer
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

import { createRouter, createWebHistory } from 'vue-router'
import ScalesView from './views/ScalesView.vue'

// A section's view once its file exists (views/ChordsView.vue ...), else "on its way".
const views = import.meta.glob(['./views/*View.vue', '!./views/ScalesView.vue'])
const lazy = (name: string, _title: string) => views[`./views/${name}.vue`] ?? (() => import('./views/ComingSoon.vue'))

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/scales' },
    { path: '/scales/:page?', component: ScalesView },
    { path: '/chords/:key?/:scale?', component: lazy('ChordsView', 'Chords'), props: { title: 'Chords' } },
    { path: '/circle/:view?/:item?', component: lazy('CircleView', 'Circle of 5ths'), props: { title: 'Circle of 5ths' } },
    { path: '/circle-scales/:key?', component: lazy('CircleScalesView', 'Circle of 5ths Scales'), props: { title: 'Circle of 5ths Scales' } },
    { path: '/accompaniment/:sheet?/:style?', component: lazy('AccompanimentView', 'Accompaniment'), props: { title: 'Accompaniment' } },
    { path: '/songwriting/:page?', component: lazy('SongwritingView', 'Songwriting'), props: { title: 'Songwriting' } },
    { path: '/drumming/:page?', component: lazy('DrummingView', 'Drumming'), props: { title: 'Drumming' } },
    { path: '/drum-styles/:sheet?/:page?', component: lazy('DrumStylesView', 'Drum Styles'), props: { title: 'Drum Styles' } },
    { path: '/arrangement/:page?', component: lazy('ArrangementView', 'Arrangement'), props: { title: 'Arrangement' } },
    { path: '/orchestration/:page?', component: lazy('ArrangementView', 'Orchestration'),
      props: { title: 'Orchestration', section: 'orchestration' } },
    { path: '/about', component: lazy('AboutView', 'About'), props: { title: 'About' } },
    { path: '/library/:path(.*)*', component: lazy('LibraryView', 'Song Library'), props: { title: 'Song Library' } },
  ],
  scrollBehavior: () => ({ top: 0 }),
})

// After the app is rebuilt, an open tab still names the old page files, which are gone:
// opening a section it had not loaded yet fails and nothing happens. Load the address
// afresh instead (once per address, so a real failure does not reload for ever).
router.onError((err, to) => {
  const stale = /dynamically imported module|Importing a module script failed|error loading dynamically imported|Unable to preload CSS|Failed to fetch/i
  if (!stale.test(String(err?.message ?? err))) return
  const key = `jf-reload:${to.fullPath}`
  if (sessionStorage.getItem(key)) return
  sessionStorage.setItem(key, '1')
  window.location.assign(to.fullPath)
})
