// node --test render/estudio/test · subtítulos del reparto de ElevenLabs (04/12/2026): el TTS del Pintas lleva ceceo, los subtítulos muestran el guion. Sin red.
import test from "node:test";
import assert from "node:assert/strict";
import { palabrasConDisplay } from "../scripts/eleven_neo.mjs";

const al = (ws) => ws.map((w, i) => ({ w, s: i * 0.3, e: i * 0.3 + 0.25 }));

test("palabrasConDisplay: con las mismas palabras se muestra el guion y se conservan los tiempos", () => {
  const r = palabrasConDisplay(al(["Vendo", "balizaz", "colegaa"]), "Vendo balizas colega");
  assert.deepEqual(r.map((x) => x.w), ["Vendo", "balizas", "colega"]);
  assert.equal(r[1].s, 0.3);
});
test("palabrasConDisplay: sin display (Neo) o con otro número de palabras no toca la alineación", () => {
  const a = al(["Hola", "mundo"]);
  assert.deepEqual(palabrasConDisplay(a, ""), a);
  assert.deepEqual(palabrasConDisplay(a, "Hola"), a);
});
