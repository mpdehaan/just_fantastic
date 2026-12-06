<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// A category's page: its subcategories and songs, and what you can do here
// (new subcategory, import, rename). Files dropped anywhere on it are imported.
import { ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { accompaniedEvents } from '../accompany'
import { getJSON, postJSON } from '../api'
import { play } from '../audio/engine'
import PageFrame from './PageFrame.vue'
import PlayButton from './PlayButton.vue'
import LibraryImport from './LibraryImport.vue'
import LibraryConfirmDelete from './LibraryConfirmDelete.vue'
import { canDrop, dropOn, endDrag, libraryPathOf, startDrag } from '../libraryDrag'
import SongStar from './SongStar.vue'
import LibraryRename from './LibraryRename.vue'
import LibraryTrail from './LibraryTrail.vue'
import { clock, libraryLink, type CategoryNode, type SongView, type TrailStep } from './libraryTypes'

const props = defineProps<{ item: CategoryNode & { trail: TrailStep[] } }>()
const emit = defineEmits<{ changed: [go?: string] }>()

const adding = ref(false)
const newName = ref('')
const error = ref('')
const importing = ref(new URLSearchParams(location.search).has('import')) // ?import=1 opens the dialog (screenshots)
const dropped = ref<File[]>([])
const dragging = ref(false)
const renamer = ref<InstanceType<typeof LibraryRename> | null>(null)
const route = useRoute()
const router = useRouter()
const overCat = ref('') // the category card something is dragged over
function catDragOver(e: DragEvent, path: string) {
  if (!canDrop(path)) return
  e.preventDefault()
  e.stopPropagation()
  overCat.value = path
}
function catDrop(e: DragEvent, path: string) {
  e.stopPropagation()
  overCat.value = ''
  dropOn(e, path, router, libraryPathOf(route.path))
}
const deleting = ref<string | null>(new URLSearchParams(location.search).get('delete')) // being confirmed (?delete= for screenshots)
function deleted(parent: string) { deleting.value = null; emit('changed', parent) }

async function act(fn: () => Promise<string | undefined>) {
  error.value = ''
  try {
    emit('changed', await fn())
  } catch (e) {
    error.value = e instanceof Error ? e.message : String(e)
  }
}
const addCategory = () => act(async () => {
  const name = newName.value.trim()
  if (!name) return undefined
  const r = await postJSON<{ path: string }>('/api/library/category', { parent: props.item.path, name })
  adding.value = false
  newName.value = ''
  return r.path
})
const rename = (path: string, name: string, go: boolean) => act(async () => {
  const r = await postJSON<{ path: string }>('/api/library/rename', { path, name })
  return go ? r.path : undefined
})

async function playSong(path: string) {
  const view = await getJSON<SongView>(`/api/library/song/view?path=${encodeURIComponent(path)}`)
  play(`song:${path}`, await accompaniedEvents(view, path))
}

function onDrop(e: DragEvent) {
  dragging.value = false
  const files = Array.from(e.dataTransfer?.files ?? [])
  if (files.length) {
    dropped.value = files
    importing.value = true
  }
}
function openImport() { dropped.value = []; importing.value = true }
function imported(paths: string[]) {
  importing.value = false
  emit('changed', paths.length === 1 ? paths[0] : undefined)
}
const songWord = (n: number) => `${n} song${n === 1 ? '' : 's'}`
</script>

<template>
  <div class="drop-zone" @dragover.prevent="dragging = true" @dragleave.self="dragging = false" @drop.prevent="onDrop">
    <PageFrame :title="item.name" :detail="`Song Library · ${songWord(item.songCount)}`"
      :print-href="`/api/library/print/index?path=${encodeURIComponent(item.path)}`" print-label="Print this category's list of songs">
      <template #left>
        <LibraryTrail :trail="item.trail" />
        <div class="actions">
          <button class="act primary" @click="openImport">
            <svg viewBox="0 0 24 24"><path d="M12 15V4M7.5 8.5 12 4l4.5 4.5M4 15v4.5h16V15" /></svg>Import songs
          </button>
          <button class="act" @click="adding = true">
            <svg viewBox="0 0 24 24"><path d="M3.5 6.5h6l2 2h9v10h-17zM12 11v5M9.5 13.5h5" /></svg>{{ item.path ? 'New subcategory' : 'New category' }}
          </button>
          <button v-if="item.path" class="act danger" @click="deleting = item.path">
            <svg viewBox="0 0 24 24"><path d="M4 7h16M9 7V4.5h6V7M6.5 7l1 13h9l1-13" /></svg>Delete
          </button>
          <button v-if="item.path" class="act" @click="renamer?.start()">
            <svg viewBox="0 0 24 24"><path d="M4 20h4L19 9l-4-4L4 16zM13.5 6.5l4 4" /></svg>Rename
          </button>
        </div>
      </template>

      <h2 v-if="item.path" class="name"><LibraryRename ref="renamer" :name="item.name" @rename="(n) => rename(item.path, n, true)" /></h2>
      <div v-if="error" class="error">{{ error }} <button @click="error = ''">×</button></div>

      <div v-if="adding" class="new-cat">
        <svg viewBox="0 0 24 24"><path d="M3.5 6.5h6l2 2h9v10h-17z" /></svg>
        <input v-model="newName" :placeholder="item.path ? 'Name of the subcategory' : 'Name of the category'" autofocus
          @keydown.enter="addCategory" @keydown.escape="adding = false" />
        <button class="act primary" :disabled="!newName.trim()" @click="addCategory">Create</button>
        <button class="act" @click="adding = false">Cancel</button>
      </div>

      <section v-if="item.categories.length" class="block">
        <h3>{{ item.path ? 'Subcategories' : 'Categories' }}</h3>
        <div class="cats">
          <div v-for="c in item.categories" :key="c.path" class="cat" :class="{ over: overCat === c.path }" draggable="true"
            @dragstart="startDrag($event, c.path)" @dragend="endDrag" @dragover="catDragOver($event, c.path)"
            @dragleave="overCat = ''" @drop="catDrop($event, c.path)">
            <svg viewBox="0 0 24 24"><path d="M3.5 6.5h6l2 2h9v10h-17z" /></svg>
            <div class="cat-text">
              <RouterLink :to="libraryLink(c.path)" class="cat-name">{{ c.name }}</RouterLink>
              <div class="cat-count">{{ songWord(c.songCount) }}<template v-if="c.categories.length"> · {{ c.categories.length }} subcategor{{ c.categories.length === 1 ? 'y' : 'ies' }}</template></div>
            </div>
            <RouterLink :to="libraryLink(c.path)" class="go" aria-label="Open">›</RouterLink>
          </div>
        </div>
      </section>

      <section class="block">
        <h3 v-if="item.songs.length">Songs</h3>
        <table v-if="item.songs.length" class="songs">
          <thead><tr><th class="p"></th><th>Title</th><th>Artist</th><th>Key</th><th class="num">Tempo</th><th class="num">Length</th><th class="x"></th><th class="x"></th></tr></thead>
          <tbody>
            <tr v-for="s in item.songs" :key="s.path" draggable="true" @dragstart="startDrag($event, s.path)" @dragend="endDrag">
              <td class="p"><PlayButton :owner="`song:${s.path}`" :label="s.title" :size="22" @play="playSong(s.path)" /></td>
              <td class="title">
                <RouterLink :to="libraryLink(s.path)">{{ s.title }}</RouterLink>
              </td>
              <td class="muted">{{ s.artist }}</td>
              <td class="muted">{{ s.key }}</td>
              <td class="num muted">{{ s.bpm ? `${s.bpm} BPM` : '' }}</td>
              <td class="num muted">{{ clock(s.seconds) }}</td>
              <td class="x"><SongStar :path="s.path" :favorite="s.favorite" :size="17" /></td>
              <td class="x"><button class="trash" :title="`Delete ${s.title}`" :aria-label="`Delete ${s.title}`" @click="deleting = s.path">
                <svg viewBox="0 0 24 24"><path d="M4 7h16M9 7V4.5h6V7M6.5 7l1 13h9l1-13" /></svg></button></td>
            </tr>
          </tbody>
        </table>
        <div v-else class="empty" :class="{ dragging }" @click="openImport">
          <svg viewBox="0 0 24 24"><path d="M12 15V4M7.5 8.5 12 4l4.5 4.5M4 15v4.5h16V15" /></svg>
          <div class="big">No songs here yet</div>
          <div class="small">Drop MIDI files anywhere on this page, or <u>import songs</u> from your computer or a URL.</div>
        </div>
      </section>
    </PageFrame>
    <div v-if="dragging" class="drag-veil">Drop to import into <b>{{ item.name }}</b></div>
    <LibraryImport v-if="importing" :category="item.path" :category-name="item.name" :files="dropped"
      @close="importing = false" @imported="imported" />
  </div>
  <LibraryConfirmDelete v-if="deleting" :path="deleting" @deleted="deleted" @cancel="deleting = null" />
</template>

<style scoped>
.drop-zone { position: relative; }
.actions { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
.act { display: inline-flex; align-items: center; gap: 7px; font-size: 13.5px; padding: 7px 12px; border-radius: 7px;
  border: 1px solid #d8d8d4; background: #fff; color: #1a1a1a; cursor: pointer; }
.act:hover { border-color: #3d63dd; }
.act svg { width: 16px; height: 16px; fill: none; stroke: currentColor; stroke-width: 1.7; stroke-linecap: round; stroke-linejoin: round; }
.act.primary { background: #1a1a1a; border-color: #1a1a1a; color: #fff; font-weight: 700; }
.act.primary:hover { background: #333; }
.act:disabled { opacity: 0.35; cursor: default; }
.name { font-size: 26px; font-weight: 400; margin: 6px 0 18px; }
.error { background: #fdecec; color: #b42318; border-radius: 7px; padding: 9px 12px; font-size: 13px; margin-bottom: 14px; display: flex; justify-content: space-between; }
.error button { border: none; background: none; color: inherit; cursor: pointer; font-size: 16px; }
.new-cat { display: flex; align-items: center; gap: 8px; padding: 10px 12px; border: 1px solid #3d63dd; border-radius: 9px; margin-bottom: 18px; background: #f6f8fc; }
.new-cat svg, .cat svg { width: 20px; height: 20px; fill: none; stroke: #1a1a1a; stroke-width: 1.5; stroke-linejoin: round; flex: none; }
.new-cat input { flex: 1; font: inherit; font-size: 14.5px; border: none; background: transparent; outline: none; }
.block { margin-bottom: 26px; }
h3 { font-size: 11.5px; letter-spacing: 0.07em; text-transform: uppercase; color: #9a9a96; font-weight: 700; margin: 0 0 10px; }
.cats { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 10px; }
.cat { display: flex; align-items: center; gap: 12px; padding: 12px 12px 12px 14px; border: 1px solid #e6e6e2; border-radius: 9px; transition: border-color 120ms; }
.cat:hover { border-color: #3d63dd; }
.cat-text { flex: 1; min-width: 0; }
.cat-name { font-size: 15px; color: #1a1a1a; text-decoration: none; font-weight: 700; display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.cat-count { font-size: 12px; color: #6b6b6b; margin-top: 2px; }
.go { color: #9a9a96; text-decoration: none; font-size: 22px; line-height: 1; padding: 0 2px; }
.songs { width: 100%; border-collapse: collapse; font-size: 14px; }
.songs th { text-align: left; font-size: 11.5px; font-weight: 400; color: #9a9a96; padding: 0 10px 8px; border-bottom: 1px solid #1a1a1a; }
.songs td { padding: 10px 10px; border-bottom: 1px solid #ececea; vertical-align: middle; }
.songs tr:hover td { background: #fafaf8; }
.songs .p { width: 36px; padding-left: 2px; padding-right: 0; }
.songs .x { width: 40px; text-align: right; }
.trash { width: 30px; height: 30px; border: none; background: none; border-radius: 7px; cursor: pointer; display: inline-grid;
  place-items: center; opacity: 0; transition: opacity 120ms, background 120ms; }
.songs tr:hover .trash, .trash:focus { opacity: 1; }
.trash:hover { background: #fdecec; }
.trash svg, .act.danger svg { width: 16px; height: 16px; fill: none; stroke: #e5484d; stroke-width: 1.7; stroke-linecap: round; stroke-linejoin: round; }
.act.danger { color: #c62f33; }
.act.danger:hover { border-color: #e5484d; }
.songs .title a { color: #1a1a1a; text-decoration: none; font-weight: 700; }
.songs .title a:hover { color: #3d63dd; }
.muted { color: #6b6b6b; }
.num, .songs th.num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
.empty { border: 1.5px dashed #d0d0cc; border-radius: 10px; padding: 34px 20px; text-align: center; cursor: pointer; color: #1a1a1a; }
.empty:hover, .empty.dragging { border-color: #3d63dd; background: #f6f8fc; }
.empty svg { width: 30px; height: 30px; fill: none; stroke: #1a1a1a; stroke-width: 1.5; stroke-linecap: round; stroke-linejoin: round; }
.big { font-size: 15px; font-weight: 700; margin-top: 8px; }
.small { font-size: 13px; color: #6b6b6b; margin-top: 4px; }
.drag-veil { position: absolute; inset: 0; border: 2px dashed #3d63dd; border-radius: 6px; background: rgba(246, 248, 252, 0.85);
  display: grid; place-items: center; font-size: 17px; color: #1a1a1a; pointer-events: none; z-index: 5; }
.cat.over { border-color: #3d63dd; box-shadow: 0 0 0 2px rgba(61, 99, 221, 0.25); background: #f6f8fc; }
.cat[draggable="true"], .songs tr[draggable="true"] { cursor: grab; }
</style>
