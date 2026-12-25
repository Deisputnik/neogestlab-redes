// node --test render/estudio/test · A/B del hueco tras la primera frase (25/12/2026). Sin red ni ffmpeg: el tramo audible se simula.
import test from "node:test";
import assert from "node:assert/strict";
import { aplicarPausa } from "../scripts/ab_pausa.mjs";
import { readFileSync } from "node:fs";

// engine.js no se importa en Node (imports sin extensión, de Vite): se evalúa su bloque de tiempos real
const motor = readFileSync(new URL("../src/studio/engine.js", import.meta.url), "utf8");
const bloque = motor.slice(motor.indexOf("export function sceneDuration"), motor.indexOf("export function totalDuration")).replaceAll("export ", "");
const timeline = new Function(`${bloque}; return timeline;`)();

// Como deja eleven_neo.mjs una escena con durationAuto: duration = offset + voice.duration + pad
const escena = (dur, extra = {}) => ({ duration: 0.05 + dur + 0.35, pad: 0.35, texts: [], voice: { url: "x", offset: 0.05, tail: 0.12, duration: dur, words: [{ w: "a", s: 0, e: dur - 0.15 }] }, ...extra });
const spec = (v) => ({ ...(v ? { ab_pausa: v, ab_hueco_s: 0.2 } : {}), scenes: [escena(3), escena(2), escena(2.5, { texts: [{ sfx: "impacto", start: 0.4 }] })] });
const tramos = (s) => ({ ini: 0.03, fin: s.voice.duration - 0.3 });
const inicios = (s) => timeline(s).map((x) => x.start);
const hueco = (s) => { const [a, b] = timeline(s); return b.start + b.scene.voice.offset + 0.03 - (a.scene.voice.offset + 2.7); };

test("A: los mismos tiempos que sin prueba, campo a campo", () => {
  const s = spec("A"), ref = spec();
  const r = aplicarPausa(s, tramos);
  assert.deepEqual(s.scenes, ref.scenes);
  assert.deepEqual(inicios(s), inicios(ref));
  assert.equal(r.ab_pausa, "A");
  assert.ok(Math.abs(r.ab_hueco_s - hueco(ref)) < 0.002);
});

test("B: hueco de 0,2 s y lo posterior se desplaza lo mismo", () => {
  const s = spec("B"), ref = spec("A");
  const r = aplicarPausa(s, tramos);
  assert.equal(r.ab_pausa, "B");
  assert.ok(Math.abs(hueco(s) - 0.2) < 0.01, `hueco ${hueco(s)}`);
  assert.ok(Math.abs(r.ab_hueco_s - 0.2) < 0.01);
  const delta = hueco(ref) - hueco(s) - (ref.scenes[1].voice.offset - s.scenes[1].voice.offset);
  assert.ok(delta > 0.4);
  for (const i of [1, 2]) assert.ok(Math.abs(inicios(ref)[i] - inicios(s)[i] - delta) < 0.002);
  assert.deepEqual(s.scenes[2], ref.scenes[2]);   // relativo a su escena: subtítulos y efectos viajan con ella
});

test("B no se aplica (y no se cuenta) con risa en la primera escena o sin voz en la segunda", () => {
  const risa = spec("B"); risa.scenes[0].texts.push({ sfx: "risas", start: 3 });
  const muda = spec("B"); delete muda.scenes[1].voice;
  for (const s of [risa, muda]) {
    const d = s.scenes[0].duration;
    assert.equal(aplicarPausa(s, tramos).ab_pausa, null);
    assert.equal(s.scenes[0].duration, d);
  }
});
