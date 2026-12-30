// Motor de render sin interfaz (Chrome sin pantalla, lo usa scripts/render.mjs). Copia de src/routes/render.jsx de Neogest Studio
// sin React ni SDK de Base44: recibe el spec, prepara las voces que falten (Piper + Whisper, respaldo) y devuelve el MP4 en base64.
import { exportMp4 } from "./studio/export.js";
import { piperSpeak, whisperWords, alignScriptToWords, compareScript, estimateWords, PIPER_VOICES } from "./studio/voice.js";
import { decodeBlob, audioBufferToWav } from "./studio/audio.js";
import { totalDuration } from "./studio/engine.js";
import { registrarPersonajes, configurarCalidad, configurarAspectoNene, configurarDibujo, precargarCaras } from "./studio/characters.js";

const toB64 = async (blob) => {
  const buf = new Uint8Array(await blob.arrayBuffer());
  let bin = "";
  for (let i = 0; i < buf.length; i += 0x8000) bin += String.fromCharCode.apply(null, buf.subarray(i, i + 0x8000));
  return btoa(bin);
};

async function prepareVoices(spec, log) {
  const qc = [];
  const voices = [];
  for (const [i, s] of (spec.scenes || []).entries()) {
    const v = s.voice;
    if (!v?.text || v.url) continue;
    log(`Voz escena ${i + 1}…`);
    const blob = await piperSpeak(v.text.replace(/\*/g, ""), v.voiceId || PIPER_VOICES[0].id);
    const buf = await decodeBlob(blob);
    let words = estimateWords(v.text, buf.duration);
    try {
      const r = await whisperWords(blob);
      if (r.words.length) words = alignScriptToWords(v.text, r.words);
      qc.push({ scene: i + 1, ...compareScript(v.text, r.text), heard: r.text });
    } catch (e) { qc.push({ scene: i + 1, error: String(e) }); }
    s.voice = { ...v, provider: "piper", url: URL.createObjectURL(blob), duration: buf.duration, words, offset: v.offset ?? 0.25 };
    voices.push({ scene: i + 1, wav: await toB64(audioBufferToWav(buf)), duration: buf.duration, words });
  }
  return { qc, voices };
}

window.__render = async (input, opts = {}) => {
  const log = (m) => { window.__renderStatus = m; };
  const spec = structuredClone(input);
  configurarCalidad(spec.calidad_dibujo);   // solo el Laboratorio pide «mejorada»; sin la clave todo se dibuja como siempre
  configurarAspectoNene(spec.aspecto_nene);   // 23/12/2026: el Nene se arregla poco a poco por Rosa (herramientas/trama_nene.py)
  configurarDibujo(spec.dibujo);   // 30/12/2026: dibujo definitivo («nuevo», por defecto) o «clasico» (equipo/control/dibujo.json)
  if (spec.personajes_extra) { registrarPersonajes(spec.personajes_extra); await precargarCaras(); }   // solo el Laboratorio de Vídeo añade personajes; el flujo no trae esta clave
  const t0 = performance.now();
  const { qc, voices } = await prepareVoices(spec, log);
  const mp4 = await exportMp4(spec, { quality: opts.quality || "alta", onStatus: log, onProgress: (p) => { window.__renderProgress = p; } });
  return { mp4: await toB64(mp4), qc, voices: opts.voices ? voices : voices.map(({ wav, ...r }) => r), duration: totalDuration(spec), seconds: Math.round((performance.now() - t0) / 1000) };
};
window.__renderReady = true;
