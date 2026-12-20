#!/usr/bin/env node
/* global process, console */
// Generador OFFLINE de decorados 3D (estancias de una casa de barrio) para el motor de vídeo.
// Construye cada estancia con three.js dentro de Chrome headless (WebGL por software, SwiftShader), con cámara a la altura de
// los ojos y formato vertical 1080x1920 (el del motor, ver FORMATS en src/studio/engine.js), y guarda un PNG fijo por estancia
// y momento del día en public/decorados3d/ (Vite lo copia tal cual a dist/decorados3d/).
// Uso: node scripts/decorados3d.mjs [id ...] [--modo dia|noche] [--sin-optimizar] [--debug]
//   sin ids = todas las estancias; sin --modo = día y noche. Necesita Google Chrome del sistema (CHROME_PATH) y ffmpeg (para optimizar el PNG).
// El código de las escenas (navegador) está en scripts/decorados3d/: escenas.js (render y postproceso), lib.js (texturas, piezas, luces) y habitaciones.js (las estancias, incluido portal3d).
// Estilo: dibujo animado 3D (PBR suave, sombras suaves, oclusión ambiental falsa, texturas procedurales); no lleva contorno negro.
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import { existsSync, mkdirSync, writeFileSync, statSync, renameSync, rmSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { join, extname, normalize } from "node:path";
import { fileURLToPath } from "node:url";
import { tmpdir } from "node:os";

const AQUI = fileURLToPath(new URL(".", import.meta.url));
const APP = join(AQUI, "..");
const SALIDA = join(APP, "public", "decorados3d");
const ESTANCIAS = ["salon3d", "cocina3d", "dormitorio3d", "bano3d", "pasillo3d", "portal3d"];

const args = process.argv.slice(2);
const flag = (n) => args.includes(n);
const modoArg = args.includes("--modo") ? args[args.indexOf("--modo") + 1] : null;
const ids = args.filter((a, i) => !a.startsWith("--") && args[i - 1] !== "--modo");
const quiero = ids.length ? ids : ESTANCIAS;
for (const id of quiero) if (!ESTANCIAS.includes(id)) { console.error(`Estancia desconocida: ${id} (válidas: ${ESTANCIAS.join(", ")})`); process.exit(1); }
const modos = modoArg ? [modoArg] : ["dia", "noche"];

const { chromium } = await import("playwright-core");
const CHROME = process.env.CHROME_PATH || ["/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/usr/bin/chromium", "/usr/bin/chromium-browser"].find(existsSync);
if (!CHROME) { console.error("No hay Google Chrome instalado (define CHROME_PATH)."); process.exit(2); }

const HTML = `<!doctype html><meta charset="utf-8"><body style="margin:0;background:#000">
<script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<script type="module" src="/escenas.js"></script>`;
const TIPOS = { ".js": "text/javascript", ".mjs": "text/javascript", ".html": "text/html" };
const servidor = createServer(async (req, res) => {
  const p = decodeURIComponent(new URL(req.url, "http://x").pathname);
  let f = null;
  if (p === "/") { res.writeHead(200, { "content-type": "text/html" }); return res.end(HTML); }
  if (/^\/[\w-]+\.js$/.test(p)) f = join(AQUI, "decorados3d", p.slice(1)); // escenas.js, lib.js, habitaciones.js
  else if (p.startsWith("/three/")) { f = normalize(join(APP, "node_modules", p)); if (!f.startsWith(join(APP, "node_modules", "three"))) f = null; }
  if (!f || !existsSync(f)) { res.writeHead(404); return res.end("no encontrado"); }
  res.writeHead(200, { "content-type": TIPOS[extname(f)] || "application/octet-stream" });
  res.end(await readFile(f));
});
await new Promise((r) => servidor.listen(0, "127.0.0.1", r));
const PORT = servidor.address().port;

const browser = await chromium.launch({ executablePath: CHROME, args: ["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--enable-webgl"] });
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
page.on("pageerror", (e) => console.error("Error en página:", e.message));
page.on("console", (m) => { if (m.type() === "error" || flag("--debug")) console.log("[navegador]", m.text()); });
await page.goto(`http://127.0.0.1:${PORT}/`, { waitUntil: "load" });
await page.waitForFunction(() => window.__listo === true || window.__error, null, { timeout: 60000 });
const err = await page.evaluate(() => window.__error);
if (err) { console.error("No arranca three.js:", err); await browser.close(); servidor.close(); process.exit(3); }

mkdirSync(SALIDA, { recursive: true });
const hayFfmpeg = (() => { try { execFileSync("ffmpeg", ["-version"], { stdio: "ignore" }); return true; } catch { return false; } })();
const tmp = join(tmpdir(), `decorados3d-${process.pid}`); mkdirSync(tmp, { recursive: true });
for (const id of quiero) for (const modo of modos) {
  const t0 = Date.now();
  const url = await page.evaluate(([i, m]) => window.renderEstancia(i, m), [id, modo]);
  const bruto = join(tmp, `${id}_${modo}.png`);
  writeFileSync(bruto, Buffer.from(url.split(",")[1], "base64"));
  const destino = join(SALIDA, `${id}_${modo}.png`);
  if (hayFfmpeg && !flag("--sin-optimizar")) {
    // paleta de 256 colores con tramado suave (sierra2_4a): el render 3D pesa ~6 MB en 24 bits y así queda en ~1,5 MB sin pérdida visible
    const pal = join(tmp, "pal.png"), opt = join(tmp, `${id}_${modo}_opt.png`);
    execFileSync("ffmpeg", ["-v", "error", "-y", "-i", bruto, "-vf", "palettegen=max_colors=256:stats_mode=full", pal]);
    execFileSync("ffmpeg", ["-v", "error", "-y", "-i", bruto, "-i", pal, "-lavfi", "paletteuse=dither=sierra2_4a", opt]);
    renameSync(opt, destino);
  } else renameSync(bruto, destino);
  console.log(`${id}_${modo}.png  ${Math.round(statSync(destino).size / 1024)} KB  (${((Date.now() - t0) / 1000).toFixed(1)} s)`);
}
rmSync(tmp, { recursive: true, force: true });
await browser.close(); servidor.close();
