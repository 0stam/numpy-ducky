import type { Frame } from './camera'
import { dragAction, dragView, zoomView, type DragAction, type Point } from './trackball'

const WHEEL_NOTCH_PIXELS = 100
const WHEEL_LINE_PIXELS = 33

/** Lets the player move the camera with a mouse, a touchpad or fingers. */
export function enableDragging(
  canvas: HTMLCanvasElement,
  view: { get(): Frame; set(view: Frame): void },
): void {
  const pointers = new Map<number, Point>()
  let action: DragAction | null = null

  canvas.style.touchAction = 'none'

  const panel = (): Point => [canvas.clientWidth, canvas.clientHeight]
  const pointIn = (event: PointerEvent): Point => {
    const { left, top } = canvas.getBoundingClientRect()
    return [event.clientX - left, event.clientY - top]
  }

  canvas.addEventListener('pointerdown', (event) => {
    // Keeps the cursor in the code input, and stops the middle button from scrolling
    event.preventDefault()
    if (pointers.size === 0) action = dragAction(event)
    pointers.set(event.pointerId, pointIn(event))
    canvas.setPointerCapture(event.pointerId)
  })

  canvas.addEventListener('pointermove', (event) => {
    const from = pointers.get(event.pointerId)
    if (!from) return
    const to = pointIn(event)
    const other = [...pointers].find(([id]) => id !== event.pointerId)?.[1]
    pointers.set(event.pointerId, to)

    if (other) view.set(pinch(view.get(), other, from, to, panel()))
    else if (action) view.set(dragView(view.get(), action, from, to, panel()))
  })

  const release = (event: PointerEvent) => pointers.delete(event.pointerId)
  canvas.addEventListener('pointerup', release)
  canvas.addEventListener('pointercancel', release)

  // The right button zooms
  canvas.addEventListener('contextmenu', (event) => event.preventDefault())

  canvas.addEventListener(
    'wheel',
    (event) => {
      event.preventDefault()
      const pixels =
        event.deltaMode === WheelEvent.DOM_DELTA_PIXEL
          ? event.deltaY
          : event.deltaY * WHEEL_LINE_PIXELS
      view.set(zoomView(view.get(), -pixels / WHEEL_NOTCH_PIXELS))
    },
    { passive: false },
  )
}

/** Two fingers move the picture along with them and zoom as they spread. */
function pinch(view: Frame, other: Point, from: Point, to: Point, panel: Point): Frame {
  const middle = (a: Point, b: Point): Point => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]
  const distance = (a: Point, b: Point) => Math.max(1, Math.hypot(a[0] - b[0], a[1] - b[1]))

  const moved = dragView(view, 'pan', middle(other, from), middle(other, to), panel)
  return { ...moved, halfHeight: (moved.halfHeight * distance(other, from)) / distance(other, to) }
}
