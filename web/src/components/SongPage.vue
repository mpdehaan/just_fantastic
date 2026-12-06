<!-- just_fantastic: learn music at the keyboard | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// A song's page: the learn PDF's header, a play triangle, its piano roll
// (lighting up as it plays) and its chords; the printer icon offers its PDFs.
import { computed, ref, watch } from 'vue'
import { getJSON, postJSON } from '../api'
import { play, sounding } from '../audio/engine'
import { degreeColor, darkTextOn } from '../theme'
import PageFrame from './PageFrame.vue'
import PlayButton from './PlayButton.vue'
import LibraryConfirmDelete from './LibraryConfirmDelete.vue'
import SongStar from './SongStar.vue'
import LibraryRename from './LibraryRename.vue'
import LibraryTrail from './LibraryTrail.vue'
import SongChords from './SongChords.vue'
import SongPrintMenu from './SongPrintMenu.vue'
import SongRoll from './SongRoll.vue'
import { clock, songEvents, type SongView } from './libraryTypes'

const props = defineProps<{ path: string; favorite?: boolean }>()
const emit = defineEmits<{ changed: [go?: string] }>()
const view = ref<SongView | null>(null)
const error = ref('')
const renamer = ref<InstanceType<typeof LibraryRename> | null>(null)
const deleting = ref(false)
const owner = computed(() => `song:${props.path}`)

watch(() => props.path, async (path) => {
  view.value = null
  error.value = ''
  try {
    view.value = await getJSON<SongView>(`/api/library/song/view?path=${encodeURIComponent(path)}`)
  } catch (e) {
    error.value = e instanceof Error ? e.message : String(e)
  }
}, { immediate: true })

const category = computed(() => view.value?.trail[view.value.trail.length - 2]?.name ?? 'Song Library')
const headline = computed(() => {
  const v = view.value
  if (!v) return ''
  return [v.artist, v.tempo ? `Tempo ${v.tempo}` : '', v.estimated ? 'estimated chords' : ''].filter(Boolean).join('   ·   ')
})
const keyChip = computed(() => view.value ? `${view.value.key.tonic} ${view.value.key.scale}` : '')
const playing = computed(() => sounding.playing === owner.value)

async function rename(name: string) {
  try {
    const r = await postJSON<{ path: string }>('/api/library/rename', { path: props.path, name })
    emit('changed', r.path)
  } catch (e) {
    error.value = e instanceof Error ? e.message : String(e)
  }
}
function playSong() { if (view.value) play(owner.value, songEvents(view.value)) }
</script>

<template>
  <div v-if="error && !view" class="missing">{{ error }}</div>
  <div v-else-if="view" class="song-page">
    <PageFrame :title="view.title" :detail="category" landscape>
      <template #left>
        <LibraryTrail :trail="view.trail" />
        <div class="headline">{{ headline }}</div>
      </template>
      <div class="titlebar">
        <PlayButton :owner="owner" :label="view.title" :size="40" @play="playSong" />
        <div class="t">
          <h2><LibraryRename ref="renamer" :name="view.title" @rename="rename" /><SongStar :path="path" :favorite="!!favorite" :size="22" /></h2>
          <div class="sub">
            <span class="chip" :style="{ background: degreeColor(1), color: darkTextOn(1) ? '#1a1a1a' : '#fff' }">{{ keyChip }}</span>
            <span class="clock">{{ playing ? `${clock(sounding.progress)} / ` : '' }}{{ clock(view.length) }}</span>
            <button class="rename-btn" @click="renamer?.start()">Rename</button>
            <button class="rename-btn danger" @click="deleting = true">Delete</button>
          </div>
        </div>
      </div>
      <div v-if="error" class="error">{{ error }}</div>
      <SongRoll :view="view" :owner="owner" />
      <h3>Chords</h3>
      <SongChords :view="view" :owner="`chord:${path}`" />
      <template #print><SongPrintMenu :path="path" /></template>
    </PageFrame>
  </div>
  <LibraryConfirmDelete v-if="deleting" :path="path" @deleted="(parent) => { deleting = false; emit('changed', parent) }"
    @cancel="deleting = false" />
</template>

<style scoped>
.song-page { position: relative; max-width: 1160px; margin: 0; }
.headline { font-size: 14px; color: #6b6b6b; margin-top: 10px; }
.titlebar { display: flex; align-items: center; gap: 16px; margin: 4px 0 22px; }
.t { min-width: 0; }
h2 { font-size: 28px; font-weight: 400; margin: 0; display: flex; align-items: center; gap: 6px; }
.sub { display: flex; align-items: center; gap: 12px; margin-top: 6px; }
.chip { font-size: 12px; font-weight: 700; padding: 2px 9px; border-radius: 999px; }
.clock { font-size: 13px; color: #6b6b6b; font-variant-numeric: tabular-nums; }
.rename-btn { border: none; background: none; color: #6b6b6b; font-size: 13px; cursor: pointer; padding: 0; text-decoration: underline; text-underline-offset: 3px; }
.rename-btn:hover { color: #3d63dd; }
h3 { font-size: 11.5px; letter-spacing: 0.07em; text-transform: uppercase; color: #9a9a96; margin: 30px 0 12px; }
.error, .missing { background: #fdecec; color: #b42318; border-radius: 7px; padding: 10px 14px; font-size: 13.5px; margin-bottom: 14px; }
.missing { max-width: 600px; margin: 40px 0; }
.rename-btn.danger { color: #c62f33; }
</style>
