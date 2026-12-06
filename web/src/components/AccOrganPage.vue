<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// The organ sheet's page about the instrument (accompaniment_organ.instrument_page).
import PageFrame from './PageFrame.vue'
import AccChordPicker from './AccChordPicker.vue'
import AccDrawbars from './AccDrawbars.vue'
import { HAND_BAND, HAND_INK, SWELL, type AccSheet } from './AccData'

defineProps<{ sheet: AccSheet }>()
const emit = defineEmits<{ go: [slug: string | null] }>()
const legend = [['R', 'right hand: upper manual'], ['L', 'left hand: lower manual'], ['P', 'pedals: the feet, the bass']]
</script>

<template>
  <PageFrame v-if="sheet.instrument" landscape :title="sheet.instrument.title" :detail="`${sheet.label} (2 of ${sheet.total})`"
    :print-href="`/api/print/study/${sheet.pdf}#page=2`" print-label="Print (opens the PDF at this page)">
    <template #tools><AccChordPicker /></template>
    <template #left>
      <nav class="crumbs"><a href="#" @click.prevent="emit('go', null)">Contents</a>
        <a v-if="sheet.styles[0]" href="#" @click.prevent="emit('go', sheet.styles[0].slug)">{{ sheet.styles[0].name }} ›</a></nav>
    </template>
    <h1>{{ sheet.instrument.heading }}</h1>
    <div class="cols">
      <div>
        <section v-for="s in sheet.instrument.sections" :key="s.title">
          <h3>{{ s.title }}</h3>
          <p>{{ s.text }}</p>
        </section>
        <div class="legend">
          <div v-for="[h, text] in legend" :key="h" :style="{ color: HAND_INK[h] }">
            <span class="swatch" :style="{ background: HAND_BAND[h], borderColor: HAND_INK[h] }" />{{ text }}</div>
          <div :style="{ color: SWELL }"><span class="swatch" :style="{ background: SWELL, borderColor: SWELL }" />the swell pedal: the volume</div>
        </div>
      </div>
      <div>
        <h3>Drawbars: the sound</h3>
        <p>{{ sheet.instrument.drawbarsText }}</p>
        <div v-for="r in sheet.instrument.registrations" :key="r.setting" class="reg">
          <AccDrawbars :setting="r.setting" :colors="sheet.instrument.drawbarColors" :feet="sheet.instrument.feet" />
          <div><b>{{ r.setting.slice(0, 2) }} {{ r.setting.slice(2, 6) }} {{ r.setting.slice(6) }}</b><p class="muted">{{ r.text }}</p></div>
        </div>
        <h3>The rotating speaker</h3>
        <p>{{ sheet.instrument.speakerText }}</p>
      </div>
    </div>
  </PageFrame>
</template>

<style scoped>
.crumbs { display: flex; gap: 14px; font-size: 13px; padding-top: 4px; }
.crumbs a { color: #3d63dd; text-decoration: none; }
h1 { font-size: 32px; margin: 0 0 16px; }
.cols { display: grid; grid-template-columns: 1fr 1fr; gap: 0 45px; }
h3 { font-size: 15.5px; margin: 14px 0 4px; }
p { font-size: 13.5px; line-height: 1.5; margin: 0 0 8px; }
.legend { margin-top: 14px; display: grid; gap: 6px; font-size: 12.5px; font-weight: 700; }
.swatch { display: inline-block; width: 22px; height: 12px; border: 1px solid; margin-right: 8px; vertical-align: -1px; }
.reg { display: flex; gap: 14px; align-items: flex-start; margin: 10px 0 14px; }
.reg b { font-size: 13.5px; }
.muted { color: #6b6b6b; font-size: 12px; margin-top: 4px; }
</style>
