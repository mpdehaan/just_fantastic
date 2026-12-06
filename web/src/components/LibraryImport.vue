<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// Bringing songs into a category: files from this computer (dropped or picked),
// or addresses on the web, one per line, imported in the background. Each
// address is marked as readable or not; the dialog never names plugins or sites.
import { computed, ref, watch } from 'vue'
import { postForm, postJSON } from '../api'
import { startImport } from '../importJobs'

const props = defineProps<{ category: string; categoryName: string; files?: File[] }>()
const emit = defineEmits<{ close: []; imported: [paths: string[]] }>()

const SUFFIXES = ['.mid', '.midi', '.abc', '.xml', '.musicxml', '.mxl', '.krn']
// ?import=url&addresses=a|b opens on the URL tab with those addresses (for screenshots)
const query = new URLSearchParams(location.search)
const tab = ref<'file' | 'url'>(query.get('import') === 'url' ? 'url' : 'file')
const picked = ref<File[]>(props.files ?? [])
const addresses = ref((query.get('addresses') ?? '').split('|').filter(Boolean).join('\n'))
const title = ref('')
const artist = ref('')
const busy = ref(false)
const error = ref('')
const over = ref(false)
const fileInput = ref<HTMLInputElement | null>(null)


const ok = (f: File) => SUFFIXES.some((s) => f.name.toLowerCase().endsWith(s))
const wrong = computed(() => picked.value.filter((f) => !ok(f)))
const lines = computed(() => addresses.value.split('\n').map((l) => l.trim()).filter(Boolean))
const one = computed(() => (tab.value === 'url' ? lines.value.length === 1 : picked.value.length === 1))
const ready = computed(() => tab.value === 'file' ? picked.value.length > 0 && !wrong.value.length
  : lines.value.length > 0 && lines.value.every((l) => readable.value[l] !== false))

// which addresses an installed plugin can read (asked shortly after typing stops)
const readable = ref<Record<string, boolean>>({})
let checkTimer = 0
watch(lines, (now) => {
  clearTimeout(checkTimer)
  checkTimer = window.setTimeout(async () => {
    const unknown = now.filter((l) => !(l in readable.value))
    if (!unknown.length) return
    try {
      const r = await postJSON<{ url: string; readable: boolean }[]>('/api/library/import/check', { urls: unknown })
      readable.value = { ...readable.value, ...Object.fromEntries(r.map((x) => [x.url, x.readable])) }
    } catch { /* checked again on import */ }
  }, 300)
}, { immediate: true })
const notReadable = computed(() => lines.value.filter((l) => readable.value[l] === false))

function add(list: FileList | null | undefined) {
  if (list) picked.value = [...picked.value, ...Array.from(list)]
  error.value = ''
}
function drop(e: DragEvent) { over.value = false; add(e.dataTransfer?.files) }

async function run() {
  busy.value = true
  error.value = ''
  try {
    const paths: string[] = []
    if (tab.value === 'file') {
      for (const f of picked.value) {
        const form = new FormData()
        form.append('category', props.category)
        form.append('file', f)
        if (one.value && title.value) form.append('title', title.value)
        if (one.value && artist.value) form.append('artist', artist.value)
        paths.push((await postForm<{ path: string }>('/api/library/import/file', form)).path)
      }
    } else {
      // addresses import in the background: the progress panel takes over
      await startImport(props.category, lines.value, one.value ? title.value : '', one.value ? artist.value : '')
      emit('close')
      return
    }
    emit('imported', paths)
  } catch (e) {
    error.value = e instanceof Error ? e.message : String(e)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="backdrop" @click.self="emit('close')" @keydown.escape="emit('close')">
    <div class="dialog" role="dialog" aria-modal="true" aria-labelledby="import-title">
      <header>
        <div>
          <div id="import-title" class="title">Import songs</div>
          <div class="into">into <b>{{ categoryName }}</b></div>
        </div>
        <button class="x" aria-label="Close" @click="emit('close')">×</button>
      </header>
      <div class="seg">
        <button :class="{ on: tab === 'file' }" @click="tab = 'file'">From this computer</button>
        <button :class="{ on: tab === 'url' }" @click="tab = 'url'">From a URL</button>
      </div>

      <div v-if="tab === 'file'">
        <div class="drop" :class="{ over }" @dragover.prevent="over = true" @dragleave="over = false" @drop.prevent="drop"
          @click="fileInput?.click()">
          <svg viewBox="0 0 24 24"><path d="M12 15V4M7.5 8.5 12 4l4.5 4.5M4 15v4.5h16V15" /></svg>
          <div class="big">Drop MIDI files here, or <u>choose files</u></div>
          <div class="small">MIDI (.mid), MusicXML, ABC or Humdrum</div>
          <input ref="fileInput" type="file" multiple :accept="SUFFIXES.join(',')" hidden @change="add(($event.target as HTMLInputElement).files)" />
        </div>
        <ul v-if="picked.length" class="files">
          <li v-for="(f, i) in picked" :key="i" :class="{ bad: !ok(f) }">
            <span>{{ f.name }}</span>
            <span v-if="!ok(f)" class="why">not a MIDI or score file</span>
            <button aria-label="Remove" @click="picked.splice(i, 1)">×</button>
          </li>
        </ul>
      </div>

      <div v-else class="url">
        <label>Addresses <span class="opt">(one per line)</span>
          <textarea v-model="addresses" rows="5" spellcheck="false" wrap="off"
            placeholder="https://example.com/songs/tune.mid&#10;https://example.com/songs/another.mid" />
        </label>
        <ul v-if="lines.length" class="checks">
          <li v-for="l in lines" :key="l" :class="{ yes: readable[l] === true, no: readable[l] === false }">
            <span class="mark">{{ readable[l] === true ? '✓' : readable[l] === false ? '✗' : '·' }}</span>
            <span class="addr">{{ l }}</span>
            <span class="what">{{ readable[l] === true ? 'can be read' : readable[l] === false ? 'not recognized' : '' }}</span>
          </li>
        </ul>
        <div class="hint">
          Each address is downloaded once and kept; songs already in the library are skipped.
          <template v-if="notReadable.length"> Remove the addresses that aren't recognized to continue.</template>
        </div>
      </div>

      <div v-if="one" class="names">
        <label>Title <span class="opt">(if the file doesn't say)</span><input v-model="title" /></label>
        <label>Artist or composer <span class="opt">(optional)</span><input v-model="artist" /></label>
      </div>

      <div v-if="error" class="error">{{ error }}</div>
      <footer>
        <button class="ghost" @click="emit('close')">Cancel</button>
        <button class="primary" :disabled="!ready || busy" @click="run">
          {{ busy ? 'Importing…' : tab === 'file' && picked.length > 1 ? `Import ${picked.length} songs`
            : tab === 'url' && lines.length > 1 ? `Import ${lines.length} songs` : 'Import' }}
        </button>
      </footer>
    </div>
  </div>
</template>

<style scoped>
.backdrop { position: fixed; inset: 0; background: rgba(20, 20, 18, 0.32); display: grid; place-items: center; z-index: 50; padding: 20px; }
.dialog { width: min(560px, 100%); background: #fff; border-radius: 10px; box-shadow: 0 20px 60px rgba(0, 0, 0, 0.22); padding: 24px 26px 20px; }
header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 16px; }
.title { font-size: 19px; font-weight: 700; }
.into { font-size: 13px; color: #6b6b6b; margin-top: 3px; }
.x { border: none; background: none; font-size: 24px; line-height: 1; color: #6b6b6b; cursor: pointer; padding: 0 4px; }
.seg { display: inline-flex; background: #f2f2ef; border-radius: 8px; padding: 3px; margin-bottom: 16px; }
.seg button { border: none; background: none; padding: 7px 14px; border-radius: 6px; font-size: 13.5px; cursor: pointer; color: #1a1a1a; }
.seg button.on { background: #fff; box-shadow: 0 1px 2px rgba(0, 0, 0, 0.12); font-weight: 700; }
.drop { border: 1.5px dashed #c8c8c4; border-radius: 10px; padding: 26px 16px; text-align: center; cursor: pointer; transition: all 120ms; }
.drop:hover, .drop.over { border-color: #3d63dd; background: #f6f8fc; }
.drop svg { width: 30px; height: 30px; fill: none; stroke: #1a1a1a; stroke-width: 1.5; stroke-linecap: round; stroke-linejoin: round; }
.big { font-size: 14.5px; margin-top: 8px; }
.small { font-size: 12px; color: #6b6b6b; margin-top: 4px; }
.files { list-style: none; padding: 0; margin: 12px 0 0; max-height: 150px; overflow: auto; }
.files li { display: flex; gap: 10px; align-items: center; font-size: 13.5px; padding: 6px 2px; border-bottom: 1px solid #efefec; }
.files li span:first-child { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.files li.bad { color: #e5484d; }
.files .why { font-size: 12px; }
.files button { border: none; background: none; cursor: pointer; color: #6b6b6b; font-size: 17px; }
label { display: block; font-size: 13px; color: #1a1a1a; font-weight: 700; margin-bottom: 12px; }
label input { display: block; width: 100%; margin-top: 5px; font: inherit; font-weight: 400; font-size: 14px; padding: 8px 10px;
  border: 1px solid #d8d8d4; border-radius: 7px; outline: none; }
label input:focus { border-color: #3d63dd; box-shadow: 0 0 0 3px rgba(61, 99, 221, 0.15); }
.opt { font-weight: 400; color: #9a9a96; }
textarea { display: block; width: 100%; margin-top: 5px; font: 13px/1.6 ui-monospace, Menlo, monospace; font-weight: 400; padding: 8px 10px;
  border: 1px solid #d8d8d4; border-radius: 7px; outline: none; resize: vertical; }
textarea:focus { border-color: #3d63dd; box-shadow: 0 0 0 3px rgba(61, 99, 221, 0.15); }
.checks { list-style: none; padding: 0; margin: -4px 0 8px; max-height: 140px; overflow: auto; }
.checks li { display: flex; gap: 8px; align-items: baseline; font-size: 12.5px; padding: 2px 0; color: #6b6b6b; }
.checks .mark { width: 12px; text-align: center; flex: none; }
.checks .addr { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.checks .what { flex: none; }
.checks li.yes .mark { color: #30a46c; }
.checks li.no { color: #b42318; }
.hint { font-size: 12px; color: #9a9a96; line-height: 1.5; }
.names { display: grid; grid-template-columns: 1fr 1fr; gap: 0 14px; margin-top: 16px; }
.error { background: #fdecec; color: #b42318; border-radius: 7px; padding: 9px 12px; font-size: 13px; margin-top: 4px; }
footer { display: flex; justify-content: flex-end; gap: 8px; margin-top: 18px; }
.ghost, .primary { font-size: 14px; padding: 8px 16px; border-radius: 7px; cursor: pointer; }
.ghost { border: 1px solid #d8d8d4; background: #fff; }
.primary { border: 1px solid #1a1a1a; background: #1a1a1a; color: #fff; font-weight: 700; }
.primary:disabled { opacity: 0.35; cursor: default; }
</style>
