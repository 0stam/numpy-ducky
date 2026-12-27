const AXIS_NAMES = ['X', 'Y', 'Z']

export interface RemappedAxes {
  shape: number[]
  names: string[]
  /** Flat array index of the element shown at the given display position. */
  flatIndex(...idx: number[]): number
}

export function remapAxes(
  shape: readonly number[],
  axisOrder: readonly number[] | null,
): RemappedAxes {
  const order = axisOrder ?? shape.map((_, axis) => axis)

  if (order.length !== shape.length) throw new Error('Incorrect axis count')
  if (new Set(order).size !== order.length) throw new Error('Duplicate axis')
  if (Math.max(...order) >= shape.length || Math.min(...order) < 0) {
    throw new Error('Axis idx out of bounds')
  }
  if (order.length > AXIS_NAMES.length) throw new Error('Not enough base axis names')

  return {
    shape: order.map((axis) => shape[axis]),
    names: order.map((axis) => AXIS_NAMES[axis]),
    flatIndex: (...idx) =>
      shape.reduce((flat, size, axis) => flat * size + idx[order.indexOf(axis)], 0),
  }
}
