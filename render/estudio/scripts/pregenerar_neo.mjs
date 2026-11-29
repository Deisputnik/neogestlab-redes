#!/usr/bin/env node
// Pre-genera las frases de Neo (ElevenLabs Johnny) de uno o varios specs en la caché, con la MISMA lógica de gasto que render.mjs (eleven_neo.mjs).
// Uso: node pregenerar_neo.mjs <destino> <spec.json> [spec2.json ...]    (entorno: ELEVENLABS_API_KEY, ELEVEN_CACHE, ELEVEN_TIPO=episodios)
// Copia a <destino>/ las entradas de caché que usan esos specs (para pasarlas como artefacto a los renders en paralelo).
// Salida: 0 todo listo · 3 presupuesto agotado · 4 error de ElevenLabs · 6 sin clave. Escribe ELEVEN_MOTIVO=<texto>.
import { readFileSync, mkdirSync, copyFileSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { neoEleven } from "./eleven_neo.mjs";

const [destino, ...specs] = process.argv.slice(2);
if (!destino || !specs.length) { console.error("Uso: node pregenerar_neo.mjs <destino> <spec.json>..."); process.exit(1); }
const EL = process.env.ELEVENLABS_API_KEY;
const motivo = (m) => console.log(`ELEVEN_MOTIVO=${m}`);
if (!EL) { motivo("sin ELEVENLABS_API_KEY"); process.exit(6); }
const CACHE = process.env.ELEVEN_CACHE || "/tmp/neogest-render/eleven-cache";
const TIPO = process.env.ELEVEN_TIPO || "episodios";
mkdirSync(destino, { recursive: true });
let total = 0;
for (const sp of specs) {
  const spec = JSON.parse(readFileSync(sp, "utf8"));
  const r = await neoEleven(spec.scenes || [], { EL, TIPO, CACHE, modo: "pregenerar" });
  if (!r.ok) { motivo(r.motivo); console.error(`ElevenLabs: ${r.motivo}`); process.exit(r.code); }
  total += r.gastado;
  for (const k of r.claves) if (existsSync(`${CACHE}/${k}.json`)) copyFileSync(`${CACHE}/${k}.json`, `${destino}/${k}.json`);
}
console.log(`Neo pre-generado: ${total} caracteres nuevos en ${specs.length} spec(s).`);
