import { readFileSync } from 'node:fs'
import { expect, test } from 'vitest'
import { evaluateSelection } from '../../src/evaluator'

interface Reference {
  python: string
  numpy: string
  errors: string[]
  groups: { name: string; dimensions: number[]; cases: [string, number | number[]][] }[]
}

// Set REFERENCE to check a larger file made with `record_reference.py --full`.
const path = process.env.REFERENCE ?? new URL('../fixtures/reference.json', import.meta.url)
const reference = JSON.parse(readFileSync(path, 'utf-8')) as Reference

function describeAnswer(answer: string | number[]): string {
  return typeof answer === 'string' ? answer : JSON.stringify(answer)
}

test.each(reference.groups)(
  'matches NumPy: $name $dimensions',
  ({ dimensions, cases }) => {
    const mismatches = new Map<string, string[]>()

    for (const [code, recorded] of cases) {
      const expected = describeAnswer(
        typeof recorded === 'number' ? reference.errors[recorded] : recorded,
      )
      const result = evaluateSelection(dimensions, code)
      const actual = describeAnswer(result.ok ? result.selected : result.error)

      if (actual !== expected) {
        const group = expected.startsWith('[') ? 'a selection' : expected
        const examples = mismatches.get(group) ?? []
        examples.push(`${JSON.stringify(code.slice(0, 60))} gave ${actual}, expected ${expected}`)
        mismatches.set(group, examples)
      }
    }

    const report = [...mismatches]
      .sort(([, a], [, b]) => b.length - a.length)
      .map(([group, examples]) => `${examples.length}x ${group}\n  ${examples.slice(0, 3).join('\n  ')}`)
    expect(report.join('\n')).toBe('')
  },
  120_000,
)
