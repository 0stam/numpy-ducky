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
