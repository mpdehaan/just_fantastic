// just_fantastic: music theory and song explorer
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

// The drum grid's data: grooves as the server gives them (drums.to_json), the
// Drumming pages, and playing a grid. The notes a grid plays are worked out on
// the server (/api/drums/events, drums.events), so the screen and the tests agree.
import { accompany } from '../../accompany'
import { getJSON, postJSON } from '../../api'
import { drumKit, play, setDrumKit, type NoteEvent } from '../../audio/engine'

export interface DrumHit { note: number; step: number; velocity: number; limb: string; repeat: number; flam: boolean; choke: boolean }
export interface DrumRow { note: number; name: string; short: string; limb: string }
export interface DrumTry { name: string; text: string; rows: { note: number; hits: DrumHit[] }[]; swing: number | null; bpm: number | null;
  offsets: Record<string, number> }
export interface DrumSection { name: string; kind: string; bar: number; bars: number; text: string }
export interface DrumGroove {
  id: string; name: string; summary: string; steps: number; beats: number; bars: number; bpm: number; tempo: [number, number]
  swing: number; swingUnit: number; kit: number; kitName: string; simplified: boolean; offsets: Record<string, number>
  rows: DrumRow[]; hits: DrumHit[]; counting: string[]; layers: { label: string; notes: number[] }[]; tries: DrumTry[]
  sections: DrumSection[]; chords: [number, number, string][]; tempoRamp: [number, number] | null; fade: [number, number] | null
  seconds: number
}
export interface DrumExample { label: string; groove: string; swing: number | null; offsets: Record<string, number>; humanize: string;
  bpm: number | null; note: string }
export interface DrumPage {
  id: string; chapter: string; chapterTitle: string; color: string; title: string; summary: string; body: string[]; listen: string[]
  research: string[]; kinds: { name: string; text: string }[]; history: string[]; drummers: { name: string; text: string }[]
  kind: string; note: string; examples: DrumExample[]; page: number; total: number; prev: string | null; next: string | null
  prevTitle: string | null; nextTitle: string | null
  label?: string; pdf?: string; sheet?: string // a Drum Styles page: its sheet, the label and PDF it prints in
  pieces?: { family: string; title: string; pieces: { note: number; name: string; short: string }[] }[]
}
export interface DrumContents {
  title: string; heading: string; intro: string; total: number; colors: Record<string, string>
  chapters: { key: string; title: string; blurb: string; pages: { id: string; title: string; summary: string; page: number }[] }[]
}

export interface DrumStylesOverview {
  title: string; heading: string; intro: string
  sheets: { id: string; title: string; blurb: string; color: string; pages: number; grooves: number; first: string }[]
}
export interface DrumStyleSheet {
  id: string; title: string; heading: string; blurb: string; intro: string[]; where: string[]; research: string[]
  drummers: { name: string; text: string }[]; color: string; first: string; total: number; pdf: string
  pages: { id: string; title: string; summary: string; page: number; simplified: boolean }[]
}

/** One color per limb, as in the PDFs (drumming.LIMB_COLORS). */
export const LIMB_COLORS: Record<string, string> = { RH: '#3E63DD', LH: '#F76B15', RF: '#30A46C', LF: '#8E4EC6', XP: '#8B8D98', '--': '#6B6B6B' }
export const LIMB_NAMES: Record<string, string> = { RH: 'right hand', LH: 'left hand', RF: 'right foot', LF: 'left foot',
  XP: 'another player', '--': 'a machine' }
export const LEVELS = { g: 30, s: 58, n: 85, a: 112 }
/** How a hit is shaded: pale for a ghost, full for an accent. */
export function shade(velocity: number): number {
  return velocity <= 45 ? 0.3 : velocity < 70 ? 0.55 : velocity <= 100 ? 0.82 : 1
}

const grooves = new Map<string, Promise<DrumGroove>>()
export function fetchGroove(id: string): Promise<DrumGroove> {
  if (!grooves.has(id)) grooves.set(id, getJSON<DrumGroove>(`/api/drums/groove/${encodeURIComponent(id)}`))
  return grooves.get(id)!.then((g) => JSON.parse(JSON.stringify(g)) as DrumGroove) // a fresh copy to edit
}

export interface PlayOptions {
  bpm?: number; swing?: number; offsets?: Record<string, number>; humanize?: string; muted?: number[]; loops?: number
  backing?: boolean
}

/** Play a grid for ``owner``: the server turns it into notes (swing, offsets,
 *  humanize, rolls, flams), with chords in the chosen accompaniment if asked. */
export async function playGroove(owner: string, g: DrumGroove, o: PlayOptions = {}) {
  if (drumKit.program !== g.kit && kitFollowsGroove.on) await setDrumKit(g.kit, false)
  const r = await postJSON<{ events: NoteEvent[]; seconds: number }>('/api/drums/events', {
    groove: g, bpm: o.bpm ?? g.bpm, swing: o.swing ?? g.swing, offsets: o.offsets ?? {}, humanize: o.humanize ?? 'off',
    muted: o.muted ?? [], loops: o.loops ?? 1,
    backing: o.backing ? (accompany.style === 'written' ? 'block' : accompany.style) : undefined,
  })
  await play(owner, r.events, 'drums')
  return r.seconds
}

/** Whether pressing play on a groove switches to the kit it suggests (on until
 *  the kit is chosen by hand on a grid). */
export const kitFollowsGroove = { on: true }

/** Open a grid as a PDF, as it is on screen. */
export function printGrid(g: DrumGroove, title: string) {
  const state = JSON.stringify({ ...g, layers: [], tries: [], sections: [], rows: [] })
  window.open(`/api/print/drum-grid?state=${encodeURIComponent(state)}&title=${encodeURIComponent(title)}`, '_blank')
}

/** The rows a grid shows: every row with a hit, plus any the groove lists. */
export const ROW_ORDER = [49, 57, 55, 52, 51, 59, 53, 46, 42, 54, 56, 39, 75, 37, 50, 48, 47, 45, 43, 41, 38, 40, 44, 35, 36]
export function sortRows(rows: DrumRow[]): DrumRow[] {
  const at = (n: number) => { const i = ROW_ORDER.indexOf(n); return i < 0 ? -1 : i }
  return [...rows].sort((a, b) => at(a.note) - at(b.note) || a.note - b.note)
}
