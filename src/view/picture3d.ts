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
import duckModelUrl from '../assets/duck.bin?url'
import duckTextureUrl from '../assets/duck.webp'
import { remapAxes } from '../game/axisRemap'
import type { Level } from '../game/levels'
import { frameLevel, LABEL_MARGIN, LAYER_SPACING, type Frame, type Vec3 } from './camera'
import { enableDragging } from './dragging'
import type { Picture } from './picture'

const BACKGROUND = '#dbca84'
const GRASS = '#008000'
const WATER = '#0000ff'
const LINES = '#000000'
// Thin black lines, blended into the background
const WALL_LINES = '#635b3b'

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
  // Layers simply cover what was drawn before them, see orderLayers
  const flat = { depthTest: false, depthWrite: false }
  const cellMaterials = [GRASS, WATER].map(
    (color) => new MeshBasicMaterial({ color, side: DoubleSide, ...flat }),
  )
  const lineMaterial = new LineBasicMaterial({ color: LINES, ...flat })
  const wallMaterial = new LineBasicMaterial({ color: WALL_LINES, ...flat })

  const scene = new Scene()
  const camera = new OrthographicCamera()
  enableDragging(canvas, {
    get: () => view,
    set(changed) {
      view = changed
      render()
    },
  })

  let size: Vec3 = [1, 1, 1]
  let ducksOnTop = false
  /** The view a level starts with, and the one that dragging has led to. */
  let frame = frameLevel(size, ducksOnTop, 1)
  let view = frame
  let content = new Group()
  let layerObjects: Layer[] = []
  let labels: Label[] = []
  let walls: Wall[] = []

  function show(level: Level, cells: readonly number[]): void {
    const { shape, names, flatIndex } = remapAxes(level.dimensions, level.axisOrder)
    size = shape as Vec3
    const [rows, columns, layers] = size

    const grid = cellOutlines(rows, columns)
    ducksOnTop = false
    layerObjects = range(layers).map((k) => {
      const z = k * LAYER_SPACING
      const grass: Vec3[] = []
      const water: Vec3[] = []
      const duckPlaces: Vec3[] = []
      for (let i = 0; i < rows; i++) {
        for (let j = 0; j < columns; j++) {
          const cell = cells[flatIndex(i, j, k)]
          ;(cell % 2 ? water : grass).push([i, j, z])
          if (cell >= 2) duckPlaces.push([i + 0.4, j + 0.6, z])
        }
      }
      ducksOnTop = duckPlaces.length > 0

      const outlines = new LineSegments(grid, lineMaterial)
      outlines.position.z = z
      return {
        cells: [
          new Mesh(cellGeometry(grass), cellMaterials[0]),
          new Mesh(cellGeometry(water), cellMaterials[1]),
        ],
        outlines,
        ducks: createDucks(duckPlaces, duckGeometry, duckMaterial),
      }
    })

    disposeContent()
    content = new Group()
    content.add(...layerObjects.flatMap((layer) => [...layer.cells, layer.outlines, layer.ducks]))
    walls = createWalls(size, wallMaterial)
    labels = createLabels(size, names)
    content.add(...walls.map(({ lines }) => lines), ...labels.map(({ sprite }) => sprite))
    scene.add(content)

    frame = view = initialView()
    applySize()
    render()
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

  function initialView(): Frame {
    const [width, height] = panelSize()
    return frameLevel(size, ducksOnTop, width / height)
  }

  function applySize(): void {
    const [width, height] = panelSize()
    renderer.setPixelRatio(Math.min(devicePixelRatio, 3))
    renderer.setSize(width, height, false)
  }

  function render(): void {
    const [width, height] = panelSize()
    const position = new Vector3(...view.position)
    const towardsCamera = position.clone().sub(new Vector3(...view.target)).normalize()

    camera.position.copy(position)
    camera.up.set(...view.up)
    camera.lookAt(...view.target)
    camera.top = view.halfHeight
    camera.bottom = -view.halfHeight
    camera.right = (view.halfHeight * width) / height
    camera.left = -camera.right
    camera.near = 1
    camera.far = 200
    camera.updateProjectionMatrix()

    const textSize = labelSize(width, height)
    const labelScale = ((2 * view.halfHeight) / height) * textSize * LABEL_CANVAS_RATIO
    canvas.dataset.labelSize = String(textSize)
    for (const { sprite, anchor } of labels) {
      sprite.scale.set(labelScale, labelScale, 1)
      sprite.visible = !isBehindLayer(anchor, towardsCamera, size)
    }
    for (const { lines, facing } of walls) lines.visible = towardsCamera.dot(facing) < 0
    orderLayers(layerObjects, towardsCamera.z < 0)

    renderer.render(scene, camera)
  }

  return {
    canvas,
    show,
    resize() {
      const zoom = view.halfHeight / frame.halfHeight
      frame = initialView()
      view = { ...view, halfHeight: frame.halfHeight * zoom }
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

function cellOutlines(rows: number, columns: number): BufferGeometry {
  return linesOrTriangles([
    ...range(rows + 1).flatMap((x) => [x, 0, 0, x, columns, 0]),
    ...range(columns + 1).flatMap((y) => [0, y, 0, rows, y, 0]),
  ])
}

interface Layer {
  cells: Mesh[]
  outlines: LineSegments
  ducks: InstancedMesh
}

/**
 * Makes layers be drawn from the farthest to the nearest. Comparing depths instead would let bits
 * of ducks show through the layer they touch.
 */
function orderLayers(layers: Layer[], fromBelow: boolean): void {
  layers.forEach(({ cells, outlines, ducks }, k) => {
    const first = 1 + 3 * (fromBelow ? layers.length - 1 - k : k)
    ducks.renderOrder = fromBelow ? first : first + 2
    for (const mesh of cells) mesh.renderOrder = fromBelow ? first + 1 : first
    outlines.renderOrder = fromBelow ? first + 2 : first + 1
  })
}

function createDucks(positions: Vec3[], geometry: BufferGeometry, material: Material): InstancedMesh {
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

/** Labels grow with the picture, but slower. They are 20 pixels tall in a 940 pixel panel. */
const labelSize = (width: number, height: number) => 10 + Math.min(width, height) / 94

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
