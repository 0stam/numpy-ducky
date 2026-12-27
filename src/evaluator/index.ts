import { interpret } from './interpret'
import { arange, markedPositions } from './ndarray'
import { parse } from './parser'
import { PythonError } from './tokenizer'
import { typeName } from './values'

export type Selection =
  | { ok: true; /** Flat indexes, sorted. */ selected: number[] }
  | { ok: false; error: string }

// Python's \s and \d cover slightly different characters than JavaScript's
const ALLOWED = /^[\p{Nd}[\](),:\-\t-\r\x1c-\x20\x85\xa0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+$/u

/** Finds which elements `array[code]` selects, or the error the player should see. */
export function evaluateSelection(dimensions: readonly number[], code: string): Selection {
  if (!code) return { ok: false, error: 'User code cannot be empty.' }
  if (!ALLOWED.test(code)) {
    return {
      ok: false,
      error:
        'Invalid input format. You can use only digits, brackets [](), commas, colons, ' +
        'whitespace, and hyphens.',
    }
  }

  try {
    // The code can close the bracket early, so it has to be evaluated as a whole
    const array = arange(dimensions)
    const result = interpret(parse(`base_array[${code}]`), array)
    if (result.type !== 'ndarray') {
      throw new PythonError(`'${typeName(result)}' object has no attribute 'flatten'`)
    }
    return { ok: true, selected: markedPositions(result, array.data.length) }
  } catch (error) {
    if (!(error instanceof PythonError)) throw error
    return { ok: false, error: `Error evaluating expression: ${error.message}` }
  }
}
