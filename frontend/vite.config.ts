import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// In development, calls to /api/... are forwarded to the FastAPI backend.
// Example: /api/ask  ->  http://127.0.0.1:8000/ask
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ""),
      },
    },
  },
});
