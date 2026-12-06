<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// Searching the whole library: a search field and a "Favorites only" switch.
// While either is in use the results replace the category's page.
import { ref, watch } from 'vue'
import { RouterLink } from 'vue-router'
import { accompaniedEvents } from '../accompany'
import { getJSON } from '../api'
import { play } from '../audio/engine'
import { libraryVersion } from '../nav'
import PlayButton from './PlayButton.vue'
import SongStar from './SongStar.vue'
import { clock, libraryLink, type SongSummary, type SongView } from './libraryTypes'

const query = defineModel<string>('query', { default: '' })
const favorites = defineModel<boolean>('favorites', { default: false })
const results = ref<(SongSummary & { where: string; favorite: boolean })[]>([])
const total = ref(0)

let timer = 0
async function run() {
  if (!query.value.trim() && !favorites.value) { results.value = []; total.value = 0; return }
  const r = await getJSON<{ songs: typeof results.value; total: number }>(
    `/api/library/search?q=${encodeURIComponent(query.value)}&favorites=${favorites.value}`)
  results.value = r.songs
  total.value = r.total
}
watch([query, favorites], () => { clearTimeout(timer); timer = window.setTimeout(run, 150) }, { immediate: true })
watch(libraryVersion, run)

async function playSong(path: string) {
  const view = await getJSON<SongView>(`/api/library/song/view?path=${encodeURIComponent(path)}`)
  play(`song:${path}`, await accompaniedEvents(view, path))
}
</script>

<template>
  <div class="search">
    <div class="bar">
      <label class="field">
        <svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="6.5" /><path d="M16 16l4.5 4.5" /></svg>
        <input v-model="query" type="search" placeholder="Search songs: title, artist, key or category" spellcheck="false" />
      </label>
      <button class="fav" :class="{ on: favorites }" :aria-pressed="favorites" @click="favorites = !favorites">
        <svg viewBox="0 0 24 24"><path d="M12 3.4l2.6 5.5 6 .8-4.4 4.1 1.1 5.9L12 16.8l-5.3 2.9 1.1-5.9L3.4 9.7l6-.8z" /></svg>
        Favorites only
      </button>
    </div>
    <div v-if="query.trim() || favorites" class="results">
      <div class="count">
        {{ total === 0 ? 'No songs found' : total === 1 ? '1 song' : `${total} songs` }}{{ total > results.length ? `, the first ${results.length} shown` : '' }}
        <button class="clear" @click="query = ''; favorites = false">Clear</button>
      </div>
      <table v-if="results.length" class="songs">
        <thead><tr><th class="p"></th><th>Title</th><th>Artist</th><th>Key</th><th>Category</th><th class="num">Length</th><th class="s"></th></tr></thead>
        <tbody>
          <tr v-for="s in results" :key="s.path">
            <td class="p"><PlayButton :owner="`song:${s.path}`" :label="s.title" :size="22" @play="playSong(s.path)" /></td>
            <td class="title"><RouterLink :to="libraryLink(s.path)">{{ s.title }}</RouterLink></td>
            <td class="muted">{{ s.artist }}</td>
            <td class="muted">{{ s.key }}</td>
            <td class="muted">{{ s.where }}</td>
            <td class="num muted">{{ clock(s.seconds) }}</td>
            <td class="s"><SongStar :path="s.path" :favorite="s.favorite" :size="17" /></td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<style scoped>
.search { margin-bottom: 22px; }
.bar { display: flex; gap: 10px; align-items: center; }
.field { flex: 1; display: flex; align-items: center; gap: 8px; border: 1px solid #d8d8d4; border-radius: 9px; padding: 0 12px; background: #fff; }
.field:focus-within { border-color: #3d63dd; box-shadow: 0 0 0 3px rgba(61, 99, 221, 0.15); }
.field svg { width: 17px; height: 17px; fill: none; stroke: #8a8a86; stroke-width: 1.8; stroke-linecap: round; flex: none; }
.field input { flex: 1; border: none; outline: none; font: inherit; font-size: 14.5px; padding: 10px 0; background: none; }
.fav { display: flex; align-items: center; gap: 7px; border: 1px solid #d8d8d4; background: #fff; border-radius: 9px; padding: 9px 13px;
  font-size: 14px; cursor: pointer; white-space: nowrap; color: #1a1a1a; }
.fav svg { width: 16px; height: 16px; fill: none; stroke: #b5b5b0; stroke-width: 1.7; stroke-linejoin: round; }
.fav:hover { border-color: #e2a203; }
.fav.on { background: #fdf6e3; border-color: #e2a203; font-weight: 700; }
.fav.on svg { fill: #f5b800; stroke: #e2a203; }
.results { margin-top: 18px; }
.count { font-size: 13px; color: #6b6b6b; margin-bottom: 10px; display: flex; gap: 12px; align-items: center; }
.clear { border: none; background: none; color: #3d63dd; cursor: pointer; font-size: 13px; padding: 0; }
.songs { width: 100%; border-collapse: collapse; font-size: 14px; }
.songs th { text-align: left; font-size: 11.5px; font-weight: 400; color: #9a9a96; padding: 0 10px 8px; border-bottom: 1px solid #1a1a1a; }
.songs td { padding: 9px 10px; border-bottom: 1px solid #ececea; vertical-align: middle; }
.songs .p { width: 36px; padding-left: 2px; padding-right: 0; }
.songs .s { width: 40px; text-align: right; }
.title a { color: #1a1a1a; text-decoration: none; font-weight: 700; }
.title a:hover { color: #3d63dd; }
.muted { color: #6b6b6b; }
.num { text-align: right; }
</style>
