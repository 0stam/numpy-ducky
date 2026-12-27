import { expect, test } from '@playwright/test'
import { answer, input, levelButton, submitButton } from './helpers'

test.describe('on a phone', () => {
  test.use({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true })

  test('the picture is above the text and nothing sticks out', async ({ page }) => {
    for (const level of [0, 15, 18, 23, 28, 30, 33]) {
      await page.goto(`/#${level}`)
      await expect(levelButton(page)).toHaveText(`Level: ${level}`)
      const picture = (await page.locator('.picture').boundingBox())!
      const text = (await page.locator('main').boundingBox())!
      expect(picture.y + picture.height).toBeLessThanOrEqual(text.y)
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)
      expect(overflow, `level ${level}`).toBeLessThanOrEqual(0)
    }
    await expect(page.locator('.divider')).toBeHidden()
  })

  test('symbols can be typed with buttons', async ({ page }) => {
    await page.goto('/#18')
    await input(page).tap()
    await input(page).pressSequentially('13')
    await input(page).press('ArrowLeft')
    await page.getByRole('button', { name: ':', exact: true }).tap()
    await expect(input(page)).toHaveValue('1:3')
    await expect(input(page)).toBeFocused()

    // The cursor stays after the inserted symbol
    await page.getByRole('button', { name: '-', exact: true }).tap()
    await expect(input(page)).toHaveValue('1:-3')
    for (const symbol of ['[', ']', ',']) {
      await expect(page.getByRole('button', { name: symbol, exact: true })).toBeVisible()
    }
  })

  test('symbol buttons count as changing a correct answer', async ({ page }) => {
    await page.goto('/')
    await answer(page, '2')
    await expect(submitButton(page)).toHaveText('Correct! Next level')
    await page.getByRole('button', { name: ':', exact: true }).tap()
    await expect(submitButton(page)).toHaveText('Check')
  })

  test('the description is below the input and its errors', async ({ page }) => {
    await page.goto('/#18')
    await answer(page, '1, 2, 3')
    const code = (await page.locator('.code-box').boundingBox())!
    const error = (await page.locator('.error').boundingBox())!
    const description = (await page.locator('.description').boundingBox())!
    expect(error.height).toBeGreaterThan(0)
    expect(error.y).toBeGreaterThanOrEqual(code.y + code.height)
    expect(description.y).toBeGreaterThanOrEqual(error.y + error.height)
  })

  test('the numeric keyboard opens', async ({ page }) => {
    await page.goto('/')
    await expect(input(page)).toHaveAttribute('inputmode', 'numeric')
  })

  test('opening a level does not bring up the keyboard', async ({ page }) => {
    await page.goto('/')
    await expect(levelButton(page)).toBeVisible()
    await expect(input(page)).not.toBeFocused()
  })

  test('levels can be solved', async ({ page }) => {
    await page.goto('/#28')
    await answer(page, '1,0,1')
    await expect(submitButton(page)).toHaveText('Correct! Next level')
    await submitButton(page).tap()
    await expect(levelButton(page)).toHaveText('Level: 29')
  })

  test('labels on 2D pictures are big enough to read', async ({ page }) => {
    await page.goto('/#18')
    const label = page.locator('.picture text').first()
    const size = await label.evaluate((text: SVGTextElement) => {
      return parseFloat(getComputedStyle(text).fontSize) * text.getScreenCTM()!.a
    })
    expect(size).toBeGreaterThan(11)
  })

  test('3D pictures fill the picture area', async ({ page }) => {
    for (let level = 28; level < 34; level++) {
      await page.goto(`/#${level}`)
      await expect(page.locator('canvas[data-ready]')).toBeVisible()
      const panel = (await page.locator('.picture').boundingBox())!
      const canvas = (await page.locator('canvas').boundingBox())!
      expect(canvas).toEqual(panel)
    }
  })
})

test('a laptop keeps its own layout and keyboard', async ({ page }) => {
  await page.goto('/')
  await expect(input(page)).not.toHaveAttribute('inputmode')
  const description = (await page.locator('.description').boundingBox())!
  const code = (await page.locator('.code-box').boundingBox())!
  expect(description.y + description.height).toBeLessThanOrEqual(code.y)
  await expect(input(page)).toBeVisible()
  await expect(page.locator('.symbols')).toBeHidden()
  await expect(page.locator('.symbols button')).toHaveCount(5)
})
