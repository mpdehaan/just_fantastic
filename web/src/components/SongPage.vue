<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// A song's page: the learn PDF's header, a play triangle, and a selector of
// views, one per part of the learn packet: the whole song's piano roll, its pages
// (a page per section, as the PDF splits them), the chord chart, the chord
// changes, the chord sequence and the scales; Simplified shows the simplified
// packet. The view, page and switch are in the address (?view=pages&page=1&simple=1)
// and remembered for each song. The printer icon offers the PDFs, this view's first.
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getJSON, postJSON } from '../api'
import { play, sounding } from '../audio/engine'
import { degreeColor, darkTextOn } from '../theme'
import PageFrame from './PageFrame.vue'
import AccompanyButton from './AccompanyButton.vue'
import { accompaniedEvents } from '../accompany'
import PlayButton from './PlayButton.vue'
import LibraryConfirmDelete from './LibraryConfirmDelete.vue'
import SongStar from './SongStar.vue'
import LibraryRename from './LibraryRename.vue'
import LibraryTrail from './LibraryTrail.vue'
import SongChangesView from './SongChangesView.vue'
import SongChartView from './SongChartView.vue'
import SongLearnPages from './SongLearnPages.vue'
import SongScalesView from './SongScalesView.vue'
import SongSequenceView from './SongSequenceView.vue'
import SongPrintMenu from './SongPrintMenu.vue'
import SongRoll from './SongRoll.vue'
import { clock, type LearnData, type SongView } from './libraryTypes'

const props = defineProps<{ path: string; favorite?: boolean }>()
const emit = defineEmits<{ changed: [go?: string] }>()
const view = ref<SongView | null>(null)
const error = ref('')
const renamer = ref<InstanceType<typeof LibraryRename> | null>(null)
const deleting = ref(false)
const owner = computed(() => `song:${props.path}`)

// ---- which view: in the address, else remembered for this song, else the whole song
const VIEWS = [
  { id: 'song', name: 'Whole song', print: 'roll' },
  { id: 'pages', name: 'Sections', print: 'learn' },
  { id: 'chart', name: 'Chord Chart', print: 'chords' },
  { id: 'changes', name: 'Chord Changes', print: 'learn' },
  { id: 'sequence', name: 'Chord Sequence', print: 'key' },
  { id: 'scales', name: 'Scales', print: 'learn' },
] as const
type ViewId = (typeof VIEWS)[number]['id']
const route = useRoute()
const router = useRouter()
const remembered = () => JSON.parse(localStorage.getItem(`songview:${props.path}`) ?? '{}') as { view?: ViewId; page?: number; simple?: boolean }
const current = computed<ViewId>(() => (VIEWS.some((v) => v.id === route.query.view) ? route.query.view as ViewId
  : remembered().view ?? 'song'))
const page = computed(() => Number(route.query.page ?? remembered().page ?? 0) || 0)
const simple = computed(() => (route.query.simple !== undefined ? route.query.simple === '1' : !!remembered().simple))
function choose(change: { view?: ViewId; page?: number; simple?: boolean }) {
  const next = { view: current.value, page: page.value, simple: simple.value, ...change }
  if (change.view && change.view !== current.value && change.page === undefined) next.page = 0
  localStorage.setItem(`songview:${props.path}`, JSON.stringify(next))
  router.replace({ query: { ...route.query, view: next.view, page: String(next.page), simple: next.simple ? '1' : '0' } })
}
const printKind = computed(() => {
  const kind = VIEWS.find((v) => v.id === current.value)?.print ?? 'learn'
  return simple.value && (kind === 'learn' || kind === 'roll') ? 'learn_simple' : kind
})

// ---- the data: the whole song's roll, and (for the other views) the learn packet
const learn = ref<LearnData | null>(null)
const learnFor = ref('')
async function loadLearn() {
  const want = `${props.path}|${simple.value}`
  if (current.value === 'song' || learnFor.value === want) return
  learnFor.value = want
  learn.value = null
  try {
    learn.value = await getJSON<LearnData>(`/api/library/song/learn?path=${encodeURIComponent(props.path)}&simple=${simple.value}`)
  } catch (e) {
    error.value = e instanceof Error ? e.message : String(e)
  }
}
watch([() => props.path, simple], async ([path]) => {
  error.value = ''
  try {
    view.value = await getJSON<SongView>(`/api/library/song/view?path=${encodeURIComponent(path)}&simple=${simple.value}`)
  } catch (e) {
    view.value = null
    error.value = e instanceof Error ? e.message : String(e)
  }
  loadLearn()
}, { immediate: true })
watch(current, loadLearn)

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
async function playSong() {
  if (!view.value) return
  play(owner.value, await accompaniedEvents(view.value, props.path, simple.value))
}
// a new accompaniment choice while the song plays: start it again in the new way
function accompanyChanged() { if (sounding.playing === owner.value) playSong() }
</script>

<template>
  <div v-if="error && !view" class="missing">{{ error }}</div>
  <div v-else-if="view" class="song-page">
    <PageFrame :title="view.title" :detail="category" landscape>
      <template #tools><AccompanyButton @changed="accompanyChanged" /></template>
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
      <div class="views">
        <nav class="seg" aria-label="What to look at">
          <button v-for="v in VIEWS" :key="v.id" :class="{ on: v.id === current }" @click="choose({ view: v.id })">{{ v.name }}</button>
        </nav>
        <label class="simple"><input type="checkbox" :checked="simple" @change="choose({ simple: !simple })" /> Simplified
          <span>plain triads, easy left hand</span></label>
      </div>
      <div v-if="error" class="error">{{ error }}</div>
      <SongRoll v-if="current === 'song'" :view="view" :owner="owner" />
      <div v-else-if="!learn" class="loading">Working out the learn packet…</div>
      <template v-else>
        <SongLearnPages v-if="current === 'pages'" :learn="learn" :owner="owner" :page="page" :path="path" :simple="simple" @page="(n) => choose({ page: n })" />
        <SongChartView v-else-if="current === 'chart'" :chart="learn.chart" :owner="owner" />
        <SongChangesView v-else-if="current === 'changes'" :changes="learn.changes" :owner="owner" />
        <template v-else-if="current === 'sequence'">
          <SongSequenceView v-if="learn.sequence" :sequence="learn.sequence" :tempos="learn.printed.tempos" :owner="owner" />
          <p v-else class="loading">This song has no chords.</p>
        </template>
        <SongScalesView v-else-if="current === 'scales'" :scales="learn.scales" :owner="owner" />
      </template>
      <template #print><SongPrintMenu :path="path" :current="printKind" /></template>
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
.views { display: flex; align-items: center; gap: 18px; flex-wrap: wrap; margin: 0 0 22px; }
.seg { display: inline-flex; background: #f2f2ef; border-radius: 9px; padding: 3px; flex-wrap: wrap; }
.seg button { border: none; background: none; padding: 7px 14px; border-radius: 7px; font-size: 14px; cursor: pointer; color: #1a1a1a; }
.seg button:hover { color: #3d63dd; }
.seg button.on { background: #fff; box-shadow: 0 1px 2px rgba(0, 0, 0, 0.12); font-weight: 700; color: #1a1a1a; }
.simple { display: flex; align-items: center; gap: 7px; font-size: 14px; cursor: pointer; }
.simple span { font-size: 12px; color: #6b6b6b; }
.loading { color: #6b6b6b; font-size: 14px; }
.error, .missing { background: #fdecec; color: #b42318; border-radius: 7px; padding: 10px 14px; font-size: 13.5px; margin-bottom: 14px; }
.missing { max-width: 600px; margin: 40px 0; }
.rename-btn.danger { color: #c62f33; }
</style>
