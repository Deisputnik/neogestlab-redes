// Compila el motor de render (src/render.js) a dist/ con mediabunny incluido. Sin React ni plugins.
import { defineConfig } from "vite";
export default defineConfig({ root: ".", build: { outDir: "dist", emptyOutDir: true, target: "es2022", chunkSizeWarningLimit: 4000 } });
