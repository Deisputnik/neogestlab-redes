#!/usr/bin/env node
/* global process, Buffer, window, document */
// Un fotograma por gesto de equipo/control/gestos.json, para comprobarlos a ojo. Uso: node scripts/muestras_gestos.mjs <carpeta>
import { writeFileSync, mkdirSync, readFileSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import * as esbuild from "esbuild";
import { chromium } from "playwright-core";

const APP = fileURLToPath(new URL("..", import.meta.url));
const SALIDA = process.argv[2] || "/tmp/gestos";
const GESTOS = Object.keys(JSON.parse(readFileSync(new URL("../../../equipo/control/gestos.json", import.meta.url), "utf8")).gestos);
const CHROME = process.env.CHROME_PATH || ["/usr/bin/google-chrome", "/usr/bin/chromium"].find(existsSync);
const r = await esbuild.build({ stdin: { contents: `import * as C from "./characters.js"; window.C=C;`, resolveDir: `${APP}src/studio` }, bundle: true, write: false, format: "iife", platform: "browser", logLevel: "error" });
const browser = await chromium.launch({ executablePath: CHROME, args: ["--no-sandbox"] });
const page = await browser.newPage();
page.on("pageerror", (e) => console.error("Error en página:", e.message));
await page.setContent("<canvas id=c></canvas>");
await page.addScriptTag({ content: r.outputFiles[0].text });
await page.evaluate(() => window.C.configurarDibujo("pulido"));
mkdirSync(SALIDA, { recursive: true });
for (const g of GESTOS) {
  const url = await page.evaluate((que) => {
    const cv = document.getElementById("c"); cv.width = 1400; cv.height = 900;
    const x = cv.getContext("2d");
    x.fillStyle = "#f4efe6"; x.fillRect(0, 0, 1400, 900);
    x.fillStyle = "#161824"; x.font = "800 40px sans-serif"; x.fillText(que, 30, 55);
    ["jambo", "padre", "rosa"].forEach((who, i) => window.C.drawCharacter(x, who, { t: 0.8, seed: i + 1, expr: "neutral", mira: 1, x: 220 + i * 440, y: 870, h: 760, ...(que === "telefono" ? { telefono: true } : { gestos: [que] }) }));
    return cv.toDataURL("image/png");
  }, g);
  writeFileSync(`${SALIDA}/${g}.png`, Buffer.from(url.split(",")[1], "base64"));
}
await browser.close();
console.log(GESTOS.length, "muestras en", SALIDA);
