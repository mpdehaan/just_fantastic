// just_fantastic: music theory and song explorer
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

import { createApp } from 'vue'
import App from './App.vue'
import { router } from './router'
import { loadTheme } from './theme'

loadTheme().catch(() => {}) // the built-in colors match until the server's arrive
createApp(App).use(router).mount('#app')
