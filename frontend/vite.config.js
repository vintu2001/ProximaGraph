import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

const apiProxy = {
  target: 'http://localhost:8000',
  changeOrigin: true,
  bypass(req) {
    if (req.headers.accept && req.headers.accept.includes('text/html')) {
      return req.url
    }
  },
}

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/search': apiProxy,
      '/recommend': apiProxy,
      '/graph': apiProxy,
      '/user-profile': apiProxy,
      '/health': apiProxy,
    },
  },
})
