import { checkAnswer, unansweredCells } from '../game/check'
import type { Level } from '../game/levels'
import { hashForLevel, levelFromHash } from '../game/route'
import { createPicture } from '../view/picture'
import { createCodeBox } from './codeBox'
import { element } from './element'
import { createHeader } from './header'
import { createDivider } from './splitter'

/** Focusing the input on these brings up a keyboard that covers a part of the game. */
const ON_SCREEN_KEYBOARD = '(max-width: 699px), (pointer: coarse)'

const GITHUB_URL = 'https://github.com/0stam/numpy-ducky'

export function startApp(root: HTMLElement, levels: readonly Level[]): void {
  let current = 0
  let solved = false

  const header = createHeader(levels.length, openLevel)
  const codeBox = createCodeBox(submit, allowChecking, matchMedia(ON_SCREEN_KEYBOARD).matches)
  const description = element('div', { className: 'description' })
  const error = element('p', { className: 'error' })
  error.role = 'alert'
  const footer = element(
    'footer',
    {},
    element('a', { href: GITHUB_URL, target: '_blank', rel: 'noopener' }, 'GitHub'),
    element('a', { href: 'licenses.txt', target: '_blank' }, 'Licenses'),
  )
  const pictureArea = element('div', { className: 'picture' })
  const picture = createPicture(pictureArea)

  root.append(
    element('main', {}, header.root, description, codeBox.root, error, footer),
    createDivider(),
    pictureArea,
  )

  function openLevel(level: number): void {
    if (level < 0 || level >= levels.length) return
    if (levelFromHash(location.hash, levels.length) === level) showLevel(level)
    else location.hash = hashForLevel(level)
  }

  function showLevel(index: number): void {
    current = index
    solved = false
    header.showLevel(index)
    // Level texts are part of the game, so their HTML can be trusted
    description.innerHTML = levels[index].description
    error.textContent = ''
    codeBox.setButton('check')
    codeBox.clear()
    if (!matchMedia(ON_SCREEN_KEYBOARD).matches) codeBox.focus()
    picture.show(levels[index], unansweredCells(levels[index]))
  }

  function submit(code: string): void {
    if (solved) {
      openLevel(current + 1)
      return
    }

    const answer = checkAnswer(levels[current], code)
    solved = answer.correct
    picture.show(levels[current], answer.cells)
    error.textContent = answer.error ?? ''
    codeBox.setButton(answer.error ? 'check' : answer.correct ? 'correct' : 'wrong')
  }

  /** After a correct answer, a changed one is checked instead of opening the next level. */
  function allowChecking(): void {
    if (!solved) return
    solved = false
    codeBox.setButton('check')
  }

  const showFromAddress = () => showLevel(levelFromHash(location.hash, levels.length))
  addEventListener('hashchange', showFromAddress)
  showFromAddress()
}
