// just_fantastic: music theory and song explorer
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

// The Songwriting section's data (from /api/songwriting) and what its pages share:
// the labs' key (one choice for every lab, remembered), scale steps to pitches
// (as songwriting_labs.pitch does), degree colors, and playing a melody over chords
// in the chosen accompaniment.
import { reactive } from 'vue'
import { getJSON, postJSON } from '../../api'
import { play, type NoteEvent } from '../../audio/engine'
import { accompany } from '../../accompany'
import { theme } from '../../theme'

export interface SwSection { label: string; kind: string; start: number; end: number; color: string; darkText: boolean }
export interface SwDemo {
  id: string; title: string; tune: string; bpm: number; beatsPerBar: number; mode: 'major' | 'minor'; length: number
  melody: { t: number; d: number; pitch: number; id: string }[]
  chords: { t: number; d: number; name: string; id: string }[]
  sections: SwSection[]
}
export interface SwPage {
  id: string; chapter: string; chapterTitle: string; title: string; summary: string; body: string[]; listen: string[]
  research: string[]; kinds: { name: string; text: string }[]; demos: { id: string; label: string }[]; strip: string
  kind: string; note: string; page: number; total: number; prev: string | null; next: string | null
  prevTitle: string | null; nextTitle: string | null
  decades?: { years: string; share: number; measure: string }[]
  table?: { what: string; finding: string; source: string }[]
}
export interface SwContents {
  title: string; heading: string; intro: string; total: number
  chapters: { key: string; title: string; blurb: string; pages: { id: string; title: string; summary: string; page: number }[] }[]
}

/** A note of a lab: a scale step from the tonic (0 = degree 1), an alteration, start and length in beats. */
export interface LabNote { s: number; a?: number; t: number; d: number; sk?: boolean; home?: number; early?: boolean; syl?: string; pitch?: number }
export interface LabRow { label: string; op: string; notes: LabNote[]; chords: [number, string][]; length: number; nothing?: string; chordNames?: [number, string][] }

export const CHAPTER_COLORS: Record<string, string> = {
  shapes: '#3E63DD', parts: '#E5484D', hooks: '#F76B15', labs: '#8E4EC6', workshop: '#30A46C',
}

const STORE = 'jf.swKey'
function savedKey(): number {
  const q = new URLSearchParams(location.search).get('key')
  const names = KEYS.indexOf(q ?? '')
  if (names >= 0) return names
  try { return Number(localStorage.getItem(STORE) ?? 0) % 12 || 0 } catch { return 0 }
}
export const KEYS = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
export const labKey = reactive({ tonic: 0 })
labKey.tonic = savedKey()
export function setLabKey(t: number) {
  labKey.tonic = ((t % 12) + 12) % 12
  try { localStorage.setItem(STORE, String(labKey.tonic)) } catch { /* private mode */ }
}

const MAJOR = [0, 2, 4, 5, 7, 9, 11]
const MINOR = [0, 2, 3, 5, 7, 8, 10]
/** The labs' pitch for a scale step: the tonic is in C4..B4 (songwriting_labs.pitch). */
export function stepPitch(n: { s: number; a?: number }, tonic = labKey.tonic): number {
  const s = n.s
  return 60 + (tonic % 12) + MAJOR[((s % 7) + 7) % 7] + 12 * Math.floor(s / 7) + (n.a ?? 0)
}
export function stepDegree(s: number): number { return (((s % 7) + 7) % 7) + 1 }

/** A pitch's color: its degree in the key (major, or natural minor), gray outside it. */
export function pitchColor(pitch: number, tonic = 0, mode: 'major' | 'minor' = 'major'): string {
  const i = (mode === 'major' ? MAJOR : MINOR).indexOf((((pitch - tonic) % 12) + 12) % 12)
  return i < 0 ? theme.chromatic : theme.degrees[i + 1]
}
export function pitchDegree(pitch: number, tonic = 0, mode: 'major' | 'minor' = 'major'): number | null {
  const i = (mode === 'major' ? MAJOR : MINOR).indexOf((((pitch - tonic) % 12) + 12) % 12)
  return i < 0 ? null : i + 1
}

const NAMES = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
export function pitchName(p: number, octave = true): string {
  return NAMES[((p % 12) + 12) % 12] + (octave ? String(Math.floor(p / 12) - 1) : '')
}

/** Play a melody (beats) over chords ([start, length, symbol]) in the chosen accompaniment. */
export async function playMelody(owner: string, melody: { t: number; d: number; pitch: number; id?: string; velocity?: number }[],
  chords: [number, number, string][], bpm = 96) {
  const sec = 60 / bpm
  const events: NoteEvent[] = melody.map((n) => ({ time: n.t * sec, duration: n.d * sec, pitch: n.pitch, velocity: n.velocity ?? 92,
    id: n.id, part: 'melody' }))
  if (chords.length) {
    try {
      const r = await postJSON<{ events: NoteEvent[] }>('/api/songwriting/backing', { chords, bpm, style: accompany.style })
      events.push(...r.events)
    } catch { /* the melody alone */ }
  }
  await play(owner, events, 'melody')
}

/** A lab row's chords as [start, length, symbol] in the lab's key. */
export function rowChords(row: LabRow, offset = 0, names?: Record<string, string>): [number, number, string][] {
  const out: [number, number, string][] = []
  row.chords.forEach(([b, roman], i) => {
    const end = i + 1 < row.chords.length ? row.chords[i + 1][0] : row.length
    out.push([offset + b, end - b, names?.[roman] ?? chordName(roman)])
  })
  return out
}

const ROMAN: Record<string, [number, string]> = {
  I: [0, ''], ii: [2, 'm'], iii: [4, 'm'], IV: [5, ''], V: [7, ''], vi: [9, 'm'], 'vii°': [11, 'dim'],
  I7: [0, '7'], IV7: [5, '7'], V7: [7, '7'],
}
const FLAT_OR_C = new Set([0, 1, 3, 5, 8, 10])
const SHARP_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
/** A roman numeral's chord symbol in the lab's key (songwriting_labs.chord_symbol). */
export function chordName(roman: string, tonic = labKey.tonic): string {
  const r = ROMAN[roman]
  if (!r) return roman
  const names = FLAT_OR_C.has(tonic % 12) ? NAMES : SHARP_NAMES
  return names[(tonic + r[0]) % 12] + r[1]
}

export async function fetchDemo(id: string): Promise<SwDemo> {
  return getJSON<SwDemo>(`/api/songwriting/demo/${id}`)
}

export async function playDemo(owner: string, id: string) {
  const r = await getJSON<{ events: NoteEvent[] }>(`/api/songwriting/demo/${id}/events?style=${encodeURIComponent(accompany.style)}`)
  await play(owner, r.events, 'melody')
}

/** Open the printed page of what a lab built. */
export function printLab(page: string, rows: { label: string; notes: { pitch: number; t: number; d: number; syl?: string }[];
  chordNames?: [number, string][]; length: number }[]) {
  const state = JSON.stringify({ page, rows })
  window.open(`/api/print/songwriting-lab?state=${encodeURIComponent(state)}`, '_blank')
}
