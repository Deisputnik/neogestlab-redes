#!/usr/bin/env node
/* global process, Buffer, console, window, document */
// Hojas de modelo de los personajes definitivos (orden del dueño, 30/12/2026): cuerpo entero de frente y tres cuartos, expresiones, manos y bocas.
// Uso (desde render/estudio, con `npm ci` hecho): node scripts/hojas_modelo.mjs [personaje…]   → equipo/personajes/hojas/<personaje>.png
// Desde el 31/12/2026 (orden del dueño) las definitivas son las del dibujo pulido «B» (dibujo3.js).
// DIBUJO=nuevo node scripts/hojas_modelo.mjs → las del dibujo anterior, en equipo/personajes/archivo_hojas_anterior/.
// Se generan SIEMPRE desde el código (characters.js + dibujo3.js), que es la única fuente. CHROME_PATH elige el navegador.
import { writeFileSync, existsSync, mkdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import * as esbuild from "esbuild";
import { chromium } from "playwright-core";

const APP = fileURLToPath(new URL("..", import.meta.url));
const PRO = process.env.DIBUJO !== "nuevo";
const SALIDA = fileURLToPath(new URL(`../../../equipo/personajes/${PRO ? "hojas" : "archivo_hojas_anterior"}/`, import.meta.url));
const TODOS = ["rosa", "felipe", "sindy", "jambo", "padre", "conchaqueton", "inspector", "novia", "ruskis", "anfeta", "ojopollo", "nino", "neo"];
const pedidos = process.argv.slice(2).length ? process.argv.slice(2) : TODOS;
const CHROME = process.env.CHROME_PATH || ["/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/usr/bin/chromium"].find(existsSync);
const r = await esbuild.build({ stdin: { contents: `import * as C from "./characters.js"; import * as D from "./dibujo2.js"; import {FORMAS} from "./animacion.js"; window.C=C; window.D=D; window.FORMAS=FORMAS;`, resolveDir: `${APP}src/studio` }, bundle: true, write: false, format: "iife", platform: "browser", logLevel: "error" });
const browser = await chromium.launch({ executablePath: CHROME, args: ["--no-sandbox"] });
const page = await browser.newPage();
page.on("pageerror", (e) => console.error("Error en página:", e.message));
await page.setContent("<canvas id=c></canvas>");
await page.addScriptTag({ content: r.outputFiles[0].text });
if (PRO) await page.evaluate(() => { window.C.configurarDibujo("pulido"); window.PRO = true; });
mkdirSync(SALIDA, { recursive: true });
for (const quien of pedidos) {
  const url = await page.evaluate((who) => {
    const C = window.C, D = window.D, c = C.CHARACTERS[who], humano = c.kind === "human";
    const extra = window.PRO && humano ? 260 : 0;
    const W = 1500, H = (who === "jambo" ? 2200 : 1800) + extra;
    const cv = document.getElementById("c"); cv.width = W; cv.height = H;
    const g = cv.getContext("2d");
    g.fillStyle = "#f4efe6"; g.fillRect(0, 0, W, H);
    const titulo = (t, x, y, px = 30) => { g.fillStyle = "#161824"; g.font = `800 ${px}px sans-serif`; g.textAlign = "left"; g.fillText(t, x, y); };
    titulo(`${C.NOMBRES_COMPLETOS[who] || who} · hoja de modelo definitiva`, 40, 60, 44);
    const base = { t: 0.05, seed: 1, expr: "neutral" };
    titulo("De frente", 40, 120); titulo(window.PRO && humano ? "Contándolo" : "Tres cuartos", 560, 120); if (humano) titulo("Al teléfono", 1080, 120);
    C.drawCharacter(g, who, { ...base, x: 250, y: 900, h: 790 });
    C.drawCharacter(g, who, { ...base, x: 750, y: 900, h: 790, ...(window.PRO && humano ? { expr: "feliz", habla: true, open: window.FORMAS.D.open, forma: window.FORMAS.D } : { giro: 1 }) });
    C.drawCharacter(g, who, { ...base, x: 1210, y: 900, h: 790, telefono: true, ondas: true });
    // primeros planos de la cabeza: se dibuja grande y se recorta
    const pro = window.PRO && humano, alto = pro ? 0.775 : humano ? 0.81 : 0.66, tam = (c.alto || 1);
    const cabeza = (x, y, w, h, o, etiqueta) => {
      const hh = w * (pro ? 2.7 : 3.5) / tam;
      g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.fillStyle = "#e7dfd1"; g.fillRect(x, y, w, h);
      C.drawCharacter(g, who, { ...base, ...o, x: x + w / 2, y: y + h * 0.5 + hh * alto * tam * (c.cabezon ? 1.02 : 1), h: hh });
      g.restore(); g.strokeStyle = "#161824"; g.lineWidth = 3; g.strokeRect(x, y, w, h);
      g.fillStyle = "#161824"; g.font = "700 22px sans-serif"; g.textAlign = "center"; g.fillText(etiqueta, x + w / 2, y + h + 26);
    };
    titulo("Expresiones", 40, 965);
    if (pro) ["neutral", "feliz", "enfadado", "sorprendido", "cansado", "chulo", "triste", "grita", "rie", "ironia", "susurra", "asco", "verguenza", "miedo"].forEach((e, i) => cabeza(40 + (i % 7) * 206, 985 + Math.floor(i / 7) * 145, 190, 112, i < 7 ? { expr: e } : { emo: e, habla: true }, e));
    else ["neutral", "feliz", "enfadado", "sorprendido", "cansado", "chulo", "triste"].forEach((e, i) => cabeza(40 + i * 206, 985, 190, 220, { expr: e }, e));
    titulo("Bocas al hablar", 40, 1290);
    [["X", "cerrada"], ["A", "P B M"], ["B", "S T K"], ["C", "E"], ["D", "A"], ["E", "O"], ["F", "U"], ["G", "F V"], ["H", "L"]].forEach(([v, n], i) => cabeza(40 + i * 160, 1310, 148, 185, { forma: window.FORMAS[v], open: window.FORMAS[v].open }, n));
    titulo(pro ? "El cuerpo acompaña la emoción" : humano ? "Manos" : "Manos (tres dedos articulados)", 40, 1580);
    if (pro) ["neutral", "feliz", "enfadado", "sorprendido", "chulo", "cansado"].forEach((e, i) => C.drawCharacter(g, who, { ...base, expr: e, x: 140 + i * 244, y: 2020, h: 380 }));
    else if (humano) ["reposo", "abierta", "senala", "puno", "agarra"].forEach((gesto, i) => {
      const x = 170 + i * 290;
      D.mano(g, 9, x, 1605, Math.PI / 2, gesto, -1, c.skin, 1.2, !!c.lashes);
      g.fillStyle = "#161824"; g.font = "700 22px sans-serif"; g.textAlign = "center"; g.fillText({ senala: "señala", puno: "puño" }[gesto] || gesto, x, 1785);
    });
    else D.brazoRobot(g, 4.4, c, { pose: { rest: { 1: { a: 0.2, f: 0.2 } }, gest: 0, tempo: 1 }, t: 0, talk: 0, energia: 0, seed: 1 }, 1, 200, 1615);
    if (who === "jambo") {
      titulo("El Nene se arregla poco a poco por Rosa (niveles 0 a 5 de la trama)", 40, 1840 + extra);
      for (let n = 0; n <= 5; n++) { C.configurarAspectoNene(n); C.drawCharacter(g, who, { ...base, x: 140 + n * 244, y: 2150 + extra, h: 300 }); }
      C.configurarAspectoNene(0);
    }
    return cv.toDataURL("image/png");
  }, quien);
  writeFileSync(`${SALIDA}${quien}.png`, Buffer.from(url.split(",")[1], "base64"));
  console.log("hoja:", quien);
}
await browser.close();
