// just_fantastic: music theory and song explorer
// Copyright (C) 2026  Michael DeHaan
// SPDX-License-Identifier: GPL-3.0-or-later

// The PDF colors (served by /api/palette, so the screen always matches the paper).
import { reactive } from 'vue'
import { getJSON } from './api'

export const theme = reactive({
  degrees: {
    1: '#e5484d', 2: '#f76b15', 3: '#e2b203', 4: '#30a46c', 5: '#0090ff', 6: '#8e4ec6', 7: '#d6409f',
  } as Record<number, string>,
  lightTextOn: [3] as number[],
  chromatic: '#8b8d98',
  ink: '#1a1a1a',
  muted: '#6b6b6b',
})

export async function loadTheme() {
  const p = await getJSON<{ degrees: Record<string, string>; lightTextOn: number[]; chromatic: string; ink: string; muted: string }>('/api/palette')
  for (const [d, c] of Object.entries(p.degrees)) theme.degrees[Number(d)] = c
  theme.lightTextOn = p.lightTextOn
  theme.chromatic = p.chromatic
  theme.ink = p.ink
  theme.muted = p.muted
}

export function degreeColor(degree: number | null | undefined): string {
  return degree ? theme.degrees[degree] ?? theme.chromatic : theme.chromatic
}

export function darkTextOn(degree: number | null | undefined): boolean {
  return !!degree && theme.lightTextOn.includes(degree)
}

const NAMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
const MAJOR = [0, 2, 4, 5, 7, 9, 11]

/** A pitch's degree in C major (1-7), or null for a black key. */
export function degreeInC(pitch: number): number | null {
  const i = MAJOR.indexOf(((pitch % 12) + 12) % 12)
  return i < 0 ? null : i + 1
}

export function noteName(pitch: number, octave = false, spell?: Record<number, string>): string {
  const pc = ((pitch % 12) + 12) % 12
  return (spell?.[pc] ?? NAMES[pc]) + (octave ? String(Math.floor(pitch / 12) - 1) : '')
}
