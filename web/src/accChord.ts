// just_fantastic: music theory and song explorer
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

// The chord the Accompaniment pages play their styles over: one choice shared by
// every accompaniment page, remembered, and kept in the address (?chord=Dm).
// The server moves each style there (accompaniment.fit_to_chord).
import { reactive } from 'vue'

export const MAJOR_ROOTS = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
export const MINOR_ROOTS = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B']
const PC: Record<string, number> = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 }
const STORE = 'jf.accChord'

export function parseChord(text: string | null | undefined): { pc: number; minor: boolean } | null {
  const m = /^([A-G])([#b]?)(m?)$/.exec((text ?? '').trim())
  if (!m) return null
  return { pc: (PC[m[1]] + (m[2] === '#' ? 1 : m[2] === 'b' ? -1 : 0) + 12) % 12, minor: m[3] === 'm' }
}

function initial() {
  const fromUrl = parseChord(new URLSearchParams(location.search).get('chord'))
  let saved: string | null = null
  try { saved = localStorage.getItem(STORE) } catch { /* private mode */ }
  return fromUrl ?? parseChord(saved) ?? { pc: 0, minor: false }
}

export const accChord = reactive(initial())

/** 'C', 'Dm', 'Bb', 'F#m' */
export function chordSymbol(pc = accChord.pc, minor = accChord.minor): string {
  return (minor ? MINOR_ROOTS : MAJOR_ROOTS)[pc] + (minor ? 'm' : '')
}

export function setChord(pc: number, minor: boolean) {
  accChord.pc = pc
  accChord.minor = minor
  try { localStorage.setItem(STORE, chordSymbol()) } catch { /* private mode */ }
}

const MAJOR = [0, 2, 4, 5, 7, 9, 11]
const MINOR = [0, 2, 3, 5, 7, 8, 10]

/** A pitch's degree (1-7) in the scale of the chosen chord (major, or natural
 *  minor for a minor chord), or null for a note outside it. */
export function chordDegree(pitch: number): number | null {
  const i = (accChord.minor ? MINOR : MAJOR).indexOf((((pitch - accChord.pc) % 12) + 12) % 12)
  return i < 0 ? null : i + 1
}
