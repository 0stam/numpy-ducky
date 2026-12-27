import { expect, test, type Page } from '@playwright/test'
import { answer, input, submitButton, tile } from './helpers'

const canvas = (page: Page) => page.locator('canvas[data-ready]')
const CODE_3D = '**/picture3d*.js'

test('3D levels are drawn and can be solved', async ({ page }) => {
  await page.goto('/#28')
  await expect(canvas(page)).toBeVisible()
  const before = await canvas(page).screenshot()
  await answer(page, '1,0,1')
  await expect(submitButton(page)).toHaveText('Correct! Next level')
  expect(await canvas(page).screenshot()).not.toEqual(before)

  await input(page).press('Enter')
  await expect(page).toHaveURL(/#29$/)
  await expect(canvas(page)).toBeVisible()
})

test('dragging turns the picture and a new answer resets it', async ({ page }) => {
  await page.goto('/#28')
  await answer(page, '0')
  await expect(canvas(page)).toBeVisible()
  const original = await canvas(page).screenshot()

  const box = (await canvas(page).boundingBox())!
  await page.mouse.move(box.x + 200, box.y + 200)
  await page.mouse.down()
  await page.mouse.move(box.x + 350, box.y + 260, { steps: 5 })
  await page.mouse.up()
  expect(await canvas(page).screenshot()).not.toEqual(original)

  await answer(page, '0')
  expect(await canvas(page).screenshot()).toEqual(original)
})

interface PixelCounts {
  /** Pixels with any trace of a duck. Nothing else is much redder than it is blue. */
  duck: number
  /** Pixels inside text that has grass on both sides. Lines are too thin to count. */
  textOnGrass: number
}

async function countPixels(page: Page): Promise<PixelCounts> {
  const image = (await canvas(page).screenshot()).toString('base64')
  return page.evaluate(async (encoded) => {
    const picture = new Image()
    picture.src = `data:image/png;base64,${encoded}`
    await picture.decode()
    const { width, height } = picture
    const copy = new OffscreenCanvas(width, height).getContext('2d')!
    copy.drawImage(picture, 0, 0)
    const { data } = copy.getImageData(0, 0, width, height)

    const isDark = (i: number) => data[i] + data[i + 1] + data[i + 2] < 60
    const isGrass = (i: number) => data[i] < 5 && data[i + 1] > 120 && data[i + 2] < 5
    const near = Array.from({ length: 20 }, (_, i) => 4 * (i + 1))
    const square = [-1, 0, 1].flatMap((dy) => [-1, 0, 1].map((dx) => 4 * (dy * width + dx)))

    let duck = 0
    let textOnGrass = 0
    for (let i = 0; i < data.length; i += 4) {
      if (data[i] > 10 && data[i + 2] < data[i] * 0.4) duck++
      if (
        isDark(i) &&
        square.every((step) => isDark(i + step)) &&
        near.some((step) => isGrass(i - step)) &&
        near.some((step) => isGrass(i + step))
      ) {
        textOnGrass++
      }
    }
    return { duck, textOnGrass }
  }, image)
}

const duckPixels = async (page: Page) => (await countPixels(page)).duck

test.describe('in high resolution', () => {
  // Makes text thick enough to be told apart from lines
  test.use({ deviceScaleFactor: 2 })

  test('a layer covers the index numbers behind it', async ({ page }) => {
    await page.goto('/#31')
    await expect(canvas(page)).toBeVisible()
    const box = (await canvas(page).boundingBox())!
    await page.mouse.move(box.x + 300, box.y + 300)
    await page.mouse.down()
    // From here, the middle layer covers parts of numbers that belong to the lowest one
    for (const down of [50, 55, 60, 65, 75, 85]) {
      await page.mouse.move(box.x + 300, box.y + 300 + down)
      expect((await countPixels(page)).textOnGrass, `dragged by ${down}`).toBe(0)
    }
    await page.mouse.up()
  })
})

test('ducks cannot be seen through the layer they stand on', async ({ page }) => {
  await page.goto('/#30')
  await expect(canvas(page)).toBeVisible()
  expect(await duckPixels(page)).toBeGreaterThan(1000)

  // Look at the level from below, at a few angles that are too steep to see past the edges
  const box = (await canvas(page).boundingBox())!
  const start = { x: box.x + 200, y: box.y + box.height - 50 }
  await page.mouse.move(start.x, start.y)
  await page.mouse.down()
  for (const up of [0.555, 0.565, 0.575, 0.585, 0.595]) {
    await page.mouse.move(start.x, start.y - up * box.height, { steps: 5 })
    expect(await duckPixels(page), `dragged by ${up}`).toBe(0)
  }
  await page.mouse.up()
})

test('the wheel zooms the picture, not the page', async ({ page }) => {
  await page.goto('/#30')
  await expect(canvas(page)).toBeVisible()
  const before = await duckPixels(page)
  await canvas(page).hover()
  await page.mouse.wheel(0, 200)
  await expect.poll(() => duckPixels(page)).toBeLessThan(before * 0.7)
})

test('labels are no larger than in the original at common sizes', async ({ page }) => {
  await page.goto('/#28')
  for (const [width, height] of [[1366, 650], [1918, 950]]) {
    await page.setViewportSize({ width, height })
    await expect
      .poll(() => canvas(page).getAttribute('data-label-size').then(Number))
      .toBeLessThanOrEqual(20)
  }
  const large = Number(await canvas(page).getAttribute('data-label-size'))
  await page.setViewportSize({ width: 1366, height: 650 })
  await expect
    .poll(() => canvas(page).getAttribute('data-label-size').then(Number))
    .toBeLessThan(large)
})

test('leaving a 3D level before it has loaded keeps the new level on screen', async ({ page }) => {
  let release = () => {}
  const released = new Promise<void>((resolve) => (release = resolve))
  await page.route(CODE_3D, async (route) => {
    await released
    await route.continue()
  })

  await page.goto('/#28')
  await expect(page.getByText('Loading 3D view')).toBeVisible()
  await page.goto('/#0')
  await expect(tile(page, 0)).toBeVisible()

  const loaded = page.waitForResponse(CODE_3D)
  release()
  await loaded
  await page.waitForLoadState('networkidle')
  await expect(tile(page, 0)).toBeVisible()
  await expect(page.locator('canvas')).toHaveCount(0)
})

test('the picture fits after resizing on a 2D level', async ({ page }) => {
  await page.goto('/#28')
  await expect(canvas(page)).toBeVisible()
  await page.goto('/#0')
  await page.setViewportSize({ width: 1000, height: 600 })
  await page.goto('/#28')
  await expect(canvas(page)).toBeVisible()

  const panel = (await page.locator('.picture').boundingBox())!
  const box = (await canvas(page).boundingBox())!
  expect(box.width).toBeCloseTo(panel.width, 0)
  expect(box.height).toBeCloseTo(panel.height, 0)
  const resolution = await canvas(page).evaluate((c: HTMLCanvasElement) => c.width / c.height)
  expect(resolution).toBeCloseTo(panel.width / panel.height, 1)
})

test('a failed download can be retried', async ({ page }) => {
  await page.route(CODE_3D, (route) => route.abort())
  await page.goto('/#28')
  const retry = page.getByRole('button', { name: 'Try again' })
  await expect(retry).toBeVisible()

  await page.unroute(CODE_3D)
  await retry.click()
  await expect(canvas(page)).toBeVisible()
})

test('without WebGL the 2D levels still work', async ({ page }) => {
  await page.addInitScript(() => {
    HTMLCanvasElement.prototype.getContext = () => null
  })
  await page.goto('/#28')
  await expect(page.getByText('need WebGL')).toBeVisible()
  await page.goto('/#0')
  await expect(tile(page, 0)).toBeVisible()
})
