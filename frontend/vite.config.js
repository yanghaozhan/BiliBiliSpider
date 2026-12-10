import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  server: {
    open: true,  // 启动时自动打开浏览器
    port: 8888   // 固定端口号，防止端口冲突导致地址变化
  },
  build: {
    outDir: '../backend/static',
    emptyOutDir: true,
  },
})