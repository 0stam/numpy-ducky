/** Any error Python or NumPy would raise. The message is what the player sees. */
export class PythonError extends Error {}

export class PythonSyntaxError extends PythonError {
  constructor(message: string) {
    super(`${message} (<string>, line 1)`)
  }
}

export type TokenType = 'number' | 'name' | '(' | ')' | '[' | ']' | ',' | ':' | '-' | 'end'

export interface Token {
  type: TokenType
  text: string
  /** How many brackets are open after this token. */
  level: number
}

const MAX_NESTING = 200
const OPENING: Record<string, string> = { ')': '(', ']': '[' }

/**
 * Splits code into tokens one at a time, like Python does. Python reports the first problem it
 * runs into, so it matters that nothing is read before the parser asks for it.
 */
export class Tokenizer {
  private position = 0
  private readonly openBrackets: string[] = []

  constructor(private readonly code: string) {}

  next(): Token {
    while (' \t\f'.includes(this.code[this.position] ?? 'end')) this.position++

    const char = this.code[this.position]
    if (char === undefined) {
      const unclosed = this.openBrackets.at(-1)
      if (unclosed) throw new PythonSyntaxError(`'${unclosed}' was never closed`)
      return this.token('end', '')
    }

    if (/[0-9]/.test(char)) return this.number()
    if (/[a-z_]/.test(char)) return this.token('name', this.match(/[a-z_]+/y))

    if (char === '(' || char === '[') {
      if (this.openBrackets.length >= MAX_NESTING) {
        throw new PythonSyntaxError('too many nested parentheses')
      }
      this.openBrackets.push(char)
    } else if (char === ')' || char === ']') {
      const opening = this.openBrackets.pop()
      if (!opening) throw new PythonSyntaxError(`unmatched '${char}'`)
      if (opening !== OPENING[char]) {
        throw new PythonSyntaxError(
          `closing parenthesis '${char}' does not match opening parenthesis '${opening}'`,
        )
      }
    } else if (char !== ',' && char !== ':' && char !== '-') {
      throw invalidCharacter(char)
    }

    return this.token(char, char)
  }

  private number(): Token {
    const text = this.match(/[0-9]+/y)
    if (/^0+[1-9]/.test(text)) {
      throw new PythonSyntaxError(
        'leading zeros in decimal integer literals are not permitted; ' +
          'use an 0o prefix for octal integers',
      )
    }
    return this.token('number', text)
  }

  private match(pattern: RegExp): string {
    pattern.lastIndex = this.position
    return pattern.exec(this.code)![0]
  }

  private token(type: TokenType, text: string): Token {
    this.position += text.length
    return { type, text, level: this.openBrackets.length }
  }
}

function invalidCharacter(char: string): PythonSyntaxError {
  const code = char.codePointAt(0)!.toString(16).toUpperCase().padStart(4, '0')
  return /\s|[\x00-\x1f\x85]/.test(char)
    ? new PythonSyntaxError(`invalid non-printable character U+${code}`)
    : new PythonSyntaxError(`invalid character '${char}' (U+${code})`)
}
