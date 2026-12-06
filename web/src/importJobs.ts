// just_fantastic: music theory and song explorer
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

// Imports from addresses run on the server in the background. This keeps the
// latest one in view: it polls the server while it runs, refreshes the
// sidebar's library as songs arrive, and opens or hides the progress panel.
// (A reload picks a running import up again.)
import { reactive } from 'vue'
import { getJSON, postJSON } from './api'
import { libraryVersion } from './nav'

export interface ImportItem { url: string; status: string; detail: string; seconds?: number }
export interface ImportJob {
  id: string; category: string; items: ImportItem[]; total: number; done: number; added: number
  finished: boolean; cancelled: boolean
}

export const imports = reactive({
  job: null as ImportJob | null,
  panel: false, // the progress panel is open
  dismissed: false, // the finished import's chip was closed
})

let timer = 0
let lastAdded = 0

async function poll() {
  if (!imports.job) return
  try {
    imports.job = await getJSON<ImportJob>(`/api/library/import/jobs/${imports.job.id}`)
  } catch {
    clearInterval(timer)
    return
  }
  if (imports.job.added !== lastAdded) {
    lastAdded = imports.job.added
    libraryVersion.value++
  }
  if (imports.job.finished) clearInterval(timer)
}

function watch(job: ImportJob) {
  imports.job = job
  imports.dismissed = false
  lastAdded = job.added
  clearInterval(timer)
  if (!job.finished) timer = window.setInterval(poll, 600)
}

/** Start importing ``urls`` into ``category`` and show the progress panel. */
export async function startImport(category: string, urls: string[], title = '', artist = '') {
  const { job } = await postJSON<{ job: string }>('/api/library/import/urls', { category, urls, title, artist })
  watch(await getJSON<ImportJob>(`/api/library/import/jobs/${job}`))
  imports.panel = true
}

export async function cancelImport() {
  if (!imports.job) return
  imports.job = await postJSON<ImportJob>(`/api/library/import/jobs/${imports.job.id}/cancel`, {})
}

/** After a reload, show an import that is still running (?imports=1 also opens its panel). */
export async function resumeImports() {
  try {
    const jobs = await getJSON<ImportJob[]>('/api/library/import/jobs')
    const running = jobs.find((j) => !j.finished)
    if (running) watch(running)
    if (running && new URLSearchParams(location.search).has('imports')) imports.panel = true
  } catch { /* the library will say what's wrong */ }
}
