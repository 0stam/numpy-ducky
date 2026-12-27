import type { Level } from '../game/levels'
import { render2d } from './picture2d'

export interface Picture {
  show(level: Level, cells: readonly number[]): void
}

export function createPicture(container: HTMLElement): Picture {
  return {
    show(level, cells) {
      container.replaceChildren(...(level.dimensions.length < 3 ? [render2d(level, cells)] : []))
    },
  }
}
