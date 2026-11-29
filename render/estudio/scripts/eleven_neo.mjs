// Voz de Neo (ElevenLabs) para los specs del estudio: caché por hash voz+ajustes+texto, presupuesto mensual y contador (render/eleven_gasto.mjs).
// Lo comparten render.mjs (render de un spec) y pregenerar_neo.mjs (job «voces» de render_episodios.yml, 29/11/2026): UNA sola lógica de gasto.
// neoEleven(scenes, {EL, TIPO, CACHE, ASSETS, PORT, modo}) -> {ok:true, gastado, claves} | {ok:false, code, motivo}
//   modo «render»     : genera lo que falte (paga), escribe los mp3 en ASSETS y completa s.voice (url, duración, palabras). Comportamiento de siempre.
//   modo «pregenerar» : genera lo que falte y lo deja en CACHE; no toca los scenes ni ASSETS (para que luego lo use un render).
//   modo «solocache»  : NUNCA paga: si falta una frase en CACHE devuelve code 4 (el render en paralelo no gasta ElevenLabs ni toca el contador).
// code: 3 presupuesto agotado, 4 error de ElevenLabs (o frase sin pre-generar en solocache). El contador solo lo toca el modo que paga.
import { existsSync, readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { createHash } from "node:crypto";

export async function neoEleven(scenes, { EL, TIPO = "episodios", CACHE, ASSETS, PORT, modo = "render" }) {
  const { disponible, sumar, tope: topeDe } = await import("../../eleven_gasto.mjs");
  const pendEL = scenes.filter((s) => s.voice?.provider === "elevenlabs" && !s.voice.url && s.voice.text);
  if (!pendEL.length) return { ok: true, gastado: 0, claves: [] };
  const estadoEL = modo === "solocache" ? null : await disponible(TIPO, EL);
  mkdirSync(CACHE, { recursive: true });
  const vr = await fetch("https://api.elevenlabs.io/v1/voices", { headers: { "xi-api-key": EL } }).then((r) => r.json());   // lista de voces: gratis
  const byName = Object.fromEntries((vr.voices || []).map((v) => [v.name.split(" ")[0].toLowerCase(), v.voice_id]));
  const idDe = (v) => byName[String(v.voiceId || "liam").toLowerCase()] || v.voiceId;
  const ajustes = (v) => ({ text: v.text.replace(/\*/g, ""), model: v.model || "eleven_multilingual_v2", stability: v.stability ?? 0.4, style: v.style ?? 0.35, speed: v.speed ?? 1 });
  const clave = (v) => createHash("sha1").update(JSON.stringify([idDe(v), ajustes(v)])).digest("hex");
  const nuevos = pendEL.filter((s) => !existsSync(`${CACHE}/${clave(s.voice)}.json`));
  if (modo === "solocache" && nuevos.length) return { ok: false, code: 4, motivo: `faltan ${nuevos.length} frases de Neo sin pre-generar en la caché (el render en paralelo no paga ElevenLabs)` };
  const chars = nuevos.reduce((n, s) => n + ajustes(s.voice).text.length, 0);
  if (estadoEL && chars > estadoEL.disponible) {
    return { ok: false, code: 3, motivo: `presupuesto de ElevenLabs agotado (${TIPO}: faltan ${chars} caracteres, quedan ${estadoEL.disponible}; gastado ${estadoEL.gastado}/${estadoEL.tope} este mes${estadoEL.saldo ? `, saldo real ${estadoEL.saldo.limite - estadoEL.saldo.usados}` : ""})` };
  }
  let gastado = 0;
  const claves = [];
  for (const [i, s] of scenes.entries()) {
    const v = s.voice;
    if (v?.provider !== "elevenlabs" || v.url || !v.text) continue;
    const id = idDe(v), a = ajustes(v), fc = `${CACHE}/${clave(v)}.json`;
    claves.push(clave(v));
    let j;
    if (existsSync(fc)) j = JSON.parse(readFileSync(fc, "utf8"));
    else {
      process.stdout.write(`ElevenLabs escena ${i + 1}…\n`);
      const r = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${id}/with-timestamps?output_format=mp3_44100_128`, {
        method: "POST",
        headers: { "xi-api-key": EL, "Content-Type": "application/json" },
        body: JSON.stringify({ text: a.text, model_id: a.model, voice_settings: { stability: a.stability, similarity_boost: 0.8, style: a.style, use_speaker_boost: true, speed: a.speed } }),
      });
      if (!r.ok) { const t = (await r.text()).slice(0, 200); console.error(`ElevenLabs ${r.status}: ${t}`); return { ok: false, code: 4, motivo: `ElevenLabs ${r.status}` }; }
      const jr = await r.json();
      j = { audio_base64: jr.audio_base64, alignment: jr.alignment };
      writeFileSync(fc, JSON.stringify(j));
      gastado += a.text.length; sumar(TIPO, a.text.length);   // se apunta nada más pagar, aunque el render falle después
    }
    if (modo === "pregenerar") continue;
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
  console.log(`ElevenLabs: ${gastado} caracteres gastados en este render${estadoEL ? ` (${TIPO}: ${estadoEL.gastado} antes en el mes, tope ${topeDe(TIPO)})` : ""}.`);
  return { ok: true, gastado, claves };
}
