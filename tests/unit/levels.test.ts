import { expect, test } from 'vitest'
import { levels } from '../../src/game/levels'

test('loads every level', () => {
  expect(levels).toHaveLength(34)
  expect(levels[18].dimensions).toEqual([6, 6])
  expect(levels[18].description).toContain('Rembember the colon syntax?')
})

test('an empty or missing axis order means the default order', () => {
  expect(levels[0].axisOrder).toBeNull()
  expect(levels[1].axisOrder).toBeNull()
})

test('keeps an explicit axis order', () => {
  expect(levels[33].axisOrder).toEqual([1, 2, 0])
})
