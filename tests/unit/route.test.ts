import { expect, test } from 'vitest'
import { hashForLevel, levelFromHash } from '../../src/game/route'

test('reads the level from the address', () => {
  expect(levelFromHash('#18', 34)).toBe(18)
  expect(levelFromHash('#33', 34)).toBe(33)
})

test.each(['', '#', '#34', '#-1', '#1.5', '#abc', '#1e1', '# 1'])(
  'opens the first level for %j',
  (hash) => {
    expect(levelFromHash(hash, 34)).toBe(0)
  },
)

test('writes the level to the address', () => {
  expect(hashForLevel(18)).toBe('#18')
})
