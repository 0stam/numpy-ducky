import { element } from './element'

const NARROWEST_SIDE = 25

/** A handle that sets the `--split` width of its parent's left side while dragged. */
export function createDivider(): HTMLElement {
  const divider = element('div', { className: 'divider' })

  divider.addEventListener('pointerdown', (event) => {
    event.preventDefault()
    divider.setPointerCapture(event.pointerId)
  })
  divider.addEventListener('pointermove', (event) => {
    if (!divider.hasPointerCapture(event.pointerId)) return
    const parent = divider.parentElement!
    const { left, width } = parent.getBoundingClientRect()
    const percent = ((event.clientX - left) / width) * 100
    const allowed = Math.min(100 - NARROWEST_SIDE, Math.max(NARROWEST_SIDE, percent))
    parent.style.setProperty('--split', `${allowed}%`)
  })

  return divider
}
