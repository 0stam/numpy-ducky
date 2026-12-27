import { createReadStream, existsSync, statSync } from 'node:fs'
import { createServer, type Server } from 'node:http'
import type { AddressInfo } from 'node:net'
import { extname, join, normalize } from 'node:path'
import { expect, test } from '@playwright/test'
import { answer, levelButton, submitButton, tile } from './helpers'

const FOLDER = '/numpy-ducky/'
const TYPES: Record<string, string> = {
  '.html': 'text/html',
  '.js': 'text/javascript',
  '.css': 'text/css',
  '.txt': 'text/plain',
  '.webmanifest': 'application/manifest+json',
}

let server: Server
let address: string
let outsideRequests: string[]

// Serves the built game from a folder, like GitHub Pages does
test.beforeEach(async () => {
  outsideRequests = []
  server = createServer((request, response) => {
    const path = new URL(request.url!, 'http://localhost').pathname
    if (!path.startsWith(FOLDER)) {
      outsideRequests.push(path)
      response.writeHead(404).end()
      return
    }
    const file = join('dist', normalize(path.slice(FOLDER.length) || 'index.html'))
    if (!existsSync(file) || !statSync(file).isFile()) {
      response.writeHead(404).end()
      return
    }
    response.writeHead(200, { 'Content-Type': TYPES[extname(file)] ?? 'application/octet-stream' })
    createReadStream(file).pipe(response)
  })
  await new Promise<void>((resolve) => server.listen(0, 'localhost', resolve))
  address = `http://localhost:${(server.address() as AddressInfo).port}${FOLDER}`
})

test.afterEach(() => {
  server.closeAllConnections()
  server.close()
})

test('works from a folder without leaving it', async ({ page }) => {
  const foreign: string[] = []
  page.on('request', (request) => {
    if (!request.url().startsWith(address) && !/^(data|blob):/.test(request.url())) {
      foreign.push(request.url())
    }
  })
  await page.goto(`${address}#28`)
  await expect(page.locator('canvas[data-ready]')).toBeVisible()
  await page.evaluate(() => navigator.serviceWorker.ready.then(() => {}))
  expect(foreign).toEqual([])
  expect(outsideRequests.filter((path) => path !== '/favicon.ico')).toEqual([])
})

test('keeps working after the connection is lost', async ({ page }) => {
  await page.goto(address)
  await page.evaluate(() => navigator.serviceWorker.ready.then(() => {}))
  server.closeAllConnections()
  await new Promise((resolve) => server.close(resolve))

  await page.reload()
  await answer(page, '2')
  await expect(submitButton(page)).toHaveText('Correct! Next level')
  await expect(tile(page, 2)).toHaveAttribute('data-cell', '3')

  await page.goto(`${address}#28`)
  await expect(page.locator('canvas[data-ready]')).toBeVisible()
  await expect(levelButton(page)).toHaveText('Level: 28')
})

test('licenses can be read once the game is installed for offline use', async ({ page }) => {
  await page.goto(address)
  await page.evaluate(() => navigator.serviceWorker.ready.then(() => {}))
  await page.reload()
  const link = page.getByRole('link', { name: 'Licenses' })
  await page.goto(new URL((await link.getAttribute('href'))!, address).href)
  const text = page.locator('body')
  await expect(text).toContainText('three.js')
  await expect(text).toContainText('SIL OPEN FONT LICENSE')
  await expect(text).toContainText('BM JUA')
  await expect(text).toContainText('Adobe')
  await expect(text).toContainText('MIT License')
  await expect(text).toContainText('Jakub Ba\u0142dyga, Mateusz P\u0142aska')
})
