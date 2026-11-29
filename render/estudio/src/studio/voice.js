// Copia para el render en Actions (sin SDK de Base44; se quitó uploadBlob).
// Voces de Neogest Studio: Piper neural en el navegador (gratis, ilimitado), voz grabada o subida,
// ElevenLabs (opcional, con clave propia) y sincronización exacta de subtítulos con Whisper.
import { decodeBlob } from "./audio";

export const PIPER_VOICES = [
  { id: "es_ES-davefx-medium", label: "Dave (España, hombre) · media" },
  { id: "es_ES-sharvard-medium", label: "Sharvard (España) · media" },
  { id: "es_ES-carlfm-x_low", label: "Carlfm (España, hombre) · básica" },
  { id: "es_ES-mls_10246-low", label: "MLS 10246 (España) · baja" },
  { id: "es_ES-mls_9972-low", label: "MLS 9972 (España) · baja" },
  { id: "es_MX-claude-high", label: "Claude (México, mujer) · alta" },
  { id: "es_MX-ald-medium", label: "Ald (México, hombre) · media" },
];

// onnxruntime-web fijado a 1.18.0: es la versión cuyos .wasm carga la librería desde cdnjs
const PIPER_URL = "https://esm.sh/@mintplex-labs/piper-tts-web@1.0.5?deps=onnxruntime-web@1.18.0";
const TRANSFORMERS_URL = "https://cdn.jsdelivr.net/npm/@huggingface/transformers@4.3.2";

export async function piperSpeak(text, voiceId, onProgress) {
  const tts = await import(/* @vite-ignore */ PIPER_URL);
  const wav = await tts.predict({ text, voiceId }, (p) => {
    if (p?.total) onProgress?.(`Descargando voz ${Math.round((p.loaded * 100) / p.total)} %`);
  });
  return wav;
}

// Reparte las palabras en el tiempo según su longitud (respaldo cuando no hay tiempos exactos).
export function estimateWords(text, duration) {
  const words = String(text || "").replace(/\*/g, "").split(/\s+/).filter(Boolean);
  if (!words.length) return [];
  const weight = (w) => w.replace(/[^\p{L}\p{N}]/gu, "").length + 2 + (/[.,;:!?…]$/.test(w) ? 4 : 0);
  const total = words.reduce((a, w) => a + weight(w), 0);
  let t = 0;
  return words.map((w) => {
    const d = (weight(w) / total) * duration;
    const o = { w: w.replace(/[.,;:]+$/, ""), s: +t.toFixed(3), e: +(t + d * 0.92).toFixed(3) };
    t += d;
    return o;
  });
}

// Whisper en el navegador: transcribe y devuelve tiempos reales de cada palabra.
let asrPromise = null;
export async function whisperWords(blob, onProgress) {
  if (!asrPromise) {
    asrPromise = (async () => {
      const { pipeline } = await import(/* @vite-ignore */ TRANSFORMERS_URL);
      return await pipeline("automatic-speech-recognition", "onnx-community/whisper-base_timestamped", {
        dtype: "q8",
        progress_callback: (p) => { if (p?.status === "progress") onProgress?.(`Cargando Whisper ${Math.round(p.progress || 0)} %`); },
      });
    })();
    asrPromise.catch(() => { asrPromise = null; });
  }
  const asr = await asrPromise;
  onProgress?.("Transcribiendo…");
  const buf = await decodeBlob(blob);
  // Whisper trabaja a 16 kHz mono
  const off = new OfflineAudioContext(1, Math.ceil(buf.duration * 16000), 16000);
  const src = off.createBufferSource(); src.buffer = buf; src.connect(off.destination); src.start();
  const mono = (await off.startRendering()).getChannelData(0);
  const out = await asr(mono, { return_timestamps: "word", language: "spanish", task: "transcribe", chunk_length_s: 30 });
  const words = (out.chunks || []).map((c) => ({ w: c.text.trim(), s: c.timestamp[0], e: c.timestamp[1] ?? c.timestamp[0] + 0.3 })).filter((w) => w.w);
  return { text: (out.text || "").trim(), words };
}

// Subtítulos con el texto del guion y los tiempos reales de Whisper.
export function alignScriptToWords(text, words) {
  const sw = String(text || "").replace(/\*/g, "").split(/\s+/).filter(Boolean);
  if (!sw.length || !words?.length) return words || [];
  if (sw.length === words.length) return words.map((x, i) => ({ ...x, w: sw[i].replace(/[.,;:]+$/, "") }));
  const s0 = words[0].s, e0 = words[words.length - 1].e;
  return estimateWords(text, e0 - s0).map((w) => ({ ...w, s: +(w.s + s0).toFixed(3), e: +(w.e + s0).toFixed(3) }));
}

const NUM = { 0: "cero", 1: "uno", 2: "dos", 3: "tres", 4: "cuatro", 5: "cinco", 6: "seis", 7: "siete", 8: "ocho", 9: "nueve", 10: "diez", 11: "once", 12: "doce", 15: "quince", 20: "veinte", 30: "treinta", 50: "cincuenta", 60: "sesenta", 90: "noventa", 100: "cien", 1000: "mil" };
// Comparación guion ↔ transcripción (control de calidad: cualquier palabra distinta se marca).
export function compareScript(script, heard) {
  const norm = (s) => String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/\b\d+\b/g, (n) => NUM[n] || n).replace(/[^a-z0-9ñ\s]/g, " ").split(/\s+/).filter(Boolean);
  const a = norm(script), b = norm(heard);
  const setB = new Set(b);
  const heardDigits = /\d/.test(String(heard));
  // números escritos en letra («doscientas») que Whisper transcribe en cifra («200»), y marcas con cifras («Factura7D»): no verificables palabra a palabra
  const NUMWORD = /^(cero|uno|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|trece|catorce|quince|dieci\w+|veint\w+|treinta|cuarenta|cincuenta|sesenta|setenta|ochenta|noventa|cien|ciento|\w+cient[oa]s|quinient[oa]s|mil|millon\w*)$/;
  const missing = a.filter((w) => !setB.has(w) && !(heardDigits && NUMWORD.test(w)) && !(/\d/.test(w) && /[a-z]/.test(w)));
  return { ok: missing.length === 0, missing, score: a.length ? Math.round(((a.length - missing.length) / a.length) * 100) : 100 };
}

export async function blobDuration(blob) {
  const b = await decodeBlob(blob);
  return b.duration;
}

export function base64ToBlob(b64, type) {
  const bin = atob(b64);
  const arr = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
  return new Blob([arr], { type });
}

// ElevenLabs devuelve tiempos por carácter: los agrupamos en palabras.
export function charsToWords(al) {
  if (!al?.characters) return [];
  const words = [];
  let cur = null;
  al.characters.forEach((ch, i) => {
    if (/\s/.test(ch)) { if (cur) { words.push(cur); cur = null; } return; }
    if (!cur) cur = { w: "", s: al.character_start_times_seconds[i], e: al.character_end_times_seconds[i] };
    cur.w += ch;
    cur.e = al.character_end_times_seconds[i];
  });
  if (cur) words.push(cur);
  return words.map((w) => ({ ...w, w: w.w.replace(/[.,;:]+$/, "") }));
}

export class Recorder {
  async start() {
    this.stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true } });
    this.chunks = [];
    this.rec = new MediaRecorder(this.stream);
    this.rec.ondataavailable = (e) => e.data.size && this.chunks.push(e.data);
    this.rec.start();
  }
  stop() {
    return new Promise((resolve) => {
      this.rec.onstop = () => {
        this.stream.getTracks().forEach((t) => t.stop());
        resolve(new Blob(this.chunks, { type: this.rec.mimeType || "audio/webm" }));
      };
      this.rec.stop();
    });
  }
}
