// A/B de retención (25/12/2026, equipo/ab_retencion_2026-12-25.md): en la variante B se recorta a `ab_hueco_s` el silencio entre la primera
// réplica y la segunda. Se hace aquí y no en gen_episodios.py porque el silencio real (cola del audio + margen + `pad`) solo se conoce con la voz ya
// generada. Las escenas siguientes, subtítulos y efectos se desplazan solos (engine.js timeline). La variante A no se toca.
import { execFileSync } from "node:child_process";

const R = (x) => Math.round(x * 1000) / 1000;

// Primer y último instante audible (ventanas de 10 ms por encima de -40 dBFS) de un archivo de audio.
export function tramoAudible(fichero) {
  const sr = 16000, v = 160;
  const pcm = execFileSync("ffmpeg", ["-v", "error", "-i", fichero, "-f", "s16le", "-ac", "1", "-ar", String(sr), "-"], { maxBuffer: 1 << 28 });
  let ini = null, fin = null;
  for (let i = 0; i * 2 < pcm.length; i += v) {
    let e = 0, n = 0;
    for (let k = i; k < i + v && k * 2 + 1 < pcm.length; k++, n++) e += pcm.readInt16LE(k * 2) ** 2;
    if (n && Math.sqrt(e / n) > 327) { ini ??= i / sr; fin = (i + n) / sr; }
  }
  return ini === null ? null : { ini, fin };
}

// Devuelve {ab_pausa, ab_hueco_s} para post.json. ab_pausa null = el episodio queda fuera de la prueba (no se pudo aplicar o medir).
export function aplicarPausa(spec, tramoDe) {
  const variante = spec.ab_pausa === "A" || spec.ab_pausa === "B" ? spec.ab_pausa : null;
  const fuera = { ab_pausa: null, ab_hueco_s: null };
  const [a, b] = spec.scenes || [];
  if (!variante || !a?.voice?.url || !b?.voice?.url) return fuera;
  const ta = tramoDe(a), tb = tramoDe(b);
  if (!ta || !tb) return fuera;
  const offA = a.voice.offset ?? 0.25, offB = b.voice.offset ?? 0.25;
  const durA = Math.max(Number(a.duration) || 3, offA + (a.voice.duration || 0) + (a.voice.tail ?? 0.35));
  const antes = durA - offA - ta.fin + offB + tb.ini;
  if (variante === "A") return { ab_pausa: "A", ab_hueco_s: R(antes) };
  if (a.hold || (a.texts || []).some((t) => t.sfx === "risas")) return fuera;   // la risa necesita su sitio
  const hueco = Number(spec.ab_hueco_s) || 0.2;
  const off = Math.max(0, Math.min(offB, hueco - tb.ini));
  const cola = Math.max(0, hueco - off - tb.ini);
  const d = R(offA + ta.fin + cola);
  if (d >= durA) return fuera;
  a.duration = d;
  a.voice = { ...a.voice, duration: R(ta.fin), tail: R(cola), ...(a.voice.words ? { words: a.voice.words.map((w) => ({ ...w, s: Math.min(w.s, R(ta.fin)), e: Math.min(w.e, R(ta.fin)) })) } : {}) };
  b.voice = { ...b.voice, offset: R(off) };
  for (const t of a.texts || []) if (Number(t.start) > d - 0.5) t.start = R(Math.max(0, d - 0.5));
  if (a.cabra) { a.cabra.dur = Math.min(a.cabra.dur, d); a.cabra.t0 = R(Math.max(0, Math.min(a.cabra.t0, d - a.cabra.dur))); }
  for (const c of a.characters || []) if (c.anim && c.anim.t1 > d) c.anim = { ...c.anim, t0: Math.min(c.anim.t0, d), t1: d };
  return { ab_pausa: "B", ab_hueco_s: R(cola + off + tb.ini) };
}
