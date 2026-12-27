import type { Page } from '@playwright/test'

export const input = (page: Page) => page.getByRole('textbox')
export const submitButton = (page: Page) => page.locator('.submit')
export const levelButton = (page: Page) => page.getByRole('button', { name: /^Level: / })
export const errorText = (page: Page) => page.locator('.error')
export const tile = (page: Page, index: number) => page.locator(`[data-index="${index}"]`)

export async function answer(page: Page, code: string): Promise<void> {
  await input(page).fill(code)
  await input(page).press('Enter')
}
