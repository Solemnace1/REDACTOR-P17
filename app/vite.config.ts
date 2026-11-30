/// <reference types="vitest" />
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { viteSingleFile } from "vite-plugin-singlefile";
import path from "node:path";

const aqui = path.dirname(new URL(import.meta.url).pathname);

// Modos: "escritorio" (Electron, rutas relativas), "web" (demo en GitHub Pages), desarrollo.
export default defineConfig(({ mode }) => ({
  base: "./",
  publicDir: mode === "web" ? false : "public",
  // La demo web es UN solo archivo HTML (código, estilos, letra y SQLite incrustados).
  // Como todo va dentro del HTML, la política de seguridad permite el script incrustado (y nada externo).
  plugins: mode === "web"
    ? [react(), viteSingleFile({ removeViteModuleLoader: true }),
      { name: "csp-demo", transformIndexHtml: (h: string) => h.replace("script-src 'self' 'wasm-unsafe-eval'", "script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval'") }]
    : [react()],
  resolve: { alias: { "@": path.resolve(aqui, "src"), "@datos": path.resolve(aqui, "../data") } },
  server: { fs: { allow: [path.resolve(aqui, ".."), aqui] } },
  build: { chunkSizeWarningLimit: 4000, target: "es2022", outDir: mode === "web" ? "dist-demo" : "dist",
    assetsInlineLimit: mode === "web" ? 100_000_000 : 4096 },
  optimizeDeps: { exclude: ["sql.js"] },
  test: { environment: "jsdom", setupFiles: ["./src/test/setup.ts"], globals: true, css: false, testTimeout: 20000 },
}));
