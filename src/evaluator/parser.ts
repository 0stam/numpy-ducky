import { PythonError, PythonSyntaxError, Tokenizer, type Token, type TokenType } from './tokenizer'

export type Suffix = { type: 'index'; key: Node } | { type: 'call'; args: Node[] }

export type Node =
  | { type: 'number'; value: bigint }
  | { type: 'name' }
  | { type: 'list' | 'tuple'; items: Node[] }
  | { type: 'slice'; start: Node | null; stop: Node | null; step: Node | null }
  | { type: 'negate'; operand: Node; times: number }
  | { type: 'subtract'; first: Node; rest: Node[] }
  | { type: 'suffixes'; base: Node; suffixes: Suffix[] }

type Match = { node: Node; end: number } | null
type Memo = Map<number, Match>

/** Roughly where Python gives up on a long run of minus signs. */
const MAX_MINUS_RUN = 5900

/**
 * Follows the structure of Python's own grammar, including the order in which it tries things,
 * because that decides which message a mistake gets. Python parses the code once and, if that
 * fails, a second time looking for mistakes it has specific messages for.
 */
class Parser {
  private readonly tokenizer: Tokenizer
  private readonly tokens: Token[] = []
  private memo: Record<'expression' | 'difference' | 'negation' | 'primary', Memo> = emptyMemo()
  private lookForMistakes = false

  constructor(code: string) {
    this.tokenizer = new Tokenizer(code)
  }

  parse(): Node {
    const tree = this.program()
    if (tree) return tree

    this.lookForMistakes = true
    this.memo = emptyMemo()
    try {
      this.program()
    } catch (error) {
      if (error instanceof MissingComma) this.checkRemainingTokens()
      throw error
    }

    this.checkRemainingTokens()
    throw new PythonSyntaxError('invalid syntax')
  }

  /** Brackets that don't match win over other mistakes, even when they come later. */
  private checkRemainingTokens(): void {
    try {
      while (this.tokenizer.next().type !== 'end');
    } catch (error) {
      if (!(error instanceof PythonError) || !error.message.includes('was never closed')) throw error
    }
  }

  private token(position: number): Token {
    while (this.tokens.length <= position) this.tokens.push(this.tokenizer.next())
    return this.tokens[position]
  }

  private is(position: number, type: TokenType): boolean {
    return this.token(position).type === type
  }

  private program(): Node | null {
    const items = this.commaSeparated(0, (at) => this.expression(at))
    if (!items || !this.is(items.end, 'end')) return null
    return items.trailingComma || items.nodes.length > 1
      ? { type: 'tuple', items: items.nodes }
      : items.nodes[0]
  }

  private commaSeparated(start: number, item: (at: number) => Match) {
    const first = item(start)
    if (!first) return null

    const nodes = [first.node]
    let end = first.end
    let trailingComma = false
    while (this.is(end, ',')) {
      const next = item(end + 1)
      if (!next) {
        end++
        trailingComma = true
        break
      }
      nodes.push(next.node)
      end = next.end
    }
    return { nodes, end, trailingComma }
  }

  private memoized(rule: keyof Parser['memo'], at: number, parse: () => Match): Match {
    const memo = this.memo[rule]
    let match = memo.get(at)
    if (match === undefined) {
      match = parse()
      memo.set(at, match)
    }
    return match
  }

  private expression(at: number): Match {
    return this.memoized('expression', at, () => {
      const match = this.difference(at)
      if (match && this.lookForMistakes) {
        this.checkMissingComma(match.end)
        this.checkAfterName(at)
      }
      return match
    })
  }

  /**
   * Python checks for old-style `print x` by reading what follows a name. There is nothing like
   * that here, but reading on can run into other mistakes, which then get reported.
   */
  private checkAfterName(at: number): void {
    if (this.is(at, 'name') && !this.is(at + 1, '(')) {
      this.commaSeparated(at + 1, (next) => this.expression(next))
    }
  }

  /** Two expressions side by side inside brackets are most likely missing a comma. */
  private checkMissingComma(at: number): void {
    this.lookForMistakes = false
    const next = this.difference(at)
    this.lookForMistakes = true
    if (next && this.tokens[next.end - 1].level > 0) throw new MissingComma()
  }

  private difference(at: number): Match {
    return this.memoized('difference', at, () => {
      const first = this.negation(at)
      if (!first) return null

      const rest: Node[] = []
      let end = first.end
      while (this.is(end, '-')) {
        const next = this.negation(end + 1)
        if (!next) break
        rest.push(next.node)
        end = next.end
      }
      return rest.length ? { node: { type: 'subtract', first: first.node, rest }, end } : first
    })
  }

  private negation(at: number): Match {
    return this.memoized('negation', at, () => {
      let times = 0
      while (this.is(at + times, '-')) {
        if (++times > MAX_MINUS_RUN) {
          throw new PythonError('Parser stack overflowed - Python source too complex to parse')
        }
      }
      const operand = this.primary(at + times)
      return operand && times
        ? { node: { type: 'negate', operand: operand.node, times }, end: operand.end }
        : operand
    })
  }

  private primary(at: number): Match {
    return this.memoized('primary', at, () => {
      const base = this.atom(at)
      if (!base) return null

      const suffixes: Suffix[] = []
      let end = base.end
      for (;;) {
        const suffix = this.call(end) ?? this.subscript(end)
        if (!suffix) break
        suffixes.push(suffix.suffix)
        end = suffix.end
      }
      return suffixes.length
        ? { node: { type: 'suffixes', base: base.node, suffixes }, end }
        : base
    })
  }

  private call(at: number): { suffix: Suffix; end: number } | null {
    if (!this.is(at, '(')) return null
    const args = this.commaSeparated(at + 1, (next) => this.expression(next))
    const end = args ? args.end : at + 1
    return this.is(end, ')')
      ? { suffix: { type: 'call', args: args?.nodes ?? [] }, end: end + 1 }
      : null
  }

  private subscript(at: number): { suffix: Suffix; end: number } | null {
    if (!this.is(at, '[')) return null
    const keys = this.commaSeparated(at + 1, (next) => this.slice(next))
    if (!keys || !this.is(keys.end, ']')) return null

    const key: Node =
      keys.trailingComma || keys.nodes.length > 1
        ? { type: 'tuple', items: keys.nodes }
        : keys.nodes[0]
    return { suffix: { type: 'index', key }, end: keys.end + 1 }
  }

  private slice(at: number): Match {
    const start = this.expression(at)
    let end = start ? start.end : at
    if (!this.is(end, ':')) return start

    const stop = this.expression(end + 1)
    end = stop ? stop.end : end + 1

    let step: Match = null
    if (this.is(end, ':')) {
      step = this.expression(end + 1)
      end = step ? step.end : end + 1
    }
    return {
      node: {
        type: 'slice',
        start: start?.node ?? null,
        stop: stop?.node ?? null,
        step: step?.node ?? null,
      },
      end,
    }
  }

  private atom(at: number): Match {
    const token = this.token(at)
    if (token.type === 'number') {
      return { node: { type: 'number', value: BigInt(token.text) }, end: at + 1 }
    }
    if (token.type === 'name') return { node: { type: 'name' }, end: at + 1 }
    if (token.type !== '(' && token.type !== '[') return null

    const items = this.commaSeparated(at + 1, (next) => this.expression(next))
    const end = items ? items.end : at + 1
    if (!this.is(end, token.type === '(' ? ')' : ']')) return null

    if (token.type === '(' && items?.nodes.length === 1 && !items.trailingComma) {
      return { node: items.nodes[0], end: end + 1 }
    }
    return {
      node: { type: token.type === '(' ? 'tuple' : 'list', items: items?.nodes ?? [] },
      end: end + 1,
    }
  }
}

class MissingComma extends PythonSyntaxError {
  constructor() {
    super('invalid syntax. Perhaps you forgot a comma?')
  }
}

function emptyMemo() {
  return {
    expression: new Map(),
    difference: new Map(),
    negation: new Map(),
    primary: new Map(),
  }
}

export function parse(code: string): Node {
  return new Parser(code).parse()
}
