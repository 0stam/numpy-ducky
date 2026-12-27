import { element } from './element'

export interface Header {
  root: HTMLElement
  showLevel(level: number): void
}

export function createHeader(levelCount: number, openLevel: (level: number) => void): Header {
  let current = 0

  const arrow = (name: string, className: string, step: number) => {
    const button = element('button', {
      type: 'button',
      className: `arrow ${className}`,
      onclick: () => openLevel(current + step),
    })
    button.setAttribute('aria-label', name)
    return button
  }
  const previous = arrow('Previous level', 'previous', -1)
  const next = arrow('Next level', 'next', 1)

  const levelButton = element('button', { type: 'button', className: 'level' })
  levelButton.setAttribute('aria-expanded', 'false')

  const choices = Array.from({ length: levelCount }, (_, level) =>
    element('button', {
      type: 'button',
      textContent: String(level),
      onclick: () => {
        setOpen(false)
        openLevel(level)
      },
    }),
  )
  const menu = element('div', { className: 'level-menu', hidden: true }, ...choices)
  menu.role = 'group'
  menu.ariaLabel = 'Levels'

  const navigation = element('nav', {}, previous, levelButton, next, menu)

  function setOpen(open: boolean): void {
    menu.hidden = !open
    levelButton.setAttribute('aria-expanded', String(open))
  }

  levelButton.addEventListener('click', () => setOpen(Boolean(menu.hidden)))
  document.addEventListener('pointerdown', (event) => {
    if (!navigation.contains(event.target as Node)) setOpen(false)
  })
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && !menu.hidden) {
      setOpen(false)
      levelButton.focus()
    }
  })

  return {
    root: element('header', {}, element('h1', { textContent: 'Numpy Ducky' }), navigation),
    showLevel(level) {
      choices[current].removeAttribute('aria-current')
      choices[level].setAttribute('aria-current', 'true')
      current = level

      levelButton.textContent = `Level: ${level}`
      previous.disabled = level === 0
      next.disabled = level === levelCount - 1
    },
  }
}
