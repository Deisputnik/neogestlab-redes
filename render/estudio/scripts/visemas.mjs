/* global process, console */
// Sincronía de labios automática con Rhubarb Lip Sync (CLI gratuito, https://github.com/DanielSWolf/rhubarb-lip-sync).
// Por cada réplica (scene.voice.url) saca el JSON de visemas (A-H y X), con caché por hash del audio, y lo deja en scene.voice.visemes
// como [[ini, fin, "A"], ...]. El motor (engine.js → mouthForma) lo usa; sin visemas dibuja la boca por envolvente, como antes.
// NUNCA lanza: si falta Rhubarb, ffmpeg o algo falla, devuelve null para esa réplica y el render sigue como antes (fallback).
// Entorno: RHUBARB_BIN (ruta al ejecutable; si no, `rhubarb` del PATH), VISEMAS_CACHE (carpeta de caché), LIPSYNC=0 (desactiva),
//          RHUBARB_TIMEOUT_S (por réplica, 90 por defecto).
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, writeFileSync, rmSync } from "node:fs";
import { basename, join } from "node:path";
import { tmpdir } from "node:os";
import { normalizaCues } from "../src/studio/animacion.js";

export const VERSION_CACHE = "v1-phonetic"; // súbela si cambia el reconocedor o las opciones: invalida la caché

export function buscarRhubarb(env = process.env) {
  const cand = [env.RHUBARB_BIN, "rhubarb"].filter(Boolean);
  for (const c of cand) {
    try { execFileSync(c, ["--version"], { stdio: "pipe", timeout: 15000 }); return c; } catch { /* siguiente */ }
  }
  return null;
}

export function hashAudio(ruta) {
  return createHash("sha256").update(readFileSync(ruta)).update(VERSION_CACHE).digest("hex").slice(0, 32);
}

/** Visemas de un archivo de audio (mp3/wav). Devuelve [[ini, fin, letra], ...] o null si no se pudo. */
export function visemasDeAudio(ruta, { bin, cacheDir, timeoutS = 90, log = () => {} } = {}) {
  try {
    if (!ruta || !existsSync(ruta)) return null;
    mkdirSync(cacheDir, { recursive: true });
    const h = hashAudio(ruta), fCache = join(cacheDir, `${h}.json`);
    if (existsSync(fCache)) { const c = JSON.parse(readFileSync(fCache, "utf8")); if (Array.isArray(c.cues) && c.cues.length) return c.cues; }
    if (!bin) return null;
    const wav = join(tmpdir(), `rhubarb-${process.pid}-${h}.wav`);
    try {
      execFileSync("ffmpeg", ["-v", "error", "-y", "-i", ruta, "-ac", "1", "-ar", "16000", wav], { stdio: "pipe", timeout: 60000 });
      const out = execFileSync(bin, ["-f", "json", "-r", "phonetic", "--quiet", wav], { stdio: ["ignore", "pipe", "pipe"], timeout: timeoutS * 1000, maxBuffer: 32 * 1024 * 1024 }).toString();
      const cues = normalizaCues(JSON.parse(out));
      if (!cues.length) return null;
      writeFileSync(fCache, JSON.stringify({ v: VERSION_CACHE, cues }));
      return cues;
    } finally { rmSync(wav, { force: true }); }
  } catch (e) { log(`Rhubarb falló (${String(e.message || e).split("\n")[0].slice(0, 120)}): esa réplica usa la boca por envolvente.`); return null; }
}

/** Ruta local del audio de una réplica: URL del servidor local (…/_render/assets/<archivo>) o ruta absoluta. */
export function rutaAudio(url, assetsDir) {
  if (!url) return null;
  if (/^https?:\/\/(localhost|127\.0\.0\.1)/.test(url)) { const f = join(assetsDir, decodeURIComponent(basename(new URL(url).pathname))); return existsSync(f) ? f : null; }
  return existsSync(url) ? url : null;
}

/** Rellena scene.voice.visemes en todas las escenas con voz. Devuelve {ok, total, bin, segundos}. */
export function anotarVisemas(scenes, { assetsDir, cacheDir, env = process.env, log = console.log } = {}) {
  const r = { ok: 0, total: 0, bin: null, segundos: 0 };
  if (env.LIPSYNC === "0") { log("Sincronía de labios desactivada (LIPSYNC=0)."); return r; }
  const t0 = Date.now(), bin = buscarRhubarb(env);
  r.bin = bin;
  if (!bin) log("Rhubarb no está instalado (RHUBARB_BIN / PATH): solo se usan visemas ya en caché; sin ellos, boca por envolvente.");
  const timeoutS = Number(env.RHUBARB_TIMEOUT_S || 90);
  for (const [i, s] of (scenes || []).entries()) {
    const v = s.voice;
    if (!v?.url) continue;
    r.total++;
    const cues = visemasDeAudio(rutaAudio(v.url, assetsDir), { bin, cacheDir, timeoutS, log: (m) => log(`Escena ${i + 1}: ${m}`) });
    if (cues) { v.visemes = cues; r.ok++; }
  }
  r.segundos = Math.round((Date.now() - t0) / 100) / 10;
  log(`Visemas: ${r.ok}/${r.total} réplicas con sincronía de labios (${r.segundos} s).`);
  return r;
}
