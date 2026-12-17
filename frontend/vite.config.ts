import tailwindcss from "@tailwindcss/vite"
import react from "@vitejs/plugin-react"
import { defineConfig } from "vite"

const BACKEND = "http://127.0.0.1:8000"

export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: { alias: { "@": "/src" } },
  // Only for npm run dev. Otherwise the backend serves the built page.
  server: { proxy: { "/api": BACKEND, "/thumbnails": BACKEND } },
})
