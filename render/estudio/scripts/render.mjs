#!/usr/bin/env node
/* global process, Buffer, console, setInterval, clearInterval, window, fetch, URL */
// Render de vídeos en GitHub Actions (Chrome real sin pantalla). Adaptado de scripts/render.mjs de Neogest Studio SIN Base44:
// sirve el motor (dist/, ver servidor.mjs) en local, genera las voces ElevenLabs con ELEVENLABS_API_KEY del entorno y masteriza.
// Uso: node scripts/render.mjs <spec.json> <salida.mp4> [--calidad alta|maxima|media] [--hoja] [--final]
//  --final: guion definitivo → voces ElevenLabs con ELEVENLABS_API_KEY. Sin --final (borrador), las escenas con voz sin url usan
//           Piper en el navegador (solo para pruebas). Con --final nunca se cambia de voz: sin clave/saldo sale con 3, 4 o 6 y la pieza espera.
//  Escribe también <salida>.qc.json (Whisper en el navegador, solo para voces generadas aquí) y, con --hoja, <salida>.jpg.
// Códigos de salida: 2 sin servidor, 3 presupuesto ElevenLabs agotado, 4 error de ElevenLabs, 6 sin clave (con --final). Escribe ELEVEN_MOTIVO=<texto> en la salida.
import { execSync, spawn } from "node:child_process";
import { existsSync, readFileSync, writeFileSync, mkdirSync, copyFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const [specPath, outPath, ...rest] = process.argv.slice(2);
if (!specPath || !outPath) { console.error("Uso: node scripts/render.mjs spec.json salida.mp4 [--calidad alta] [--hoja] [--final]"); process.exit(1); }
const quality = rest.includes("--calidad") ? rest[rest.indexOf("--calidad") + 1] : "alta";
const APP = fileURLToPath(new URL("..", import.meta.url));
const PW = process.env.RENDER_TMP || "/tmp/neogest-render";
const ASSETS = process.env.ASSETS_DIR || `${PW}/assets`;
process.env.ASSETS_DIR = ASSETS;
mkdirSync(ASSETS, { recursive: true });

// 1) Playwright (solo el cliente) + Google Chrome ya instalado (H.264 solo funciona en Chrome real, no en Chromium)
const { chromium } = await import("playwright-core");
const CHROME = process.env.CHROME_PATH || ["/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/usr/bin/chromium", "/usr/bin/chromium-browser"].find(existsSync);
if (!CHROME) { console.error("No hay Google Chrome instalado (define CHROME_PATH)."); process.exit(2); }

// 2) Servidor local del motor (se compila con Vite la primera vez y se levanta si no responde)
const PORT = process.env.STUDIO_PORT || 5173;
const up = async () => { try { return (await fetch(`http://localhost:${PORT}/render`)).ok; } catch { return false; } };
let servidor = null;
if (!(await up())) {
  if (!existsSync(`${APP}dist/index.html`)) execSync("npx vite build", { cwd: APP, stdio: "inherit" });
  servidor = spawn("node", [`${APP}servidor.mjs`], { cwd: APP, stdio: "inherit", env: process.env });
  for (let i = 0; i < 50 && !(await up()); i++) await new Promise((r) => setTimeout(r, 200));
}
if (!(await up())) { console.error(`No responde http://localhost:${PORT}/render`); servidor?.kill(); process.exit(2); }
const fin = (code) => { servidor?.kill(); process.exit(code); };

const spec = JSON.parse(readFileSync(specPath, "utf8"));
// archivos locales (fondos, voces ya hechas): se sirven desde ASSETS en /_render/assets
for (const s of spec.scenes || []) {
  for (const key of ["background"]) {
    const u = s[key]?.url;
    if (u && u.startsWith("/") && existsSync(u)) {
      const name = `${Date.now()}-${u.split("/").pop()}`;
      copyFileSync(u, `${ASSETS}/${name}`);
      s[key].url = `http://localhost:${PORT}/_render/assets/${name}`;
    }
  }
  if (s.voice?.url?.startsWith("/") && existsSync(s.voice.url)) {
    const name = `${Date.now()}-${s.voice.url.split("/").pop()}`;
    copyFileSync(s.voice.url, `${ASSETS}/${name}`);
    s.voice.url = `http://localhost:${PORT}/_render/assets/${name}`;
  }
}
const FINAL = rest.includes("--final");
const EL = FINAL ? process.env.ELEVENLABS_API_KEY : null;
// Presupuesto (04/12/2026, orden del dueño: gastar los créditos del ciclo del 14 al 14): saldo real del ciclo (API user_read, o equipo/control/eleven_ciclo.json de respaldo)
// sin reserva final; ELEVEN_TIPO = episodios (Neo/Johnny, prioridad 1) o promos (Martin, 2). Detalle en render/eleven_gasto.mjs. ELEVEN_TOPE_<TIPO> pone un tope manual opcional.
const { neoEleven } = await import("./eleven_neo.mjs");
const TIPO = process.env.ELEVEN_TIPO || "episodios";
const HAY_EL = !!EL;
const motivoEL = (m) => console.log(`ELEVEN_MOTIVO=${m}`);
// Regla del dueño: las voces NO cambian de motor. Con --final nunca se cae a Piper/edge: sin clave sale con código 6 y el episodio espera.
if (!HAY_EL && FINAL && (spec.scenes || []).some((s) => s.voice?.provider === "elevenlabs" && !s.voice.url && s.voice.text)) {
  motivoEL("sin ELEVENLABS_API_KEY"); console.error("ElevenLabs: sin clave; el vídeo espera (no se usa otra voz)."); fin(6);
}
if (!HAY_EL) {
  const FEM = /^(laura|jessica|matilda|sarah|alice|lily|bella|river)$/i;
  for (const s of spec.scenes || []) {
    if (s.voice?.provider === "elevenlabs" && !s.voice.url) s.voice = { ...s.voice, provider: "piper", voiceId: FEM.test(s.voice.voiceId || "") ? "es_MX-claude-high" : "es_ES-davefx-medium" };
  }
  if ((spec.scenes || []).some((s) => s.voice?.text && !s.voice.url)) console.log("Borrador (sin --final): voces con Piper (gratis, no se publica). Para el definitivo con ElevenLabs: --final.");
}
// 29/11/2026: la generación de Neo (caché, presupuesto, contador) vive en eleven_neo.mjs y la comparte pregenerar_neo.mjs (job «voces» de
// render_episodios.yml). ELEVEN_SOLO_CACHE=1 (jobs de render en paralelo): solo se usan frases ya pre-generadas; si falta una, sale con 4 sin pagar.
const SOLO_CACHE = process.env.ELEVEN_SOLO_CACHE === "1";
if (HAY_EL) {
  const r = await neoEleven(spec.scenes || [], { EL, TIPO, CACHE: process.env.ELEVEN_CACHE || `${PW}/eleven-cache`, ASSETS, PORT, modo: SOLO_CACHE ? "solocache" : "render" });
  if (!r.ok) { motivoEL(r.motivo); console.error(`ElevenLabs: ${r.motivo}. El vídeo espera con su voz (no se usa otra).`); fin(r.code); }
}

// A/B de retención (ab_pausa.mjs): con las voces ya en ASSETS. Si algo falla, el vídeo sale como siempre y fuera de la prueba.
let ab = { ab_pausa: null, ab_hueco_s: null };
try {
  const { aplicarPausa, tramoAudible } = await import("./ab_pausa.mjs");
  ab = aplicarPausa(spec, (s) => tramoAudible(`${ASSETS}/${s.voice.url.split("/").pop()}`));
  if (spec.ab_pausa) console.log(`A/B pausa: variante ${ab.ab_pausa ?? "no aplicada"}, hueco tras la primera frase ${ab.ab_hueco_s ?? "-"} s`);
} catch (e) { console.error("A/B pausa no aplicada:", e.message); }

// Sincronía de labios (Rhubarb): visemas por réplica con caché por hash del audio; si falla, la boca va por envolvente como antes.
try {
  const { anotarVisemas } = await import("./visemas.mjs");
  anotarVisemas(spec.scenes || [], { assetsDir: ASSETS, cacheDir: process.env.VISEMAS_CACHE || `${PW}/visemas-cache` });
} catch (e) { console.error("Visemas no aplicados (boca por envolvente):", e.message); }

const browser = await chromium.launch({ executablePath: CHROME, args: ["--autoplay-policy=no-user-gesture-required", "--no-sandbox"] });
const page = await browser.newPage();
page.on("pageerror", (e) => console.error("Error en página:", e.message));
await page.goto(`http://localhost:${PORT}/render`, { waitUntil: "networkidle", timeout: 120000 });
await page.waitForFunction(() => window.__renderReady, null, { timeout: 120000 });
const timer = setInterval(async () => { try { const s = await page.evaluate(() => [window.__renderStatus, window.__renderProgress]); process.stdout.write(`\r${s[0] || ""} ${s[1] ? Math.round(s[1] * 100) + " %" : ""}        `); } catch { /* fin */ } }, 5000);
let res;
try { res = await page.evaluate(([s, q]) => window.__render(s, { quality: q }), [spec, quality]); }
catch (e) { clearInterval(timer); console.error("\nFALLO DEL RENDER:", String(e).slice(0, 400)); await browser.close(); fin(5); }
clearInterval(timer);
await browser.close();

writeFileSync(outPath, Buffer.from(res.mp4, "base64"));
// máster obligatorio: −14 LUFS, pico ≤ −1 dB. Tope de tamaño MASTER_MAX_MB (por defecto 22: la release de GitHub admite mucho más que los 19 MB de Base44, y el ciclo remasteriza)
try {
  const { masterizar } = await import("./masterizar.mjs");
  const m = masterizar(outPath, outPath, Number(process.env.MASTER_MAX_MB || 22));
  console.log(`\nMáster: ${m.lufs} LUFS · pico ${m.pico} dBFS · ${m.MB} MB`);
  res.master = m;
} catch (e) { console.error("MÁSTER NO APLICADO (el vídeo saldrá con el pico del render):", e.message); }
writeFileSync(`${outPath}.qc.json`, JSON.stringify({ qc: res.qc, voices: res.voices, duration: res.duration, master: res.master, ...ab }, null, 2));
console.log(`\nOK ${outPath} · ${res.duration.toFixed(1)} s de vídeo · renderizado en ${res.seconds} s`);
for (const q of res.qc) console.log(q.error ? `Escena ${q.scene}: Whisper no disponible` : `Escena ${q.scene}: ${q.ok ? "✔" : "✘"} ${q.score} %${q.ok ? "" : " — faltan: " + q.missing.join(", ")} · se oye: «${q.heard}»`);

if (rest.includes("--hoja")) {
  try {
    const n = 6, d = res.duration;
    const sel = Array.from({ length: n }, (_, i) => `eq(n\\,${Math.round(((i + 0.5) * d / n) * 30)})`).join("+");
    execSync(`ffmpeg -v error -y -i ${outPath} -vf "select='${sel}',scale=270:-1,tile=${n}x1" -frames:v 1 -q:v 4 ${outPath}.jpg`);
    console.log(`Hoja de fotogramas: ${outPath}.jpg`);
  } catch (e) { console.error("No se pudo crear la hoja:", e.message); }
}
fin(0);
