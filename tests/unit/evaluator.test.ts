import { describe, expect, test } from 'vitest'
import { evaluateSelection } from '../../src/evaluator'
import reference from '../fixtures/reference.json'

const failure = (message: string) => ({
  ok: false,
  error: `Error evaluating expression: ${message}`,
})

describe('input rules', () => {
  test('rejects empty input', () => {
    expect(evaluateSelection([5], '')).toEqual({ ok: false, error: 'User code cannot be empty.' })
  })

  test('rejects characters outside the allowed set', () => {
    expect(evaluateSelection([5], 'a')).toEqual({
      ok: false,
      error:
        'Invalid input format. You can use only digits, brackets [](), commas, colons, whitespace, and hyphens.',
    })
  })
})

test('subtracts numbers', () => {
  expect(evaluateSelection([5], '5-3')).toEqual({ ok: true, selected: [2] })
})

test('selects a block of a 2D array', () => {
  expect(evaluateSelection([4, 7], '1:3, -2:')).toEqual({ ok: true, selected: [12, 13, 19, 20] })
})

test('reports an index that is out of bounds', () => {
  expect(evaluateSelection([5], '9')).toEqual(
    failure('index 9 is out of bounds for axis 0 with size 5'),
  )
})

test('reports an unclosed bracket', () => {
  expect(evaluateSelection([5], '[1')).toEqual(failure("'[' was never closed (<string>, line 1)"))
})

test('reports errors the desktop version ignored', () => {
  expect(evaluateSelection([5], '0],[1')).toEqual(
    failure("'tuple' object has no attribute 'flatten'"),
  )
  expect(evaluateSelection([5], '4]-[99')).toEqual(
    failure('index -95 is out of bounds for axis 0 with size 5'),
  )
})

test.each(['(', '[', '-', '1-', '1,', '[0]'])('survives a huge run of %s', (piece) => {
  const start = performance.now()
  expect(evaluateSelection([5], piece.repeat(100_000)).ok).toBe(false)
  expect(performance.now() - start).toBeLessThan(1000)
})

test('treats a pasted non-breaking space like Python does', () => {
  const group = reference.groups.find((g) => g.name === 'handwritten')!
  const [, error] = group.cases.find(([code]) => code === '1\u00a0')!
  expect(evaluateSelection([5], '1\u00a0')).toEqual({
    ok: false,
    error: reference.errors[error as number],
  })
})
