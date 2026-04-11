// import { defineConfig } from 'vite'
// import react from '@vitejs/plugin-react'
// import tailwindcss from '@tailwindcss/vite'

// // https://vite.dev/config/
// export default defineConfig({
//   plugins: [react(),tailwindcss(),],
// // })
// import { defineConfig } from 'vite'
// import react from '@vitejs/plugin-react'
// import tailwindcss from '@tailwindcss/vite'


// export default defineConfig({
//   plugins: [react(),tailwindcss()],
//   server: {
//     proxy: {
//       '/predict_text': {
//         target: 'http://127.0.0.1:5000',  // use 127.0.0.1 not localhost
//         changeOrigin: true,
//       },
//       '/upload_audio': {
//         target: 'http://127.0.0.1:5000',
//         changeOrigin: true,
//       },
//       '/analyze_image': {
//         target: 'http://127.0.0.1:5000',
//         changeOrigin: true,
//       },
//     }
//   }
// })

import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'



export default defineConfig({
  plugins: [react(),tailwindcss()],
  server: {
    proxy: {
      '/predict_text':  { target: 'http://192.168.1.111:5000', changeOrigin: true },
      '/upload_audio':  { target: 'http://192.168.1.111:5000', changeOrigin: true },
      '/analyze_image': { target: 'http://192.168.1.111:5000', changeOrigin: true },
    }
  }
})