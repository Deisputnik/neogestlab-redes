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
// Presupuesto (29/11/2026): tope del TIPO de pieza (ELEVEN_TIPO: episodios = Neo/Johnny 23.000/mes; promos = Martin 6.500/mes) menos lo ya
// gastado ese mes (equipo/control/eleven_gasto.json), y nunca por encima del saldo real de user_read (límite − 500). ELEVEN_TOPE_EPISODIOS / ELEVEN_TOPE_PROMOS cambian el tope.
const { disponible, sumar, tope: topeDe } = await import("../../eleven_gasto.mjs");
const TIPO = process.env.ELEVEN_TIPO || "episodios";
const estadoEL = EL ? await disponible(TIPO, EL) : null;
const PRESUPUESTO = topeDe(TIPO);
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
const pendEL = (spec.scenes || []).filter((s) => s.voice?.provider === "elevenlabs" && !s.voice.url && s.voice.text);
if (HAY_EL && pendEL.length) {
  const { createHash } = await import("node:crypto");
  const CACHE = process.env.ELEVEN_CACHE || `${PW}/eleven-cache`;
  mkdirSync(CACHE, { recursive: true });
  let byName = {};
  if (EL) {
    const vr = await fetch("https://api.elevenlabs.io/v1/voices", { headers: { "xi-api-key": EL } }).then((r) => r.json());
    byName = Object.fromEntries((vr.voices || []).map((v) => [v.name.split(" ")[0].toLowerCase(), v.voice_id]));
  }
  const idDe = (v) => byName[String(v.voiceId || "liam").toLowerCase()] || v.voiceId;
  const ajustes = (v) => ({ text: v.text.replace(/\*/g, ""), model: v.model || "eleven_multilingual_v2", stability: v.stability ?? 0.4, style: v.style ?? 0.35, speed: v.speed ?? 1 });
  const clave = (v) => createHash("sha1").update(JSON.stringify([idDe(v), ajustes(v)])).digest("hex");
  const nuevos = pendEL.filter((s) => !existsSync(`${CACHE}/${clave(s.voice)}.json`));
  const chars = nuevos.reduce((n, s) => n + ajustes(s.voice).text.length, 0);
  if (estadoEL && chars > estadoEL.disponible) {
    const m = `presupuesto de ElevenLabs agotado (${TIPO}: faltan ${chars} caracteres, quedan ${estadoEL.disponible}; gastado ${estadoEL.gastado}/${estadoEL.tope} este mes${estadoEL.saldo ? `, saldo real ${estadoEL.saldo.limite - estadoEL.saldo.usados}` : ""})`;
    motivoEL(m); console.error(`ElevenLabs: ${m}. El vídeo espera con su voz (no se usa otra).`);
    fin(3);
  }
  let gastado = 0;
  for (const [i, s] of spec.scenes.entries()) {
    const v = s.voice;
    if (v?.provider !== "elevenlabs" || v.url || !v.text) continue;
    const id = idDe(v);
    const a = ajustes(v);
    const fc = `${CACHE}/${clave(v)}.json`;
    let j;
    if (existsSync(fc)) j = JSON.parse(readFileSync(fc, "utf8"));
    else {
      process.stdout.write(`ElevenLabs escena ${i + 1}…\n`);
      const r = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${id}/with-timestamps?output_format=mp3_44100_128`, {
            method: "POST",
            headers: { "xi-api-key": EL, "Content-Type": "application/json" },
            body: JSON.stringify({ text: a.text, model_id: a.model, voice_settings: { stability: a.stability, similarity_boost: 0.8, style: a.style, use_speaker_boost: true, speed: a.speed } }),
          });
      if (!r.ok) { const t = (await r.text()).slice(0, 200); motivoEL(`ElevenLabs ${r.status}`); console.error(`ElevenLabs ${r.status}: ${t}`); fin(4); }
      const jr = await r.json();
      j = { audio_base64: jr.audio_base64, alignment: jr.alignment };
      writeFileSync(fc, JSON.stringify(j));
      gastado += a.text.length; sumar(TIPO, a.text.length);   // se apunta nada más pagar, aunque el render falle después
    }
    const name = `${Date.now()}-el-${i + 1}.mp3`;
    writeFileSync(`${ASSETS}/${name}`, Buffer.from(j.audio_base64, "base64"));
    const al = j.alignment;
    const words = [];
    let cur = null;
    al.characters.forEach((ch, k) => {
      if (/\s/.test(ch)) { if (cur) { words.push(cur); cur = null; } return; }
      if (!cur) cur = { w: "", s: al.character_start_times_seconds[k], e: al.character_end_times_seconds[k] };
      cur.w += ch; cur.e = al.character_end_times_seconds[k];
    });
    if (cur) words.push(cur);
    s.voice = { ...v, url: `http://localhost:${PORT}/_render/assets/${name}`, duration: al.character_end_times_seconds.at(-1) + 0.15, words: words.map((w) => ({ ...w, w: w.w.replace(/[.,;:¡!¿?«»]+/g, "") })), offset: v.offset ?? 0.25 };
    // la duración de la escena no se conoce hasta tener la voz: con durationAuto la fija el audio
    if (s.durationAuto) s.duration = Math.round((s.voice.offset + s.voice.duration + (s.pad ?? 0.3)) * 100) / 100;
  }
  console.log(`ElevenLabs: ${gastado} caracteres gastados en este render${estadoEL ? ` (${TIPO}: ${estadoEL.gastado} antes en el mes, tope ${PRESUPUESTO})` : ""}.`);
}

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
writeFileSync(`${outPath}.qc.json`, JSON.stringify({ qc: res.qc, voices: res.voices, duration: res.duration, master: res.master }, null, 2));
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
