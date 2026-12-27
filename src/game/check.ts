import { evaluateSelection } from '../evaluator'
import type { Level } from './levels'

// Cell values: 0 grass, 1 water, 2 duck on grass, 3 duck in water
const WATER = 1
const DUCK = 2

export interface Answer {
  correct: boolean
  cells: number[]
  error: string | null
}

export function unansweredCells(level: Level): number[] {
  const cells: number[] = Array(level.dimensions.reduce((a, b) => a * b, 1)).fill(0)
  for (const position of level.solution) cells[position] = DUCK
  return cells
}

export function checkAnswer(level: Level, code: string): Answer {
  const cells = unansweredCells(level)
  const selection = evaluateSelection(level.dimensions, code)
  if (!selection.ok) return { correct: false, cells, error: selection.error }

  for (const position of selection.selected) cells[position] += WATER
  const correct = cells.every((cell) => cell === 0 || cell === DUCK + WATER)
  return { correct, cells, error: null }
}
