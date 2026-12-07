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
    { path: '/about', component: lazy('AboutView', 'About'), props: { title: 'About' } },
    { path: '/library/:path(.*)*', component: lazy('LibraryView', 'Song Library'), props: { title: 'Song Library' } },
  ],
  scrollBehavior: () => ({ top: 0 }),
})
