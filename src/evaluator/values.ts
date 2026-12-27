import type { NdArray } from './ndarray'
import { PythonError } from './tokenizer'

export interface Slice {
  type: 'slice'
  start: Value | null
  stop: Value | null
  step: Value | null
}

export interface Sequence {
  type: 'list' | 'tuple'
  items: Value[]
}

export type Value = { type: 'int'; value: bigint } | Sequence | Slice | NdArray

const INDEX_LIMIT = 2n ** 63n

export function fitsInt64(value: bigint): boolean {
  return value >= -INDEX_LIMIT && value < INDEX_LIMIT
}

/** Positions selected by a slice in a sequence of the given length. */
export function slicePositions(slice: Slice, length: number): number[] {
  const step = slicePart(slice.step) ?? 1n
  if (step === 0n) throw new PythonError('slice step cannot be zero')

  const size = BigInt(length)
  const lowest = step > 0n ? 0n : -1n
  const highest = step > 0n ? size : size - 1n
  const resolve = (part: bigint | null, fallback: bigint) => {
    if (part === null) return fallback
    const position = part < 0n ? part + size : part
    return position < lowest ? lowest : position > highest ? highest : position
  }

  const start = resolve(slicePart(slice.start), step > 0n ? lowest : highest)
  const stop = resolve(slicePart(slice.stop), step > 0n ? highest : lowest)

  const positions: number[] = []
  for (let at = start; step > 0n ? at < stop : at > stop; at += step) positions.push(Number(at))
  return positions
}

function slicePart(part: Value | null): bigint | null {
  if (part === null) return null
  if (part.type !== 'int') {
    throw new PythonError(
      'slice indices must be integers or None or have an __index__ method',
    )
  }
  return part.value
}

export function indexSequence(sequence: Sequence, key: Value): Value {
  const { type, items } = sequence
  if (key.type === 'slice') {
    return { type, items: slicePositions(key, items.length).map((at) => items[at]) }
  }
  if (key.type !== 'int') {
    throw new PythonError(`${type} indices must be integers or slices, not ${typeName(key)}`)
  }
  if (!fitsInt64(key.value)) {
    throw new PythonError("cannot fit 'int' into an index-sized integer")
  }

  const position = key.value < 0n ? key.value + BigInt(items.length) : key.value
  if (position < 0n || position >= BigInt(items.length)) {
    throw new PythonError(`${type} index out of range`)
  }
  return items[Number(position)]
}

export function typeName(value: Value): string {
  if (value.type !== 'ndarray') return value.type
  if (value.shape.length > 0) return 'numpy.ndarray'
  return value.integers ? 'numpy.int64' : 'numpy.float64'
}

export function formatShape(shape: readonly number[]): string {
  return shape.length === 1 ? `(${shape[0]},)` : `(${shape.join(', ')})`
}
