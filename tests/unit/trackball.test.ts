import { expect, test } from 'vitest'
import type { Frame, Vec3 } from '../../src/view/camera'
import { dragAction, dragView, zoomView, type Point } from '../../src/view/trackball'
import recorded from '../fixtures/drags.json'

type RecordedView = (typeof recorded)[number]['before']

const toFrame = ({ position, target, up, parallelScale }: RecordedView): Frame => ({
  position: position as Vec3,
  target: target as Vec3,
  up: up as Vec3,
  halfHeight: parallelScale,
})

const BUTTONS: Record<string, number> = { left: 0, middle: 1, right: 2 }

test.each(recorded)('moves the camera like the original: $name', (drag) => {
  let view = toFrame(drag.before)

  if (drag.button === 'wheel') {
    for (const step of drag.steps as number[]) view = zoomView(view, step)
  } else {
    const action = dragAction({
      button: BUTTONS[drag.button],
      shiftKey: drag.shift,
      ctrlKey: drag.ctrl,
    })
    const panel = drag.panel as Point
    // The recordings start 300 pixels from the left and from the bottom
    let from: Point = [300, panel[1] - 300]
    for (const [dx, dy] of drag.steps as Point[]) {
      const to: Point = [from[0] + dx, from[1] + dy]
      view = dragView(view, action!, from, to, panel)
      from = to
    }
  }

  const expected = toFrame(drag.after)
  for (const part of ['position', 'target', 'up'] as const) {
    view[part].forEach((value, axis) => expect(value).toBeCloseTo(expected[part][axis], 3))
  }
  expect(view.halfHeight).toBeCloseTo(expected.halfHeight, 3)
})

test('other mouse buttons do nothing', () => {
  expect(dragAction({ button: 3, shiftKey: false, ctrlKey: false })).toBeNull()
})
