import { expect, test } from '@playwright/test'
import { answer, errorText, input, levelButton, submitButton, tile } from './helpers'

const previous = { name: 'Previous level' }
const next = { name: 'Next level', exact: true }

test('starts on the first level, ready to type', async ({ page }) => {
  await page.goto('/')
  await expect(levelButton(page)).toHaveText('Level: 0')
  await expect(page.getByText("Welcome to Numpy Ducky! It's a game")).toBeVisible()
  await expect(page.locator('.code')).toContainText('arr[')
  await expect(page.locator('.line-numbers')).toHaveText('12')
  await expect(submitButton(page)).toHaveText('Check')
  await expect(input(page)).toBeFocused()
  await expect(page.getByRole('button', previous)).toBeDisabled()
  await expect(page.locator('[data-cell]')).toHaveCount(5)
  await expect(tile(page, 2)).toHaveAttribute('data-cell', '2')
})

test('a correct answer leads to the next level', async ({ page }) => {
  await page.goto('/')
  await answer(page, '2')
  await expect(submitButton(page)).toHaveText('Correct! Next level')
  await expect(tile(page, 2)).toHaveAttribute('data-cell', '3')

  await input(page).press('Enter')
  await expect(page).toHaveURL(/#1$/)
  await expect(levelButton(page)).toHaveText('Level: 1')
  await expect(submitButton(page)).toHaveText('Check')
  await expect(input(page)).toHaveValue('')
  await expect(input(page)).toBeFocused()
})

test('changing a correct answer allows more experiments', async ({ page }) => {
  await page.goto('/')
  await answer(page, '2')
  await expect(submitButton(page)).toHaveText('Correct! Next level')

  await input(page).press('Backspace')
  await expect(submitButton(page)).toHaveText('Check')
  await input(page).pressSequentially('0')
  await input(page).press('Enter')
  await expect(levelButton(page)).toHaveText('Level: 0')
  await expect(submitButton(page)).toHaveText('Wrong, try again.')
  await expect(tile(page, 0)).toHaveAttribute('data-cell', '1')

  await answer(page, '2')
  await expect(submitButton(page)).toHaveText('Correct! Next level')
  await input(page).press('Enter')
  await expect(levelButton(page)).toHaveText('Level: 1')
})

test('all tiles are downloaded before they are needed', async ({ page }) => {
  const downloaded: string[] = []
  page.on('requestfinished', (request) => downloaded.push(request.url()))
  await page.goto('/')
  await expect(tile(page, 2)).toBeVisible()
  for (const name of ['grass', 'water', 'duck-on-grass', 'duck-in-water']) {
    await expect
      .poll(() => downloaded.some((url) => url.includes(`/${name}-`)), { message: name })
      .toBe(true)
  }
})

test('checking an answer keeps the picture instead of drawing it again', async ({ page }) => {
  await page.goto('/')
  const before = await tile(page, 2).elementHandle()
  await answer(page, '2')
  await expect(tile(page, 2)).toHaveAttribute('data-cell', '3')
  await expect(tile(page, 2)).toHaveAttribute('href', /duck-in-water/)
  expect(await before!.evaluate((image) => image.isConnected)).toBe(true)
})

test('works with the mouse', async ({ page }) => {
  await page.goto('/')
  await input(page).fill('2')
  await submitButton(page).click()
  await expect(submitButton(page)).toHaveText('Correct! Next level')
  await submitButton(page).click()
  await expect(levelButton(page)).toHaveText('Level: 1')
})

test('a wrong answer shows where the water went', async ({ page }) => {
  await page.goto('/')
  await answer(page, '0')
  await expect(submitButton(page)).toHaveText('Wrong, try again.')
  await expect(tile(page, 0)).toHaveAttribute('data-cell', '1')
  await expect(input(page)).toHaveValue('0')
})

test('an error is shown in place of the water', async ({ page }) => {
  await page.goto('/')
  await answer(page, '0')
  await answer(page, '9')
  await expect(errorText(page)).toHaveText(
    'Error evaluating expression: index 9 is out of bounds for axis 0 with size 5',
  )
  await expect(submitButton(page)).toHaveText('Check')
  await expect(tile(page, 0)).toHaveAttribute('data-cell', '0')

  await answer(page, '2')
  await expect(errorText(page)).toHaveText('')
})

test('holding Enter moves on by one level at most', async ({ page }) => {
  await page.goto('/')
  await answer(page, '2')
  await page.keyboard.down('Enter')
  for (let i = 0; i < 10; i++) await page.keyboard.down('Enter')
  await page.keyboard.up('Enter')
  await expect(levelButton(page)).toHaveText('Level: 1')
  await expect(errorText(page)).toHaveText('')
})

test('a level can be opened, refreshed and left through its address', async ({ page }) => {
  await page.goto('/#0')
  await page.goto('/#18')
  await expect(page.locator('[data-cell]')).toHaveCount(36)
  await page.reload()
  await expect(levelButton(page)).toHaveText('Level: 18')
  await page.goBack()
  await expect(levelButton(page)).toHaveText('Level: 0')
})

test('axis letters follow the level axis order', async ({ page }) => {
  await page.goto('/#18')
  const right = await page.locator('[data-axis]', { hasText: 'Y' }).boundingBox()
  const below = await page.locator('[data-axis]', { hasText: 'X' }).boundingBox()
  const last = await tile(page, 35).boundingBox()
  expect(right!.x).toBeGreaterThan(last!.x + last!.width)
  expect(below!.y).toBeGreaterThan(last!.y + last!.height)
  // Rows show the second axis here, so element 1 is below element 0
  const first = await tile(page, 0).boundingBox()
  const second = await tile(page, 1).boundingBox()
  expect(second!.y).toBeGreaterThan(first!.y)
})

test('1D levels are a column with one axis', async ({ page }) => {
  await page.goto('/#0')
  await expect(page.locator('[data-axis]')).toHaveText(['X'])
  const first = await tile(page, 0).boundingBox()
  const second = await tile(page, 1).boundingBox()
  expect(second!.y).toBeGreaterThan(first!.y)
  expect(second!.x).toBeCloseTo(first!.x)
})

test('levels can be picked from the menu', async ({ page }) => {
  await page.goto('/#3')
  const menu = page.getByRole('group', { name: 'Levels' })
  await levelButton(page).click()
  await expect(menu.getByRole('button')).toHaveCount(34)
  await expect(menu.locator('[aria-current]')).toHaveText('3')

  const boxes = await menu.getByRole('button').evaluateAll((buttons) =>
    buttons.map((button) => button.getBoundingClientRect().top),
  )
  expect(boxes[3]).toBe(boxes[0])
  expect(boxes[4]).toBeGreaterThan(boxes[0])

  await page.keyboard.press('Escape')
  await expect(menu).toBeHidden()
  await levelButton(page).click()
  await page.locator('.picture').click()
  await expect(menu).toBeHidden()

  await levelButton(page).click()
  await menu.getByRole('button', { name: '7', exact: true }).click()
  await expect(levelButton(page)).toHaveText('Level: 7')
  await expect(menu).toBeHidden()
  await expect(input(page)).toBeFocused()
})

test('the last level has nothing after it', async ({ page }) => {
  await page.goto('/#33')
  await expect(page.getByRole('button', next)).toBeDisabled()
  await page.getByRole('button', previous).click()
  await expect(levelButton(page)).toHaveText('Level: 32')
  await page.getByRole('button', next).click()
  await answer(page, '1')
  await input(page).press('Enter')
  await expect(levelButton(page)).toHaveText('Level: 33')
})

test('links to the project on GitHub', async ({ page }) => {
  await page.goto('/')
  const link = page.getByRole('link', { name: 'GitHub' })
  await expect(link).toHaveAttribute('href', 'https://github.com/0stam/numpy-ducky')
  await expect(link).toHaveAttribute('target', '_blank')
  await expect(link).toBeInViewport()
})

test('the divider can be dragged, within limits', async ({ page }) => {
  await page.goto('/')
  const picture = page.locator('.picture')
  const handle = (await page.locator('.divider').boundingBox())!
  await page.mouse.move(handle.x + handle.width / 2, 300)
  await page.mouse.down()
  await page.mouse.move(900, 300)
  expect((await picture.boundingBox())!.x).toBeGreaterThan(890)
  await page.mouse.move(1360, 300)
  await page.mouse.up()
  expect((await picture.boundingBox())!.width).toBeGreaterThan(1366 * 0.23)
})

test('every level fits on a small laptop screen without sideways scrolling', async ({ page }) => {
  for (let level = 0; level < 34; level++) {
    await page.goto(`/#${level}`)
    await expect(levelButton(page)).toHaveText(`Level: ${level}`)
    const overflow = await page.evaluate(
      () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
    )
    expect(overflow, `level ${level}`).toBeLessThanOrEqual(0)
    await expect(submitButton(page)).toBeInViewport()
  }
})
