import { expect, test } from 'vitest'
import { remapAxes } from '../../src/game/axisRemap'

test('no axis order keeps shape and names', () => {
  const a = remapAxes([2, 3], null)
  expect([a.shape, a.names, a.flatIndex(1, 2)]).toEqual([[2, 3], ['X', 'Y'], 5])
})

test('swaps two axes', () => {
  const b = remapAxes([2, 2], [1, 0])
  expect([b.names, b.flatIndex(1, 0)]).toEqual([['Y', 'X'], 1])
})

test('reorders three axes', () => {
  const c = remapAxes([2, 3, 4], [2, 0, 1])
  expect([c.shape, c.names, c.flatIndex(2, 0, 1)]).toEqual([[4, 2, 3], ['Z', 'X', 'Y'], 6])
})

test.each([
  [[2, 3], [0], 'Incorrect axis count'],
  [[2, 3], [0, 0], 'Duplicate axis'],
  [[2, 3], [0, 2], 'Axis idx out of bounds'],
  [[2, 3], [-1, 0], 'Axis idx out of bounds'],
  [[1, 1, 1, 1], [0, 1, 2, 3], 'Not enough base axis names'],
])('rejects shape %j with order %j', (shape, order, message) => {
  expect(() => remapAxes(shape, order)).toThrow(message)
})
