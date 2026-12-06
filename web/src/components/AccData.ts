// just_fantastic: music theory and song explorer
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

// The Accompaniment section's data (from /api/accompaniment) and the bits of
// accompaniment.py's drawing that every Acc component shares.
import type { NoteEvent } from '../audio/engine'

export interface AccHit { hand: 'R' | 'L' | 'P'; start: number; length: number; pitches: number[] }
export interface AccStyle {
  name: string; slug: string; summary: string; description: string; hear: string; tips: string[]; onOrgan: string
  hits: AccHit[]; chordMarks: [number, string][]; beats: number; split: number; swing: boolean; meter: string
  bpm: number; length: number; say: [number, string][]; swell: [number, number][]; swellLabel: string
  spell: Record<string, string>; hands: string[]; lanes: [string, number][]; page: number
}
export interface AccInstrument {
  page: number; title: string; heading: string; sections: { title: string; text: string }[]
  drawbarsText: string; speakerText: string; feet: string[]; drawbarColors: string[]
  registrations: { setting: string; text: string }[]
}
export interface AccSheet {
  key: string; tab: string; title: string; label: string; heading: string; intro: string; pdf: string
  total: number; styles: AccStyle[]; instrument: AccInstrument | null; chord: AccChordInfo
}
export interface AccChordInfo {
  symbol: string; name: string; root: string; quality: 'major' | 'minor'; pitches: number[]
  tones: { '1': string; '3': string; '5': string; '7': string }
}

export const GRID = '#e4e4e4'
export const BAR_LINE = '#9a9a9a'
export const SWELL = '#30A46C'
export const HAND_BAND: Record<string, string> = { R: '#f6f8fc', L: '#fbf6f1', P: '#f5f3fb' }
export const HAND_INK: Record<string, string> = { R: '#3d63dd', L: '#c2620a', P: '#6e56cf' }
export const HAND_NAME: Record<string, string> = { R: 'right hand', L: 'left hand', P: 'pedals' }
export const COUNT_WORDS: Record<number, string[]> = { 2: ['', '&'], 3: ['', '&', 'a'], 4: ['', 'e', '&', 'a'] }

export function spellOf(style: AccStyle): Record<number, string> {
  return Object.fromEntries(Object.entries(style.spell).map(([k, v]) => [Number(k), v]))
}

export function noteId(hitIndex: number, pitch: number): string {
  return `n${hitIndex}-${pitch}`
}

/** With swing, the second eighth of each beat comes two thirds of the way through it (as in the MIDI). */
function swung(style: AccStyle, t: number): number {
  if (!style.swing) return t
  const b = Math.floor(t)
  const f = t - b
  return b + (f <= 0.5 ? (f * 4) / 3 : 2 / 3 + (f - 0.5) * (2 / 3))
}

/** The two bars, ``passes`` times, as notes to play, each tagged with its drawn note's id. */
export function styleEvents(style: AccStyle, passes = 2): NoteEvent[] {
  const sec = 60 / style.bpm
  const out: NoteEvent[] = []
  for (let n = 0; n < passes; n++) {
    style.hits.forEach((h, i) => {
      const a = swung(style, h.start)
      const b = swung(style, h.start + h.length)
      const strong = h.start === Math.floor(h.start) && h.start % 2 === 0
      for (const p of h.pitches) {
        out.push({ time: (n * style.length + a) * sec, duration: (b - a) * sec, pitch: p,
          velocity: (h.hand === 'R' ? 72 : 64) + (strong ? 8 : 0), id: noteId(i, p) })
      }
    })
  }
  return out
}

export function tint(hex: string, amount: number): string {
  const n = parseInt(hex.slice(1), 16)
  const ch = [n >> 16, (n >> 8) & 255, n & 255].map((c) => Math.round(c + (255 - c) * amount))
  return `rgb(${ch.join(',')})`
}
