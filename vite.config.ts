import { VitePWA } from 'vite-plugin-pwa'
import { defineConfig } from 'vitest/config'

export default defineConfig({
  base: './',
  build: {
    // Three.js is about this big. It's loaded separately from the rest.
    chunkSizeWarningLimit: 700,
  },
  plugins: [
    VitePWA({
      // A new version waits until the game is closed, so that it never interrupts a level
      registerType: 'prompt',
      injectRegister: 'script-defer',
      workbox: {
        globPatterns: ['**/*.{html,js,css,woff2,webp,bin,txt}', 'icon-192.png'],
        navigateFallbackDenylist: [/licenses\.txt$/],
      },
      manifest: {
        name: 'Numpy Ducky',
        short_name: 'Numpy Ducky',
        description: 'Learn NumPy by helping ducks get into water.',
        theme_color: '#d7ac00',
        background_color: '#d7ac00',
        icons: [
          { src: 'icon-192.png', sizes: '192x192', type: 'image/png' },
          { src: 'icon-512.png', sizes: '512x512', type: 'image/png' },
        ],
      },
    }),
  ],
  test: { include: ['tests/unit/**/*.test.ts'] },
})
