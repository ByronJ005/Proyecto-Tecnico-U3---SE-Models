import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'
import fs from 'fs'

// Detectar si existen certificados SSL
let httpsConfig = false
const certPath = path.resolve(__dirname, '../certs/cert.pem')
const keyPath = path.resolve(__dirname, '../certs/key.pem')

if (fs.existsSync(certPath) && fs.existsSync(keyPath)) {
  httpsConfig = {
    key: fs.readFileSync(keyPath),
    cert: fs.readFileSync(certPath)
  }
}

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src')
    }
  },
  server: {
    port: 5173,
    https: httpsConfig,  // Usar HTTPS si existen certificados
    proxy: {
      '/api': {
        target: httpsConfig ? 'https://localhost:8000' : 'http://localhost:8000',
        changeOrigin: true,
        rejectUnauthorized: false  // Para certificados self-signed en dev
      }
    }
  }
})
