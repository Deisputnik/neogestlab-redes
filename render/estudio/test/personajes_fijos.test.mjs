// Los personajes son DEFINITIVOS (orden del dueño, 30/12/2026): «dibújalo lo mejor posible y ya los tenemos guardados para siempre».
// Esta prueba falla si cambia el dibujo de un personaje sin querer. Solo con orden expresa del dueño se regeneran las huellas:
//   ACTUALIZAR_PERSONAJES=1 node --test test/personajes_fijos.test.mjs   y después   node scripts/hojas_modelo.mjs
import { test } from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync, writeFileSync, existsSync } from "node:fs";
import * as C from "../src/studio/characters.js";

const FICHERO = new URL("./personajes_fijos.json", import.meta.url);
const huella = (t) => createHash("sha256").update(t.replace(/\r\n/g, "\n")).digest("hex").slice(0, 16);
const DEFINITIVOS = ["rosa", "felipe", "sindy", "jambo", "padre", "conchaqueton", "inspector", "novia", "ruskis", "anfeta", "ojopollo", "nino", "neo"];
const PIEZAS = ["drawMelenaAtras", "barbaPoblada", "pelosRevueltos", "accAtras", "accTorso", "accDelante", "accCapuchaAtras", "accCabeza"];

const actual = {
  "dibujo2.js": huella(readFileSync(new URL("../src/studio/dibujo2.js", import.meta.url), "utf8")),
  // 31/12/2026: Neo pasa al acabado pulido por orden del dueño («dibujado en el nuevo formato»); el resto de personajes no cambia
  // 31/12/2026: dibujo pulido (B), elegido por el dueño («La B me gusta más, es muy profesional»)
  // 31/12/2026 (noche): se añaden los gestos y objetos del guion (equipo/control/gestos.json). Sin gestos, los 13 personajes salen idénticos (65 dibujos comparados).
  // 02/01/2027: Matías (orden del dueño: «utiliza a Felipe, ya está dibujado, solo es retocar»): extras solo para él. Los 13 salen idénticos (78 dibujos comparados).
  "dibujo3.js": huella(readFileSync(new URL("../src/studio/dibujo3.js", import.meta.url), "utf8")),
  ...Object.fromEntries(PIEZAS.map((n) => [`pieza:${n}`, huella(C[n].toString())])),
  ...Object.fromEntries(DEFINITIVOS.map((n) => [`personaje:${n}`, huella(JSON.stringify(C.CHARACTERS[n] ?? null))])),
};

// Definitivo desde el 31/12/2026: dibujo pulido «B» (dibujo3.js + dibujo2.js, del que toma piezas); hojas en equipo/personajes/hojas/.
test("el dibujo definitivo de los personajes no ha cambiado", () => {
  if (process.env.ACTUALIZAR_PERSONAJES === "1") writeFileSync(FICHERO, `${JSON.stringify(actual, null, 2)}\n`);
  const fijo = JSON.parse(readFileSync(FICHERO, "utf8"));
  const cambiados = Object.keys({ ...fijo, ...actual }).filter((k) => fijo[k] !== actual[k]);
  assert.deepEqual(cambiados, [], `PERSONAJES DEFINITIVOS modificados: ${cambiados.join(", ")}. No se redibujan sin orden del dueño (equipo/serie_jambo.md). Si la hay, lee la cabecera de esta prueba.`);
});

test("cada personaje definitivo tiene su hoja de modelo guardada", () => {
  for (const n of DEFINITIVOS) assert.ok(existsSync(new URL(`../../../equipo/personajes/hojas/${n}.png`, import.meta.url)), `falta la hoja de ${n}`);
});
