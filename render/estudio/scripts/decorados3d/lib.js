// Biblioteca de los decorados 3D (se ejecuta en el navegador): texturas procedurales, materiales, piezas con volumen,
// atrezo (cuadros, plantas, lámparas con halo, cortinas, libros...) y luces. Estilo: dibujo animado 3D tipo Pixar (colores
// saturados y cálidos, bordes redondeados, sombras suaves, oclusión ambiental falsa), sin contorno negro.
// Convenciones: x a la derecha, y arriba, z hacia la cámara. Los objetos se colocan por la Y de su BASE.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";

export const W = 1080, H = 1920, K = 1.5;
export const BACK = -2.3, CAM_Z = 2.3, ALTO = 2.5, OJOS = 1.5;
export const INK = 0x161824;

// ---------- aleatorio determinista (los PNG salen idénticos en cada ejecución) ----------
export function rng(seed = 1) { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const hex = (n) => "#" + n.toString(16).padStart(6, "0");
const mixHex = (a, b, t) => { const ca = new THREE.Color(a), cb = new THREE.Color(b); return "#" + ca.lerp(cb, t).getHexString(); };
export const tono = (c, f) => { const k = new THREE.Color(c); const hsl = {}; k.getHSL(hsl); k.setHSL(hsl.h, hsl.s, Math.min(1, Math.max(0, hsl.l * f))); return "#" + k.getHexString(); };

// ---------- texturas ----------
export function ctex(w, h, dibuja, o = {}) {
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  dibuja(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = o.lineal ? THREE.NoColorSpace : THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = o.clamp ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping;
  t.repeat.set(o.rx ?? 1, o.ry ?? 1); t.anisotropy = 16; t.needsUpdate = true;
  return t;
}
const ruido = (g, w, h, a, seed = 5, tam = 2) => { const r = rng(seed); for (let i = 0; i < (w * h) / 40; i++) { g.fillStyle = r() > 0.5 ? `rgba(255,255,255,${a * r()})` : `rgba(0,0,0,${a * r()})`; g.fillRect(r() * w, r() * h, tam, tam); } };

// Tarima de madera: tablones a lo largo de z (hacia la cámara). La textura cubre 0,9 m x 1,8 m.
export function texTarima(base = "#c28d5c", seed = 3, ancho = 6) {
  return ctex(1024, 2048, (g, w, h) => {
    const r = rng(seed), pw = w / ancho;
    for (let i = 0; i < ancho; i++) {
      let y = -r() * 700;
      while (y < h) {
        const len = 700 + r() * 800, f = 0.9 + r() * 0.2, col = tono(base, f);
        const x0 = i * pw, y0 = Math.max(0, y), y1 = Math.min(h, y + len);
        const gr = g.createLinearGradient(x0, 0, x0 + pw, 0); gr.addColorStop(0, tono(base, f * 1.05)); gr.addColorStop(0.5, col); gr.addColorStop(1, tono(base, f * 0.93));
        g.fillStyle = gr; g.fillRect(x0, y0, pw, y1 - y0);
        for (let k = 0; k < 26; k++) { // veta
          g.strokeStyle = `rgba(${r() > 0.5 ? "70,35,10" : "255,225,170"},${0.05 + r() * 0.09})`; g.lineWidth = 1 + r() * 2.2; g.beginPath();
          const xx = x0 + 6 + r() * (pw - 12); g.moveTo(xx, y0);
          for (let yy = y0; yy < y1; yy += 90) g.lineTo(xx + Math.sin(yy * 0.01 + k) * 7 * r(), yy); g.stroke();
        }
        if (r() > 0.6) { const kx = x0 + pw * (0.3 + r() * 0.4), ky = y0 + (y1 - y0) * r(); for (let q = 4; q > 0; q--) { g.strokeStyle = `rgba(80,40,15,${0.12 + 0.05 * q})`; g.lineWidth = 2; g.beginPath(); g.ellipse(kx, ky, 6 + q * 6, 11 + q * 11, 0, 0, 7); g.stroke(); } }
        g.fillStyle = "rgba(40,18,6,0.55)"; g.fillRect(x0, y0, pw, 3.5); // junta de testa
        g.fillStyle = "rgba(255,235,200,0.25)"; g.fillRect(x0, y0 + 3.5, pw, 2.5);
        y += len;
      }
      g.fillStyle = "rgba(40,18,6,0.6)"; g.fillRect(i * pw, 0, 3.5, h); g.fillStyle = "rgba(255,235,200,0.22)"; g.fillRect(i * pw + 3.5, 0, 2.5, h);
    }
    ruido(g, w, h, 0.05, seed);
  });
}

// Baldosa hidráulica (típica de piso español): 4 colores, cenefa y rosetón. Cubre 1 baldosa.
export function texHidraulica(c1 = "#f4ead2", c2 = "#2f7f8f", c3 = "#d9694a", c4 = "#e8b64a", seed = 7) {
  return ctex(1024, 1024, (g, w, h) => {
    g.fillStyle = c1; g.fillRect(0, 0, w, h);
    g.fillStyle = c2; g.fillRect(40, 40, w - 80, 40); g.fillRect(40, h - 80, w - 80, 40); g.fillRect(40, 40, 40, h - 80); g.fillRect(w - 80, 40, 40, h - 80);
    g.fillStyle = c3; for (let i = 0; i < 6; i++) { const t = 150 + i * 144; for (const [x, y] of [[t, 60], [t, h - 60], [60, t], [w - 60, t]]) { g.beginPath(); g.arc(x, y, 13, 0, 7); g.fill(); } }
    g.save(); g.translate(w / 2, h / 2);
    for (let i = 0; i < 8; i++) { g.rotate(Math.PI / 4); g.fillStyle = i % 2 ? c3 : c2; g.beginPath(); g.ellipse(0, -230, 70, 175, 0, 0, 7); g.fill(); g.fillStyle = c1; g.beginPath(); g.ellipse(0, -255, 27, 75, 0, 0, 7); g.fill(); }
    g.fillStyle = c4; g.beginPath(); g.arc(0, 0, 105, 0, 7); g.fill(); g.fillStyle = c2; g.beginPath(); g.arc(0, 0, 52, 0, 7); g.fill(); g.restore();
    g.fillStyle = c4; for (const [x, y] of [[190, 190], [w - 190, 190], [190, h - 190], [w - 190, h - 190]]) { g.save(); g.translate(x, y); g.rotate(Math.PI / 4); g.fillRect(-45, -45, 90, 90); g.fillStyle = c3; g.fillRect(-20, -20, 40, 40); g.fillStyle = c4; g.restore(); }
    g.strokeStyle = "rgba(60,40,20,0.35)"; g.lineWidth = 8; g.strokeRect(0, 0, w, h);
    ruido(g, w, h, 0.07, seed);
  });
}

// Baldosas lisas con junta y matices (damero opcional). Cubre 2x2 baldosas.
export function texBaldosa(c1 = "#f3e8cc", c2 = "#c4573a", seed = 9, damero = true) {
  return ctex(1024, 1024, (g, w, h) => {
    const r = rng(seed), n = 2, s = w / n;
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
      const c = damero ? ((i + j) % 2 ? c2 : c1) : c1, f = 0.95 + r() * 0.1;
      const gr = g.createLinearGradient(i * s, j * s, (i + 1) * s, (j + 1) * s); gr.addColorStop(0, tono(c, f * 1.06)); gr.addColorStop(1, tono(c, f * 0.94));
      g.fillStyle = gr; g.fillRect(i * s, j * s, s, s);
      g.fillStyle = "rgba(255,255,255,0.16)"; g.fillRect(i * s + 8, j * s + 8, s - 16, 14); g.fillRect(i * s + 8, j * s + 8, 14, s - 16);
      g.fillStyle = "rgba(0,0,0,0.10)"; g.fillRect(i * s + 8, (j + 1) * s - 22, s - 16, 14); g.fillRect((i + 1) * s - 22, j * s + 8, 14, s - 16);
    }
    g.fillStyle = "rgba(60,50,40,0.5)"; for (let i = 0; i <= n; i++) { g.fillRect(i * s - 4, 0, 8, h); g.fillRect(0, i * s - 4, w, 8); }
    ruido(g, w, h, 0.06, seed);
  });
}

// Azulejo de pared (4x4 baldosas biseladas con brillo). Cubre 0,6 m.
export function texAzulejo(c1 = "#9fd0d4", junta = "#e8f3f3", seed = 4, dec = null) {
  return ctex(1024, 1024, (g, w, h) => {
    const r = rng(seed), n = 4, s = w / n;
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
      const f = 0.96 + r() * 0.08;
      const gr = g.createLinearGradient(i * s, j * s, (i + 1) * s, (j + 1) * s); gr.addColorStop(0, tono(c1, f * 1.12)); gr.addColorStop(0.55, tono(c1, f)); gr.addColorStop(1, tono(c1, f * 0.9));
      g.fillStyle = gr; g.fillRect(i * s, j * s, s, s);
      g.fillStyle = "rgba(255,255,255,0.55)"; g.beginPath(); g.ellipse(i * s + s * 0.3, j * s + s * 0.27, s * 0.17, s * 0.07, -0.5, 0, 7); g.fill();
      g.fillStyle = "rgba(255,255,255,0.18)"; g.fillRect(i * s + 6, j * s + 6, s - 12, 9); g.fillRect(i * s + 6, j * s + 6, 9, s - 12);
      g.fillStyle = "rgba(0,0,0,0.12)"; g.fillRect(i * s + 6, (j + 1) * s - 15, s - 12, 9);
      if (dec && (i + j * 2) % 5 === 0) { g.fillStyle = dec; g.beginPath(); g.arc(i * s + s / 2, j * s + s / 2, s * 0.2, 0, 7); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.arc(i * s + s / 2, j * s + s / 2, s * 0.08, 0, 7); g.fill(); }
    }
    g.fillStyle = junta; for (let i = 0; i <= n; i++) { g.fillRect(i * s - 3, 0, 6, h); g.fillRect(0, i * s - 3, w, 6); }
  });
}

// Papel pintado. tipo: rayas | flor | rombo | liso. Cubre 0,5 m.
export function texPapel(c1, c2, tipo = "rayas", seed = 2) {
  return ctex(1024, 1024, (g, w, h) => {
    const r = rng(seed);
    g.fillStyle = c1; g.fillRect(0, 0, w, h);
    if (tipo === "rayas") { for (let x = 0; x < w; x += 256) { g.fillStyle = c2; g.fillRect(x + 64, 0, 128, h); g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(x + 56, 0, 6, h); g.fillRect(x + 194, 0, 6, h); } for (let y = 64; y < h; y += 256) for (let x = 0; x < w; x += 256) { g.fillStyle = "rgba(255,255,255,0.45)"; g.beginPath(); g.arc(x + 128, y + 64, 11, 0, 7); g.fill(); } }
    if (tipo === "flor") { for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) { const cx = i * 256 + (j % 2 ? 128 : 0) + 64, cy = j * 256 + 128; g.fillStyle = c2; for (let p = 0; p < 5; p++) { const a = (p / 5) * 6.283; g.beginPath(); g.arc(cx + Math.cos(a) * 20, cy + Math.sin(a) * 20, 15, 0, 7); g.fill(); } g.fillStyle = "#fff6d0"; g.beginPath(); g.arc(cx, cy, 11, 0, 7); g.fill(); g.fillStyle = "rgba(255,255,255,0.35)"; g.beginPath(); g.ellipse(cx + 70, cy + 40, 22, 9, 0.7, 0, 7); g.fill(); } }
    if (tipo === "rombo") { g.strokeStyle = c2; g.lineWidth = 8; for (let j = -1; j < 5; j++) for (let i = -1; i < 5; i++) { const cx = i * 256 + (j % 2 ? 128 : 0), cy = j * 256; g.beginPath(); g.moveTo(cx, cy - 120); g.lineTo(cx + 90, cy); g.lineTo(cx, cy + 120); g.lineTo(cx - 90, cy); g.closePath(); g.stroke(); g.fillStyle = c2; g.beginPath(); g.arc(cx, cy, 14, 0, 7); g.fill(); } }
    if (tipo === "damasco") { for (let j = 0; j < 2; j++) for (let i = 0; i < 2; i++) { const cx = i * 512 + 256 + (j % 2 ? 0 : 0), cy = j * 512 + 256; g.fillStyle = c2; g.beginPath(); g.moveTo(cx, cy - 190); g.bezierCurveTo(cx + 150, cy - 90, cx + 130, cy + 90, cx, cy + 190); g.bezierCurveTo(cx - 130, cy + 90, cx - 150, cy - 90, cx, cy - 190); g.fill(); g.fillStyle = c1; g.beginPath(); g.ellipse(cx, cy, 36, 76, 0, 0, 7); g.fill(); g.fillStyle = c2; g.beginPath(); g.arc(cx, cy, 20, 0, 7); g.fill(); } }
    ruido(g, w, h, 0.045, seed);
  });
}

// Tela (sofás, cortinas, cojines): fibra sutil para el relieve.
export const texTela = (seed = 6) => ctex(256, 256, (g, w, h) => { g.fillStyle = "#808080"; g.fillRect(0, 0, w, h); const r = rng(seed); for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(${r() > 0.5 ? 255 : 0},${r() > 0.5 ? 255 : 0},${r() > 0.5 ? 255 : 0},0.10)`; g.fillRect(r() * w, r() * h, 3, 1); g.fillRect(r() * w, r() * h, 1, 3); } }, { lineal: true });

// Alfombra con cenefa (la imagen cubre toda la pieza).
export function texAlfombra(fondo, c2, c3, c4 = "#f3e8cc", ancho = 1024, alto = 1536, flecos = true) {
  return ctex(ancho, alto, (g, w, h) => {
    const fl = flecos ? 40 : 0;
    g.fillStyle = fondo; g.fillRect(0, 0, w, h);
    g.fillStyle = c2; g.fillRect(28, fl + 28, w - 56, h - 2 * fl - 56); g.fillStyle = fondo; g.fillRect(52, fl + 52, w - 104, h - 2 * fl - 104);
    g.strokeStyle = c4; g.lineWidth = 8; g.strokeRect(82, fl + 82, w - 164, h - 2 * fl - 164);
    for (let x = 130; x < w - 100; x += 74) for (const y of [fl + 120, h - fl - 120]) { g.fillStyle = c3; g.beginPath(); g.moveTo(x, y - 20); g.lineTo(x + 20, y); g.lineTo(x, y + 20); g.lineTo(x - 20, y); g.fill(); }
    g.save(); g.translate(w / 2, h / 2); const rr = Math.min(w, h) * 0.3;
    for (let i = 0; i < 12; i++) { g.rotate(Math.PI / 6); g.fillStyle = i % 2 ? c3 : c4; g.beginPath(); g.ellipse(0, -rr, rr * 0.18, rr * 0.5, 0, 0, 7); g.fill(); }
    g.fillStyle = c2; g.beginPath(); g.arc(0, 0, rr * 0.45, 0, 7); g.fill(); g.fillStyle = c4; g.beginPath(); g.arc(0, 0, rr * 0.28, 0, 7); g.fill(); g.fillStyle = c3; g.beginPath(); g.arc(0, 0, rr * 0.13, 0, 7); g.fill(); g.restore();
    ruido(g, w, h, 0.09, 3, 3);
    if (flecos) { g.fillStyle = "#efe2c4"; g.fillRect(0, 0, w, fl); g.fillRect(0, h - fl, w, fl); g.strokeStyle = "rgba(120,95,60,0.7)"; g.lineWidth = 3; for (let x = 6; x < w; x += 14) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, fl); g.moveTo(x, h - fl); g.lineTo(x, h); g.stroke(); } }
  }, { clamp: true });
}

// Cielo de la ventana: día (sol, nubes con volumen, tres capas de edificios, árboles) o noche (luna con halo, estrellas, ventanas encendidas).
export function texCielo(modo, seed = 11) {
  return ctex(1024, 1024, (g, w, h) => {
    const r = rng(seed), dia = modo === "dia";
    const gr = g.createLinearGradient(0, 0, 0, h);
    if (dia) { gr.addColorStop(0, "#4aa8ee"); gr.addColorStop(0.55, "#9fd7fb"); gr.addColorStop(1, "#fff1cf"); } else { gr.addColorStop(0, "#0a1236"); gr.addColorStop(0.5, "#27337a"); gr.addColorStop(0.85, "#8a4a7a"); gr.addColorStop(1, "#f09a6a"); }
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    if (dia) {
      const sol = g.createRadialGradient(780, 150, 0, 780, 150, 380); sol.addColorStop(0, "rgba(255,248,200,1)"); sol.addColorStop(0.12, "rgba(255,244,190,0.95)"); sol.addColorStop(0.13, "rgba(255,240,180,0.55)"); sol.addColorStop(1, "rgba(255,240,180,0)"); g.fillStyle = sol; g.fillRect(0, 0, w, h);
      for (const [x, y, s] of [[200, 190, 1.1], [520, 300, 0.8], [820, 360, 1.0], [90, 420, 0.7]]) { // nubes
        for (let k = 0; k < 7; k++) { const cx = x + (k - 3) * 38 * s, cy = y + Math.sin(k * 1.7) * 14 * s, rad = (46 - Math.abs(k - 3) * 6) * s; const cg = g.createRadialGradient(cx - 10, cy - 14, 4, cx, cy, rad); cg.addColorStop(0, "#fff"); cg.addColorStop(0.7, "#f4f9ff"); cg.addColorStop(1, "#cfe2f4"); g.fillStyle = cg; g.beginPath(); g.arc(cx, cy, rad, 0, 7); g.fill(); }
        g.fillStyle = "#fff"; g.fillRect(x - 130 * s, y + 26 * s, 260 * s, 10 * s);
      }
    } else {
      for (let i = 0; i < 90; i++) { const a = 0.4 + r() * 0.6, s = r() > 0.9 ? 3 : 1.6; g.fillStyle = `rgba(255,255,240,${a})`; g.fillRect(r() * w, r() * h * 0.6, s, s); }
      const lu = g.createRadialGradient(760, 190, 0, 760, 190, 260); lu.addColorStop(0, "rgba(255,248,215,0.9)"); lu.addColorStop(0.18, "rgba(255,244,205,0.5)"); lu.addColorStop(1, "rgba(180,200,255,0)"); g.fillStyle = lu; g.fillRect(0, 0, w, h);
      g.fillStyle = "#fbf5d8"; g.beginPath(); g.arc(760, 190, 62, 0, 7); g.fill(); g.fillStyle = "rgba(210,200,160,0.55)"; for (const [x, y, rr] of [[742, 176, 13], [782, 208, 10], [770, 168, 7]]) { g.beginPath(); g.arc(x, y, rr, 0, 7); g.fill(); }
    }
    // capas de ciudad: lejana (azulada), media y cercana con ventanas, balcones y azoteas
    const capas = dia ? [["#a9c3dc", 0.52, 70, 0.0], ["#d7a78a", 0.62, 100, 0.0], ["#c98a6e", 0.76, 140, 1.0]] : [["#241f55", 0.52, 70, 0.0], ["#1a1a46", 0.64, 100, 0.0], ["#12123a", 0.78, 140, 1.0]];
    capas.forEach(([col, yb, bw, vent], li) => {
      let x = -20 + r() * 40;
      while (x < w) {
        const bwid = bw * (0.7 + r() * 0.7), bh = h * (1 - yb) * (0.45 + r() * 0.85), by = h - bh * (0.85 + li * 0.12) - li * 0.0 - (li === 2 ? 0 : 0);
        const top = by; g.fillStyle = col; g.fillRect(x, top, bwid, h - top);
        if (li < 2 && r() > 0.5) { g.fillRect(x + bwid * 0.4, top - 28, 5, 28); } // antena
        if (vent) {
          const rows = Math.floor((h - top) / 46), cols = Math.max(2, Math.floor(bwid / 38));
          for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
            const vx = x + 12 + i * ((bwid - 24) / cols), vy = top + 16 + j * 46, ww = (bwid - 24) / cols - 8;
            if (dia) { g.fillStyle = "#5e86ab"; g.fillRect(vx, vy, ww, 26); g.fillStyle = "rgba(255,255,255,0.4)"; g.fillRect(vx, vy, ww * 0.4, 26); if (r() > 0.72) { g.fillStyle = "#cb4b3c"; g.fillRect(vx - 3, vy + 28, ww + 6, 6); } }
            else { const on = r() > 0.42; g.fillStyle = on ? (r() > 0.2 ? "#ffd27a" : "#9fd8ff") : "#232a5a"; g.fillRect(vx, vy, ww, 26); if (on) { g.fillStyle = "rgba(255,210,120,0.25)"; g.fillRect(vx - 5, vy - 5, ww + 10, 36); } }
          }
        }
        x += bwid + 6 + r() * 12;
      }
    });
    if (dia) for (let i = 0; i < 9; i++) { const x = 40 + i * 118 + r() * 40, y = h - 46 - r() * 20; g.fillStyle = "#4e7d3a"; g.beginPath(); g.arc(x, y, 48 + r() * 18, 0, 7); g.fill(); g.fillStyle = "#6aa04a"; g.beginPath(); g.arc(x - 12, y - 14, 30, 0, 7); g.fill(); }
  }, { clamp: true });
}

// ---------- cuadros (arte procedural) ----------
export function texArte(tipo, p = ["#e8905b", "#2f7f8f", "#f3d27a", "#d9694a"], seed = 1) {
  return ctex(512, 512, (g, w, h) => {
    const r = rng(seed);
    if (tipo === "paisaje") {
      const cg = g.createLinearGradient(0, 0, 0, h); cg.addColorStop(0, p[1]); cg.addColorStop(0.7, p[2]); cg.addColorStop(1, p[0]); g.fillStyle = cg; g.fillRect(0, 0, w, h);
      g.fillStyle = "#fff6d0"; g.beginPath(); g.arc(w * 0.68, h * 0.38, 62, 0, 7); g.fill();
      [["#7b4f6e", 0.62, 0.0], ["#b6566a", 0.72, 1.4], ["#e4784f", 0.82, 3.1]].forEach(([c, yb, ph]) => { g.fillStyle = c; g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += 8) g.lineTo(x, h * yb + Math.sin(x * 0.015 + ph) * 36 + Math.sin(x * 0.04 + ph) * 10); g.lineTo(w, h); g.fill(); });
    } else if (tipo === "abstracto") {
      g.fillStyle = p[2]; g.fillRect(0, 0, w, h);
      g.fillStyle = p[0]; g.beginPath(); g.arc(150, 180, 130, 0, 7); g.fill(); g.fillStyle = p[1]; g.fillRect(250, 80, 170, 340); g.fillStyle = p[3]; g.beginPath(); g.moveTo(60, 460); g.lineTo(240, 260); g.lineTo(380, 470); g.fill();
      g.strokeStyle = "#1d1d2a"; g.lineWidth = 9; g.beginPath(); g.arc(360, 150, 70, 0, 7); g.stroke(); g.beginPath(); g.moveTo(40, 100); g.bezierCurveTo(180, 20, 200, 300, 470, 220); g.stroke();
    } else if (tipo === "barco") {
      const cg = g.createLinearGradient(0, 0, 0, h); cg.addColorStop(0, "#9fd7fb"); cg.addColorStop(0.55, "#fff1cf"); cg.addColorStop(0.56, "#2f7f8f"); cg.addColorStop(1, "#1d4f6a"); g.fillStyle = cg; g.fillRect(0, 0, w, h);
      g.fillStyle = "#fff"; g.beginPath(); g.moveTo(250, 120); g.lineTo(250, 330); g.lineTo(130, 330); g.closePath(); g.fill(); g.fillStyle = "#f4a65a"; g.beginPath(); g.moveTo(268, 150); g.lineTo(268, 330); g.lineTo(370, 330); g.closePath(); g.fill();
      g.fillStyle = "#7a4a2a"; g.beginPath(); g.moveTo(100, 340); g.lineTo(400, 340); g.lineTo(350, 400); g.lineTo(150, 400); g.fill(); g.fillStyle = "#3a2a1a"; g.fillRect(256, 110, 6, 240);
      g.strokeStyle = "rgba(255,255,255,0.6)"; g.lineWidth = 4; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(40 + i * 80, 430 + (i % 2) * 24); g.quadraticCurveTo(70 + i * 80, 412, 100 + i * 80, 430 + (i % 2) * 24); g.stroke(); }
    } else if (tipo === "flores") {
      g.fillStyle = p[2]; g.fillRect(0, 0, w, h); g.fillStyle = p[1]; g.fillRect(0, h * 0.72, w, h * 0.28);
      for (let i = 0; i < 6; i++) { const x = 90 + i * 66, y = 150 + r() * 120; g.strokeStyle = "#3f8a4a"; g.lineWidth = 7; g.beginPath(); g.moveTo(x, h * 0.75); g.quadraticCurveTo(x + 18, (y + h * 0.75) / 2, x, y); g.stroke(); g.fillStyle = [p[0], p[3], "#fff6d0"][i % 3]; for (let k = 0; k < 6; k++) { const a = (k / 6) * 6.283; g.beginPath(); g.arc(x + Math.cos(a) * 24, y + Math.sin(a) * 24, 17, 0, 7); g.fill(); } g.fillStyle = "#f3b43a"; g.beginPath(); g.arc(x, y, 14, 0, 7); g.fill(); }
      g.fillStyle = p[3]; g.fillRect(150, h * 0.7, 210, 70);
    } else if (tipo === "retrato") {
      g.fillStyle = p[1]; g.fillRect(0, 0, w, h); g.fillStyle = p[3]; g.beginPath(); g.ellipse(256, 520, 190, 200, 0, 0, 7); g.fill(); g.fillStyle = "#f2c7a0"; g.beginPath(); g.ellipse(256, 230, 100, 120, 0, 0, 7); g.fill();
      g.fillStyle = "#3a2a22"; g.beginPath(); g.ellipse(256, 150, 110, 70, 0, Math.PI, 0); g.fill(); g.fillStyle = "#222"; g.beginPath(); g.arc(222, 235, 9, 0, 7); g.arc(290, 235, 9, 0, 7); g.fill(); g.strokeStyle = "#a3513a"; g.lineWidth = 7; g.beginPath(); g.arc(256, 270, 30, 0.2, 2.9); g.stroke();
    } else if (tipo === "mapa") {
      g.fillStyle = "#f1e1b6"; g.fillRect(0, 0, w, h); g.fillStyle = "#cfe3a8"; for (let i = 0; i < 5; i++) { g.beginPath(); g.ellipse(100 + r() * 300, 90 + r() * 330, 50 + r() * 60, 40 + r() * 40, r() * 3, 0, 7); g.fill(); }
      g.strokeStyle = "#c0603a"; g.lineWidth = 6; g.setLineDash([16, 12]); g.beginPath(); g.moveTo(60, 430); g.bezierCurveTo(160, 220, 330, 400, 450, 90); g.stroke(); g.setLineDash([]); g.fillStyle = "#d33"; g.fillRect(432, 70, 36, 36);
    }
  }, { clamp: true });
}

// ---------- el constructor de piezas ----------
export class Constructor {
  constructor(scene, noche, renderer) {
    this.scene = scene; this.noche = noche; this.renderer = renderer; this.focos = [];
    this.texTela = texTela();
  }
  mat(color, o = {}) {
    const m = new THREE.MeshStandardMaterial({
      color, map: o.map || null, roughness: o.rough ?? 0.72, metalness: o.metal ?? 0,
      emissive: o.em ?? 0x000000, emissiveIntensity: o.emi ?? 1,
      bumpMap: o.bump || null, bumpScale: o.bumpS ?? 1.5, transparent: !!o.op, opacity: o.op ?? 1, side: o.dos ? THREE.DoubleSide : THREE.FrontSide,
      envMapIntensity: o.env ?? 1,
    });
    if (o.tela) { m.bumpMap = this.texTela; m.bumpScale = 1.2; m.roughness = 0.95; if (m.map) m.map.needsUpdate = true; }
    return m;
  }
  fin(me, o) {
    me.castShadow = o.cast !== false; me.receiveShadow = o.recv !== false;
    if (o.rot) me.rotation.set(...o.rot);
    (o.parent || this.scene).add(me);
    return me;
  }
  // caja con aristas redondeadas (radio r); y = base
  box(w, h, d, c, x, y, z, o = {}) {
    const r = Math.min(o.r ?? 0.012, w / 2.01, h / 2.01, d / 2.01);
    const g = r > 0.002 ? new RoundedBoxGeometry(w, h, d, o.seg ?? 3, r) : new THREE.BoxGeometry(w, h, d);
    const me = new THREE.Mesh(g, this.mat(c, o)); me.position.set(x, y + h / 2, z);
    this.fin(me, o);
    if (!o.parent && y < 0.04 && h > 0.06 && o.ao !== false && !o.rot) this.sombra(x, z, w + 0.14, d + 0.14, o.aoOp ?? 0.28);
    return me;
  }
  cyl(r, h, c, x, y, z, o = {}) {
    const g = new THREE.CylinderGeometry(o.rt ?? r, r, h, o.seg ?? 40);
    const me = new THREE.Mesh(g, this.mat(c, o)); me.position.set(x, y + h / 2, z);
    this.fin(me, o);
    if (!o.parent && y < 0.04 && h > 0.06 && o.ao !== false && Math.max(r, o.rt ?? 0) > 0.07) this.sombra(x, z, Math.max(r, o.rt ?? 0) * 2 + 0.16, Math.max(r, o.rt ?? 0) * 2 + 0.16, o.aoOp ?? 0.26);
    return me;
  }
  sph(r, c, x, y, z, o = {}) {
    const g = new THREE.SphereGeometry(r, 36, 24);
    const me = new THREE.Mesh(g, this.mat(c, o)); me.position.set(x, y, z); me.scale.set(o.sx ?? 1, o.sy ?? 1, o.sz ?? 1);
    return this.fin(me, o);
  }
  // pieza de revolución: pts = [[radio, y], ...] (jarrones, macetas, pantallas)
  lathe(pts, c, x, y, z, o = {}) {
    const g = new THREE.LatheGeometry(pts.map(([r, yy]) => new THREE.Vector2(r, yy)), o.seg ?? 40);
    const me = new THREE.Mesh(g, this.mat(c, { dos: true, ...o })); me.position.set(x, y, z);
    this.fin(me, o);
    if (!o.parent && y < 0.04 && o.ao !== false) { const rm = Math.max(...pts.map((p) => p[0])); if (rm > 0.07) this.sombra(x, z, rm * 2 + 0.16, rm * 2 + 0.16, 0.26); }
    return me;
  }
  // plano plano (cuadro, halo, cartel): material sin iluminar o iluminado
  plano(w, h, tex, x, y, z, o = {}) {
    const m = o.lit
      ? new THREE.MeshStandardMaterial({ map: tex, roughness: o.rough ?? 0.6, transparent: !!o.transp, opacity: o.op ?? 1, side: THREE.DoubleSide })
      : new THREE.MeshBasicMaterial({ map: tex, toneMapped: o.tm ?? false, transparent: !!o.transp || !!o.add, opacity: o.op ?? 1, blending: o.add ? THREE.AdditiveBlending : THREE.NormalBlending, depthWrite: o.dw ?? !(o.transp || o.add), side: THREE.DoubleSide });
    const me = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); me.position.set(x, y, z);
    if (o.rot) me.rotation.set(...o.rot); me.castShadow = false; me.receiveShadow = !!o.lit; (o.parent || this.scene).add(me); return me;
  }
  grupo(x, y, z, ry = 0) { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; this.scene.add(g); return g; }
  // sombra de contacto suave bajo un objeto (oclusión ambiental falsa)
  sombra(x, z, w, d, op = 0.3, rot = 0) {
    const t = TEX_SOMBRA();
    const me = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ map: t, transparent: true, opacity: op, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
    me.rotation.set(-Math.PI / 2, 0, rot); me.position.set(x, 0.004, z); me.renderOrder = 1; this.scene.add(me); return me;
  }
  // alfombra plana sobre el suelo (plano con textura; recibe sombras)
  alfombra(w, d, x, z, tex, o = {}) {
    const me = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshStandardMaterial({ map: tex, roughness: 1, bumpMap: this.texTela, bumpScale: 0.6, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 }));
    me.rotation.set(-Math.PI / 2, 0, o.rz ?? 0); me.position.set(x, o.y ?? 0.007, z); me.receiveShadow = true; me.castShadow = false; this.scene.add(me);
    this.sombra(x, z, w + 0.12, d + 0.12, 0.16);
    return me;
  }
  // mancha de luz aditiva (luz de ventana en el suelo, charcos de lámpara)
  charco(x, z, w, d, rgb, op, rot = 0, y = 0.008) {
    const me = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ map: texLuz(rgb), transparent: true, opacity: op, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending }));
    me.rotation.set(-Math.PI / 2, 0, rot); me.position.set(x, y, z); me.renderOrder = 2; this.scene.add(me); return me;
  }
  // halo de luz (esfera de resplandor orientada a la cámara)
  halo(x, y, z, tam, rgb = "255,220,150", op = 0.8) {
    const me = new THREE.Mesh(new THREE.PlaneGeometry(tam, tam), new THREE.MeshBasicMaterial({ map: texLuz(rgb, true), transparent: true, opacity: op, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending }));
    me.position.set(x, y, z); me.renderOrder = 5; this.scene.add(me); return me;
  }
  // franja degradada de oclusión en una esquina (alpha de op a 0 a lo largo de h)
  franja(x, y, z, w, h, rot, op = 0.3, color = "20,12,8") {
    const t = ctex(4, 128, (g, cw, ch) => { const gr = g.createLinearGradient(0, 0, 0, ch); gr.addColorStop(0, `rgba(${color},1)`); gr.addColorStop(0.4, `rgba(${color},0.35)`); gr.addColorStop(1, `rgba(${color},0)`); g.fillStyle = gr; g.fillRect(0, 0, cw, ch); }, { clamp: true });
    const me = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, opacity: op, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }));
    me.position.set(x, y, z); me.rotation.set(...rot); me.renderOrder = 1; this.scene.add(me); return me;
  }
}
const _cache = {};
function TEX_SOMBRA() { return _cache.sombra ||= ctex(128, 128, (g, w, h) => { const r = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); r.addColorStop(0, "rgba(30,18,14,1)"); r.addColorStop(0.55, "rgba(30,18,14,0.55)"); r.addColorStop(1, "rgba(30,18,14,0)"); g.fillStyle = r; g.fillRect(0, 0, w, h); }, { clamp: true }); }
function texLuz(rgb, halo = false) { const k = rgb + halo; return _cache[k] ||= ctex(256, 256, (g, w, h) => { const r = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); if (halo) { r.addColorStop(0, `rgba(${rgb},1)`); r.addColorStop(0.15, `rgba(${rgb},0.7)`); r.addColorStop(0.45, `rgba(${rgb},0.22)`); r.addColorStop(1, `rgba(${rgb},0)`); } else { r.addColorStop(0, `rgba(${rgb},1)`); r.addColorStop(1, `rgba(${rgb},0)`); } g.fillStyle = r; g.fillRect(0, 0, w, h); }, { clamp: true }); }

// ---------- habitación ----------
// o: hw (semiancho), back, wall (color), wallTex, wallTexSide, floorTex, ceil, zocalo, dado {h, color, tex}, win {x,y0,w,h,mull}, cielo, frame
export function habitacion(B, o) {
  const { hw, back = BACK, front = CAM_Z + 0.3 } = o;
  const prof = front - back, zc = (front + back) / 2, noche = B.noche;
  const t = o.floorTex; if (t) t.repeat.set((2 * hw) / (o.floorW ?? 0.9), prof / (o.floorH ?? 1.8));
  B.box(2 * hw, 0.1, prof, 0xffffff, 0, -0.1, zc, { map: t, bump: t, bumpS: 0.8, rough: o.floorRough ?? 0.5, r: 0, ao: false, env: 0.6 });
  B.box(2 * hw, 0.1, prof, o.ceil || 0xfff4e2, 0, ALTO, zc, { cast: false, r: 0, rough: 0.9, ao: false, em: o.ceil || 0xfff4e2, emi: noche ? 0.06 : 0.35 });
  // pared del fondo con hueco de ventana (extrusión con agujero)
  const sh = new THREE.Shape(); sh.moveTo(-hw, 0); sh.lineTo(hw, 0); sh.lineTo(hw, ALTO); sh.lineTo(-hw, ALTO); sh.closePath();
  const v = o.win;
  if (v) { const p = new THREE.Path(); p.moveTo(v.x - v.w / 2, v.y0); p.lineTo(v.x - v.w / 2, v.y0 + v.h); p.lineTo(v.x + v.w / 2, v.y0 + v.h); p.lineTo(v.x + v.w / 2, v.y0); p.closePath(); sh.holes.push(p); }
  const g = new THREE.ExtrudeGeometry(sh, { depth: 0.12, bevelEnabled: false });
  const tp = o.wallTex || null; if (tp) tp.repeat.set(1 / (o.wallS ?? 0.5), 1 / (o.wallS ?? 0.5));
  const pared = new THREE.Mesh(g, B.mat(o.wall, { map: tp, rough: o.wallRough ?? 0.85, bump: o.wallBump ? tp : null, bumpS: 0.6 })); pared.position.set(0, 0, back - 0.12); pared.receiveShadow = true; pared.castShadow = true; B.scene.add(pared);
  // paredes laterales
  for (const s of [-1, 1]) {
    const tl = o.wallTexSide ? o.wallTexSide() : (o.wallTex ? o.wallTex.clone() : null);
    if (tl) { tl.needsUpdate = true; tl.repeat.set(prof / (o.wallS ?? 0.5), ALTO / (o.wallS ?? 0.5)); }
    B.box(0.1, ALTO, prof, o.wallSide || o.wall, s * (hw + 0.05), 0, zc, { map: tl, cast: true, r: 0, rough: o.wallRough ?? 0.85, ao: false, bump: o.wallBump ? tl : null, bumpS: 0.6 });
  }
  const zoc = o.zocalo || 0xffffff;
  // rodapié y moldura del techo
  B.box(2 * hw, 0.12, 0.025, zoc, 0, 0, back + 0.0125, { cast: false, r: 0.006, ao: false }); B.box(2 * hw, 0.035, 0.035, zoc, 0, 0.12, back + 0.0125, { cast: false, r: 0.012, ao: false });
  B.box(2 * hw, 0.09, 0.05, o.ceilMold || 0xfff8ec, 0, ALTO - 0.09, back + 0.025, { cast: false, r: 0.015, ao: false });
  for (const s of [-1, 1]) {
    B.box(0.025, 0.12, prof, zoc, s * (hw - 0.0125), 0, zc, { cast: false, r: 0.006, ao: false }); B.box(0.035, 0.035, prof, zoc, s * (hw - 0.0125), 0.12, zc, { cast: false, r: 0.012, ao: false });
    B.box(0.05, 0.09, prof, o.ceilMold || 0xfff8ec, s * (hw - 0.025), ALTO - 0.09, zc, { cast: false, r: 0.015, ao: false });
  }
  // dado (friso de madera/paneles a media pared)
  if (o.dado) {
    const d = o.dado, dh = d.h ?? 0.95, dc = d.color ?? 0xffffff;
    const panel = (x0, z0, ancho, ry) => {
      const gr = B.grupo(x0, 0, z0, ry);
      B.box(ancho, dh, 0.025, dc, 0, 0.12, 0, { parent: gr, cast: false, r: 0.006, map: d.tex || null, rough: 0.55 });
      B.box(ancho, 0.05, 0.045, dc, 0, 0.12 + dh, 0.005, { parent: gr, cast: false, r: 0.018, rough: 0.55 });
      const n = Math.max(2, Math.round(ancho / 0.55)), pw = ancho / n;
      for (let i = 0; i < n; i++) B.box(pw - 0.12, dh - 0.2, 0.012, tono(dc, 0.94), -ancho / 2 + pw * (i + 0.5), 0.12 + 0.1, 0.014, { parent: gr, cast: false, r: 0.004, ao: false, rough: 0.5 });
    };
    panel(0, back + 0.0125, 2 * hw, 0);
    panel(-(hw - 0.0125), zc, prof, Math.PI / 2); panel(hw - 0.0125, zc, prof, -Math.PI / 2);
  }
  // ventana (marco, alféizar, cristal con reflejo y exterior)
  if (v) {
    const f = v.marco ?? 0.06, c = o.frame || 0xffffff, bz = back;
    if (!v.sinAlfeizar) B.box(v.w + 2 * f + 0.14, 0.05, 0.2, c, v.x, v.y0 - f - 0.02, bz + 0.05, { r: 0.018, rough: 0.5 }); // alféizar
    B.box(v.w + 2 * f, f, 0.12, c, v.x, v.y0 - f, bz + 0.03, { r: 0.012, rough: 0.5 });
    B.box(v.w + 2 * f, f, 0.12, c, v.x, v.y0 + v.h, bz + 0.03, { r: 0.012, rough: 0.5 });
    B.box(f, v.h, 0.12, c, v.x - v.w / 2 - f / 2, v.y0, bz + 0.03, { r: 0.012, rough: 0.5 });
    B.box(f, v.h, 0.12, c, v.x + v.w / 2 + f / 2, v.y0, bz + 0.03, { r: 0.012, rough: 0.5 });
    if (v.mull !== "no") { B.box(v.w, 0.035, 0.06, c, v.x, v.y0 + v.h / 2 - 0.0175, bz + 0.02, { r: 0.008, rough: 0.5, ao: false }); B.box(0.035, v.h, 0.06, c, v.x - 0.0175, v.y0, bz + 0.02, { r: 0.008, rough: 0.5, ao: false }); }
    B.plano(v.w + (v.ext ?? 0.9), v.h + (v.ext ?? 0.9), o.cielo, v.x, v.y0 + v.h / 2, bz - 0.55);
    // reflejos del cristal
    const rf = ctex(64, 256, (gg, w, h) => { const gr = gg.createLinearGradient(0, 0, w, 0); gr.addColorStop(0, "rgba(255,255,255,0)"); gr.addColorStop(0.5, "rgba(255,255,255,1)"); gr.addColorStop(1, "rgba(255,255,255,0)"); gg.fillStyle = gr; gg.fillRect(0, 0, w, h); }, { clamp: true });
    for (const [dx, wd, op] of [[-0.22, 0.1, 0.16], [-0.06, 0.04, 0.12]]) B.plano(wd, v.h * 1.5, rf, v.x + dx * v.w, v.y0 + v.h / 2, bz + 0.02, { add: true, op, rot: [0, 0, 0.35] });
    // luz que entra: resplandor en el hueco
    if (!noche) B.halo(v.x, v.y0 + v.h / 2, bz + 0.06, v.w * 2.6, "255,244,210", 0.38);
  }
  // oclusión ambiental falsa en las esquinas
  const hz = (zc), s = 0.32;
  B.franja(0, ALTO - s / 2, back + 0.016, 2 * hw, s, [0, 0, 0], 0.24);                              // techo-pared del fondo
  for (const sd of [-1, 1]) B.franja(sd * (hw - 0.014), ALTO - s / 2, zc, prof, s, [0, -sd * Math.PI / 2, 0], 0.2); // techo-paredes
  for (const sd of [-1, 1]) B.franja(sd * (hw - s / 2), ALTO / 2, back + 0.017, s, ALTO, [0, 0, -sd * Math.PI / 2], 0.22); // esquinas verticales
  B.franja(0, s / 2 + 0.002, back + 0.2, 2 * hw, s, [-Math.PI / 2, 0, Math.PI], 0.3); // suelo-pared del fondo (sobre el suelo)
  for (const sd of [-1, 1]) B.franja(sd * (hw - 0.2), 0.003, zc, prof, 0.4, [-Math.PI / 2, 0, sd * Math.PI / 2 + Math.PI], 0.26);
  void hz;
}

// ---------- atrezo ----------
// Cuadro con marco, paspartú y luz de cuadros opcional.
export function cuadro(B, w, h, x, y, z, o = {}) {
  const g = B.grupo(x, y, z, o.ry || 0), m = o.marcoGrosor ?? 0.035;
  B.box(w, h, 0.035, o.marco ?? 0xe8c36a, 0, -h / 2, 0, { parent: g, r: 0.012, rough: 0.35, metal: o.metal ?? 0.35, cast: true });
  B.box(w - 2 * m, h - 2 * m, 0.036, o.paspartu ?? 0xfff8ea, 0, -h / 2 + m, 0.002, { parent: g, r: 0.004, cast: false, rough: 0.9 });
  const mm = o.pas ?? 0.06;
  B.plano(w - 2 * m - 2 * mm, h - 2 * m - 2 * mm, texArte(o.arte || "paisaje", o.paleta, o.seed ?? 1), 0, 0, 0.0215, { parent: g, lit: true, rough: 0.5 });
  return g;
}
export function reloj(B, x, y, z, r = 0.15, o = {}) {
  const g = B.grupo(x, y, z, o.ry || 0);
  B.cyl(r + 0.02, 0.05, o.marco ?? 0x8a4a2a, 0, 0, 0, { parent: g, rot: [Math.PI / 2, 0, 0], rough: 0.4, ao: false });
  const t = ctex(256, 256, (c, w, h) => { c.fillStyle = "#fffaf0"; c.beginPath(); c.arc(128, 128, 126, 0, 7); c.fill(); c.fillStyle = "#2a2f45"; for (let i = 0; i < 12; i++) { const a = (i / 12) * 6.283; c.fillRect(128 + Math.sin(a) * 104 - 4, 128 - Math.cos(a) * 104 - (i % 3 ? 5 : 10), 8, i % 3 ? 10 : 20); } c.lineCap = "round"; c.lineWidth = 12; c.strokeStyle = "#2a2f45"; c.beginPath(); c.moveTo(128, 128); c.lineTo(128 + Math.sin(0.9) * 52, 128 - Math.cos(0.9) * 52); c.stroke(); c.lineWidth = 8; c.beginPath(); c.moveTo(128, 128); c.lineTo(128 + Math.sin(3.1) * 82, 128 - Math.cos(3.1) * 82); c.stroke(); c.fillStyle = "#c0392b"; c.beginPath(); c.arc(128, 128, 9, 0, 7); c.fill(); }, { clamp: true });
  B.plano(r * 2, r * 2, t, 0, 0, 0.0265, { parent: g, transp: true, tm: false });
  return g;
}
// Libros en fila (altura, color y ladeo variados). Devuelve el ancho total.
export function libros(B, x, y, z, n, o = {}) {
  const r = rng(o.seed ?? 3), pal = o.pal ?? [0xd9534f, 0x2f7f8f, 0xe8b64a, 0x5a8f4f, 0x8e5ea2, 0xe8905b, 0x3f6f8f, 0xf0e6d0];
  let cx = x;
  for (let i = 0; i < n; i++) {
    const wd = 0.035 + r() * 0.035, hh = (o.alto ?? 0.24) * (0.8 + r() * 0.35), dd = o.fondo ?? 0.17, c = pal[Math.floor(r() * pal.length)];
    if (o.inclinado && i === n - 1) { B.box(wd, hh, dd, c, cx + 0.04, y, z, { rot: [0, 0, -0.28], r: 0.004, ao: false }); cx += 0.1; }
    else { B.box(wd, hh, dd, c, cx + wd / 2, y, z, { r: 0.004, ao: false, rough: 0.6 }); B.box(wd * 0.9, 0.012, dd + 0.004, 0xfff3d0, cx + wd / 2, y + hh * 0.5, z, { r: 0.002, ao: false, cast: false }); cx += wd + 0.004; }
  }
  return cx - x;
}
export function planta(B, x, y, z, o = {}) {
  const tipo = o.tipo || "monstera", s = o.s ?? 1, r = rng(o.seed ?? 5), mac = o.maceta ?? 0xc96f4a;
  B.lathe([[0.0, 0], [0.1 * s, 0], [0.15 * s, 0.02], [0.17 * s, 0.26 * s], [0.2 * s, 0.29 * s], [0.2 * s, 0.31 * s], [0.17 * s, 0.31 * s]], mac, x, y, z, { rough: 0.5, ao: y < 0.04 });
  B.cyl(0.165 * s, 0.015, 0x4a3022, x, y + 0.285 * s, z, { ao: false, rough: 1 });
  const verdes = o.verdes ?? [0x3f9d5a, 0x2e8a4a, 0x62b85a, 0x1f7a45];
  const by = y + 0.3 * s;
  if (tipo === "monstera") {
    for (let i = 0; i < 11; i++) {
      const a = (i / 11) * 6.283 + r(), lean = 0.7 + r() * 0.5, len = (0.42 + r() * 0.35) * s;
      const px = Math.cos(a) * len * 0.55, pz = Math.sin(a) * len * 0.5, py = len * (0.5 + 0.5 * Math.sin(lean));
      const tallo = B.cyl(0.008 * s, len * 0.95, 0x3f7a3a, x, by, z, { ao: false, cast: false }); tallo.position.set(x + px * 0.5, by + py * 0.5, z + pz * 0.5); tallo.lookAt(x + px, by + py, z + pz); tallo.rotateX(Math.PI / 2);
      const hoja = B.sph(1, verdes[i % verdes.length], x + px, by + py, z + pz, { sx: 0.13 * s, sy: 0.02 * s, sz: 0.17 * s, ao: false, rough: 0.5 }); hoja.rotation.set(-0.5 + r() * 0.5, -a, 0.3 * (r() - 0.5));
    }
  } else if (tipo === "ficus") {
    B.cyl(0.02 * s, 0.7 * s, 0x6b4a2f, x, by, z, { ao: false });
    for (const [dx, dy, dz, rr] of [[0, 0.78, 0, 0.2], [-0.15, 0.62, 0.05, 0.16], [0.16, 0.66, -0.04, 0.17], [0.02, 0.98, 0.0, 0.14], [-0.06, 0.5, 0.1, 0.12]]) B.sph(rr * s, verdes[Math.floor(r() * 4)], x + dx * s, by + dy * s, z + dz * s, { rough: 0.55 });
  } else if (tipo === "cactus") {
    B.lathe([[0, 0], [0.1 * s, 0.0], [0.1 * s, 0.5 * s], [0.0, 0.58 * s]], 0x4c9a5a, x, by - 0.01, z, { ao: false });
    B.cyl(0.04 * s, 0.22 * s, 0x4c9a5a, x + 0.1 * s, by + 0.28 * s, z, { rt: 0.04 * s, ao: false }); B.cyl(0.04 * s, 0.1 * s, 0x4c9a5a, x + 0.06 * s, by + 0.2 * s, z, { rot: [0, 0, Math.PI / 2], ao: false });
    B.sph(0.035 * s, 0xf06a9a, x, by + 0.6 * s, z);
  } else if (tipo === "colgante") {
    for (let i = 0; i < 9; i++) { const a = r() * 6.283; B.cyl(0.009 * s, (0.3 + r() * 0.5) * s, 0x4f9a50, x + Math.cos(a) * 0.14 * s, by - (0.3 + r() * 0.3) * s + 0.05, z + Math.sin(a) * 0.14 * s, { ao: false, cast: false }); B.sph(0.05 * s, verdes[i % 4], x + Math.cos(a) * 0.14 * s, by - 0.28 * s - r() * 0.3 * s, z + Math.sin(a) * 0.14 * s, { sy: 0.45, ao: false }); }
    for (let i = 0; i < 5; i++) B.sph(0.09 * s, verdes[i % 4], x + (i - 2) * 0.06 * s, by + 0.05 * s + (i % 2) * 0.03, z, { sy: 0.6 });
  }
}
// Jarrón con flores.
export function florero(B, x, y, z, o = {}) {
  const c = o.color ?? 0x3f8fa4, r = rng(o.seed ?? 8), s = o.s ?? 1;
  B.lathe([[0, 0], [0.05 * s, 0], [0.07 * s, 0.07 * s], [0.045 * s, 0.17 * s], [0.04 * s, 0.2 * s], [0.055 * s, 0.22 * s]], c, x, y, z, { rough: 0.2, metal: 0.1, ao: false });
  const fl = o.flores ?? [0xf06a6a, 0xf5c04a, 0xffffff, 0xf08ab0];
  for (let i = 0; i < 6; i++) { const a = (i / 6) * 6.283, dx = Math.cos(a) * 0.06 * s * (0.4 + r()), dz = Math.sin(a) * 0.03 * s, hh = (0.22 + r() * 0.12) * s; const t = B.cyl(0.004, hh, 0x3f8a3a, x + dx * 0.5, y + 0.2 * s, z + dz * 0.5, { ao: false, cast: false }); t.rotation.z = -dx * 4; B.sph(0.028 * s, fl[i % fl.length], x + dx, y + 0.2 * s + hh, z + dz, { ao: false, rough: 0.5 }); }
}
export function cojin(B, x, y, z, c, o = {}) {
  const w = o.w ?? 0.34, h = o.h ?? 0.34;
  return B.box(w, h, o.d ?? 0.11, c, x, y, z, { r: 0.045, seg: 6, tela: true, rough: 0.92, rot: o.rot, ao: false });
}
// Lámpara de mesa con pantalla encendida (de noche) y halo.
export function lamparaMesa(B, x, y, z, o = {}) {
  const s = o.s ?? 1, noche = B.noche, c = o.pantalla ?? 0xfff0c0;
  B.lathe([[0, 0], [0.07 * s, 0], [0.075 * s, 0.03 * s], [0.03 * s, 0.1 * s], [0.025 * s, 0.22 * s], [0.012 * s, 0.24 * s]], o.base ?? 0x3f8fa4, x, y, z, { rough: 0.25, metal: 0.2, ao: false });
  B.lathe([[0.075 * s, 0], [0.13 * s, 0.22 * s], [0.125 * s, 0.22 * s], [0.07 * s, 0.0]], c, x, y + 0.2 * s, z, { em: noche ? 0xffd88a : 0x000000, emi: noche ? 1.1 : 0, rough: 0.9, ao: false, cast: !noche });
  if (noche) B.halo(x, y + 0.3 * s, z + 0.05, 0.85 * s, "255,210,130", 0.75);
}
export function lamparaPie(B, x, z, o = {}) {
  const noche = B.noche, h = o.h ?? 1.55, c = o.pantalla ?? 0xfff0c0;
  B.cyl(0.14, 0.03, 0x2b2f38, x, 0, z, { metal: 0.6, rough: 0.3 }); B.cyl(0.012, h, 0x2b2f38, x, 0.03, z, { metal: 0.6, rough: 0.3, ao: false });
  B.lathe([[0.1, 0], [0.22, 0.3], [0.215, 0.3], [0.095, 0.0]], c, x, 0 + h - 0.05, z, { em: noche ? 0xffd88a : 0x000000, emi: noche ? 1.1 : 0, rough: 0.9, ao: false, cast: !noche });
  if (noche) B.halo(x, h + 0.1, z + 0.05, 1.3, "255,205,125", 0.8);
}
// Lámpara de techo (colgante con pantalla)
export function colgante(B, x, y, z, o = {}) {
  const noche = B.noche, c = o.color ?? 0xfff0c0, r = o.r ?? 0.3;
  B.cyl(0.006, ALTO - y - 0.12, 0x222222, x, y + 0.12, z, { cast: false, ao: false });
  B.cyl(0.04, 0.03, 0xd8b45a, x, ALTO - 0.03, z, { metal: 0.7, rough: 0.3, ao: false });
  if (o.tipo === "globo") { B.sph(r * 0.75, c, x, y + 0.05, z, { em: noche ? 0xffe2a0 : 0x000000, emi: noche ? 1.15 : 0.2, rough: 0.4, cast: false }); }
  else B.lathe([[0.06, 0], [r, -0.22], [r - 0.012, -0.22], [0.05, -0.0]], c, x, y + 0.22, z, { em: noche ? 0xffd88a : 0x000000, emi: noche ? 1.0 : 0, rough: 0.7, ao: false, cast: false });
  if (noche) B.halo(x, y - 0.02, z + 0.05, r * 4.8, "255,215,140", 0.7);
}
// Cortina con pliegues (tela ondulada) + barra con remates + recogida.
export function cortinas(B, xc, ancho, y0, y1, color, z, abierta = 0.28) {
  const w = ancho * abierta, hh = y1 - y0;
  const hazla = (cx, lado) => {
    const g = new THREE.PlaneGeometry(w, hh, 40, 6), pos = g.attributes.position, col = [];
    const base = new THREE.Color(color);
    for (let i = 0; i < pos.count; i++) {
      const u = pos.getX(i) / w + 0.5, vy = pos.getY(i) / hh + 0.5, ph = u * 6.283 * 3.5;
      pos.setZ(i, Math.sin(ph) * 0.035 + (1 - vy) * 0.0); pos.setX(i, pos.getX(i) + lado * Math.sin(vy * 3.1416) * 0.0 + (lado * (1 - vy) * -0.03 * 0));
      const k = 0.78 + 0.28 * Math.cos(ph); col.push(base.r * k, base.g * k, base.b * k);
    }
    g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals();
    const me = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, side: THREE.DoubleSide, bumpMap: B.texTela, bumpScale: 0.8 }));
    me.position.set(cx, y0 + hh / 2, z); me.castShadow = true; me.receiveShadow = true; B.scene.add(me);
    return me;
  };
  hazla(xc - ancho / 2 + w / 2, -1); hazla(xc + ancho / 2 - w / 2, 1);
  B.cyl(0.016, ancho + 0.2, 0x7a4a2a, xc, y1 + 0.02, z + 0.03, { rot: [0, 0, Math.PI / 2], rough: 0.35, metal: 0.3, ao: false });
  for (const s of [-1, 1]) B.sph(0.03, 0xe8c36a, xc + s * (ancho / 2 + 0.11), y1 + 0.02, z + 0.03, { metal: 0.6, rough: 0.3 });
}
// Rótulo de marca (texto) en marco con luz
export function placa(B, w, h, x, y, z, o = {}) {
  const g = B.grupo(x, y, z, o.ry || 0);
  B.box(w, h, 0.035, o.marco ?? 0x2a2f45, 0, -h / 2, 0, { parent: g, r: 0.014, rough: 0.35, metal: 0.3 });
  const t = ctex(512, Math.round(512 * h / w), (c, cw, ch) => {
    const gr = c.createLinearGradient(0, 0, cw, ch); gr.addColorStop(0, o.fondo || "#10162b"); gr.addColorStop(1, tono(parseInt((o.fondo || "#10162b").slice(1), 16), 1.7)); c.fillStyle = gr; c.fillRect(0, 0, cw, ch);
    c.fillStyle = o.texto || "#69e6ff"; c.textAlign = "center"; c.textBaseline = "middle"; c.shadowColor = o.texto || "#69e6ff"; c.shadowBlur = 14;
    c.font = `800 ${Math.round(cw * 0.115)}px Montserrat, "Arial Black", Arial, sans-serif`; c.fillText("NEOGEST LAB", cw / 2, ch * 0.5);
  });
  B.plano(w * 0.92, h * 0.82, t, 0, 0, 0.019, { parent: g });
  return g;
}
// Interruptor y enchufe
export function interruptor(B, x, y, z, ry = 0) { const g = B.grupo(x, y, z, ry); B.box(0.08, 0.08, 0.012, 0xfdf8ee, 0, -0.04, 0, { parent: g, r: 0.012, ao: false, cast: false }); B.box(0.025, 0.04, 0.01, 0xe6dccb, 0, -0.06, 0.008, { parent: g, r: 0.005, ao: false, cast: false }); }
// Ventana ya integrada en habitacion(); esto añade una puerta con marco. o: {color, marco, pomo}
export function puerta(B, x, z, ry, o = {}) {
  const g = B.grupo(x, 0, z, ry), w = o.w ?? 0.82, h = o.h ?? 2.05, c = o.color ?? 0xc8a06a, mc = o.marco ?? 0xfff8ec;
  B.box(w + 0.16, h + 0.08, 0.04, mc, 0, 0, 0, { parent: g, r: 0.012, rough: 0.5, cast: false });
  B.box(w, h, 0.05, c, 0, 0, 0.012, { parent: g, r: 0.01, rough: 0.5, bump: o.map || null, map: o.map || null, cast: false });
  for (const [py, ph] of [[0.12, 0.72], [1.0, 0.9]]) { B.box(w * 0.68, ph, 0.02, tono(c, 0.9), 0, py, 0.04, { parent: g, r: 0.006, rough: 0.5, cast: false, ao: false }); B.box(w * 0.6, ph - 0.1, 0.015, tono(c, 1.08), 0, py + 0.05, 0.05, { parent: g, r: 0.004, rough: 0.5, cast: false, ao: false }); }
  B.sph(0.035, o.pomo ?? 0xe8c36a, w / 2 - 0.1, 1.0, 0.09, { metal: 0.8, rough: 0.25, cast: false });
  return g;
}
export function taza(B, x, y, z, c = 0xf4f1e8, ry = 0) { B.cyl(0.04, 0.07, c, x, y, z, { rt: 0.045, seg: 28, rough: 0.2, ao: false }); B.cyl(0.036, 0.004, 0x4a2a1a, x, y + 0.066, z, { ao: false, cast: false, rough: 0.2 }); const a = new THREE.Mesh(new THREE.TorusGeometry(0.022, 0.006, 8, 16), B.mat(c, { rough: 0.2 })); a.position.set(x + 0.05 * Math.cos(ry), y + 0.037, z); a.castShadow = true; B.scene.add(a); }

// ---------- luces ----------
// o: win {x,cy,w,h} (centro y tamaño del hueco de ventana), puntos [[x,y,z,intensidad?]], sombras (nº de puntos con sombra)
export function luces(B, o = {}) {
  const { scene, noche } = B;
  if (!noche) {
    scene.add(new THREE.HemisphereLight(0xfff4e2, 0xd9b07a, 1.05));
    const key = new THREE.DirectionalLight(0xffe7c4, 0.9); key.position.set(-2.6, 3.4, 4.5); key.target.position.set(0.2, 0.4, -1.2); key.castShadow = true;
    Object.assign(key.shadow, { bias: -0.0003, normalBias: 0.02, radius: 5, blurSamples: 16 }); key.shadow.mapSize.set(2048, 2048);
    Object.assign(key.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 0.5, far: 16 }); scene.add(key, key.target);
    if (o.win) { // sol entrando por la ventana desde detrás de la pared del fondo
      const sol = new THREE.DirectionalLight(0xffd79a, o.sunI ?? 4.2), dir = new THREE.Vector3(o.sunX ?? 0.2, -0.62, 0.78).normalize();
      const c = new THREE.Vector3(o.win.x, o.win.cy, o.back ?? BACK);
      sol.position.copy(c).addScaledVector(dir, -7); sol.target.position.copy(c); sol.castShadow = true;
      Object.assign(sol.shadow, { bias: -0.0002, normalBias: 0.015, radius: 6, blurSamples: 16 }); sol.shadow.mapSize.set(4096, 4096);
      Object.assign(sol.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 18 }); scene.add(sol, sol.target);
    }
  } else {
    scene.add(new THREE.HemisphereLight(0x5f70c0, 0x2a2044, 0.5));
    const key = new THREE.DirectionalLight(0xb8c6ff, 0.22); key.position.set(-2.6, 3.4, 4.5); key.target.position.set(0.2, 0.4, -1.2); scene.add(key, key.target);
    if (o.win) {
      const luna = new THREE.DirectionalLight(0x9db4ff, o.moonI ?? 1.5), dir = new THREE.Vector3(o.sunX ?? 0.35, -0.55, 0.78).normalize(), c = new THREE.Vector3(o.win.x, o.win.cy, o.back ?? BACK);
      luna.position.copy(c).addScaledVector(dir, -7); luna.target.position.copy(c); luna.castShadow = true;
      Object.assign(luna.shadow, { bias: -0.0002, normalBias: 0.015, radius: 7, blurSamples: 16 }); luna.shadow.mapSize.set(2048, 2048);
      Object.assign(luna.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 18 }); scene.add(luna, luna.target);
    }
    (o.puntos || []).forEach(([x, y, z, i = 9], n) => {
      const l = new THREE.PointLight(0xffb060, i * 0.5, 6, 2); l.position.set(x, y, z);
      if (n < (o.sombras ?? 2)) { l.castShadow = true; l.shadow.mapSize.set(1024, 1024); l.shadow.bias = -0.0008; l.shadow.normalBias = 0.03; l.shadow.radius = 5; l.shadow.camera.near = 0.15; l.shadow.camera.far = 8; }
      scene.add(l);
    });
  }
}

// Calle vista a través de la puerta del portal: fachada de enfrente, coche, árbol, farola y acera.
export function texCalle(modo, seed = 21) {
  return ctex(1024, 1448, (g, w, h) => {
    const r = rng(seed), dia = modo === "dia", hor = h * 0.62;
    const gr = g.createLinearGradient(0, 0, 0, hor); if (dia) { gr.addColorStop(0, "#58b0f0"); gr.addColorStop(1, "#d8f0ff"); } else { gr.addColorStop(0, "#0b1238"); gr.addColorStop(1, "#4a3a86"); }
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    if (!dia) { for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(255,255,240,${0.4 + r() * 0.6})`; g.fillRect(r() * w, r() * 300, 2.5, 2.5); } g.fillStyle = "#fbf5d8"; g.beginPath(); g.arc(840, 150, 48, 0, 7); g.fill(); }
    // fachada de enfrente (4 colores) con balcones
    const col = dia ? ["#e9b98b", "#d98c6a", "#f1d79a", "#b9d3a6"] : ["#2a2455", "#352c63", "#221e4a", "#2d2a5a"];
    const bw = w / 4;
    for (let k = 0; k < 4; k++) {
      const x = k * bw, top = 180 + (k % 2) * 60; g.fillStyle = col[k]; g.fillRect(x, top, bw + 2, hor - top + 10);
      for (let j = 0; j < 5; j++) for (let i = 0; i < 2; i++) {
        const vx = x + 36 + i * 108, vy = top + 40 + j * 130, on = !dia && r() > 0.4;
        g.fillStyle = dia ? "#6c93b9" : (on ? "#ffd27a" : "#1a1a42"); g.fillRect(vx, vy, 74, 100);
        if (on) { g.fillStyle = "rgba(255,210,120,0.28)"; g.fillRect(vx - 8, vy - 8, 90, 116); }
        if (dia) { g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(vx, vy, 26, 100); }
        g.fillStyle = dia ? "#7a4a3a" : "#14143a"; g.fillRect(vx - 6, vy + 100, 86, 9); g.fillRect(vx - 6, vy + 60, 4, 40); g.fillRect(vx + 76, vy + 60, 4, 40);
      }
    }
    // acera, calzada, coche, árbol y farola
    g.fillStyle = dia ? "#cfc6b8" : "#4a4666"; g.fillRect(0, hor, w, h * 0.12); g.fillStyle = dia ? "#6d727c" : "#262a45"; g.fillRect(0, hor + h * 0.12, w, h);
    g.fillStyle = dia ? "#f3f0e8" : "#8f8fb0"; for (let i = 0; i < 6; i++) g.fillRect(40 + i * 180, h * 0.88, 100, 10);
    g.fillStyle = "#d9534f"; g.beginPath(); g.roundRect(120, hor + 40, 330, 120, 40); g.fill(); g.fillStyle = "#e86b66"; g.beginPath(); g.roundRect(190, hor - 20, 190, 90, 36); g.fill(); g.fillStyle = dia ? "#aee0f5" : "#3a4a7a"; g.fillRect(205, hor - 6, 80, 60); g.fillRect(295, hor - 6, 70, 60); g.fillStyle = "#222"; g.beginPath(); g.arc(190, hor + 160, 34, 0, 7); g.arc(390, hor + 160, 34, 0, 7); g.fill();
    g.fillStyle = "#6b4a2f"; g.fillRect(760, hor - 150, 22, 190); g.fillStyle = dia ? "#4e9a46" : "#1f4a3a"; for (const [dx, dy, rr] of [[0, -200, 90], [-60, -130, 70], [60, -140, 70]]) { g.beginPath(); g.arc(771 + dx, hor + dy, rr, 0, 7); g.fill(); }
    g.fillStyle = "#2a2f38"; g.fillRect(600, hor - 260, 10, 300); g.fillRect(560, hor - 262, 60, 10);
    if (!dia) { const lg = g.createRadialGradient(570, hor - 250, 0, 570, hor - 250, 240); lg.addColorStop(0, "rgba(255,220,140,0.95)"); lg.addColorStop(0.2, "rgba(255,210,120,0.4)"); lg.addColorStop(1, "rgba(255,200,100,0)"); g.fillStyle = lg; g.fillRect(250, hor - 500, 640, 640); g.fillStyle = "#fff2c0"; g.beginPath(); g.arc(570, hor - 250, 16, 0, 7); g.fill(); }
  }, { clamp: true });
}

// Alfombra de pasillo (camino): fondo con cenefa y rombos repetidos a lo largo (la imagen cubre toda la pieza, que es larga y estrecha).
export function texCamino(fondo = "#c24e3a", c2 = "#8f3426", c3 = "#e8b64a", c4 = "#f3e8cc") {
  return ctex(512, 2048, (g, w, h) => {
    g.fillStyle = fondo; g.fillRect(0, 0, w, h); g.fillStyle = c2; g.fillRect(14, 0, w - 28, h); g.fillStyle = fondo; g.fillRect(34, 0, w - 68, h);
    g.fillStyle = c4; g.fillRect(48, 0, 6, h); g.fillRect(w - 54, 0, 6, h);
    for (let y = 60; y < h; y += 150) { g.fillStyle = c3; g.beginPath(); g.moveTo(w / 2, y - 46); g.lineTo(w / 2 + 40, y); g.lineTo(w / 2, y + 46); g.lineTo(w / 2 - 40, y); g.fill(); g.fillStyle = c2; g.beginPath(); g.moveTo(w / 2, y - 24); g.lineTo(w / 2 + 21, y); g.lineTo(w / 2, y + 24); g.lineTo(w / 2 - 21, y); g.fill(); g.fillStyle = c4; for (const dx of [-90, 90]) { g.beginPath(); g.arc(w / 2 + dx, y, 8, 0, 7); g.fill(); } }
    ruido(g, w, h, 0.09, 3, 3);
  }, { clamp: true });
}
