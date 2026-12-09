import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// During `npm run dev`, forward API calls to the Flask server so there are no
// CORS issues. In production Flask serves the built files from frontend/dist.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:5000',
        changeOrigin: true,
      },
    },
  },
})
