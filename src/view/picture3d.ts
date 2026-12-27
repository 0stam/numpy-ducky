import {
  BufferAttribute,
  BufferGeometry,
  CanvasTexture,
  Group,
  InstancedMesh,
  LinearFilter,
  LineBasicMaterial,
  LineSegments,
  Matrix4,
  Mesh,
  MeshBasicMaterial,
  OrthographicCamera,
  Scene,
  Sprite,
  SpriteMaterial,
  SRGBColorSpace,
  TextureLoader,
  Vector3,
  WebGLRenderer,
  DoubleSide,
  type Material,
  type Texture,
} from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import duckModelUrl from '../assets/duck.bin?url'
import duckTextureUrl from '../assets/duck.webp'
import { remapAxes } from '../game/axisRemap'
import type { Level } from '../game/levels'
import { frameLevel, LABEL_MARGIN, LAYER_SPACING, type Vec3 } from './camera'
import type { Picture } from './picture'

const BACKGROUND = '#dbca84'
const GRASS = '#008000'
const WATER = '#0000ff'
const LINES = '#000000'

const LETTER_MARGIN = 0.8

export interface Picture3d extends Picture {
  canvas: HTMLCanvasElement
  /** Adjusts to the size of the canvas's parent. */
  resize(): void
}

export class WebGLUnavailable extends Error {
  override name = 'WebGLUnavailable'
}

export async function createPicture3d(): Promise<Picture3d> {
  const renderer = createRenderer()
  const canvas = renderer.domElement
  const [duckGeometry, duckTexture] = await Promise.all([loadDuck(), loadTexture()])
  await document.fonts.load('32px Jua')

  const duckMaterial = new MeshBasicMaterial({ map: duckTexture })
  const cellMaterials = [GRASS, WATER].map(
    (color) =>
      new MeshBasicMaterial({
        color,
        side: DoubleSide,
        // Pushed back a little so that lines are drawn cleanly on top
        polygonOffset: true,
        polygonOffsetFactor: 1,
        polygonOffsetUnits: 1,
      }),
  )
  const lineMaterial = new LineBasicMaterial({ color: LINES })
  const wallMaterial = new LineBasicMaterial({ color: LINES, transparent: true, opacity: 0.55 })

  const scene = new Scene()
  const camera = new OrthographicCamera()
  const controls = new OrbitControls(camera, canvas)
  controls.enablePan = false
  controls.addEventListener('change', render)

  let size: Vec3 = [1, 1, 1]
  let ducksOnTop = false
  let content = new Group()
  let labels: Label[] = []
  let walls: Wall[] = []

  function show(level: Level, cells: readonly number[]): void {
    const { shape, names, flatIndex } = remapAxes(level.dimensions, level.axisOrder)
    size = shape as Vec3
    const cellAt = (i: number, j: number, k: number) => cells[flatIndex(i, j, k)]
    const [rows, columns, layers] = size

    const positions: Record<'grass' | 'water' | 'duck', Vec3[]> = { grass: [], water: [], duck: [] }
    ducksOnTop = false
    for (let k = 0; k < layers; k++) {
      for (let i = 0; i < rows; i++) {
        for (let j = 0; j < columns; j++) {
          const cell = cellAt(i, j, k)
          positions[cell % 2 ? 'water' : 'grass'].push([i, j, k * LAYER_SPACING])
          if (cell >= 2) {
            positions.duck.push([i + 0.4, j + 0.6, k * LAYER_SPACING])
            ducksOnTop ||= k === layers - 1
          }
        }
      }
    }

    disposeContent()
    content = new Group()
    content.add(
      new Mesh(cellGeometry(positions.grass), cellMaterials[0]),
      new Mesh(cellGeometry(positions.water), cellMaterials[1]),
      new LineSegments(cellOutlines(size), lineMaterial),
      ducks(positions.duck, duckGeometry, duckMaterial),
    )
    walls = createWalls(size, wallMaterial)
    labels = createLabels(size, names)
    content.add(...walls.map(({ lines }) => lines), ...labels.map(({ sprite }) => sprite))
    scene.add(content)

    resetCamera()
    canvas.dataset.ready = 'true'
  }

  function disposeContent(): void {
    scene.remove(content)
    content.traverse((object) => {
      if (object instanceof InstancedMesh) object.dispose()
      else if (object instanceof Mesh || object instanceof LineSegments) object.geometry.dispose()
    })
    for (const { sprite } of labels) {
      sprite.material.map?.dispose()
      sprite.material.dispose()
    }
  }

  function panelSize(): [number, number] {
    const { clientWidth = 0, clientHeight = 0 } = canvas.parentElement ?? {}
    return [Math.max(1, clientWidth), Math.max(1, clientHeight)]
  }

  function resetCamera(): void {
    const [width, height] = panelSize()
    const frame = frameLevel(size, ducksOnTop, width / height)
    camera.up.set(...frame.up)
    camera.position.set(...frame.position)
    camera.zoom = 1
    controls.target.set(...frame.target)
    applySize()
    controls.update()
    render()
  }

  function applySize(): void {
    const [width, height] = panelSize()
    const aspect = width / height
    const { halfHeight } = frameLevel(size, ducksOnTop, aspect)
    camera.top = halfHeight
    camera.bottom = -halfHeight
    camera.right = halfHeight * aspect
    camera.left = -camera.right
    camera.near = 1
    camera.far = 200
    camera.updateProjectionMatrix()
    renderer.setPixelRatio(Math.min(devicePixelRatio, 3))
    renderer.setSize(width, height, false)
  }

  function render(): void {
    const [width, height] = panelSize()
    const towardsCamera = new Vector3().subVectors(camera.position, controls.target).normalize()
    const unitsPerPixel = (camera.top - camera.bottom) / camera.zoom / height
    const textSize = Math.min(36, Math.max(16, Math.min(width, height) / 32)) * unitsPerPixel

    for (const { sprite, anchor } of labels) {
      sprite.scale.set(textSize * LABEL_CANVAS_RATIO, textSize * LABEL_CANVAS_RATIO, 1)
      sprite.visible = !isBehindLayer(anchor, towardsCamera, size)
    }
    for (const { lines, facing } of walls) lines.visible = towardsCamera.dot(facing) < 0

    renderer.render(scene, camera)
  }

  return {
    canvas,
    show,
    resize() {
      applySize()
      render()
    },
  }
}

function createRenderer(): WebGLRenderer {
  try {
    const renderer = new WebGLRenderer({ antialias: true })
    renderer.setClearColor(BACKGROUND)
    return renderer
  } catch {
    throw new WebGLUnavailable()
  }
}

/** Reads the file made by tools/pack-duck.mjs. */
async function loadDuck(): Promise<BufferGeometry> {
  const response = await fetch(duckModelUrl)
  if (!response.ok) throw new Error('The duck could not be loaded')
  const buffer = await response.arrayBuffer()

  const header = new DataView(buffer)
  const vertexCount = header.getUint32(0, true)
  const indexCount = header.getUint32(4, true)
  const [scale, x, y, z] = [8, 12, 16, 20].map((at) => header.getFloat32(at, true))

  const positionsAt = 24
  const coordinatesAt = positionsAt + vertexCount * 6
  const indexesAt = coordinatesAt + vertexCount * 4
  const packed = new Uint16Array(buffer, positionsAt, vertexCount * 3)

  return new BufferGeometry()
    .setAttribute('position', new BufferAttribute(Float32Array.from(packed), 3))
    .setAttribute(
      'uv',
      new BufferAttribute(new Uint16Array(buffer, coordinatesAt, vertexCount * 2), 2, true),
    )
    .setIndex(new BufferAttribute(new Uint16Array(buffer, indexesAt, indexCount), 1))
    .scale(scale, scale, scale)
    .translate(x, y, z)
}

async function loadTexture(): Promise<Texture> {
  const texture = await new TextureLoader().loadAsync(duckTextureUrl)
  texture.colorSpace = SRGBColorSpace
  // Mipmaps would blur the eyes away
  texture.generateMipmaps = false
  texture.minFilter = LinearFilter
  return texture
}

function cellGeometry(cells: Vec3[]): BufferGeometry {
  const corners = cells.flatMap(([x, y, z]) => [
    ...[x, y, z, x + 1, y, z, x + 1, y + 1, z],
    ...[x, y, z, x + 1, y + 1, z, x, y + 1, z],
  ])
  return linesOrTriangles(corners)
}

function linesOrTriangles(coordinates: number[]): BufferGeometry {
  return new BufferGeometry().setAttribute(
    'position',
    new BufferAttribute(new Float32Array(coordinates), 3),
  )
}

const range = (length: number) => Array.from({ length }, (_, i) => i)

function cellOutlines([rows, columns, layers]: Vec3): BufferGeometry {
  return linesOrTriangles(
    range(layers).flatMap((k) => {
      const z = k * LAYER_SPACING
      return [
        ...range(rows + 1).flatMap((x) => [x, 0, z, x, columns, z]),
        ...range(columns + 1).flatMap((y) => [0, y, z, rows, y, z]),
      ]
    }),
  )
}

function ducks(positions: Vec3[], geometry: BufferGeometry, material: Material): InstancedMesh {
  const mesh = new InstancedMesh(geometry, material, positions.length)
  positions.forEach((position, i) => {
    mesh.setMatrixAt(i, new Matrix4().makeTranslation(...position))
  })
  return mesh
}

/** Vertical lines along one side of the level, only shown while that side is at the back. */
interface Wall {
  lines: LineSegments
  facing: Vector3
}

function createWalls([rows, columns, layers]: Vec3, material: LineBasicMaterial): Wall[] {
  const top = (layers - 1) * LAYER_SPACING
  const wall = (points: [number, number][], facing: Vector3): Wall => ({
    lines: new LineSegments(
      linesOrTriangles(points.flatMap(([x, y]) => [x, y, 0, x, y, top])),
      material,
    ),
    facing,
  })
  const alongRows = (y: number) => range(rows + 1).map((x): [number, number] => [x, y])
  const alongColumns = (x: number) => range(columns + 1).map((y): [number, number] => [x, y])

  return [
    wall(alongRows(0), new Vector3(0, -1, 0)),
    wall(alongRows(columns), new Vector3(0, 1, 0)),
    wall(alongColumns(0), new Vector3(-1, 0, 0)),
    wall(alongColumns(rows), new Vector3(1, 0, 0)),
  ]
}

interface Label {
  sprite: Sprite
  anchor: Vector3
}

const LABEL_CANVAS_SIZE = 128
/** How much larger the label's canvas is than its text. */
const LABEL_CANVAS_RATIO = 2

function createLabels([rows, columns, layers]: Vec3, names: string[]): Label[] {
  const top = (layers - 1) * LAYER_SPACING
  return [
    ...range(rows).map((i) => indexLabel(i, [i + 0.5, -LABEL_MARGIN, 0])),
    ...range(columns).map((j) => indexLabel(j, [-LABEL_MARGIN, j + 0.5, 0])),
    ...range(layers).map((k) =>
      indexLabel(k, [-LABEL_MARGIN, columns + LABEL_MARGIN, k * LAYER_SPACING]),
    ),
    axisLabel(names[0], [rows / 2, columns + LETTER_MARGIN, 0]),
    axisLabel(names[1], [rows + LETTER_MARGIN, columns / 2, 0]),
    axisLabel(names[2], [rows + LETTER_MARGIN / 2, -LETTER_MARGIN / 2, top / 2]),
  ]
}

const axisLabel = (name: string, anchor: Vec3) => label(name, anchor, 'center', 'middle')

/** Index numbers sit above and to the right of their anchor, which keeps them clear of lines. */
const indexLabel = (index: number, anchor: Vec3) =>
  label(String(index), anchor, 'left', 'alphabetic')

function label(
  text: string,
  anchor: Vec3,
  align: CanvasTextAlign,
  baseline: CanvasTextBaseline,
): Label {
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = LABEL_CANVAS_SIZE
  const context = canvas.getContext('2d')!
  context.font = `${LABEL_CANVAS_SIZE / LABEL_CANVAS_RATIO}px Jua, sans-serif`
  context.textAlign = align
  context.textBaseline = baseline
  context.fillText(text, LABEL_CANVAS_SIZE / 2, LABEL_CANVAS_SIZE / 2)

  // Labels are hidden or shown as a whole, instead of being cut off by the layers they overlap
  const sprite = new Sprite(
    new SpriteMaterial({ map: new CanvasTexture(canvas), depthTest: false }),
  )
  sprite.position.set(...anchor)
  sprite.renderOrder = 1
  return { sprite, anchor: sprite.position }
}

function isBehindLayer(point: Vector3, towardsCamera: Vector3, [rows, columns, layers]: Vec3) {
  return range(layers).some((k) => {
    const distance = (k * LAYER_SPACING - point.z) / towardsCamera.z
    if (!(distance > 1e-6 && distance < Infinity)) return false
    const x = point.x + towardsCamera.x * distance
    const y = point.y + towardsCamera.y * distance
    return x > 0 && x < rows && y > 0 && y < columns
  })
}
