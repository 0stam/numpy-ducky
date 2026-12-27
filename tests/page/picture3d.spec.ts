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

/** Number of pixels with any trace of a duck. Nothing else is much redder than it is blue. */
async function duckPixels(page: Page): Promise<number> {
  const image = (await canvas(page).screenshot()).toString('base64')
  return page.evaluate(async (data) => {
    const picture = new Image()
    picture.src = `data:image/png;base64,${data}`
    await picture.decode()
    const copy = new OffscreenCanvas(picture.width, picture.height).getContext('2d')!
    copy.drawImage(picture, 0, 0)
    const { data: pixels } = copy.getImageData(0, 0, picture.width, picture.height)
    let count = 0
    for (let i = 0; i < pixels.length; i += 4) {
      if (pixels[i] > 10 && pixels[i + 2] < pixels[i] * 0.4) count++
    }
    return count
  }, image)
}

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
