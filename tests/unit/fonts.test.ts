import { readFileSync } from 'node:fs'
import { expect, test } from 'vitest'
import { levels } from '../../src/game/levels'

// If this fails, run tools/build_fonts.py to add the new characters to the fonts
test('the fonts have every character the game uses', () => {
  const available = readFileSync(
    new URL('../../src/assets/fonts/characters.txt', import.meta.url),
    'utf-8',
  )
  const ascii = Array.from({ length: 0x7f - 0x20 }, (_, i) => String.fromCharCode(0x20 + i))
  const used = new Set([...ascii, ...levels.flatMap(({ description }) => [...description])])
  expect([...used].filter((character) => !available.includes(character))).toEqual([])
})
