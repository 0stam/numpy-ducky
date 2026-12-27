import duckInWater from '../assets/tiles/duck-in-water.webp'
import duckOnGrass from '../assets/tiles/duck-on-grass.webp'
import grass from '../assets/tiles/grass.webp'
import water from '../assets/tiles/water.webp'
import { remapAxes } from '../game/axisRemap'
import type { Level } from '../game/levels'

const TILES = [grass, water, duckOnGrass, duckInWater]

/** Downloaded in advance and kept, so that tiles never flicker when they first change. */
export const preloadedTiles = TILES.map((url) => {
  const image = new Image()
  image.src = url
  return image
})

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

/** Changes the tiles of a drawn level. Drawing it again would make the whole picture blink. */
export function updateTiles(root: SVGElement, cells: readonly number[]): void {
  for (const image of root.querySelectorAll('image')) {
    const cell = String(cells[Number(image.dataset.index)])
    if (image.dataset.cell === cell) continue
    image.dataset.cell = cell
    image.setAttribute('href', TILES[Number(cell)])
  }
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
