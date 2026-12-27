import duckOnGrass from '../../assets/images/tile_actual_grass_duck.jpg'
import grass from '../../assets/images/tile_actual_grass.jpg'
import duckInWater from '../../assets/images/tile_water_duck.jpg'
import water from '../../assets/images/tile_water.jpg'
import { remapAxes } from '../game/axisRemap'
import type { Level } from '../game/levels'

const TILES = [grass, water, duckOnGrass, duckInWater]

const TILE = 500
const FONT_SIZE = 67
const LABEL_OFFSET = 80
const AXIS_OFFSET = 120

function svg(tag: string, attributes: Record<string, string | number>): SVGElement {
  const created = document.createElementNS('http://www.w3.org/2000/svg', tag)
  for (const [name, value] of Object.entries(attributes)) created.setAttribute(name, String(value))
  return created
}

function label(text: string, x: number, y: number, attributes = {}): SVGElement {
  const created = svg('text', { x, y, ...attributes })
  created.textContent = text
  return created
}

/** Draws a 1D or 2D level. 1D levels are shown as a single column. */
export function render2d(level: Level, cells: readonly number[]): SVGElement {
  const { shape, names, flatIndex } = remapAxes(level.dimensions, level.axisOrder)
  const [rows, columns = 1] = shape
  const is2d = shape.length === 2
  const width = columns * TILE
  const height = rows * TILE

  const [left, right] = [-215, width + 245]
  const [top, bottom] = is2d ? [-215, height + 260] : [-100, height + 100]
  const root = svg('svg', {
    viewBox: `${left} ${top} ${right - left} ${bottom - top}`,
    'font-family': 'Arial, Liberation Sans, Helvetica, sans-serif',
    'font-weight': 'bold',
    'font-size': FONT_SIZE,
    'text-anchor': 'middle',
    'dominant-baseline': 'central',
  })

  for (let row = 0; row < rows; row++) {
    for (let column = 0; column < columns; column++) {
      const index = is2d ? flatIndex(row, column) : row
      root.append(
        svg('image', {
          href: TILES[cells[index]],
          x: column * TILE,
          y: row * TILE,
          width: TILE,
          height: TILE,
          'data-index': index,
          'data-cell': cells[index],
        }),
      )
    }
  }

  for (let row = 0; row < rows; row++) {
    root.append(label(String(row), -LABEL_OFFSET, (row + 0.5) * TILE))
  }
  root.append(label(names[0], width + AXIS_OFFSET, height / 2, { 'data-axis': 0 }))

  if (is2d) {
    for (let column = 0; column < columns; column++) {
      root.append(label(String(column), (column + 0.5) * TILE, -LABEL_OFFSET))
    }
    root.append(label(names[1], width / 2, height + AXIS_OFFSET, { 'data-axis': 1 }))
  }

  return root
}
