<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The song page's printer icon (upper right): a short menu of its printouts,
// the one matching the view on screen first ("this view").
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'

const props = defineProps<{ path: string; current?: string }>()
const open = ref(false)
const root = ref<HTMLElement | null>(null)
const kinds = [
  { kind: 'learn', name: 'Learn packet', note: 'piano roll, chord chart, chord changes, chord sequence' },
  { kind: 'learn_simple', name: 'Learn packet, simplified', note: 'plain triads and an easy left hand' },
  { kind: 'chords', name: 'Chord chart', note: 'each chord on a keyboard' },
  { kind: 'key', name: 'Chord sequence', note: 'every chord in the order it is played' },
  { kind: 'roll', name: 'Piano roll', note: 'the melody with counting and chords' },
]
const ordered = computed(() => {
  const first = kinds.find((k) => k.kind === props.current)
  return first ? [first, ...kinds.filter((k) => k !== first)] : kinds
})
function print(kind: string) {
  open.value = false
  window.open(`/api/library/print?path=${encodeURIComponent(props.path)}&kind=${kind}`, '_blank')
}
const outside = (e: MouseEvent) => { if (root.value && !root.value.contains(e.target as Node)) open.value = false }
onMounted(() => document.addEventListener('mousedown', outside))
onBeforeUnmount(() => document.removeEventListener('mousedown', outside))
</script>

<template>
  <div ref="root" class="menu-wrap">
    <button class="print" :class="{ on: open }" title="Print" aria-label="Print" :aria-expanded="open" @click="open = !open">
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path d="M7 9V3.5h10V9" /><rect x="3" y="9" width="18" height="8" rx="2" />
        <path d="M7 14h10v6.5H7z" class="paper" /><circle cx="17.5" cy="12" r="0.9" class="dot" />
      </svg>
    </button>
    <div v-if="open" class="menu" role="menu">
      <div class="head">Print</div>
      <button v-for="k in ordered" :key="k.kind" role="menuitem" @click="print(k.kind)">
        <span class="name">{{ k.name }}<em v-if="k.kind === current"> · this view</em></span><span class="note">{{ k.note }}</span>
      </button>
    </div>
  </div>
</template>

<style scoped>
.menu-wrap { position: relative; }
.print { width: 38px; height: 38px; border-radius: 8px; border: 1px solid #d8d8d8; background: #fff; cursor: pointer;
  display: grid; place-items: center; padding: 0; transition: border-color 120ms, background 120ms; }
.print:hover, .print.on { border-color: #3d63dd; background: #f6f8fc; }
svg { width: 22px; height: 22px; fill: none; stroke: #1a1a1a; stroke-width: 1.6; stroke-linejoin: round; }
.paper { fill: #fff; }
.dot { fill: #1a1a1a; stroke: none; }
.menu { position: absolute; right: 0; top: 44px; width: 300px; background: #fff; border: 1px solid #e4e4e0; border-radius: 9px;
  box-shadow: 0 12px 34px rgba(0, 0, 0, 0.14); padding: 6px; z-index: 20; }
.head { font-size: 11px; letter-spacing: 0.06em; text-transform: uppercase; color: #9a9a96; padding: 6px 10px 4px; }
.menu button { display: block; width: 100%; text-align: left; border: none; background: none; padding: 8px 10px; border-radius: 6px; cursor: pointer; }
.menu button:hover { background: #f2f2ef; }
.name { display: block; font-size: 14px; color: #1a1a1a; font-weight: 700; }
.note { display: block; font-size: 12px; color: #6b6b6b; margin-top: 1px; }
.name em { font-style: normal; font-weight: 400; color: #3d63dd; font-size: 12px; }
</style>
