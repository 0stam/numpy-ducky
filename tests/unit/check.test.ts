import { expect, test } from 'vitest'
import { checkAnswer, unansweredCells } from '../../src/game/check'

const level = { description: '', dimensions: [2, 3], solution: [1, 4], axisOrder: null }

test('before answering there are only ducks and grass', () => {
  expect(unansweredCells(level)).toEqual([0, 2, 0, 0, 2, 0])
})

test('a correct answer puts every duck in water', () => {
  expect(checkAnswer(level, ':,1')).toEqual({
    correct: true,
    cells: [0, 3, 0, 0, 3, 0],
    error: null,
  })
})

test('a wrong answer shows misplaced water', () => {
  expect(checkAnswer(level, '1')).toEqual({
    correct: false,
    cells: [0, 2, 0, 1, 3, 1],
    error: null,
  })
})

test('extra water is wrong even when all ducks are in water', () => {
  expect(checkAnswer(level, ':').correct).toBe(false)
})

test('selecting nothing is wrong but not an error', () => {
  expect(checkAnswer(level, '[]')).toEqual({
    correct: false,
    cells: [0, 2, 0, 0, 2, 0],
    error: null,
  })
})

test('an error leaves the ducks without water', () => {
  expect(checkAnswer(level, '9')).toEqual({
    correct: false,
    cells: [0, 2, 0, 0, 2, 0],
    error: 'Error evaluating expression: index 9 is out of bounds for axis 0 with size 2',
  })
})
