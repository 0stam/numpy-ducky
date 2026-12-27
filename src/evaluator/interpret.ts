import { indexArray, subtractFromArray, type NdArray } from './ndarray'
import type { Node } from './parser'
import { PythonError } from './tokenizer'
import { indexSequence, typeName, type Value } from './values'

/** Runs parsed code left to right. The only name it can contain stands for `array`. */
export function interpret(node: Node, array: NdArray): Value {
  const run = (child: Node) => interpret(child, array)
  const runOptional = (child: Node | null) => (child ? run(child) : null)

  switch (node.type) {
    case 'name':
      return array
    case 'number':
      return { type: 'int', value: node.value }
    case 'list':
    case 'tuple':
      return { type: node.type, items: node.items.map(run) }
    case 'slice':
      return {
        type: 'slice',
        start: runOptional(node.start),
        stop: runOptional(node.stop),
        step: runOptional(node.step),
      }
    case 'negate': {
      const operand = run(node.operand)
      if (operand.type !== 'int') {
        throw new PythonError(`bad operand type for unary -: '${typeName(operand)}'`)
      }
      return node.times % 2 ? { type: 'int', value: -operand.value } : operand
    }
    case 'subtract':
      return node.rest.reduce((left, right) => subtract(left, run(right)), run(node.first))
    case 'suffixes':
      return node.suffixes.reduce((value, suffix) => {
        if (suffix.type === 'index') return index(value, run(suffix.key))
        suffix.args.forEach(run)
        throw new PythonError(`'${typeName(value)}' object is not callable`)
      }, run(node.base))
  }
}

function subtract(left: Value, right: Value): Value {
  if (left.type === 'ndarray') return subtractFromArray(left, right)
  if (left.type === 'int' && right.type === 'int') {
    return { type: 'int', value: left.value - right.value }
  }
  throw new PythonError(
    `unsupported operand type(s) for -: '${typeName(left)}' and '${typeName(right)}'`,
  )
}

function index(value: Value, key: Value): Value {
  if (value.type === 'ndarray') return indexArray(value, key)
  if (value.type === 'list' || value.type === 'tuple') return indexSequence(value, key)
  throw new PythonError(`'${typeName(value)}' object is not subscriptable`)
}
