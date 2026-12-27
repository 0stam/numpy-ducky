import type { Level } from '../game/levels'
import { element } from '../ui/element'
import { render2d, updateTiles } from './picture2d'
import type { Picture3d } from './picture3d'

export interface Picture {
  show(level: Level, cells: readonly number[]): void
}

export function createPicture(container: HTMLElement): Picture {
  let picture2d: { level: Level; root: SVGElement } | null = null
  let picture3d: Picture3d | null = null
  let loading: Promise<void> | null = null
  let draw3d: (() => void) | null = null

  /** The 3D view is big, so it comes separately and doesn't hold up the first levels. */
  function load3d(): Promise<void> {
    loading ??= import('./picture3d')
      .then(({ createPicture3d }) => createPicture3d())
      .then((picture) => {
        picture3d = picture
      })
      .catch((error: unknown) => {
        loading = null
        throw error
      })
    return loading
  }

  function showMessage(...content: (Node | string)[]): void {
    container.replaceChildren(element('div', { className: 'message' }, ...content))
  }

  function showFailure(error: unknown): void {
    if (error instanceof Error && error.name === 'WebGLUnavailable') {
      showMessage('3D levels need WebGL, which is not available in this browser.')
      return
    }
    // Some browsers remember failed downloads until the page is opened again
    const retry = element('button', { type: 'button', onclick: () => location.reload() }, 'Try again')
    showMessage(element('p', {}, 'The 3D view could not be loaded.'), retry)
  }

  new ResizeObserver(() => {
    if (draw3d && picture3d) picture3d.resize()
  }).observe(container)

  // Get the 3D view ready in the background. Failing is fine, 3D levels will try again.
  const preload = () => void load3d().catch(() => {})
  if (document.readyState === 'complete') preload()
  else addEventListener('load', preload, { once: true })

  return {
    show(level, cells) {
      if (level.dimensions.length < 3) {
        draw3d = null
        if (picture2d?.level === level) {
          updateTiles(picture2d.root, cells)
        } else {
          picture2d = { level, root: render2d(level, cells) }
          container.replaceChildren(picture2d.root)
        }
        return
      }
      picture2d = null

      const draw = () => {
        if (draw3d !== draw) return // Something else has been shown since
        if (picture3d!.canvas.parentElement !== container) {
          container.replaceChildren(picture3d!.canvas)
        }
        picture3d!.show(level, cells)
      }
      draw3d = draw

      if (picture3d) {
        draw()
        return
      }
      showMessage('Loading 3D view...')
      load3d().then(draw, (error) => {
        if (draw3d === draw) showFailure(error)
      })
    },
  }
}
