import { element } from './element'

export type ButtonState = 'check' | 'wrong' | 'correct'

const BUTTON_TEXT: Record<ButtonState, string> = {
  check: 'Check',
  wrong: 'Wrong, try again.',
  correct: 'Correct! Next level',
}

/** Symbols that take extra taps to reach on a phone's keyboard. */
const SYMBOLS = ['[', ']', ':', ',', '-']

export interface CodeBox {
  root: HTMLElement
  setButton(state: ButtonState): void
  clear(): void
  focus(): void
}

export function createCodeBox(
  submit: (code: string) => void,
  onEdit: () => void,
  numericKeyboard: boolean,
): CodeBox {
  const input = element('input', {
    type: 'text',
    autocomplete: 'off',
    autocapitalize: 'off',
    spellcheck: false,
    oninput: onEdit,
  })
  input.setAttribute('autocorrect', 'off')
  input.setAttribute('aria-label', 'Index')
  // The buttons below provide the symbols that this keyboard may lack
  if (numericKeyboard) input.inputMode = 'numeric'

  // Keeps the cursor in the input while the button is clicked
  const button = element('button', { onpointerdown: (event) => event.preventDefault() })

  const symbols = SYMBOLS.map((symbol) =>
    element('button', {
      type: 'button',
      textContent: symbol,
      onpointerdown: (event) => event.preventDefault(),
      onclick: () => {
        input.focus()
        input.setRangeText(symbol, input.selectionStart!, input.selectionEnd!, 'end')
        onEdit()
      },
    }),
  )

  const root = element(
    'form',
    {
      className: 'code-box',
      onsubmit: (event) => {
        event.preventDefault()
        submit(input.value)
      },
    },
    element('div', { className: 'line-numbers' }, element('span', {}, '1'), element('span', {}, '2')),
    element('div', { className: 'code' }, 'arr[', input, ']'),
    button,
    element('div', { className: 'symbols' }, ...symbols),
  )

  // Holding Enter must not skip through levels
  input.addEventListener('keydown', (event) => {
    if (event.key === 'Enter' && event.repeat) event.preventDefault()
  })

  return {
    root,
    setButton(state) {
      button.textContent = BUTTON_TEXT[state]
      button.className = `submit ${state}`
    },
    clear() {
      input.value = ''
    },
    focus() {
      input.focus()
    },
  }
}
