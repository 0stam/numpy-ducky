// Turns the duck model into the compact file the game loads:
//
//   uint32 vertex count, uint32 index count, float32 scale, float32 offset x, y, z,
//   uint16 positions (3 per vertex), uint16 texture coordinates (2 per vertex), uint16 indexes
//
//   node tools/pack-duck.mjs
//
// The texture is made with ImageMagick:
//
//   magick assets/models/duck.png -resize 1024x1024 -quality 85 src/assets/duck.webp

import { readFileSync, writeFileSync } from 'node:fs'

const MODEL_SCALE = 0.2
const LARGEST = 65535

const file = (path) => new URL(`../${path}`, import.meta.url)

const points = []
const coordinates = []
const vertices = []
const vertexNumbers = new Map()
const indexes = []

function vertexNumber(corner) {
  const [point, coordinate] = corner.split('/')
  const key = `${point}/${coordinate}`
  if (!vertexNumbers.has(key)) {
    vertexNumbers.set(key, vertices.length)
    vertices.push({ point: points[point - 1], coordinate: coordinates[coordinate - 1] })
  }
  return vertexNumbers.get(key)
}

for (const line of readFileSync(file('assets/models/duck.obj'), 'utf-8').split('\n')) {
  const [type, ...values] = line.trim().split(/\s+/)
  if (type === 'v') {
    const [x, y, z] = values.map((value) => Number(value) * MODEL_SCALE)
    points.push([z, x, y]) // The model has y pointing up, the game has z
  } else if (type === 'vt') {
    coordinates.push(values.slice(0, 2).map(Number))
  } else if (type === 'f') {
    const corners = values.map(vertexNumber)
    for (let i = 2; i < corners.length; i++) indexes.push(corners[0], corners[i - 1], corners[i])
  }
}

if (vertices.length > LARGEST) throw new Error('Too many vertices for 16-bit indexes')
if (coordinates.flat().some((value) => value < 0 || value > 1)) {
  throw new Error('Texture coordinates have to be between 0 and 1')
}

const axis = (i) => points.map((point) => point[i])
const offset = [0, 1, 2].map((i) => Math.min(...axis(i)))
const scale = Math.max(...[0, 1, 2].map((i) => Math.max(...axis(i)) - offset[i])) / LARGEST

const numbers = Uint16Array.from([
  ...vertices.flatMap(({ point }) => point.map((value, i) => Math.round((value - offset[i]) / scale))),
  ...vertices.flatMap(({ coordinate }) => coordinate.map((value) => Math.round(value * LARGEST))),
  ...indexes,
])
const header = Buffer.alloc(24)
header.writeUInt32LE(vertices.length, 0)
header.writeUInt32LE(indexes.length, 4)
;[scale, ...offset].forEach((value, i) => header.writeFloatLE(value, 8 + 4 * i))

writeFileSync(file('src/assets/duck.bin'), Buffer.concat([header, Buffer.from(numbers.buffer)]))
