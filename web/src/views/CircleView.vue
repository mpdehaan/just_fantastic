<!-- just_fantastic: music theory and song explorer | Copyright (C) 2026  Michael DeHaan | SPDX-License-Identifier: GPL-3.0-or-later -->
<script setup lang="ts">
// Circle of 5ths: the pages of circle.pdf, circle_poster.pdf, circle_chords.pdf
// and circle_progressions.pdf. Every wedge and every key plays when pressed.
//   /circle/circle/<key>             the circle, that key selected (its page is in CircleScalesView)
//   /circle/scales                   every major scale around the circle
//   /circle/chords/major|minor       the chord wheel
//   /circle/progressions/<id>~<key>  a progression as a path on the circle
import { computed, onMounted, ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { getJSON } from '../api'
import CircleAround, { type AroundItem } from '../components/CircleAround.vue'
import type { KeyPage } from '../components/CircleKeyPage.vue'
import CircleProgression, { type ProgKey } from '../components/CircleProgression.vue'
import CircleWheel, { type Wedge } from '../components/CircleWheel.vue'
import PageFrame from '../components/PageFrame.vue'
import type { ScaleBlockData } from '../components/ScaleBlock.vue'
import { darkTextOn, degreeColor } from '../theme'

interface WheelChord { i: number; name: string; pitches: number[]; names: string[]; color: string; note: string }
interface WheelPage { title: string; ring: number; chords: WheelChord[]; printPage: number }
interface Progression { id: string; name: string; romans: string[]; about: string; keys: Record<string, ProgKey> }
interface CircleData {
  wedges: Wedge[]; bottom: number; legend: { color: string; text: string }[]; keys: KeyPage[]
  poster: { i: number; signature: string; scale: ScaleBlockData }[]
  wheel: { major: WheelPage; minor: WheelPage }
  progressionKeys: string[]; progressions: Progression[]; stay: string; move: string
}

const data = ref<CircleData | null>(null)
const route = useRoute()
const router = useRouter()
onMounted(async () => { data.value = await getJSON<CircleData>('/api/circle') })

const TABS = [
  { id: 'circle', name: 'The circle' },
  { id: 'scales', name: 'Scales around the circle' },
  { id: 'chords', name: 'Chord wheel' },
  { id: 'progressions', name: 'Progressions' },
]
const view = computed(() => (TABS.some((t) => t.id === route.params.view) ? String(route.params.view) : 'circle'))
const item = computed(() => String(route.params.item ?? ''))
const slug = (key: string) => key.replace('#', 'sharp')

// the circle and one key's page
const keyPage = computed(() => data.value?.keys.find((k) => slug(k.key) === item.value) ?? data.value?.keys[0])
function selectKey(i: number) {
  if (data.value) router.replace(`/circle/circle/${slug(data.value.keys[i].key)}`)
}
const HOW = ['Find the key on the outside ring:', 'its neighbours are IV (left) and V (right).',
  'The minors inside them are ii, vi and iii.']

// scales around the circle
const posterItems = computed<AroundItem[]>(() => (data.value?.poster ?? []).map((p) => ({
  i: p.i, label: p.scale.label, right: p.signature, lo: p.scale.lo, hi: p.scale.hi, visible: p.scale.visible,
  fills: Object.fromEntries(p.scale.keys.map((k) => [k.pitch, degreeColor(k.degree)])),
  labels: Object.fromEntries(p.scale.keys.map((k) => [k.pitch, `${k.name}\n${k.number}`])),
  dark: p.scale.keys.filter((k) => darkTextOn(k.degree)).map((k) => k.pitch),
  sequence: true, pitches: p.scale.keys.map((k) => k.pitch),
})))

// the chord wheel
const wheelPage = computed(() => (item.value === 'minor' ? data.value?.wheel.minor : data.value?.wheel.major))
const wheelItems = computed<AroundItem[]>(() => (wheelPage.value?.chords ?? []).map((c) => ({
  i: c.i, label: c.name, notes: c.names.join(' '), right: c.note, lo: 60, hi: 79,
  fills: Object.fromEntries(c.pitches.map((p) => [p, c.color])),
  labels: Object.fromEntries(c.pitches.map((p, k) => [p, c.names[k]])), dark: c.pitches,
  sequence: false, pitches: c.pitches,
})))

// progressions
const progression = computed(() => {
  const [id, key] = item.value.split('~')
  const prog = data.value?.progressions.find((p) => p.id === id) ?? data.value?.progressions[0]
  const keyName = prog && key && prog.keys[key] ? key : data.value?.progressionKeys[0] ?? 'C'
  return prog ? { prog, keyName, total: data.value!.progressions.length * data.value!.progressionKeys.length } : null
})
</script>

<template>
  <div v-if="data">

    <template v-if="view === 'circle' && keyPage">
      <PageFrame title="The Circle of Fifths" detail="Circle of Fifths (1 of 13)" landscape
        print-href="/api/print/study/circle#page=1" print-label="Print the circle of fifths (opens the PDF)">
        <p class="caption">Clockwise, each key is a fifth higher and has one more sharp (or one fewer flat).
          Neighbours share all but one note. Press any key on the circle to hear its chord.</p>
        <div class="circle-page">
          <div class="how">
            <div class="how-title">A key's chords on the circle</div>
            <p v-for="line in HOW" :key="line">{{ line }}</p>
            <p class="gap">For C major:</p>
            <pre>F    C    G      IV   I   V
Dm   Am   Em     ii   vi  iii</pre>
            <p class="gap">The vii° (B° in C) is the one left over.</p>
            <p>Each key's scale and chords are under Circle of 5ths Scales.</p>
            <RouterLink class="open-key" :to="`/circle-scales/${slug(keyPage.key)}`">{{ keyPage.title }}: its scale and chords &rarr;</RouterLink>
            <div class="legend">
              <div v-for="l in data.legend" :key="l.text"><span :style="{ background: l.color }" />{{ l.text }}</div>
            </div>
          </div>
          <div class="big">
            <CircleWheel :wedges="data.wedges" owner="circle:wheel" signatures :selected="keyPage.i"
              @select="(i) => selectKey(i)" />
          </div>
        </div>
      </PageFrame>
    </template>

    <PageFrame v-else-if="view === 'scales'" title="The Circle of Fifths" detail="every major scale" landscape
      print-href="/api/print/study/circle-poster" print-label="Print the circle with every scale (opens the PDF)">
      <CircleAround :wedges="data.wedges" :items="posterItems" owner-prefix="circle:poster" :keyboard-offset="22" />
    </PageFrame>

    <template v-else-if="view === 'chords' && wheelPage">
      <PageFrame :title="wheelPage.title" :detail="`Chord Wheel (${wheelPage.printPage} of 2)`" landscape
        :print-href="`/api/print/study/circle-chords#page=${wheelPage.printPage}`" print-label="Print the chord wheel (opens the PDF)">
        <CircleAround :key="wheelPage.ring" :wedges="data.wedges" :items="wheelItems"
          :owner-prefix="`circle:wheel-${wheelPage.ring}`" :keyboard-offset="18"
          :highlight="wheelPage.ring ? data.wedges.map((w) => `${w.i}:1`) : null" />
      </PageFrame>
    </template>

    <template v-else-if="view === 'progressions' && progression">
      <PageFrame :title="`${progression.prog.name} in ${progression.keyName}`"
        :detail="`Progressions (${progression.prog.keys[progression.keyName].printPage} of ${progression.total})`" landscape
        :print-href="`/api/print/study/circle-progressions#page=${progression.prog.keys[progression.keyName].printPage}`"
        print-label="Print the progressions (opens the PDF at this page)">
        <CircleProgression :key="`${progression.prog.id}~${progression.keyName}`" :id="progression.prog.id"
          :name="progression.prog.name" :romans="progression.prog.romans" :about="progression.prog.about"
          :key-name="progression.keyName" :data="progression.prog.keys[progression.keyName]" :wedges="data.wedges"
          :stay="data.stay" :move="data.move" />
      </PageFrame>
    </template>
  </div>
</template>

<style scoped>
.caption { font-size: 13px; color: #6b6b6b; margin: -4px 0 10px; }
.circle-page { display: grid; grid-template-columns: 250px 1fr; gap: 20px; align-items: center; }
.how { font-size: 13px; color: #6b6b6b; line-height: 1.45; align-self: stretch; display: flex; flex-direction: column; justify-content: center; }
.how p { margin: 0; }
.how .gap { margin-top: 12px; }
.how-title { font-weight: 700; font-size: 14px; color: #1a1a1a; margin-bottom: 12px; }
.how pre { font-family: Helvetica, Arial, sans-serif; font-size: 13px; margin: 2px 0 0 14px; color: #6b6b6b; }
.legend { margin-top: auto; padding-top: 30px; font-size: 12.5px; }
.legend div { display: flex; align-items: center; gap: 8px; margin-top: 5px; }
.legend span { width: 13px; height: 13px; display: inline-block; }
.open-key { display: inline-block; margin-top: 14px; font-size: 13px; color: #3d63dd; text-decoration: none; font-weight: 700; }
.open-key:hover { text-decoration: underline; }
.big { max-width: 640px; width: 100%; justify-self: center; }
</style>
