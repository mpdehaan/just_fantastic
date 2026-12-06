<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The import that runs in the background: a small chip in the corner while it
// runs ("Importing 3 of 10…"), and, when opened, a panel with every address and
// what happened to it, a countdown while a site asks to wait, and Cancel.
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import { cancelImport, imports } from '../importJobs'
import { libraryLink } from './libraryTypes'

const job = computed(() => imports.job)
const showChip = computed(() => !!job.value && !imports.panel && !(job.value.finished && imports.dismissed))
const LABELS: Record<string, string> = {
  queued: 'Waiting its turn', downloading: 'Downloading…', added: 'Added', skipped: 'Already in the library',
  failed: 'Not imported', cancelled: 'Cancelled',
}
function label(status: string, seconds?: number) {
  return status === 'waiting' ? `Waiting ${seconds ?? ''} s (the site asks for a pause)` : LABELS[status] ?? status
}
const summary = computed(() => {
  const j = job.value
  if (!j) return ''
  if (!j.finished) return `Importing ${Math.min(j.done + 1, j.total)} of ${j.total}…`
  const failed = j.items.filter((i) => i.status === 'failed').length
  return [`${j.added} added`, failed ? `${failed} not imported` : '', j.cancelled ? 'cancelled' : ''].filter(Boolean).join(', ')
})
</script>

<template>
  <button v-if="showChip" class="chip" :class="{ done: job!.finished }" @click="imports.panel = true">
    <span v-if="!job!.finished" class="spin" />
    <svg v-else viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" /></svg>
    {{ summary }}
    <span v-if="job!.finished" class="close" role="button" aria-label="Dismiss" @click.stop="imports.dismissed = true">×</span>
  </button>

  <div v-if="imports.panel && job" class="backdrop" @click.self="imports.panel = false">
    <div class="panel" role="dialog" aria-modal="true" aria-labelledby="progress-title">
      <header>
        <div>
          <div id="progress-title" class="title">{{ job.finished ? 'Import finished' : 'Importing songs' }}</div>
          <div class="sub">{{ summary }}</div>
        </div>
        <button class="x" aria-label="Close" title="Close (the import carries on)" @click="imports.panel = false">×</button>
      </header>
      <div class="bar"><div class="fill" :style="{ width: (100 * job.done / job.total) + '%' }" /></div>
      <ol class="items">
        <li v-for="(it, i) in job.items" :key="i" :class="it.status">
          <span class="mark" />
          <div class="text">
            <div class="url">{{ it.url }}</div>
            <div class="state">
              {{ label(it.status, it.seconds) }}
              <RouterLink v-if="(it.status === 'added' || it.status === 'skipped') && it.detail" :to="libraryLink(it.detail)"
                @click="imports.panel = false">open</RouterLink>
              <span v-if="it.status === 'failed'" class="why">{{ it.detail }}</span>
            </div>
          </div>
        </li>
      </ol>
      <footer>
        <button v-if="!job.finished" class="ghost" @click="cancelImport">Cancel the rest</button>
        <button class="primary" @click="imports.panel = false">{{ job.finished ? 'Done' : 'Hide' }}</button>
      </footer>
    </div>
  </div>
</template>

<style scoped>
.chip { position: fixed; right: 22px; bottom: 22px; z-index: 40; display: flex; align-items: center; gap: 9px; background: #1a1a1a;
  color: #fff; border: none; border-radius: 999px; padding: 10px 16px; font-size: 14px; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2); cursor: pointer; }
.chip.done { background: #fff; color: #1a1a1a; border: 1px solid #d8d8d4; }
.chip svg { width: 16px; height: 16px; fill: none; stroke: #30a46c; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; }
.chip .close { margin-left: 4px; color: #9a9a96; font-size: 17px; line-height: 1; }
.spin { width: 13px; height: 13px; border-radius: 50%; border: 2px solid rgba(255, 255, 255, 0.35); border-top-color: #fff; animation: spin 0.8s linear infinite; }
@keyframes spin { to { transform: rotate(360deg) } }
.backdrop { position: fixed; inset: 0; background: rgba(20, 20, 18, 0.32); display: grid; place-items: center; z-index: 50; padding: 20px; }
.panel { width: min(620px, 100%); max-height: 86vh; display: flex; flex-direction: column; background: #fff; border-radius: 10px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.22); padding: 22px 24px 18px; }
header { display: flex; justify-content: space-between; align-items: flex-start; }
.title { font-size: 19px; font-weight: 700; }
.sub { font-size: 13px; color: #6b6b6b; margin-top: 3px; }
.x { border: none; background: none; font-size: 24px; line-height: 1; color: #6b6b6b; cursor: pointer; padding: 0 4px; }
.bar { height: 4px; background: #efefec; border-radius: 2px; margin: 14px 0 10px; overflow: hidden; }
.fill { height: 100%; background: #3d63dd; transition: width 300ms; }
.items { list-style: none; padding: 0; margin: 0; overflow: auto; }
.items li { display: flex; gap: 12px; align-items: flex-start; padding: 9px 2px; border-bottom: 1px solid #efefec; }
.mark { width: 9px; height: 9px; border-radius: 50%; background: #d8d8d4; margin-top: 6px; flex: none; }
li.downloading .mark, li.waiting .mark { background: #3d63dd; animation: pulse 0.9s ease-in-out infinite alternate; }
li.added .mark { background: #30a46c; }
li.skipped .mark { background: #8b8d98; }
li.failed .mark { background: #e5484d; }
@keyframes pulse { from { opacity: 1 } to { opacity: 0.3 } }
.text { min-width: 0; flex: 1; }
.url { font-size: 13.5px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.state { font-size: 12.5px; color: #6b6b6b; margin-top: 2px; display: flex; gap: 8px; flex-wrap: wrap; }
.state a { color: #3d63dd; text-decoration: none; }
.why { color: #b42318; }
footer { display: flex; justify-content: flex-end; gap: 8px; margin-top: 16px; }
.ghost, .primary { font-size: 14px; padding: 8px 16px; border-radius: 7px; cursor: pointer; }
.ghost { border: 1px solid #d8d8d4; background: #fff; }
.primary { border: 1px solid #1a1a1a; background: #1a1a1a; color: #fff; font-weight: 700; }
</style>
