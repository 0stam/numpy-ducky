export type Vec3 = [number, number, number]

export interface Frame {
  position: Vec3
  target: Vec3
  up: Vec3
  /** Half of the height the camera sees, in cells. */
  halfHeight: number
}

export const LAYER_SPACING = 3
export const DUCK_HEIGHT = 0.4556
export const LABEL_MARGIN = 0.2

// This angle was chosen so that every level in the game is readable. Change with care.
const DIRECTION: Vec3 = [0.69277, 0.5813, 0.4268]
const DISTANCE = 100

// Leaves room for the axis letters
const ZOOM = 0.9

/** Camera that shows a whole level, given its displayed rows, columns and layers. */
export function frameLevel(
  [rows, columns, layers]: Vec3,
  ducksOnTop: boolean,
  aspect: number,
): Frame {
  const lowest: Vec3 = [-LABEL_MARGIN, -LABEL_MARGIN, 0]
  const highest: Vec3 = [
    rows,
    columns + LABEL_MARGIN,
    (layers - 1) * LAYER_SPACING + (ducksOnTop ? DUCK_HEIGHT : 0),
  ]
  const center = (axis: number) => (lowest[axis] + highest[axis]) / 2
  const target: Vec3 = [center(0), center(1), center(2)]

  // A ball around the level fits at every angle, so turning the picture never cuts it off
  const radius = Math.hypot(...highest.map((value, axis) => value - lowest[axis])) / 2

  return {
    target,
    position: [
      target[0] + DIRECTION[0] * DISTANCE,
      target[1] + DIRECTION[1] * DISTANCE,
      target[2] + DIRECTION[2] * DISTANCE,
    ],
    up: [0, 0, 1],
    halfHeight: radius / ZOOM / Math.min(1, aspect),
  }
}
