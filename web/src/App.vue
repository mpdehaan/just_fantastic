<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The app: a sidebar that opens and closes, with every section as a tree of
// its pages (each node opens and closes; all can be opened or closed at once),
// and the page.
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { RouterLink, RouterView, useRoute, useRouter } from 'vue-router'
import { getJSON } from './api'
import { sounding } from './audio/engine'
import ImportProgress from './components/ImportProgress.vue'
import NavNodeView from './components/NavNode.vue'
import { resumeImports } from './importJobs'
import type { CategoryNode } from './components/libraryTypes'
import { libraryLink } from './components/libraryTypes'
import { allIds, ancestorsOf, favoritesOnly, libraryVersion, open as opened, withIds, type NavNode } from './nav'
import { canDrop, dropOn, libraryPathOf } from './libraryDrag'

const open = ref(localStorage.getItem('sidebar') !== 'closed')
watch(open, (v) => localStorage.setItem('sidebar', v ? 'open' : 'closed'))

// The pages are laid out at the PDFs' proportions (1160 wide). On a bigger
// window a page is zoomed up to use the space, like zooming a PDF, but only as
// far as it still fits the window's height: the whole page stays in view. A page
// taller than the window even at its normal size stays at its normal size.
const route = useRoute()
const mainEl = ref<HTMLElement | null>(null)
const stageEl = ref<HTMLElement | null>(null)
const mainWidth = ref(0)
const viewHeight = ref(window.innerHeight)
const pageHeight = ref(0) // the page's height at its normal size
const zoom = ref(1)
const PAD = 86 + 14 // the main area's padding, top (26) and bottom (60), and a little room: a fitted page never scrolls
// If the zoom ever goes back to a value it had a moment ago (A, B, A: a page whose size
// depends on the zoom), it settles on the smaller of the two until the window changes.
let recent: { z: number; t: number }[] = []
let settled: number | null = null
function fit() {
  const design = Number(route.meta.design ?? 1160)
  const byWidth = (mainWidth.value - 60) / design
  const byHeight = pageHeight.value ? (viewHeight.value - PAD) / pageHeight.value : byWidth
  let next = Math.max(1, Math.min(2.2, byWidth, byHeight))
  if (settled !== null) next = Math.min(next, settled)
  // a dead zone, so rounding can never make the zoom flutter
  if (!(Math.abs(next - zoom.value) > 0.01 || (next === 1) !== (zoom.value === 1))) return
  const now = performance.now()
  recent = recent.filter((r) => now - r.t < 1500)
  if (recent.some((r) => Math.abs(r.z - next) <= 0.01)) {
    settled = Math.min(next, zoom.value)
    next = settled
  }
  recent.push({ z: next, t: now })
  zoom.value = next
}
// While zoomed, the page is laid out at exactly its normal width, so zooming
// never reflows it (a reflow would change its height, and so the zoom: the page
// would bounce). At normal size it simply takes the width it has.
const stageStyle = computed(() => zoom.value > 1
  ? { zoom: zoom.value, width: `${Number(route.meta.design ?? 1160)}px` }
  : { zoom: 1 })
let observer: ResizeObserver | null = null
const onResize = () => { viewHeight.value = window.innerHeight; settled = null; recent = []; fit() }
onMounted(() => {
  observer = new ResizeObserver((entries) => {
    for (const entry of entries) {
      if (entry.target === mainEl.value) mainWidth.value = entry.contentRect.width + 60
      // the stage is drawn zoomed, so its normal height is what's measured divided by the zoom
      if (entry.target === stageEl.value) {
        const h = stageEl.value!.getBoundingClientRect().height / zoom.value
        if (Math.abs(h - pageHeight.value) > 1) pageHeight.value = h
      }
    }
    fit()
  })
  if (mainEl.value) observer.observe(mainEl.value)
  if (stageEl.value) observer.observe(stageEl.value)
  window.addEventListener('resize', onResize)
})
onBeforeUnmount(() => { observer?.disconnect(); window.removeEventListener('resize', onResize) })

const ICONS: Record<string, string> = {
  scales: 'M3 17h3v-4H3zm5 0h3V9H8zm5 0h3V6h-3zm5 0h3V3h-3z',
  chords: 'M4 4h16v16H4zM9 4v9M15 4v9M4 13h16',
  circle: 'M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18M12 8a4 4 0 1 0 0 8a4 4 0 1 0 0-8',
  'circle-scales': 'M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18M12 3v4M21 12h-4M12 21v-4M3 12h4',
  accompaniment: 'M3 18h4V8H3zM10 18h4V4h-4zM17 18h4v-7h-4z',
  songwriting: 'M5 20l3-1 10-10-2-2L6 17zM14.5 5.5l2 2M4 4h8M4 8h5',
  drumming: 'M4 10a8 3 0 1 0 16 0a8 3 0 1 0-16 0M4 10v6a8 3 0 0 0 16 0v-6M7 3l4 6M17 3l-4 6',
  'drum-styles': 'M3 5h18M3 5v14h18V5M9 5v14M15 5v14M3 12h18',
  arrangement: 'M3 18h18M5 18V9M9 18V5M13 18V8M17 18v-6M5 9h0M3 6l2 3 2-3',
  orchestration: 'M9 18V5l11-2v13M9 18a3 3 0 1 1-6 0a3 3 0 1 1 6 0M20 16a3 3 0 1 1-6 0a3 3 0 1 1 6 0',
  library: 'M4 5h6l2 2h8v12H4z',
}
interface Section { id: string; title: string; to: string; children: NavNode[] }
const study = ref<Section[]>([
  { id: 'scales', title: 'Scales', to: '/scales', children: [] },
  { id: 'chords', title: 'Chords', to: '/chords', children: [] },
  { id: 'circle', title: 'Circle of 5ths', to: '/circle', children: [] },
  { id: 'circle-scales', title: 'Circle of 5ths Scales', to: '/circle-scales', children: [] },
  { id: 'accompaniment', title: 'Accompaniment', to: '/accompaniment', children: [] },
  { id: 'songwriting', title: 'Songwriting', to: '/songwriting', children: [] },
  { id: 'drumming', title: 'Drumming', to: '/drumming', children: [] },
  { id: 'drum-styles', title: 'Drum Styles', to: '/drum-styles', children: [] },
  { id: 'arrangement', title: 'Arrangement', to: '/arrangement', children: [] },
])
const library = ref<NavNode[]>([])
function onlyFavorites(nodes: NavNode[]): NavNode[] {
  return nodes.flatMap((n) => {
    if (n.kind === 'song') return n.favorite ? [n] : []
    const kids = onlyFavorites(n.children ?? [])
    return kids.length ? [{ ...n, children: kids }] : []
  })
}
const sections = computed<Section[]>(() => [...study.value,
  { id: 'library', title: 'Song Library', to: '/library', children: favoritesOnly.value ? onlyFavorites(library.value) : library.value }])

function libraryNodes(cat: CategoryNode, parent: string): NavNode[] {
  const categories: NavNode[] = cat.categories.map((c) => {
    const kids = libraryNodes(c, parent)
    return { id: `${parent}/${c.path}`, title: c.name, to: libraryLink(c.path), kind: 'category', path: c.path,
      children: kids.length ? kids : undefined }
  })
  const songs: NavNode[] = cat.songs.map((s) => ({ id: `${parent}/${s.path}`, title: s.title, to: libraryLink(s.path), kind: 'song',
    favorite: s.favorite, path: s.path }))
  return [...categories, ...songs]
}
async function loadLibrary() {
  try { library.value = libraryNodes(await getJSON<CategoryNode>('/api/library'), '/Song Library') } catch { /* shown on the page */ }
}
onMounted(async () => {
  const nav = await getJSON<{ sections: { id: string; title: string; to: string; children: Omit<NavNode, 'id'>[] }[] }>('/api/nav')
  study.value = nav.sections.map((s) => ({ ...s, children: withIds(s.children, `/${s.title}`) }))
  await loadLibrary()
  revealCurrent()
  resumeImports()
})
watch(libraryVersion, loadLibrary)

const router = useRouter()
const topOver = ref(false)
function topDragOver(e: DragEvent, s: Section) {
  if (s.id !== 'library' || !canDrop('')) return
  e.preventDefault()
  topOver.value = true
}
function topDrop(e: DragEvent, s: Section) {
  topOver.value = false
  if (s.id === 'library') dropOn(e, '', router, libraryPathOf(route.path))
}
const sectionId = (s: Section) => `/${s.title}`
const inSection = (s: Section) => route.path === s.to || route.path.startsWith(s.to + '/')
function toggleSection(s: Section) {
  const id = sectionId(s)
  if (opened.has(id)) opened.delete(id)
  else opened.add(id)
}
/** Open the branches down to the page being shown. */
function revealCurrent() {
  for (const s of sections.value) {
    if (!inSection(s)) continue
    opened.add(sectionId(s))
    for (const id of ancestorsOf(s.children, decodeURIComponent(route.path)) ?? []) opened.add(id)
  }
}
watch(() => route.path, revealCurrent)
watch(() => route.path, () => { settled = null; recent = [] })
function expandAll() {
  for (const s of sections.value) {
    opened.add(sectionId(s))
    for (const id of allIds(s.children)) opened.add(id)
  }
}
function collapseAll() { opened.clear() }
</script>

<template>
  <div class="app" :class="{ closed: !open }">
    <aside class="sidebar">
      <div class="brand">
        <button class="toggle" :title="open ? 'Close the sidebar' : 'Open the sidebar'" @click="open = !open">
          <svg viewBox="0 0 24 24"><path d="M4 6h16M4 12h16M4 18h16" /></svg>
        </button>
        <span v-if="open" class="name">just_fantastic</span>
      </div>
      <div v-if="open" class="tree-tools">
        <button title="Expand everything" @click="expandAll">
          <svg viewBox="0 0 24 24"><path d="M7 9l5-5 5 5M7 15l5 5 5-5" /></svg>Expand all
        </button>
        <button title="Collapse everything" @click="collapseAll">
          <svg viewBox="0 0 24 24"><path d="M7 4l5 5 5-5M7 20l5-5 5 5" /></svg>Collapse all
        </button>
      </div>
      <nav class="tree">
        <div v-for="s in sections" :key="s.id" class="section">
          <div class="item" :class="{ current: inSection(s), over: s.id === 'library' && topOver }"
            @dragover="topDragOver($event, s)" @dragleave="topOver = false" @drop="topDrop($event, s)">
            <RouterLink :to="s.to" class="item-link" :title="s.title" @click="open && opened.add(sectionId(s))">
              <svg viewBox="0 0 24 24"><path :d="ICONS[s.id]" /></svg>
              <span v-if="open">{{ s.title }}</span>
            </RouterLink>
            <button v-if="open && s.children.length" class="twisty" :class="{ on: opened.has(sectionId(s)) }"
              :aria-label="opened.has(sectionId(s)) ? `Collapse ${s.title}` : `Expand ${s.title}`" @click="toggleSection(s)">
              <svg viewBox="0 0 10 10"><path d="M3 1.5 7 5 3 8.5" /></svg>
            </button>
          </div>
          <label v-if="open && s.id === 'library' && opened.has(sectionId(s))" class="fav-switch">
            <input v-model="favoritesOnly" type="checkbox" />
            <svg viewBox="0 0 24 24"><path d="M12 3.4l2.6 5.5 6 .8-4.4 4.1 1.1 5.9L12 16.8l-5.3 2.9 1.1-5.9L3.4 9.7l6-.8z" /></svg>
            Favorites only
          </label>
          <div v-if="open && s.id === 'library' && favoritesOnly && opened.has(sectionId(s)) && !s.children.length" class="no-favs">
            No favorites yet: press the star beside a song.
          </div>
          <ul v-if="open && opened.has(sectionId(s))" class="kids">
            <NavNodeView v-for="n in s.children" :key="n.id" :node="n" :depth="1" />
          </ul>
        </div>
      </nav>
      <RouterLink to="/about" class="about" title="About">
        <svg viewBox="0 0 24 24"><path d="M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18M12 11v6M12 7.5v.5" /></svg>
        <span v-if="open">About</span>
      </RouterLink>
      <div v-if="open && sounding.status === 'error'" class="sound-error">
        No sound: {{ sounding.error.includes('404') ? 'no SoundFont found (run user_scripts/install_soundfont.sh)' : sounding.error }}
      </div>
    </aside>
    <main ref="mainEl" class="main"><div ref="stageEl" class="stage" :style="stageStyle"><RouterView /></div></main>
    <ImportProgress />
  </div>
</template>

<style>
* { box-sizing: border-box; }
/* the scrollbar's space is always reserved: a scrollbar appearing or vanishing must
   never change the page's width (that would change the zoom, and the page would bounce) */
html { overflow-y: scroll; scrollbar-gutter: stable; }
html, body { margin: 0; background: #ffffff; color: #1a1a1a; font-family: Helvetica, "Helvetica Neue", Arial, sans-serif; }
button { font-family: inherit; }
.tabs { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; max-width: 1160px; margin: 0 0 16px; }
.tabs button { border: 1px solid #d8d8d4; background: #fff; border-radius: 999px; padding: 6px 13px; font-size: 13px;
  color: #1a1a1a; cursor: pointer; }
.tabs button:hover { border-color: #3d63dd; }
.tabs button.on { background: #1a1a1a; border-color: #1a1a1a; color: #fff; }
.tabs button.key { padding: 6px 9px; min-width: 34px; }
.tabs .sep { font-size: 12px; color: #6b6b6b; margin: 0 4px 0 12px; }
</style>

<style scoped>
.app { display: grid; grid-template-columns: 310px 1fr; min-height: 100vh; transition: grid-template-columns 160ms; }
.app.closed { grid-template-columns: 60px 1fr; }
.sidebar { background: #fff; border-right: 1px solid #e4e4e0; padding: 14px 10px; position: sticky; top: 0; height: 100vh;
  display: flex; flex-direction: column; gap: 14px; overflow: hidden; }
.brand { display: flex; align-items: center; gap: 10px; height: 36px; }
.toggle { width: 38px; height: 36px; border: none; background: none; border-radius: 8px; cursor: pointer; display: grid; place-items: center; flex: none; }
.toggle:hover { background: #f2f2ef; }
.toggle svg, .item-link svg, .about svg { width: 20px; height: 20px; fill: none; stroke: #1a1a1a; stroke-width: 1.7; stroke-linecap: round; stroke-linejoin: round; flex: none; }
.name { font-weight: 700; font-size: 19px; letter-spacing: 0.01em; white-space: nowrap; }
.tree-tools { display: flex; gap: 6px; padding: 0 2px; }
.tree-tools button { flex: 1; display: flex; align-items: center; justify-content: center; gap: 5px; font-size: 15px; color: #4a4a4a;
  border: 1px solid #e4e4e0; background: #fff; border-radius: 7px; padding: 5px 6px; cursor: pointer; white-space: nowrap; }
.tree-tools button:hover { border-color: #3d63dd; color: #1a1a1a; }
.tree-tools svg { width: 13px; height: 13px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
.tree { display: flex; flex-direction: column; gap: 2px; overflow-y: auto; min-height: 0; flex: 1; margin-right: -6px; padding-right: 6px; }
.section { display: flex; flex-direction: column; }
.item { display: flex; align-items: center; border-radius: 8px; }
.item-link { display: flex; align-items: center; gap: 12px; padding: 9px 9px; flex: 1; min-width: 0; color: #1a1a1a; text-decoration: none;
  font-size: 18.5px; white-space: nowrap; }
.item:hover { background: #f2f2ef; }
.item.current { background: #1a1a1a; }
.item.current .item-link { color: #fff; }
.item.current .item-link svg { stroke: #fff; }
.item.current .twisty svg { stroke: #fff; }
.twisty { width: 30px; height: 34px; border: none; background: none; cursor: pointer; display: grid; place-items: center; flex: none; }
.twisty svg { width: 10px; height: 10px; fill: none; stroke: #8a8a86; stroke-width: 1.7; stroke-linecap: round; stroke-linejoin: round;
  transition: transform 120ms; }
.twisty.on svg { transform: rotate(90deg); }
.kids { list-style: none; margin: 4px 0 8px; padding: 0 0 0 4px; }
.about { display: flex; align-items: center; gap: 12px; padding: 9px 9px; border-radius: 8px; color: #1a1a1a; text-decoration: none; font-size: 18.5px; }
.about:hover { background: #f2f2ef; }
.about.router-link-active { background: #1a1a1a; color: #fff; }
.about.router-link-active svg { stroke: #fff; }
.sound-error { font-size: 14px; color: #e5484d; line-height: 1.35; }
.main { padding: 26px 40px 60px 64px; min-width: 0; }
.stage { min-width: 0; display: flow-root; } /* flow-root: its children's margins count in its measured height */
.fav-switch { display: flex; align-items: center; gap: 7px; font-size: 15.5px; color: #4a4a4a; padding: 6px 10px 2px 18px; cursor: pointer;
  user-select: none; }
.fav-switch input { margin: 0; accent-color: #e2a203; }
.fav-switch svg { width: 14px; height: 14px; fill: #f5b800; stroke: #e2a203; stroke-width: 1.5; stroke-linejoin: round; }
.no-favs { font-size: 15px; color: #9a9a96; padding: 6px 10px 6px 20px; line-height: 1.4; }
.item.over { box-shadow: inset 0 0 0 2px #3d63dd; }
</style>
