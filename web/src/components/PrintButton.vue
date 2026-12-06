<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The printer icon in the upper right of every page: opens the page's PDF.
const props = defineProps<{ href: string; label?: string }>()
function open() { window.open(props.href, '_blank') }
</script>

<template>
  <button class="print" :title="label ?? 'Print this page'" aria-label="Print" @click="open">
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M7 9V3.5h10V9" />
      <rect x="3" y="9" width="18" height="8" rx="2" />
      <path d="M7 14h10v6.5H7z" class="paper" />
      <circle cx="17.5" cy="12" r="0.9" class="dot" />
    </svg>
  </button>
</template>

<style scoped>
.print { width: 38px; height: 38px; border-radius: 8px; border: 1px solid #d8d8d8; background: #fff; cursor: pointer;
  display: grid; place-items: center; padding: 0; transition: border-color 120ms, background 120ms; }
.print:hover { border-color: #3d63dd; background: #f6f8fc; }
svg { width: 22px; height: 22px; fill: none; stroke: #1a1a1a; stroke-width: 1.6; stroke-linejoin: round; }
.paper { fill: #fff; }
.dot { fill: #1a1a1a; stroke: none; }
</style>
