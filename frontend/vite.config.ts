import tailwindcss from "@tailwindcss/vite"
import react from "@vitejs/plugin-react"
import { defineConfig } from "vite"

const BACKEND = "http://127.0.0.1:8000"

export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: { alias: { "@": "/src" } },
  // Only for "npm run dev". The built page comes from the backend itself.
  server: { proxy: { "/api": BACKEND, "/thumbnails": BACKEND } },
})
