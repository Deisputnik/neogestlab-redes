// Servidor estático mínimo: sirve dist/ en /render (y en /) y los archivos locales de ASSETS_DIR en /_render/assets/.
// Uso: node servidor.mjs   (puerto STUDIO_PORT, por defecto 5173). Sin dependencias.
import { createServer } from "node:http";
import { readFile, stat } from "node:fs/promises";
import { join, extname, normalize } from "node:path";
import { fileURLToPath } from "node:url";

const AQUI = fileURLToPath(new URL(".", import.meta.url));
const DIST = join(AQUI, "dist");
const ASSETS = process.env.ASSETS_DIR || "/tmp/neogest-render/assets";
const PORT = Number(process.env.STUDIO_PORT || 5173);
const TIPOS = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".mp3": "audio/mpeg", ".wav": "audio/wav", ".mp4": "video/mp4", ".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg", ".wasm": "application/wasm", ".svg": "image/svg+xml" };

async function archivo(raiz, ruta) {
  const f = normalize(join(raiz, ruta));
  if (!f.startsWith(raiz)) return null; // sin salir de la carpeta
  try { return (await stat(f)).isFile() ? f : null; } catch { return null; }
}

createServer(async (req, res) => {
  const u = new URL(req.url, "http://localhost");
  const p = decodeURIComponent(u.pathname);
  let f = null;
  if (p.startsWith("/_render/assets/")) f = await archivo(ASSETS, p.slice("/_render/assets/".length));
  else if (p === "/" || p === "/render" || p === "/render/") f = join(DIST, "index.html");
  else f = await archivo(DIST, p.slice(1));
  if (!f) { res.writeHead(404); return res.end("no encontrado"); }
  res.writeHead(200, { "content-type": TIPOS[extname(f)] || "application/octet-stream", "access-control-allow-origin": "*", "cache-control": "no-store" });
  res.end(await readFile(f));
}).listen(PORT, "127.0.0.1", () => console.log(`Motor de render en http://localhost:${PORT}/render (assets: ${ASSETS})`));
