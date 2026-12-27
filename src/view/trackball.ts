import type { Frame, Vec3 } from './camera'

export type Point = [number, number]
export type DragAction = 'rotate' | 'pan' | 'zoom' | 'spin'

// The same feel as VTK's trackball camera, which the desktop version of the game used
const DEGREES_PER_PANEL = 200
const ZOOM_PER_NOTCH = 1.1 ** 2
const ZOOM_PER_HALF_PANEL = 1.1 ** 10

const add = (a: Vec3, b: Vec3, scale = 1): Vec3 => [
  a[0] + b[0] * scale,
  a[1] + b[1] * scale,
  a[2] + b[2] * scale,
]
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

/** Turns a vector around a unit-length axis. */
function turn(vector: Vec3, axis: Vec3, degrees: number): Vec3 {
  const angle = (degrees * Math.PI) / 180
  const along = dot(vector, axis) * (1 - Math.cos(angle))
  const turned = add([0, 0, 0], vector, Math.cos(angle))
  return add(add(turned, cross(axis, vector), Math.sin(angle)), axis, along)
}

/** Directions on the screen, as seen in the scene. */
function screenAxes(view: Frame) {
  const forward = normalize(add(view.target, view.position, -1))
  const right = normalize(cross(forward, view.up))
  return { forward, right, up: cross(right, forward) }
}

export function dragAction(event: {
  button: number
  shiftKey: boolean
  ctrlKey: boolean
}): DragAction | null {
  if (event.button === 1) return 'pan'
  if (event.button === 2) return 'zoom'
  if (event.button !== 0) return null
  return event.shiftKey ? 'pan' : event.ctrlKey ? 'spin' : 'rotate'
}

/** The view after the pointer moved between two points of a panel, given in pixels. */
export function dragView(
  view: Frame,
  action: DragAction,
  from: Point,
  to: Point,
  [width, height]: Point,
): Frame {
  const dx = to[0] - from[0]
  const dy = to[1] - from[1]

  switch (action) {
    case 'rotate': {
      const offset = add(view.position, view.target, -1)
      const sideways = turn(offset, normalize(view.up), (-dx / width) * DEGREES_PER_PANEL)
      const moved = { ...view, position: add(view.target, sideways) }
      const { right } = screenAxes(moved)
      const tilted = turn(sideways, right, (-dy / height) * DEGREES_PER_PANEL)
      const position = add(view.target, tilted)
      // Keeping "up" square to the view allows turning over the top without getting stuck
      return { ...view, position, up: screenAxes({ ...view, position }).up }
    }
    case 'pan': {
      const { right, up } = screenAxes(view)
      const unitsPerPixel = (2 * view.halfHeight) / height
      const shift = (point: Vec3) =>
        add(add(point, right, -dx * unitsPerPixel), up, dy * unitsPerPixel)
      return { ...view, position: shift(view.position), target: shift(view.target) }
    }
    case 'zoom':
      return { ...view, halfHeight: view.halfHeight * ZOOM_PER_HALF_PANEL ** (dy / (height / 2)) }
    case 'spin': {
      const angleAt = ([x, y]: Point) =>
        (Math.atan2(height / 2 - y, x - width / 2) * 180) / Math.PI
      const { forward, up } = screenAxes(view)
      return { ...view, up: turn(up, forward, angleAt(to) - angleAt(from)) }
    }
  }
}

/** Zooms in by a number of mouse wheel notches, or out if it's negative. */
export function zoomView(view: Frame, notches: number): Frame {
  return { ...view, halfHeight: view.halfHeight / ZOOM_PER_NOTCH ** notches }
}
