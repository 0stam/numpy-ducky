import raw from '../../assets/levels/levels.json'

export interface Level {
  description: string
  dimensions: readonly number[]
  solution: readonly number[]
  /** Array axes in display order, or null for the default order. */
  axisOrder: readonly number[] | null
}

interface RawLevel {
  description: string
  dimensions: number[]
  solution: number[]
  axis_order?: number[]
}

export const levels: readonly Level[] = (raw as RawLevel[]).map((level) => ({
  description: level.description,
  dimensions: level.dimensions,
  solution: level.solution,
  axisOrder: level.axis_order?.length ? level.axis_order : null,
}))
