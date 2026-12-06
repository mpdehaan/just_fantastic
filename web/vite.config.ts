// just_fantastic: music theory and song explorer
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vite'

// The built app goes into the Python package, which serves it (just_fantastic serve).
// In development (npm run dev) the API is proxied to a running server on port 8765.
export default defineConfig({
  plugins: [vue()],
  build: { outDir: '../src/just_fantastic/server/static', emptyOutDir: true },
  server: { proxy: { '/api': 'http://127.0.0.1:8765' } },
})
