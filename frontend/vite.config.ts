import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    host: true,   // listen on all interfaces (avoids IPv6-only ::1 binding on Windows)
    port: 5173,
    strictPort: true,
    proxy: {
      // Use the IPv4 loopback so the proxy reaches the Django backend reliably.
      '/api': 'http://127.0.0.1:8000',
    },
  },
})
