import { PythonError } from './tokenizer'
import { fitsInt64, formatShape, slicePositions, type Sequence, type Value } from './values'

/** A NumPy array, or a NumPy number when the shape is empty. */
export interface NdArray {
  type: 'ndarray'
  shape: number[]
  data: bigint[]
  /** False once a calculation has turned the numbers into something that can't be an index. */
  integers: boolean
}

const MAX_DIMENSIONS = 64
const NOT_AN_INDEX =
  'only integers, slices (`:`), ellipsis (`...`), numpy.newaxis (`None`) ' +
  'and integer or boolean arrays are valid indices'
const TOO_LARGE = 'Python int too large to convert to C long'

const product = (shape: readonly number[]) => shape.reduce((total, size) => total * size, 1)

export function arange(shape: readonly number[]): NdArray {
  const data = Array.from({ length: product(shape) }, (_, i) => BigInt(i))
  return { type: 'ndarray', shape: [...shape], data, integers: true }
}

type NumberKind = 'int64' | 'uint64' | 'float' | 'object'

interface Converted {
  shape: number[]
  data: bigint[]
  kind: NumberKind
}

/** What `np.asarray` makes of a list or tuple. */
function toArray(sequence: Sequence): Converted {
  const shape: number[] = []
  const data: bigint[] = []
  let depthLimit = MAX_DIMENSIONS
  let depthKnown = false
  let ragged = false

  const visit = (value: Value, depth: number): void => {
    if (value.type !== 'list' && value.type !== 'tuple') {
      if (value.type === 'int') data.push(value.value)
      if (depth < depthLimit) {
        ragged ||= depthKnown || shape.length > depth
        depthLimit = depth
      }
      depthKnown = true
      return
    }

    if (depth === depthLimit) {
      if (!depthKnown) {
        throw new PythonError(
          'setting an array element with a sequence. The requested array would exceed ' +
            `the maximum number of dimension of ${MAX_DIMENSIONS}.`,
        )
      }
      ragged = true
      return
    }

    const size = value.items.length
    if (shape.length === depth) {
      shape.push(size)
    } else if (shape[depth] !== size) {
      ragged = true
      depthLimit = depth
      depthKnown = true
      return
    }
    if (size === 0) {
      depthLimit = depth + 1
      depthKnown = true
    }
    for (const item of value.items) visit(item, depth + 1)
  }
  visit(sequence, 0)

  if (ragged) {
    throw new PythonError(
      'setting an array element with a sequence. The requested array has an inhomogeneous shape ' +
        `after ${depthLimit} dimensions. The detected shape was ` +
        `${formatShape(shape.slice(0, depthLimit))} + inhomogeneous part.`,
    )
  }
  return { shape, data, kind: numberKind(data) }
}

function numberKind(data: bigint[]): NumberKind {
  if (data.length === 0) return 'float'
  if (data.every(fitsInt64)) return 'int64'
  return data.every((value) => value >= 0n && value < 2n ** 64n) ? 'uint64' : 'object'
}

function broadcastShapes(shapes: readonly number[][]): number[] | null {
  const result: number[] = []
  const dimensions = Math.max(...shapes.map((shape) => shape.length))
  for (let axis = 1; axis <= dimensions; axis++) {
    const sizes = shapes.map((shape) => shape.at(-axis) ?? 1).filter((size) => size !== 1)
    if (new Set(sizes).size > 1) return null
    result.unshift(sizes[0] ?? 1)
  }
  return result
}

/** Repeats data so that it fills a larger, compatible shape. */
function broadcast(data: bigint[], shape: readonly number[], target: readonly number[]): bigint[] {
  let positions = [0]
  target.forEach((size, axis) => {
    const ownSize = shape[axis - target.length + shape.length] ?? 1
    positions = positions.flatMap((position) =>
      Array.from({ length: size }, (_, i) => position * ownSize + (ownSize === 1 ? 0 : i)),
    )
  })
  return positions.map((position) => data[position])
}

const listShapes = (shapes: readonly number[][]) =>
  // Unlike in other messages, there is no space after the commas
  shapes.map((shape) => `${formatShape(shape).replaceAll(', ', ',')} `).join('')

function checkBounds(index: bigint, axis: number, size: number): number {
  const length = BigInt(size)
  if (index < -length || index >= length) {
    throw new PythonError(
      `index ${index} is out of bounds for axis ${axis} with size ${size}`,
    )
  }
  return Number(index < 0n ? index + length : index)
}

type AxisKey =
  | { type: 'int'; value: bigint }
  | { type: 'slice'; slice: Extract<Value, { type: 'slice' }> }
  | { type: 'array'; shape: number[]; data: bigint[] }

function toAxisKey(value: Value): AxisKey {
  if (value.type === 'slice') return { type: 'slice', slice: value }
  if (value.type === 'int') {
    if (fitsInt64(value.value)) return value
    throw new PythonError(numberKind([value.value]) === 'uint64' ? TOO_LARGE : NOT_AN_INDEX)
  }
  if (value.type === 'ndarray') throw new Error('Arrays are never nested in player input')

  const { shape, data, kind } = toArray(value)
  if (kind === 'object') throw new PythonError(NOT_AN_INDEX)
  return { type: 'array', shape, data: data.map((index) => BigInt.asIntN(64, index)) }
}

export function indexArray(array: NdArray, key: Value): NdArray {
  const isScalar = array.shape.length === 0
  if (isScalar) {
    if (key.type === 'tuple' && key.items.length === 0) return array
    throw new PythonError('invalid index to scalar variable.')
  }

  const keys = (key.type === 'tuple' ? key.items : [key]).map(toAxisKey)
  if (keys.length > array.shape.length) {
    throw new PythonError(
      `too many indices for array: array is ${array.shape.length}-dimensional, ` +
        `but ${keys.length} were indexed`,
    )
  }

  // NumPy resolves numbers and slices first, then arrays
  const plain = array.shape.map((size, axis): number[] | null => {
    const axisKey = keys[axis]
    if (!axisKey) return Array.from({ length: size }, (_, i) => i)
    if (axisKey.type === 'int') return [checkBounds(axisKey.value, axis, size)]
    return axisKey.type === 'slice' ? slicePositions(axisKey.slice, size) : null
  })

  const arrays = keys.flatMap((axisKey, axis) =>
    axisKey.type === 'array' ? [{ ...axisKey, axis }] : [],
  )
  const arrayShape = arrays.length ? broadcastShapes(arrays.map(({ shape }) => shape)) : []
  if (!arrayShape) {
    throw new PythonError(
      'shape mismatch: indexing arrays could not be broadcast together with shapes ' +
        listShapes(arrays.map(({ shape }) => shape)),
    )
  }

  const strides = array.shape.map((_, axis) => product(array.shape.slice(axis + 1)))
  let arrayOffsets: number[] = Array(product(arrayShape)).fill(0)
  if (arrayOffsets.length > 0) {
    for (const { shape, data, axis } of arrays) {
      const positions = data.map((index) => checkBounds(index, axis, array.shape[axis]))
      const offsets = broadcast(positions.map(BigInt), shape, arrayShape)
      arrayOffsets = arrayOffsets.map((offset, i) => offset + Number(offsets[i]) * strides[axis])
    }
  }

  // Array results take the place of the axes they index, or go first when those are apart.
  // Numbers count as arrays here if there is any real array.
  const advanced = keys.flatMap((axisKey, axis) => (axisKey.type === 'slice' ? [] : [axis]))
  const together = advanced.every((axis, i) => axis === advanced[0] + i)
  const arrayPlace = arrays.length && together ? advanced[0] : 0

  const shape: number[] = []
  let offsets = [0]
  const extend = (steps: number[]) => {
    offsets = offsets.flatMap((offset) => steps.map((step) => offset + step))
  }
  array.shape.forEach((_, axis) => {
    if (axis === arrayPlace) {
      shape.push(...arrayShape)
      extend(arrayOffsets)
    }
    const positions = plain[axis]
    if (!positions) return
    if (keys[axis]?.type !== 'int') shape.push(positions.length)
    extend(positions.map((position) => position * strides[axis]))
  })

  if (shape.length > MAX_DIMENSIONS) {
    throw new PythonError(
      `number of dimensions must be within [0, ${MAX_DIMENSIONS}], ` +
        `indexing result would have ${shape.length}`,
    )
  }
  return { ...array, shape, data: offsets.map((offset) => array.data[offset]) }
}

export function subtractFromArray(left: NdArray, right: Value): NdArray {
  if (right.type === 'slice' || right.type === 'ndarray') {
    throw new Error('Player input never subtracts these')
  }

  let other: Converted
  if (right.type === 'int') {
    if (left.integers && !fitsInt64(right.value)) throw new PythonError(TOO_LARGE)
    other = { shape: [], data: [right.value], kind: 'int64' }
  } else {
    other = toArray(right)
  }

  const shape = broadcastShapes([left.shape, other.shape])
  if (!shape) {
    throw new PythonError(
      'operands could not be broadcast together with shapes ' +
        listShapes([left.shape, other.shape]),
    )
  }
  const a = broadcast(left.data, left.shape, shape)
  const b = broadcast(other.data, other.shape, shape)
  return {
    type: 'ndarray',
    shape,
    data: a.map((value, i) => BigInt.asIntN(64, value - b[i])),
    integers: left.integers && other.kind === 'int64',
  }
}

/** Sorted positions marked by `mask[selection.flatten()] = 1`. */
export function markedPositions(selection: NdArray, total: number): number[] {
  if (!selection.integers) {
    throw new PythonError('arrays used as indices must be of integer (or boolean) type')
  }
  const marked = new Set(selection.data.map((index) => checkBounds(index, 0, total)))
  return [...marked].sort((a, b) => a - b)
}
