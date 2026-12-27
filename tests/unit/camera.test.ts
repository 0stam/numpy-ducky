import { expect, test } from 'vitest'
import { remapAxes } from '../../src/game/axisRemap'
import { levels } from '../../src/game/levels'
import { frameLevel, type Frame, type Vec3 } from '../../src/view/camera'
import recorded from '../fixtures/camera.json'

// The original zooms out by this much for its first 3D picture, which keeps axis letters in view
const ORIGINAL_ZOOM = 0.9

const levels3d = levels.flatMap((level, number) =>
  level.dimensions.length === 3 ? [{ level, number }] : [],
)

function setup(number: number) {
  const level = levels[number]
  const { shape, flatIndex } = remapAxes(level.dimensions, level.axisOrder)
  const [rows, columns, layers] = shape
  const top: number[] = []
  for (let i = 0; i < rows; i++) {
    for (let j = 0; j < columns; j++) top.push(flatIndex(i, j, layers - 1))
  }
  return {
    size: shape as Vec3,
    ducksOnTop: top.some((index) => level.solution.includes(index)),
  }
}

const subtract = (a: Vec3, b: Vec3): Vec3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
const dot = (a: Vec3, b: Vec3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
const cross = (a: Vec3, b: Vec3): Vec3 => [
  a[1] * b[2] - a[2] * b[1],
  a[2] * b[0] - a[0] * b[2],
  a[0] * b[1] - a[1] * b[0],
]
const normalize = (a: Vec3): Vec3 => {
  const length = Math.hypot(...a)
  return [a[0] / length, a[1] / length, a[2] / length]
}

/** Screen position, where 1 is half the panel height. */
function project(frame: Frame, point: Vec3): [number, number] {
  const forward = normalize(subtract(frame.target, frame.position))
  const right = normalize(cross(forward, frame.up))
  const up = cross(right, forward)
  const offset = subtract(point, frame.target)
  return [dot(offset, right) / frame.halfHeight, dot(offset, up) / frame.halfHeight]
}

function corners([rows, columns, layers]: Vec3): Vec3[] {
  return [0, rows].flatMap((x) =>
    [0, columns].flatMap((y) => [0, (layers - 1) * 3].map((z): Vec3 => [x, y, z])),
  )
}

test('there are recordings for every 3D level', () => {
  expect(new Set(recorded.map(({ level }) => level))).toEqual(
    new Set(levels3d.map(({ number }) => number)),
  )
})

test.each(recorded)('level $level in a $panel panel looks like the original', (original) => {
  const { size, ducksOnTop } = setup(original.level)
  const [width, height] = original.panel
  const ours = frameLevel(size, ducksOnTop, width / height)
  const theirs: Frame = {
    position: original.position as Vec3,
    target: original.target as Vec3,
    up: original.up as Vec3,
    halfHeight: original.parallelScale / ORIGINAL_ZOOM,
  }

  for (const corner of corners(size)) {
    const [x, y] = project(ours, corner)
    const [expectedX, expectedY] = project(theirs, corner)
    expect(Math.hypot(x - expectedX, y - expectedY)).toBeLessThan(0.02)
  }
})

test.each(levels3d)('level $number stays inside panels of any shape', ({ number }) => {
  const { size, ducksOnTop } = setup(number)
  for (const aspect of [0.5, 0.75, 1, 1.5, 2]) {
    const frame = frameLevel(size, ducksOnTop, aspect)
    for (const corner of corners(size)) {
      const [x, y] = project(frame, corner)
      expect(Math.abs(x)).toBeLessThan(aspect)
      expect(Math.abs(y)).toBeLessThan(1)
    }
  }
})
