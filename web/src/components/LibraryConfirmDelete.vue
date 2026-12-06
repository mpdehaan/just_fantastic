<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// "Delete …?" before a song or category is removed from the disk. It says
// exactly what goes (a category takes its subcategories and songs with it);
// Delete is the only way through, Escape or Cancel keeps everything.
import { onMounted, onBeforeUnmount, ref } from 'vue'
import { getJSON, postJSON } from '../api'

const props = defineProps<{ path: string }>()
const emit = defineEmits<{ deleted: [parent: string]; cancel: [] }>()
const info = ref<{ kind: 'song' | 'category'; name: string; songs: number; categories: number } | null>(null)
const error = ref('')
const busy = ref(false)

const plural = (n: number, one: string, many: string) => `${n} ${n === 1 ? one : many}`
const what = () => {
  const i = info.value!
  if (i.kind === 'song') return 'This song and its printouts will be removed from your library folder.'
  const parts = [i.songs ? plural(i.songs, 'song', 'songs') : '', i.categories ? plural(i.categories, 'subcategory', 'subcategories') : '']
    .filter(Boolean)
  return parts.length ? `This category and everything in it (${parts.join(' and ')}) will be removed from your library folder.`
    : 'This empty category will be removed from your library folder.'
}

async function confirm() {
  busy.value = true
  try {
    const r = await postJSON<{ parent: string }>('/api/library/delete', { path: props.path })
    emit('deleted', r.parent)
  } catch (e) {
    error.value = e instanceof Error ? e.message : String(e)
    busy.value = false
  }
}
const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') emit('cancel') }
onMounted(async () => {
  window.addEventListener('keydown', onKey)
  try { info.value = await getJSON(`/api/library/contents?path=${encodeURIComponent(props.path)}`) }
  catch (e) { error.value = e instanceof Error ? e.message : String(e) }
})
onBeforeUnmount(() => window.removeEventListener('keydown', onKey))
</script>

<template>
  <div class="veil" @click.self="emit('cancel')">
    <div class="dialog" role="alertdialog" aria-modal="true" aria-labelledby="del-title">
      <div class="icon">
        <svg viewBox="0 0 24 24"><path d="M4 7h16M9 7V4.5h6V7M6.5 7l1 13h9l1-13M10 11v6M14 11v6" /></svg>
      </div>
      <div class="text">
        <div id="del-title" class="title">Delete {{ info ? `“${info.name}”` : '' }}?</div>
        <p v-if="info">{{ what() }} This can't be undone.</p>
        <p v-if="error" class="error">{{ error }}</p>
        <div class="buttons">
          <button class="cancel" @click="emit('cancel')">Cancel</button>
          <button class="delete" :disabled="!info || busy" @click="confirm">{{ busy ? 'Deleting…' : 'Delete' }}</button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.veil { position: fixed; inset: 0; background: rgba(20, 20, 20, 0.35); display: grid; place-items: center; z-index: 50; padding: 20px; }
.dialog { width: min(480px, 100%); background: #fff; border-radius: 12px; box-shadow: 0 20px 60px rgba(0, 0, 0, 0.25);
  padding: 22px 24px 18px; display: flex; gap: 16px; }
.icon { width: 40px; height: 40px; border-radius: 50%; background: #fdecec; display: grid; place-items: center; flex: none; }
.icon svg { width: 21px; height: 21px; fill: none; stroke: #e5484d; stroke-width: 1.7; stroke-linecap: round; stroke-linejoin: round; }
.text { flex: 1; min-width: 0; }
.title { font-weight: 700; font-size: 17px; margin: 2px 0 6px; overflow-wrap: anywhere; }
p { margin: 0 0 6px; font-size: 14px; color: #4a4a4a; line-height: 1.45; }
.error { color: #e5484d; }
.buttons { display: flex; justify-content: flex-end; gap: 8px; margin-top: 16px; }
button { font: inherit; font-size: 14px; border-radius: 8px; padding: 8px 15px; cursor: pointer; }
.cancel { background: #fff; border: 1px solid #d8d8d4; color: #1a1a1a; }
.cancel:hover { border-color: #1a1a1a; }
.delete { background: #e5484d; border: 1px solid #e5484d; color: #fff; font-weight: 700; }
.delete:hover { background: #d13438; }
.delete:disabled { opacity: 0.6; cursor: default; }
</style>
