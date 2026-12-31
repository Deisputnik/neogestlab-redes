// DIBUJO DEFINITIVO de los humanos de «El Jambo que sabe» (orden del dueño, 30/12/2026: «las manos son círculos… hay que mejorarlos muchísimo con
// detalles que ahora no existen, lo más realista posible… y ya los tenemos guardados para siempre»). Proporciones más humanas (cabeza menor, piernas
// y brazos largos), manos con palma, pulgar y cuatro dedos, hombro, codo, muñeca, muslo, rodilla, pantorrilla y tobillo, zapatos con suela y
// cordones, cara con párpados, iris, pupila, cejas, nariz, pómulos, orejas y boca con labios, dientes y lengua, ropa con costuras y bolsillos.
// NO se redibuja sin orden del dueño: test/personajes_fijos.test.mjs avisa si cambia. Hojas de modelo: equipo/personajes/<personaje>.png
// Volver al dibujo anterior: equipo/control/dibujo.json → {"version": "clasico"} (el teléfono sigue funcionando en los dos).
// Coordenadas: u = unidad del personaje; en el tronco el origen es la cadera. Los rasgos de la cabeza se dibujan en su espacio de siempre
// (centro (0,-62)) y `enCabeza` los coloca y los escala sobre el cuello.
import { extremidad, brazo, geometriaPiernas } from "./animacion.js";
import { rr, drawMelenaAtras, pelosRevueltos, accAtras, accTorso, accDelante, accCapuchaAtras, accCabeza } from "./characters.js";
import { drawMerchChest } from "./sets2.js";

const INK = "#161824";
const TAU = Math.PI * 2;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));

// proporciones (las usa también characters.js para colocar la cadera y las marcas de reacción)
export const PROP = { K: 0.63, PIERNA: 62, TRONCO: 1.07, BARBILLA: 51, CABEZA: 0.74 };
const CAB_Y = 40.6;   // barbilla en el espacio de la cabeza

/** color #rrggbb aclarado (k>0) u oscurecido (k<0) */
export function tono(hex, k) {
  const n = parseInt(hex.slice(1), 16), f = (v) => Math.round(clamp(k < 0 ? v * (1 + k) : v + (255 - v) * k, 0, 255));
  return `rgb(${f(n >> 16)},${f((n >> 8) & 255)},${f(n & 255)})`;
}
function pintar(ctx, fill, lw) { ctx.fillStyle = fill; ctx.fill(); if (lw) { ctx.lineJoin = "round"; ctx.lineCap = "round"; ctx.strokeStyle = INK; ctx.lineWidth = lw; ctx.stroke(); } }
function linea(ctx, color, lw, pts) {   // [x0,y0, cx,cy, x1,y1] (curva) o [x0,y0,x1,y1]
  ctx.strokeStyle = color; ctx.lineWidth = lw; ctx.lineCap = "round"; ctx.beginPath(); ctx.moveTo(pts[0], pts[1]);
  if (pts.length === 6) ctx.quadraticCurveTo(pts[2], pts[3], pts[4], pts[5]); else ctx.lineTo(pts[2], pts[3]);
  ctx.stroke();
}
function costura(ctx, u, color, pts) { ctx.save(); ctx.setLineDash([1.1 * u, 0.9 * u]); linea(ctx, color, 0.32 * u, pts); ctx.restore(); }
function ovalo(ctx, x, y, rx, ry, fill, lw, rot = 0) { ctx.beginPath(); ctx.ellipse(x, y, rx, ry, rot, 0, TAU); pintar(ctx, fill, lw); }

/** Traza un tramo de miembro que se estrecha, con volumen (abultamiento distinto a cada lado). */
function tramo(ctx, x0, y0, r0, x1, y1, r1, b1 = 0, b2 = 0, en = 0.4) {
  const th = Math.atan2(y1 - y0, x1 - x0), nx = -Math.sin(th), ny = Math.cos(th), mx = x0 + (x1 - x0) * en, my = y0 + (y1 - y0) * en, rm = r0 + (r1 - r0) * en;
  ctx.beginPath(); ctx.moveTo(x0 + nx * r0, y0 + ny * r0);
  ctx.quadraticCurveTo(mx + nx * (rm + b1), my + ny * (rm + b1), x1 + nx * r1, y1 + ny * r1);
  ctx.arc(x1, y1, r1, th + Math.PI / 2, th - Math.PI / 2, true);
  ctx.quadraticCurveTo(mx - nx * (rm + b2), my - ny * (rm + b2), x0 - nx * r0, y0 - ny * r0);
  ctx.arc(x0, y0, r0, th - Math.PI / 2, th + Math.PI / 2, true);
  ctx.closePath();
}
/** Dos o más tramos como una sola pieza (contorno de todos primero, rellenos después: sin costura en codo ni rodilla) con sombra lateral. */
function pieza(ctx, u, tramos, lw = 0.95) {
  tramos.forEach((t) => { tramo(ctx, ...t.p); ctx.strokeStyle = INK; ctx.lineWidth = lw * 2 * u; ctx.lineJoin = "round"; ctx.stroke(); });
  tramos.forEach((t) => {
    tramo(ctx, ...t.p); ctx.fillStyle = t.fill; ctx.fill();
    ctx.save(); ctx.clip();
    const [x0, y0, r0, x1, y1, r1] = t.p, d = Math.hypot(x1 - x0, y1 - y0) || 1, s = y1 >= y0 ? 1 : -1, nx = s * (y1 - y0) / d, ny = -s * (x1 - x0) / d;   // hacia la derecha
    linea(ctx, "rgba(30,14,50,0.17)", r0 * 0.95, [x0 + nx * r0 * 0.85, y0 + ny * r0 * 0.85, x1 + nx * r1 * 0.85, y1 + ny * r1 * 0.85]);
    linea(ctx, "rgba(255,255,255,0.13)", r0 * 0.35, [x0 - nx * r0 * 0.5, y0 - ny * r0 * 0.5, x1 - nx * r1 * 0.5, y1 - ny * r1 * 0.5]);
    ctx.restore();
  });
}

// ---------- manos ----------
// Marco local: muñeca en (0,0), los dedos hacia +y; th = lado del pulgar (±1). Gestos: reposo, abierta, senala, puno, agarra.
function dedo(ctx, u, x, y, ang, largo, r0, r1, piel, unha = false) {
  const x1 = x + Math.sin(ang) * largo, y1 = y + Math.cos(ang) * largo;
  tramo(ctx, x * u, y * u, r0 * u, x1 * u, y1 * u, r1 * u, 0.12 * u, 0.12 * u, 0.5);
  pintar(ctx, piel, 0.6 * u);
  const mx = x + Math.sin(ang) * largo * 0.5, my = y + Math.cos(ang) * largo * 0.5;
  linea(ctx, "rgba(90,40,30,0.4)", 0.3 * u, [(mx - Math.cos(ang) * 0.6) * u, (my + Math.sin(ang) * 0.6) * u, (mx + Math.cos(ang) * 0.6) * u, (my - Math.sin(ang) * 0.6) * u]);
  if (unha) ovalo(ctx, (x + Math.sin(ang) * (largo - 0.3)) * u, (y + Math.cos(ang) * (largo - 0.3)) * u, 0.55 * u, 0.85 * u, "rgba(255,225,230,0.75)", 0, -ang);
}
export function mano(ctx, u, x, y, angulo, gesto, th, piel, k = 1.2, unhas = false) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(angulo - Math.PI / 2); ctx.scale(k, k);
  const xs = [2.55, 0.85, -0.85, -2.5].map((v) => v * th);   // índice junto al pulgar … meñique
  const palma = (fondo = 6) => {
    ctx.beginPath(); ctx.moveTo(-2.4 * u, -0.6 * u); ctx.lineTo(2.4 * u, -0.6 * u);
    ctx.bezierCurveTo(3.9 * u, 1.2 * u, 4 * u, (fondo - 1.5) * u, 3.4 * u, fondo * u);
    ctx.quadraticCurveTo(0, (fondo + 1) * u, -3.4 * u, fondo * u);
    ctx.bezierCurveTo(-4 * u, (fondo - 1.5) * u, -3.9 * u, 1.2 * u, -2.4 * u, -0.6 * u); ctx.closePath();
    ctx.fillStyle = piel; ctx.fill();
  };
  const bordes = (fondo = 6) => [-1, 1].forEach((s) => linea(ctx, INK, 0.65 * u, [s * 2.4 * u, -0.4 * u, s * 4.1 * u, 2.6 * u, s * 3.4 * u, (fondo - 0.2) * u]));
  if (gesto === "puno") {
    palma(7); bordes(7);
    xs.forEach((dx) => { ctx.beginPath(); ctx.ellipse(dx * u, 7 * u, 1.15 * u, 1.7 * u, 0, 0, TAU); pintar(ctx, piel, 0.6 * u); });
    dedo(ctx, u, th * 3.3, 2.2, -th * 0.95, 4.6, 1.35, 1.05, piel);
  } else if (gesto === "senala") {
    palma(6.4); bordes(6.4);
    [1, 2, 3].forEach((i) => { ctx.beginPath(); ctx.ellipse(xs[i] * u, 6.6 * u, 1.1 * u, 1.55 * u, 0, 0, TAU); pintar(ctx, piel, 0.6 * u); });
    dedo(ctx, u, xs[0], 5.4, th * 0.05, 7, 1.15, 0.9, piel, unhas);
    dedo(ctx, u, th * 3.2, 2.4, -th * 0.8, 4.4, 1.35, 1.05, piel);
  } else if (gesto === "agarra") {
    palma(5.6);
    [0, 1, 2, 3].forEach((i) => dedo(ctx, u, -th * 1.2, 1.4 + i * 1.85, th * (Math.PI / 2), 4.6, 0.98, 0.9, piel, unhas));
    linea(ctx, INK, 0.65 * u, [-th * 2.4 * u, -0.4 * u, -th * 4.2 * u, 3 * u, -th * 2 * u, 8 * u]);
    dedo(ctx, u, -th * 2.4, 0.8, -th * 0.55, 4.2, 1.35, 1.1, piel);
  } else {
    const ab = gesto === "abierta", ang = ab ? [0.42, 0.13, -0.14, -0.45] : [0.1, 0.03, -0.05, -0.14], larg = ab ? [5.6, 6.3, 5.9, 4.7] : [4.7, 5.3, 5, 3.9];
    dedo(ctx, u, th * 2.9, 1.6, th * (ab ? 1.05 : 0.62), ab ? 5 : 4.5, 1.4, 1.05, piel, unhas);
    [3, 2, 1, 0].forEach((i) => dedo(ctx, u, xs[i], 5.1, ang[i] * th, larg[i], 1.06, 0.88, piel, unhas));
    palma(5.8); bordes(5.6);
    linea(ctx, "rgba(90,40,30,0.35)", 0.35 * u, [th * 2.6 * u, 1.6 * u, th * 0.4 * u, 3.2 * u, th * 0.6 * u, 5.2 * u]);   // pliegue del pulgar
    linea(ctx, "rgba(90,40,30,0.25)", 0.3 * u, [-th * 2.8 * u, 3.6 * u, 0, 4.6 * u, th * 2 * u, 3.8 * u]);
  }
  ctx.restore();
}

/** Gesto de cada mano según la emoción, el lado y si está hablando (determinista). */
export function gestoDe(expr, s, talk, t, seed) {
  if (expr === "enfadado") return s === 1 && talk > 0.3 && Math.floor(t / 1.4 + seed) % 2 ? "senala" : "puno";
  if (expr === "sorprendido") return "abierta";
  if (expr === "chulo" && s === -1) return "agarra";   // la mano en la cadera
  if (talk > 0.25) return s === 1 ? ["abierta", "senala", "abierta"][Math.floor(t / 1.7 + seed) % 3] : "reposo";
  return "reposo";
}

const medidas = (c) => ({ b: c.belly || 1, g: Math.pow(c.belly || 1, 0.4), mujer: !!c.lashes });

// ---------- brazos ----------
function brazoDibujado(ctx, u, c, st, s, sx, sy, ex, ey, hx, hy, gesto) {
  const { g, mujer } = medidas(c), f = mujer ? 0.88 : 1;
  const manga = c.cazadora || (c.suit ? "#3a3e4b" : c.shirt), piel = c.skin, larga = !!(c.suit || c.mangaLarga || c.cazadora);
  pieza(ctx, u, [
    { p: [sx, sy, 4.2 * u * g * f, ex, ey, 3 * u * g * f, 0.6 * u, 0.2 * u], fill: larga ? manga : piel },
    { p: [ex, ey, 3.15 * u * g * f, hx, hy, 2 * u * f, 0.7 * u, 0.35 * u, 0.3], fill: larga ? manga : piel },
  ]);
  const d = Math.hypot(ex - sx, ey - sy) || 1, ux = (ex - sx) / d, uy = (ey - sy) / d;
  if (larga) {
    const mx = hx + (ex - hx) * 0.11, my = hy + (ey - hy) * 0.11;
    pieza(ctx, u, [{ p: [mx, my, 2.6 * u * f, hx, hy, 2.45 * u * f], fill: tono(manga, -0.18) }], 0.7);   // puño
    ovalo(ctx, (mx + hx) / 2 + s * 1.2 * u, (my + hy) / 2, 0.55 * u, 0.55 * u, "#e9e5da", 0.35 * u);   // botón del puño
    [-0.9, 1.4].forEach((o) => linea(ctx, "rgba(20,10,30,0.4)", 0.45 * u, [ex - 2.4 * u * s, ey + (o - 1) * u, ex, ey + (o + 0.6) * u, ex + 1.8 * u * s, ey + (o - 0.8) * u]));
    costura(ctx, u, "rgba(255,255,255,0.35)", [sx + s * 2.4 * u, sy, ex + s * 1.4 * u, ey]);
  } else {
    const k = 0.6, mx = sx + (ex - sx) * k, my = sy + (ey - sy) * k;   // manga corta con dobladillo y costura
    pieza(ctx, u, [{ p: [sx, sy, 4.5 * u * g * f, mx, my, 3.8 * u * g * f, 0.3 * u, 0.3 * u], fill: manga }]);
    const nx = -uy, ny = ux, r = 3.6 * u * g * f;
    linea(ctx, INK, 0.5 * u, [mx - ux * 1.5 * u + nx * r, my - uy * 1.5 * u + ny * r, mx - ux * 1.5 * u - nx * r, my - uy * 1.5 * u - ny * r]);
    costura(ctx, u, "rgba(255,255,255,0.5)", [mx - ux * 0.6 * u + nx * r, my - uy * 0.6 * u + ny * r, mx - ux * 0.6 * u - nx * r, my - uy * 0.6 * u - ny * r]);
    linea(ctx, "rgba(90,40,30,0.4)", 0.4 * u, [ex - 1.5 * u * s, ey - 0.2 * u, ex, ey + 0.9 * u, ex + 1.1 * u * s, ey - 0.4 * u]);   // codo
    ovalo(ctx, hx - (hx - ex) * 0.06 + s * 1.3 * u, hy - (hy - ey) * 0.06, 0.8 * u, 0.6 * u, "rgba(120,60,40,0.22)", 0);   // hueso de la muñeca
  }
  if (c.franjas) { ctx.strokeStyle = c.franjas; ctx.lineWidth = 1.3 * u; ctx.lineCap = "round"; ctx.lineJoin = "round"; ctx.beginPath(); ctx.moveTo(sx + s * 2 * u, sy); ctx.lineTo(ex + s * 1.2 * u, ey); ctx.lineTo(hx + (ex - hx) * 0.15 + s * 0.6 * u, hy + (ey - hy) * 0.15); ctx.stroke(); }
  if (gesto) mano(ctx, u, hx, hy, Math.atan2(hy - ey, hx - ex), gesto, -s, piel, 1.2 * (mujer ? 0.92 : 1), mujer);
}
export function brazoNormal(ctx, u, c, st, s) {
  const { b } = medidas(c), sx = s * 17 * u * Math.pow(b, 0.85), sy = -35.5 * u;
  const { a, f } = brazo(st.pose, s, st.t, st.talk, st.energia, st.seed);
  const L = extremidad(s, a, f, 17.5 * u, 15.5 * u);
  brazoDibujado(ctx, u, c, st, s, sx, sy, sx + L.ex, sy + L.ey, sx + L.hx, sy + L.hy, gestoDe(st.expr, s, st.talk, st.t, st.seed));
}

/** Brazo doblado con el móvil pegado a la oreja (lado cercano). `ondas`: habla la persona del otro lado. Coordenadas de la cadera. */
export function brazoTelefono(ctx, u, c, st) {
  const s = 1, { b } = medidas(c), P = PROP;
  const sx = s * 17 * u * Math.pow(b, 0.85) * P.TRONCO, sy = -35.5 * u * P.TRONCO;
  const oy = -(P.BARBILLA + P.CABEZA * (59.5 - CAB_Y)) * u, ox = 19.6 * P.CABEZA * u;   // la oreja
  const ex = sx + 13 * u, ey = -31 * u, hx = ox + 8 * u, hy = oy + 12.5 * u;
  brazoDibujado(ctx, u, c, st, s, sx, sy, ex, ey, hx, hy, null);
  ctx.save(); ctx.translate(ox + 2 * u, oy + 3 * u); ctx.rotate(-0.3);
  rr(ctx, -3.6 * u, -8 * u, 7.2 * u, 16 * u, 2 * u); pintar(ctx, "#23262f", 0.9 * u);
  rr(ctx, -2.5 * u, -6.4 * u, 5 * u, 12 * u, 1 * u); pintar(ctx, "#3d4a66", 0);
  ovalo(ctx, 1.2 * u, -4.2 * u, 1.15 * u, 1.15 * u, "#0d0f15", 0.45 * u);
  linea(ctx, "rgba(255,255,255,0.5)", 0.75 * u, [-1.9 * u, -5 * u, -1.9 * u, 3 * u]);
  ctx.restore();
  mano(ctx, u, hx, hy, Math.atan2(-9 * u, -5 * u), "agarra", 1, c.skin, 1.12, !!c.lashes);
  if (st.ondas) {   // señal de que habla la persona del teléfono
    ctx.lineCap = "round";
    for (let i = 0; i < 3; i++) {
      const p = (st.t * 1.8 + i / 3) % 1;
      ctx.globalAlpha = 1 - p * 0.8;
      const r = (6 + p * 10) * u;
      ctx.beginPath(); ctx.arc(ox + 5 * u, oy - 2 * u, r, -0.85, 0.3); ctx.strokeStyle = INK; ctx.lineWidth = 2.6 * u; ctx.stroke();
      ctx.strokeStyle = "#ffffff"; ctx.lineWidth = 1.4 * u; ctx.stroke();
    }
    ctx.globalAlpha = 1;
  }
}

// ---------- piernas y pies ----------
function zapato(ctx, u, x, s, color) {
  ctx.save(); ctx.translate(x, 0); ctx.scale(s * 1.04, 1.04); ctx.lineJoin = "round";
  const claro = ["#f2f2f2", "#e9e6e0", "#d9d6cc"].includes(color);
  ctx.beginPath(); ctx.moveTo(-4.4 * u, -1.4 * u);
  ctx.bezierCurveTo(-4.8 * u, -5.5 * u, -3.2 * u, -7 * u, -0.2 * u, -6.8 * u);
  ctx.bezierCurveTo(2 * u, -6.6 * u, 3 * u, -4.8 * u, 6 * u, -4.2 * u);
  ctx.bezierCurveTo(9.8 * u, -3.6 * u, 10.8 * u, -1.6 * u, 10.2 * u, -0.6 * u);
  ctx.lineTo(-4.2 * u, -0.2 * u); ctx.closePath(); pintar(ctx, color, 0.95 * u);
  ctx.beginPath(); ctx.moveTo(-4.6 * u, -1.4 * u); ctx.lineTo(10.4 * u, -1.5 * u); ctx.bezierCurveTo(11 * u, 1 * u, 8.4 * u, 1.4 * u, 5 * u, 1.3 * u);
  ctx.lineTo(-2.8 * u, 1.3 * u); ctx.bezierCurveTo(-5.2 * u, 1.3 * u, -5.2 * u, -0.4 * u, -4.6 * u, -1.4 * u); ctx.closePath(); pintar(ctx, claro ? "#8d8f9c" : "#e4e0d4", 0.8 * u);   // suela
  for (let i = -2; i < 9; i += 2) linea(ctx, "rgba(0,0,0,0.35)", 0.35 * u, [i * u, 0.3 * u, i * u, 1.2 * u]);   // dibujo de la suela
  linea(ctx, claro ? "#6c6e7a" : "rgba(255,255,255,0.55)", 0.45 * u, [4.4 * u, -4.4 * u, 7.6 * u, -3.2 * u, 7.2 * u, -1.6 * u]);   // puntera
  costura(ctx, u, claro ? "#6c6e7a" : "rgba(255,255,255,0.5)", [-3.6 * u, -2.4 * u, 2 * u, -1.8 * u, 6 * u, -2.4 * u]);
  [[0.2, -6], [1.6, -5.2], [3.1, -4.6]].forEach(([px, py]) => linea(ctx, claro ? "#4a4c58" : "#f0ede4", 0.5 * u, [(px - 0.9) * u, (py + 0.7) * u, (px + 1.2) * u, (py - 0.1) * u]));   // cordones
  linea(ctx, claro ? "#4a4c58" : "#f0ede4", 0.45 * u, [0.4 * u, -6.4 * u, -1.2 * u, -8 * u, -1.6 * u, -6 * u]);   // lazada
  ctx.restore();
}
export function piernas(ctx, c, u, st, hipY) {
  const { b, g, mujer } = medidas(c), pant = c.pants || "#3d4350", zap = c.shoes || "#222";
  const geo = geometriaPiernas({ human: true, hipY: hipY / u, pieY: -3 }), ancho = 1.1 * Math.min(1.22, Math.max(0.92, g));
  const corto = !!c.bermudas, A = 1.1;
  // sombra de contacto bajo cada zapato
  geo.forEach((l) => ovalo(ctx, l.fx * u * A + l.s * 2 * u, 0.6 * u, 8.5 * u, 2 * u, "rgba(0,0,0,0.3)", 0));
  geo.forEach((l) => {
    const s = l.s, hx = l.hx * u * A, hy = hipY + 1 * u, kx = l.kx * u * A, ky = l.ky * u - 1.5 * u, fx = l.fx * u * A, ay = -6.6 * u;
    if (corto) {
      pieza(ctx, u, [
        { p: [hx, hy, 5.7 * u * ancho, kx, ky, 3.2 * u * ancho, 0.5 * u, 0.5 * u], fill: c.skin },
        { p: [kx, ky, 3.3 * u * ancho, fx, ay, 1.9 * u, s > 0 ? 0.5 * u : 2.2 * u, s > 0 ? 2.2 * u : 0.5 * u, 0.3], fill: c.skin },
      ]);
      linea(ctx, "rgba(110,50,35,0.6)", 0.5 * u, [kx - 2.1 * u, ky - 0.4 * u, kx, ky + 1.8 * u, kx + 2.1 * u, ky - 0.4 * u]);   // rótula
      linea(ctx, "rgba(110,50,35,0.35)", 0.4 * u, [kx - 1.5 * u, ky - 2.8 * u, kx, ky - 2 * u, kx + 1.5 * u, ky - 2.8 * u]);
      ovalo(ctx, kx - 0.6 * u, ky - 0.8 * u, 1.3 * u, 1.6 * u, "rgba(255,255,255,0.18)", 0);
      for (let i = 0; i < 9; i++) linea(ctx, "rgba(70,40,20,0.35)", 0.25 * u, [kx + (i % 3 - 1) * 1.4 * u, ky + (6 + i * 2.1) * u, kx + (i % 3 - 1) * 1.4 * u + s * 0.5 * u, ky + (7 + i * 2.1) * u]);   // vello
      pieza(ctx, u, [{ p: [fx - (fx - kx) * 0.1, ay - 3 * u, 2.35 * u, fx, ay + 1.6 * u, 2.3 * u], fill: "#eceae4" }], 0.7);   // calcetín
      linea(ctx, "#b8473a", 0.6 * u, [fx - 2.2 * u, ay - 1.6 * u, fx + 2.2 * u, ay - 1.6 * u]);
      const bx = hx + (kx - hx) * 0.82, by = hy + (ky - hy) * 0.82;
      ctx.beginPath(); ctx.moveTo(hx - 6.8 * u * ancho, hy - 4 * u); ctx.lineTo(hx + 6.8 * u * ancho, hy - 4 * u);
      ctx.lineTo(bx + 5.2 * u * ancho, by); ctx.quadraticCurveTo(bx, by + 1.6 * u, bx - 5.2 * u * ancho, by); ctx.closePath(); pintar(ctx, pant, 0.95 * u);
      linea(ctx, "rgba(20,10,30,0.45)", 0.45 * u, [bx - 5 * u * ancho, by - 2.2 * u, bx, by - 0.8 * u, bx + 5 * u * ancho, by - 2.2 * u]);
      costura(ctx, u, "rgba(255,255,255,0.4)", [bx - 5 * u * ancho, by - 1.2 * u, bx, by + 0.2 * u, bx + 5 * u * ancho, by - 1.2 * u]);
      rr(ctx, bx + s * 1.6 * u - 2.4 * u, by - 11 * u, 4.8 * u, 5.6 * u, 0.8 * u); ctx.strokeStyle = "rgba(20,10,30,0.45)"; ctx.lineWidth = 0.45 * u; ctx.stroke();   // bolsillo de la bermuda
    } else {
      pieza(ctx, u, [
        { p: [hx, hy, 6 * u * ancho, kx, ky, 3.8 * u * ancho, mujer ? 0.6 * u : 0.3 * u, mujer ? 0.6 * u : 0.3 * u], fill: pant },
        { p: [kx, ky, 3.9 * u * ancho, fx, ay, 2.7 * u * ancho, s > 0 ? 0.3 * u : 1.3 * u, s > 0 ? 1.3 * u : 0.3 * u, 0.3], fill: pant },
      ]);
      linea(ctx, "rgba(10,6,24,0.45)", 0.5 * u, [kx - 3.1 * u, ky - 1 * u, kx, ky + 1.2 * u, kx + 3.1 * u, ky - 0.2 * u]);   // arrugas de la rodilla
      linea(ctx, "rgba(10,6,24,0.3)", 0.45 * u, [kx - 2.4 * u, ky + 2.6 * u, kx, ky + 4 * u, kx + 2.2 * u, ky + 2.8 * u]);
      linea(ctx, "rgba(10,6,24,0.22)", 0.45 * u, [kx - 2 * u, ky - 4 * u, kx + s * 1 * u, ky - 2.4 * u, kx + 2.4 * u, ky - 3.6 * u]);
      ovalo(ctx, kx - 0.6 * u, ky - 4 * u, 1.8 * u, 3.2 * u, "rgba(255,255,255,0.11)", 0);
      linea(ctx, "rgba(10,6,24,0.28)", 0.45 * u, [hx, hy + 8 * u, kx, ky - 4 * u]);   // raya
      costura(ctx, u, "rgba(255,255,255,0.28)", [hx + s * 4.6 * u * ancho, hy + 3 * u, kx + s * 2.9 * u * ancho, ky]);
      costura(ctx, u, "rgba(255,255,255,0.28)", [kx + s * 3 * u * ancho, ky, fx + s * 1.9 * u * ancho, ay]);
      linea(ctx, INK, 0.6 * u, [fx - 2.9 * u * ancho, ay - 0.4 * u, fx, ay + 1.1 * u, fx + 2.9 * u * ancho, ay - 0.4 * u]);   // bajo
      linea(ctx, "rgba(10,6,24,0.4)", 0.45 * u, [fx - 2.8 * u, ay - 3 * u, fx - 0.4 * u, ay - 1.8 * u, fx + 2.6 * u, ay - 3.4 * u]);
      if (c.franjas) { ctx.strokeStyle = c.franjas; ctx.lineWidth = 1.3 * u; ctx.lineCap = "round"; ctx.lineJoin = "round"; const o = s * 2.6 * u; ctx.beginPath(); ctx.moveTo(hx + o * 1.5, hy); ctx.lineTo(kx + o, ky); ctx.lineTo(fx + o * 0.8, ay - 1 * u); ctx.stroke(); }
    }
  });
  geo.forEach((l) => zapato(ctx, u, l.fx * u * A - l.s * 0.6 * u, l.s, zap));
  // cadera: une las dos piernas, con cinturilla, cinturón, bragueta y bolsillos
  const w = 12.2 * u * Math.pow(b, 0.8);
  ctx.beginPath(); ctx.moveTo(-w, hipY - 6 * u); ctx.lineTo(w, hipY - 6 * u); ctx.quadraticCurveTo(w + 1.4 * u, hipY + 2 * u, w - 0.4 * u, hipY + 7 * u);
  ctx.quadraticCurveTo(w * 0.35, hipY + 6 * u, 0, hipY + 11 * u); ctx.quadraticCurveTo(-w * 0.35, hipY + 6 * u, -w + 0.4 * u, hipY + 7 * u); ctx.quadraticCurveTo(-w - 1.4 * u, hipY + 2 * u, -w, hipY - 6 * u);
  ctx.closePath(); ctx.fillStyle = pant; ctx.fill();
  [-1, 1].forEach((s) => linea(ctx, INK, 0.95 * u, [s * w, hipY - 6 * u, s * (w + 1.4 * u), hipY + 2 * u, s * (w - 0.4 * u), hipY + 7 * u]));
  linea(ctx, INK, 0.65 * u, [0, hipY + 3 * u, 0, hipY + 11 * u]);
  costura(ctx, u, "rgba(255,255,255,0.3)", [-2.2 * u, hipY + 2 * u, -2 * u, hipY + 8 * u, -0.4 * u, hipY + 9 * u]);
  [-1, 1].forEach((s) => { linea(ctx, "rgba(10,6,24,0.5)", 0.5 * u, [s * w * 0.38, hipY + 1.5 * u, s * w * 0.6, hipY + 6.4 * u, s * w * 1.0, hipY + 5.2 * u]); });
  ctx.beginPath(); ctx.rect(-w, hipY + 0.8 * u, 2 * w, 2.4 * u); pintar(ctx, c.chandalRuskis || c.chandal ? tono(pant, -0.3) : tono(pant, -0.45), 0.5 * u);
}

// ---------- cuello y tronco (coordenadas del tronco, escaladas por PROP.TRONCO) ----------
function cuello(ctx, u, c) {
  const { b, mujer } = medidas(c), w = (mujer ? 4.2 : 5.3) * u * Math.min(1.3, Math.max(0.95, b));
  ctx.beginPath(); ctx.moveTo(-w, -52 * u); ctx.lineTo(w, -52 * u); ctx.quadraticCurveTo(w * 0.92, -45 * u, w * 1.55, -40.5 * u); ctx.lineTo(w * 1.5, -37 * u); ctx.lineTo(-w * 1.5, -37 * u); ctx.lineTo(-w * 1.55, -40.5 * u); ctx.quadraticCurveTo(-w * 0.92, -45 * u, -w, -52 * u); ctx.closePath();
  pintar(ctx, c.skin, 0.9 * u);
  ctx.save(); ctx.clip(); ovalo(ctx, 0, -48.4 * u, w * 1.4, 3.6 * u, "rgba(110,40,40,0.26)", 0); ctx.restore();
  [-1, 1].forEach((k) => linea(ctx, "rgba(110,45,35,0.3)", 0.4 * u, [k * w * 0.7, -46 * u, k * w * 0.35, -43 * u, k * w * 0.12, -40 * u]));
}
function formaTronco(ctx, u, c) {
  const { b, mujer } = medidas(c);
  const hombro = 21.6 * u * Math.pow(b, 0.85), cint = (mujer ? 14 : 17.6) * u * (b > 1.1 ? b * 1.04 : b), bajo = (mujer ? 17.6 : 18.2) * u * b;
  ctx.beginPath(); ctx.moveTo(-7 * u, -43 * u);
  ctx.bezierCurveTo(-11 * u, -40.6 * u, -hombro * 0.9, -42 * u, -hombro, -33 * u);
  ctx.bezierCurveTo(-hombro * 1.03, -27 * u, -cint * 1.02, -22 * u, -cint, -13 * u);
  ctx.quadraticCurveTo(-cint * 0.99, -5 * u, -bajo, 1.5 * u);
  ctx.quadraticCurveTo(0, 4.2 * u, bajo, 1.5 * u);
  ctx.quadraticCurveTo(cint * 0.99, -5 * u, cint, -13 * u);
  ctx.bezierCurveTo(cint * 1.02, -22 * u, hombro * 1.03, -27 * u, hombro, -33 * u);
  ctx.bezierCurveTo(hombro * 0.9, -42 * u, 11 * u, -40.6 * u, 7 * u, -43 * u);
  ctx.quadraticCurveTo(0, -38 * u, -7 * u, -43 * u); ctx.closePath();
  return { hombro, cint, bajo };
}
function tronco(ctx, u, c, st, nene) {
  const { b, mujer } = medidas(c), tela = c.suit ? "#3a3e4b" : c.chaleco || c.shirt;
  const m = formaTronco(ctx, u, c); pintar(ctx, tela, 0);
  ctx.save(); ctx.clip();
  ctx.fillStyle = "rgba(30,14,50,0.19)"; ctx.beginPath(); ctx.moveTo(m.cint * 0.55, -44 * u); ctx.bezierCurveTo(m.cint * 0.85, -26 * u, m.cint * 0.4, -14 * u, m.cint * 0.72, 5 * u); ctx.lineTo(40 * u, 5 * u); ctx.lineTo(40 * u, -44 * u); ctx.fill();
  ovalo(ctx, -m.cint * 0.55, -30 * u, 4 * u, 8.5 * u, "rgba(255,255,255,0.13)", 0, 0.45);
  if (mujer) [-1, 1].forEach((k) => { linea(ctx, "rgba(30,14,40,0.32)", 0.55 * u, [k * m.cint * 0.86, -27 * u, k * m.cint * 0.45, -22 * u, k * 1.6 * u, -24.5 * u]); });
  else linea(ctx, "rgba(30,14,40,0.18)", 0.5 * u, [-m.cint * 0.75, -27 * u, 0, -22 * u, m.cint * 0.75, -27 * u]);
  [-1, 1].forEach((k) => {   // pliegues en sisa y cintura, costuras de hombro y costado
    linea(ctx, "rgba(20,10,30,0.42)", 0.55 * u, [k * m.hombro * 0.93, -30 * u, k * m.cint * 0.74, -28 * u, k * m.cint * 0.6, -23 * u]);
    linea(ctx, "rgba(20,10,30,0.36)", 0.5 * u, [k * m.cint * 1.02, -11 * u, k * m.cint * 0.66, -10 * u, k * m.cint * 0.46, -6 * u]);
    linea(ctx, "rgba(20,10,30,0.3)", 0.45 * u, [k * m.cint * 1.02, -6 * u, k * m.cint * 0.75, -4.5 * u, k * m.cint * 0.62, -1.6 * u]);
    costura(ctx, u, "rgba(255,255,255,0.35)", [k * 8 * u, -41.6 * u, k * m.hombro * 0.86, -38 * u, k * m.hombro * 0.98, -32 * u]);
    costura(ctx, u, "rgba(255,255,255,0.25)", [k * m.cint * 0.9, -22 * u, k * m.cint * 0.88, -10 * u, k * m.bajo * 0.93, 0]);
  });
  linea(ctx, "rgba(20,10,30,0.45)", 0.45 * u, [-m.bajo, -1.8 * u, 0, 1 * u, m.bajo, -1.8 * u]);
  costura(ctx, u, "rgba(255,255,255,0.4)", [-m.bajo, -0.6 * u, 0, 2.2 * u, m.bajo, -0.6 * u]);
  if (c.scruffy && nene < 1) {
    ["-9,-21,5,3.2", "8,-11,4,5", "-3,-7,3,2.2"].forEach((q) => { const [x, y, rx, ry] = q.split(",").map(Number); ovalo(ctx, x * u, y * u, rx * u, ry * u, "rgba(120,96,40,0.55)", 0, 0.4); });
    ovalo(ctx, 11 * u, -27 * u, 3.2 * u, 2.2 * u, "rgba(30,30,30,0.35)", 0, -0.3);
    ctx.beginPath(); ctx.moveTo(-14 * u, -13 * u); ctx.lineTo(-10 * u, -16 * u); ctx.lineTo(-8 * u, -12 * u); ctx.lineTo(-11 * u, -8 * u); ctx.lineTo(-15 * u, -10 * u); ctx.closePath(); pintar(ctx, c.skin, 0.6 * u);
    [[-14, -15, -17, -19], [-8, -10, -5, -8], [-13, -7, -15, -4]].forEach(([a, d, e, f]) => linea(ctx, "rgba(20,10,20,0.6)", 0.35 * u, [a * u, d * u, e * u, f * u]));
  }
  ctx.restore();
  formaTronco(ctx, u, c); ctx.strokeStyle = INK; ctx.lineWidth = 1 * u; ctx.lineJoin = "round"; ctx.stroke();
  const banda = (hondo, color) => {
    ctx.beginPath(); ctx.moveTo(-7 * u, -43 * u); ctx.quadraticCurveTo(0, (hondo - 2.6) * u, 7 * u, -43 * u); ctx.lineTo(9 * u, -42.2 * u); ctx.quadraticCurveTo(0, (hondo + 2.2) * u, -9 * u, -42.2 * u); ctx.closePath(); pintar(ctx, color, 0.6 * u);
    for (let i = -5; i <= 5; i++) linea(ctx, "rgba(20,10,30,0.3)", 0.25 * u, [i * 1.3 * u, (hondo + 1.6 - (i * i) * 0.11) * u - 1.3 * u, i * 1.4 * u, (hondo + 2.6 - (i * i) * 0.13) * u - 1.3 * u]);   // canalé
  };
  const solapas = (color) => [-1, 1].forEach((k) => { ctx.beginPath(); ctx.moveTo(k * 6.4 * u, -43.6 * u); ctx.lineTo(k * 0.8 * u, -38 * u); ctx.lineTo(k * 6.4 * u, -33.6 * u); ctx.lineTo(k * 11.2 * u, -40.6 * u); ctx.closePath(); pintar(ctx, color, 0.7 * u); costura(ctx, u, "rgba(20,10,30,0.4)", [k * 2.2 * u, -38 * u, k * 6.2 * u, -35 * u, k * 9.8 * u, -40 * u]); });
  const botones = (ys) => ys.forEach((y) => { ovalo(ctx, 0, y * u, 1 * u, 1 * u, "#f1ede2", 0.45 * u); [-0.3, 0.3].forEach((o) => ovalo(ctx, o * u, y * u, 0.18 * u, 0.18 * u, INK, 0)); });
  const bolsillo = (x, y) => { ctx.beginPath(); ctx.moveTo((x - 3.6) * u, y * u); ctx.lineTo((x + 3.6) * u, y * u); ctx.lineTo((x + 3.4) * u, (y + 6) * u); ctx.lineTo(x * u, (y + 7.4) * u); ctx.lineTo((x - 3.4) * u, (y + 6) * u); ctx.closePath(); ctx.strokeStyle = "rgba(20,10,30,0.5)"; ctx.lineWidth = 0.5 * u; ctx.stroke(); costura(ctx, u, "rgba(255,255,255,0.45)", [(x - 3.2) * u, (y + 1) * u, (x + 3.2) * u, (y + 1) * u]); };
  if (c.chaleco) {
    ctx.beginPath(); ctx.moveTo(-7.6 * u, -42 * u); ctx.lineTo(0, -17 * u); ctx.lineTo(7.6 * u, -42 * u); ctx.quadraticCurveTo(0, -38 * u, -7.6 * u, -42 * u); ctx.closePath(); pintar(ctx, c.shirt, 0.7 * u);
    solapas(c.shirt); ovalo(ctx, 0, -31 * u, 0.9 * u, 0.9 * u, INK, 0);
    [-10, -4.5, 1].forEach((y) => ovalo(ctx, 0, y * u, 1.35 * u, 1.35 * u, "#3a2618", 0.5 * u));
    [-1, 1].forEach((k) => { linea(ctx, "rgba(0,0,0,0.35)", 0.6 * u, [k * 8 * u * b, -9 * u, k * 14.5 * u * b, -10 * u]); for (let y = -30; y < 0; y += 3.4) linea(ctx, "rgba(0,0,0,0.12)", 0.3 * u, [k * 4 * u, y * u, k * 14 * u * b, (y - 1.4) * u]); });   // punto del chaleco
  } else if (c.suit) {
    ctx.beginPath(); ctx.moveTo(-7.6 * u, -42 * u); ctx.lineTo(0, -20 * u); ctx.lineTo(7.6 * u, -42 * u); ctx.quadraticCurveTo(0, -38 * u, -7.6 * u, -42 * u); ctx.closePath(); pintar(ctx, "#f4f4f4", 0.7 * u);
    [-1, 1].forEach((k) => linea(ctx, INK, 0.6 * u, [k * 8.2 * u, -42 * u, k * 7 * u, -28 * u, 0, -19 * u]));
    botones([-13, -7]);
  } else if (c.tie) {
    solapas(tono(c.shirt, 0.18)); bolsillo(-9.5, -27); bolsillo(9.5, -27); botones([-9, -2]);
    linea(ctx, "#e8c24a", 0.8 * u, [7 * u, -28 * u, 12 * u, -28 * u]);
  } else if (c.scruffy) {
    if (nene >= 5) { solapas("#2f6f9a"); botones([-29, -24]); } else banda(nene >= 2 ? -36.5 : -32, tono(c.shirt, -0.22));
  } else if (c.bun) {
    solapas(tono(c.shirt, 0.25)); linea(ctx, "rgba(20,10,30,0.45)", 0.45 * u, [0, -37 * u, 0, -2 * u]); botones([-31, -23, -15, -7]);
    costura(ctx, u, "rgba(255,255,255,0.4)", [1.8 * u, -36 * u, 1.8 * u, 0]);
  } else if (mujer && !c.chandalRuskis) {
    ctx.beginPath(); ctx.moveTo(-7.8 * u, -42.8 * u); ctx.quadraticCurveTo(-5 * u, -35.4 * u, 0, -35 * u); ctx.quadraticCurveTo(5 * u, -35.4 * u, 7.8 * u, -42.8 * u); ctx.quadraticCurveTo(0, -38 * u, -7.8 * u, -42.8 * u); ctx.closePath(); pintar(ctx, c.skin, 0.65 * u);
    [-1, 1].forEach((k) => linea(ctx, "rgba(110,45,35,0.4)", 0.4 * u, [k * 1.2 * u, -38.4 * u, k * 3.4 * u, -39.4 * u, k * 6 * u, -40 * u]));   // clavículas
    if (c.melena) {   // collar: solo Rosa, que es un poco pija
      ctx.strokeStyle = "#e8c24a"; ctx.lineWidth = 0.55 * u; ctx.beginPath(); ctx.moveTo(-5.6 * u, -41 * u); ctx.quadraticCurveTo(0, -31 * u, 5.6 * u, -41 * u); ctx.stroke();
      ovalo(ctx, 0, -35.4 * u, 1.1 * u, 1.3 * u, "#e8c24a", 0.4 * u);
    }
  } else if (!c.chandal && !c.chandalRuskis && !c.capucha) { banda(-36.5, tono(c.shirt, -0.16)); if (!c.despeinado) bolsillo(9, -28); else { botones([-33, -29]); bolsillo(-9, -26); } }
  if (c.tie) {
    ctx.beginPath(); ctx.moveTo(-2.3 * u, -38 * u); ctx.lineTo(2.3 * u, -38 * u); ctx.lineTo(1.5 * u, -34.6 * u); ctx.lineTo(3.8 * u, -18 * u); ctx.lineTo(0, -13 * u); ctx.lineTo(-3.8 * u, -18 * u); ctx.lineTo(-1.5 * u, -34.6 * u); ctx.closePath(); pintar(ctx, c.tie, 0.7 * u);
    linea(ctx, INK, 0.5 * u, [-1.7 * u, -34.6 * u, 1.7 * u, -34.6 * u]);
    [-30, -25, -20].forEach((y) => linea(ctx, "rgba(255,255,255,0.35)", 0.5 * u, [-2.4 * u, (y + 2) * u, 2.2 * u, (y - 1) * u]));
  }
  if (c.cazadora) {   // cazadora corta abierta sobre la camiseta
    [-1, 1].forEach((k) => {
      ctx.beginPath(); ctx.moveTo(k * 7.6 * u, -42.6 * u); ctx.bezierCurveTo(k * 15 * u, -42 * u, k * m.hombro, -38 * u, k * m.hombro, -32 * u);
      ctx.bezierCurveTo(k * m.hombro, -26 * u, k * m.cint, -20 * u, k * m.cint * 1.04, -7 * u); ctx.lineTo(k * 5.6 * u, -6 * u); ctx.quadraticCurveTo(k * 4 * u, -24 * u, k * 7.6 * u, -42.6 * u); ctx.closePath(); pintar(ctx, c.cazadora, 0.9 * u);
      ctx.beginPath(); ctx.moveTo(k * 7.2 * u, -43 * u); ctx.lineTo(k * 13 * u, -40 * u); ctx.lineTo(k * 8.4 * u, -30.5 * u); ctx.lineTo(k * 6 * u, -33 * u); ctx.closePath(); pintar(ctx, tono(c.cazadora, 0.16), 0.7 * u);
      linea(ctx, "#c9ccd6", 0.55 * u, [k * 6.4 * u, -27 * u, k * 6 * u, -8 * u]);
      linea(ctx, "#c9ccd6", 0.6 * u, [k * 8.4 * u, -15 * u, k * 13 * u, -17 * u]);   // cremallera del bolsillo
      costura(ctx, u, "rgba(255,255,255,0.35)", [k * m.cint * 0.95, -9 * u, k * 6.4 * u, -8 * u]);
    });
  }
}

// ---------- cara ----------
function formaCara(ctx, u, c) {
  const { b, mujer } = medidas(c), ancha = c.papada || b > 1.25, j = ancha ? 1.1 : mujer ? 0.84 : 1;
  ctx.beginPath(); ctx.moveTo(-19 * u, -62 * u);
  ctx.bezierCurveTo(-19 * u, -73.6 * u, -10.5 * u, -83 * u, 0, -83 * u);
  ctx.bezierCurveTo(10.5 * u, -83 * u, 19 * u, -73.6 * u, 19 * u, -62 * u);
  ctx.bezierCurveTo(19 * u, -56 * u, 18 * u * j, -52 * u, 15.6 * u * j, -48.5 * u);   // pómulo y mandíbula
  ctx.bezierCurveTo(12 * u * j, -44 * u, 7 * u * j, -40.6 * u, 0, -40.6 * u);
  ctx.bezierCurveTo(-7 * u * j, -40.6 * u, -12 * u * j, -44 * u, -15.6 * u * j, -48.5 * u);
  ctx.bezierCurveTo(-18 * u * j, -52 * u, -19 * u, -56 * u, -19 * u, -62 * u); ctx.closePath();
}
const IRIS = { rosa: "#6b4a2a", felipe: "#4a6b45", sindy: "#3d2616", jambo: "#5a4630", padre: "#4a6f8f", conchaqueton: "#5a6b7a", novia: "#3a2412" };
function ojos(ctx, u, c, st, quien) {
  const { expr, blink, lookX, nene } = st, mujer = !!c.lashes, alm = !!c.almendrados;
  [-1, 1].forEach((s) => {
    const cx = s * 8.2 * u, cy = -63.4 * u, rx = (alm ? 5.6 : 4.8) * u, punta = (alm ? 2.1 : 0) * u;   // punta: el extremo de fuera, más alto
    let up = alm ? 3 : 4.6, down = alm ? 2.3 : 3.6;
    if (expr === "cansado") up *= 0.45; else if (expr === "sorprendido") { up *= 1.3; down *= 1.2; } else if (expr === "chulo") up *= 0.65; else if (expr === "feliz") down *= 0.55; else if (expr === "enfadado") up *= 0.85;
    if (c.scruffy && nene < 4 && expr !== "sorprendido") up = Math.min(up, 1.8);
    const k = 1 - blink, uy = up * u * k, dy = down * u * Math.max(0.15, k);
    const skx = expr === "enfadado" ? -s * 1 * u : expr === "triste" ? s * 1 * u : 0;
    const ext = [cx + s * rx, cy - punta], int = [cx - s * rx, cy + punta * 0.35];
    const [izq, der] = s < 0 ? [ext, int] : [int, ext];
    const arriba = () => ctx.bezierCurveTo(cx - rx * 0.62 + skx * 0.3, cy - uy * 1.33 - skx * s * 0.7, cx + rx * 0.62 + skx * 0.3, cy - uy * 1.33 + skx * s * 0.7, der[0], der[1]);
    const contorno = () => { ctx.beginPath(); ctx.moveTo(izq[0], izq[1]); arriba(); ctx.bezierCurveTo(cx + rx * 0.6, cy + dy * 1.3, cx - rx * 0.6, cy + dy * 1.3, izq[0], izq[1]); ctx.closePath(); };
    ovalo(ctx, cx, cy - 0.4 * u, rx * 1.3, 6 * u, "rgba(130,60,55,0.11)", 0);   // cuenca
    if (c.scruffy && nene < 4 && expr !== "sorprendido") {   // párpados caídos del Nene (su estado normal es de sueño)
      ctx.beginPath(); ctx.ellipse(cx, cy, rx * 1.08, 4.9 * u, 0, Math.PI, TAU); ctx.closePath(); pintar(ctx, "#a9785a", 0.45 * u);
    }
    if (uy + dy > 1.2 * u) {
      contorno(); pintar(ctx, "#fbf9f4", 0);
      ctx.save(); ctx.clip();
      const ix = cx + lookX * 1.6 * u, iy = cy + 0.1 * u, ri = (alm ? 2.6 : 2.9) * u;
      ovalo(ctx, ix, iy, ri, ri, IRIS[quien] || "#4a3222", 0.45 * u);
      ovalo(ctx, ix, iy + 0.7 * u, ri * 0.72, ri * 0.55, "rgba(255,210,150,0.22)", 0);
      ovalo(ctx, ix, iy, ri * 0.5, ri * 0.5, "#0b0b10", 0);
      ovalo(ctx, ix + 1 * u, iy - 1.05 * u, 0.78 * u, 0.78 * u, "#ffffff", 0);
      ovalo(ctx, ix - 1.05 * u, iy + 1.05 * u, 0.36 * u, 0.36 * u, "rgba(255,255,255,0.8)", 0);
      linea(ctx, "rgba(70,60,110,0.22)", 1.8 * u, [izq[0], cy - uy * 0.75, cx, cy - uy * 1.25, der[0], cy - uy * 0.75]);
      ovalo(ctx, cx - s * rx * 0.86, cy + punta * 0.3, 0.8 * u, 0.6 * u, "rgba(220,110,110,0.6)", 0);   // lagrimal
      ctx.restore();
      contorno(); ctx.strokeStyle = "rgba(60,30,30,0.55)"; ctx.lineWidth = 0.45 * u; ctx.stroke();
    }
    ctx.strokeStyle = INK; ctx.lineWidth = (mujer ? 1.45 : 1.1) * u; ctx.lineCap = "round"; ctx.beginPath(); ctx.moveTo(izq[0], izq[1]); arriba(); ctx.stroke();
    if (alm) linea(ctx, INK, 1.15 * u, [ext[0], ext[1], ext[0] + s * 1.5 * u, ext[1] - 0.9 * u]);
    if (blink < 0.6 && !alm) linea(ctx, "rgba(100,45,35,0.55)", 0.45 * u, [cx - s * rx * 0.6, cy - uy - (alm ? 0.8 : 1.4) * u, cx + s * rx * 0.15, cy - uy - (alm ? 1.5 : 2.3) * u, cx + s * rx * 0.95, cy - uy * 0.7 - 1.1 * u]);
    linea(ctx, "rgba(100,45,35,0.3)", 0.4 * u, [cx - rx * 0.7, cy + dy + 1.2 * u, cx, cy + dy + 2 * u, cx + rx * 0.75, cy + dy + 0.9 * u]);   // bolsa
    if (mujer) [[1, -0.1, 2.2, -1.4], [0.72, -0.55, 1.6, -2.1], [0.36, -0.85, 0.8, -2.2], [0, -1, 0.2, -1.8]].forEach(([px, py, ox, oy]) => {
      const x = cx + s * rx * px, y = cy - punta * px + uy * py;
      linea(ctx, INK, 0.55 * u, [x, y, x + s * ox * 0.6 * u, y + oy * 0.3 * u, x + s * ox * u, y + oy * u * Math.max(0.4, k)]);
    });
    if (c.scruffy && nene < 4) {
      linea(ctx, `rgba(70,40,95,${nene === 3 ? 0.35 : 0.7})`, 1.2 * u, [cx - 4.6 * u, cy + 4.2 * u, cx, cy + 6.8 * u, cx + 4.6 * u, cy + 4.2 * u]);
    } else if (expr === "cansado") linea(ctx, "rgba(90,60,120,0.5)", 0.8 * u, [cx - 3.6 * u, cy + 4.6 * u, cx, cy + 6.2 * u, cx + 3.6 * u, cy + 4.6 * u]);
    // ceja: relleno que se afina hacia fuera, con pelos
    const incl = { enfadado: 0.38, triste: -0.32, chulo: s === 1 ? -0.22 : 0.08, cansado: -0.1, sorprendido: -0.05, feliz: -0.06 }[expr] ?? 0.02;
    const alto = expr === "sorprendido" ? 11 : expr === "enfadado" ? 6.6 : expr === "chulo" && s === 1 ? 10 : 8.2;
    ctx.save(); ctx.translate(cx, cy - alto * u); ctx.rotate(-s * incl); ctx.scale(s, 1);
    const gr = mujer ? 1.1 : c.scruffy || c.barba ? 2.3 : 1.85, color = c.cejas || (["#f1f1f4", "#8a8f9a"].includes(c.hair) ? tono(c.hair, -0.35) : tono(c.hair, -0.1));
    ctx.beginPath(); ctx.moveTo(-4.8 * u, 0.5 * u); ctx.quadraticCurveTo(0.6 * u, -(mujer ? 2.4 : 1.8) * u - gr * u * 0.4, 5.6 * u, 0.5 * u); ctx.quadraticCurveTo(0.6 * u, -(mujer ? 2.4 : 1.8) * u + gr * u * 0.75, -4.6 * u, 0.5 * u + gr * u * 0.75); ctx.closePath();
    pintar(ctx, color, 0.35 * u);
    if (!mujer) for (let i = -4; i < 5; i += 1.5) linea(ctx, color, 0.35 * u, [i * u, -0.2 * u, (i + 1.1) * u, -1.6 * u]);
    ctx.restore();
  });
}
function nariz(ctx, u, c) {
  const gorda = c.papada || (c.belly || 1) > 1.15 ? 1.22 : c.lashes ? 0.8 : 1;
  ctx.beginPath(); ctx.moveTo(0.8 * u, -62.5 * u); ctx.quadraticCurveTo(2.4 * u, -57 * u, 3.8 * u * gorda, -54.4 * u); ctx.quadraticCurveTo(3 * u, -52.6 * u, 0.6 * u, -52.8 * u); ctx.quadraticCurveTo(1.4 * u, -57 * u, 0.8 * u, -62.5 * u); ctx.closePath(); pintar(ctx, "rgba(140,55,45,0.17)", 0);   // lado en sombra
  linea(ctx, "rgba(120,50,35,0.6)", 0.55 * u, [1 * u, -62 * u, 1.9 * u * gorda, -58 * u, 3.1 * u * gorda, -55.6 * u]);
  ovalo(ctx, 0, -55 * u, 2.8 * u * gorda, 2.3 * u * gorda, "rgba(215,110,90,0.24)", 0);
  linea(ctx, "rgba(95,35,30,0.85)", 0.65 * u, [3.1 * u * gorda, -55.6 * u, 3.9 * u * gorda, -53 * u, 1.3 * u, -53.2 * u]);
  linea(ctx, "rgba(95,35,30,0.75)", 0.55 * u, [-1.3 * u, -53.2 * u, -3.9 * u * gorda, -53 * u, -3.1 * u * gorda, -55.6 * u]);
  linea(ctx, "rgba(95,35,30,0.8)", 0.55 * u, [-1.3 * u, -53.2 * u, 0, -52 * u, 1.3 * u, -53.2 * u]);
  [-1, 1].forEach((s) => ovalo(ctx, s * 1.9 * u * gorda, -53.3 * u, 0.85 * u, 0.45 * u, "rgba(80,25,25,0.75)", 0, s * 0.3));   // orificios
  ovalo(ctx, -0.7 * u, -55.8 * u, 0.9 * u, 0.7 * u, "rgba(255,255,255,0.45)", 0);
}
// El bigote va con cualquier boca (31/12/2026: con la boca de sorpresa, en «o», el Nene salía sin bigote).
function bigote(ctx, u, my) {
    ctx.beginPath(); ctx.moveTo(-10.2 * u, my - 0.6 * u); ctx.quadraticCurveTo(-5.5 * u, my - 6.6 * u, 0, my - 4.2 * u); ctx.quadraticCurveTo(5.5 * u, my - 6.6 * u, 10.2 * u, my - 0.6 * u);
    ctx.quadraticCurveTo(5 * u, my - 2.8 * u, 0, my - 2.2 * u); ctx.quadraticCurveTo(-5 * u, my - 2.8 * u, -10.2 * u, my - 0.6 * u); pintar(ctx, "#2a1c14", 0.7 * u);
    [-1, 1].forEach((k) => [2, 4, 6, 8].forEach((x) => linea(ctx, "rgba(255,255,255,0.22)", 0.35 * u, [k * x * 0.7 * u, my - 4.2 * u, k * (x + 1.2) * u, my - 2.4 * u])));
}
function boca(ctx, u, c, st) {
  const { expr } = st, f = st.forma, my = -47.6 * u, open = f.open;
  const labio = c.labios || (c.lashes ? tono(c.skin, -0.28) : tono(c.skin, -0.22)), ancho = (c.lashes ? 0.95 : 1.03);
  ctx.save(); ctx.lineJoin = "round"; ctx.lineCap = "round";
  linea(ctx, "rgba(120,50,35,0.3)", 0.4 * u, [-0.9 * u, -51.6 * u, -1.2 * u, -50.2 * u]); linea(ctx, "rgba(120,50,35,0.3)", 0.4 * u, [0.9 * u, -51.6 * u, 1.2 * u, -50.2 * u]);   // surco
  if (open > 0.06) {
    const h = (1.6 + open * 7.4) * u, w = 7.2 * f.wide * u * ancho;
    const top = my - h * 0.28, bot = my + h * 0.76;
    const hueco = () => { ctx.beginPath(); ctx.moveTo(-w, my); ctx.bezierCurveTo(-w * 0.55, top - 0.5 * u, -w * 0.2, top - 0.2 * u, 0, top + 0.5 * u); ctx.bezierCurveTo(w * 0.2, top - 0.2 * u, w * 0.55, top - 0.5 * u, w, my); ctx.bezierCurveTo(w * 0.7, bot + h * 0.12, -w * 0.7, bot + h * 0.12, -w, my); ctx.closePath(); };
    hueco(); ctx.strokeStyle = INK; ctx.lineWidth = 3 * u; ctx.stroke(); ctx.strokeStyle = labio; ctx.lineWidth = 2 * u; ctx.stroke(); pintar(ctx, "#4a0f1c", 0);
    ctx.save(); ctx.clip();
    if (f.tongue > 0.05) { const ty = bot - h * (f.tongue >= 0.95 && open < 0.7 ? 0.32 : 0.08); ovalo(ctx, 0, ty, w * 0.68, h * 0.34 * (0.5 + 0.5 * f.tongue), "#d9576a", 0); linea(ctx, "#a8374a", 0.4 * u, [0, ty - h * 0.14, 0, ty + h * 0.2]); }
    if (f.teeth > 0.2) {
      const alto = Math.max(1.2 * u, Math.min(2.5 * u, h * 0.3 * (0.6 + 0.4 * f.teeth)));
      const fila = (y, dir, n) => { const a = w * 1.6 / n; for (let i = 0; i < n; i++) { rr(ctx, -w * 0.8 + i * a + 0.1 * u, dir > 0 ? y : y - alto, a - 0.2 * u, alto, 0.55 * u); pintar(ctx, "#fdfaf0", 0.28 * u); } };
      if (c.gapTeeth) [-0.52, 0.02, 0.5].forEach((p, i) => { rr(ctx, w * p - w * 0.11, top - 0.6 * u, w * 0.22, alto + (i === 1 ? 0.5 * u : 0), 0.55 * u); pintar(ctx, "#f7f0d8", 0.4 * u); });
      else { fila(top - 0.1 * u, 1, 6); if (f.teeth > 0.6 && open > 0.35) fila(bot + h * 0.06, -1, 6); }
    }
    if (f.lipBite > 0.5) { rr(ctx, -w, my + h * 0.16, w * 2, h, 2 * u); pintar(ctx, labio, 0.5 * u); }
    ctx.restore();
    hueco(); ctx.strokeStyle = INK; ctx.lineWidth = 0.55 * u; ctx.stroke();
    linea(ctx, "rgba(90,35,30,0.45)", 0.5 * u, [-3 * u, bot + 2.3 * u, 0, bot + 3.1 * u, 3 * u, bot + 2.3 * u]);
  } else {
    const press = f.press > 0.5;
    let dl = { feliz: -2.4, enfadado: 1.7, triste: 2.4, cansado: 0.8 }[expr] ?? -0.8, dr = dl;   // altura de las comisuras
    if (expr === "chulo") { dl = 0.8; dr = -2.6; }
    const w = (press ? 5.6 : 6.4) * u * ancho;
    if (expr === "sorprendido" && !press) { ovalo(ctx, 0, my + 0.5 * u, 3.2 * u, 3.8 * u, labio, 0.65 * u); ovalo(ctx, 0, my + 0.6 * u, 1.9 * u, 2.6 * u, "#4a0f1c", 0.4 * u); if (c.mustache) bigote(ctx, u, my); ctx.restore(); return; }
    const grueso = press ? 0.6 : 1, yl = my + dl * u, yr = my + dr * u;
    const medio = (yl + yr) / 2 * 0.25 + my * 0.75 - (dl + dr) * 0.2 * u;
    ctx.beginPath(); ctx.moveTo(-w, yl); ctx.bezierCurveTo(-w * 0.55, medio - 2.4 * u * grueso, -w * 0.2, medio - 2.2 * u * grueso, 0, medio - 1.2 * u * grueso); ctx.bezierCurveTo(w * 0.2, medio - 2.2 * u * grueso, w * 0.55, medio - 2.4 * u * grueso, w, yr); ctx.quadraticCurveTo(0, medio + 0.9 * u, -w, yl); ctx.closePath(); pintar(ctx, labio, 0.4 * u);
    ctx.beginPath(); ctx.moveTo(-w * 0.86, yl + 0.4 * u); ctx.quadraticCurveTo(0, medio + 0.9 * u, w * 0.86, yr + 0.4 * u); ctx.quadraticCurveTo(0, medio + 5 * u * grueso, -w * 0.86, yl + 0.4 * u); ctx.closePath(); pintar(ctx, tono(c.labios || c.skin, c.labios ? 0.12 : -0.1), 0.35 * u);
    linea(ctx, INK, 0.75 * u, [-w, yl, 0, medio + 0.9 * u, w, yr]);
    linea(ctx, "rgba(95,35,30,0.7)", 0.5 * u, [-w - 0.4 * u, yl - 1.1 * u, -w - 0.2 * u, yl, -w - 0.5 * u, yl + 0.9 * u]);
    linea(ctx, "rgba(95,35,30,0.7)", 0.5 * u, [w + 0.4 * u, yr - 1.1 * u, w + 0.2 * u, yr, w + 0.5 * u, yr + 0.9 * u]);
    ovalo(ctx, 0, medio + 2.3 * u * grueso, 2 * u, 0.55 * u, "rgba(255,255,255,0.32)", 0);
  }
  if (c.mustache) bigote(ctx, u, my);
  ctx.restore();
}

// ---------- pelo ----------
function mechones(ctx, u, color, lista, lw = 0.6) { lista.forEach((p) => linea(ctx, color, lw * u, p.map((v) => v * u))); }
function pelo(ctx, u, c) {
  const oscuro = "rgba(0,0,0,0.32)", brillo = "rgba(255,255,255,0.26)", mujer = !!c.lashes;
  ctx.save(); formaCara(ctx, u, c); ctx.clip();
  ctx.fillStyle = c.hair;
  if (c.bald) {
    [-1, 1].forEach((k) => { ctx.beginPath(); ctx.moveTo(k * 22 * u, -52 * u); ctx.lineTo(k * 15 * u, -52 * u); ctx.quadraticCurveTo(k * 17 * u, -62 * u, k * 14 * u, -69 * u); ctx.lineTo(k * 22 * u, -71 * u); ctx.fill(); });
    ovalo(ctx, -5 * u, -76 * u, 5 * u, 2.4 * u, "rgba(255,255,255,0.3)", 0, -0.35);
  } else if (c.entradas) { [-1, 1].forEach((k) => { ctx.beginPath(); ctx.moveTo(k * 20.5 * u, -47 * u); ctx.quadraticCurveTo(k * 21.5 * u, -68 * u, k * 14 * u, -76 * u); ctx.quadraticCurveTo(k * 16.5 * u, -66 * u, k * 16 * u, -50 * u); ctx.fill(); }); }
  else if (c.media) {
    ctx.beginPath(); ctx.moveTo(-22 * u, -52 * u); ctx.lineTo(-22 * u, -86 * u); ctx.lineTo(22 * u, -86 * u); ctx.lineTo(22 * u, -52 * u); ctx.lineTo(17.6 * u, -56 * u);
    ctx.quadraticCurveTo(17 * u, -72 * u, 9 * u, -76 * u); ctx.quadraticCurveTo(-3 * u, -69 * u, -16.6 * u, -68 * u); ctx.quadraticCurveTo(-18 * u, -60 * u, -22 * u, -52 * u); ctx.fill();
  } else {
    ctx.beginPath(); ctx.moveTo(-21 * u, -58 * u); ctx.lineTo(-21 * u, -86 * u); ctx.lineTo(21 * u, -86 * u); ctx.lineTo(21 * u, -58 * u); ctx.lineTo(17.6 * u, -60 * u);
    ctx.quadraticCurveTo(16.8 * u, -70 * u, 12 * u, -74.6 * u); ctx.quadraticCurveTo(5 * u, -72 * u, -2 * u, -73.6 * u); ctx.quadraticCurveTo(-12 * u, -72 * u, -17.6 * u, -62 * u); ctx.lineTo(-21 * u, -58 * u); ctx.fill();
  }
  ctx.restore();
  if (c.bun) {
    ovalo(ctx, 0, -87.5 * u, 9.5 * u, 7.4 * u, c.hair, 0.95 * u);
    mechones(ctx, u, oscuro, [[-6, -89, 0, -95, 6, -89], [-4, -86, 1, -91, 5, -85], [-8, -86, -2, -84, 3, -82]]);
    linea(ctx, "#7a3a5a", 1.2 * u, [-7 * u, -82 * u, 0, -80.5 * u, 7 * u, -82 * u]);
    [-1, 1].forEach((k) => { ctx.beginPath(); ctx.moveTo(k * 18.6 * u, -73 * u); ctx.quadraticCurveTo(k * 24 * u, -58 * u, k * 20 * u, -47 * u); ctx.quadraticCurveTo(k * 17 * u, -58 * u, k * 15 * u, -68 * u); ctx.closePath(); pintar(ctx, c.hair, 0.8 * u); });
  }
  formaCara(ctx, u, c); ctx.lineWidth = 1.1 * u; ctx.strokeStyle = INK; ctx.stroke();
  if (!c.bald && !c.entradas) {
    ctx.beginPath(); ctx.moveTo(-19.4 * u, -62 * u); ctx.bezierCurveTo(-23 * u, -93 * u, 23 * u, -93 * u, 19.4 * u, -62 * u);
    ctx.bezierCurveTo(19 * u, -84 * u, -19 * u, -84 * u, -19.4 * u, -62 * u); ctx.closePath(); pintar(ctx, c.hair, 0);
    ctx.beginPath(); ctx.moveTo(-19.4 * u, -62 * u); ctx.bezierCurveTo(-23 * u, -93 * u, 23 * u, -93 * u, 19.4 * u, -62 * u); ctx.strokeStyle = INK; ctx.lineWidth = 1.1 * u; ctx.stroke();
    mechones(ctx, u, oscuro, [[-16, -72, -12, -82, -2, -83.6], [16, -71, 13, -81, 4, -83.6], [-2, -76, 5, -79, 11, -75], [-12, -74, -10, -78, -5, -80], [13, -76, 11, -79, 7, -81], [-7, -75, 0, -80, 6, -83]]);
    mechones(ctx, u, brillo, [[-13, -79, -7, -84, 1, -84.6], [-9, -77, -5, -80.5, 0, -81], [8, -83, 13, -80, 15, -76]], 0.8);
  } else if (c.entradas) {
    ctx.beginPath(); ctx.moveTo(-12 * u, -78 * u); ctx.quadraticCurveTo(0, -88 * u, 12 * u, -78 * u); ctx.quadraticCurveTo(0, -80 * u, -12 * u, -78 * u); pintar(ctx, c.hair, 0.65 * u);
    mechones(ctx, u, oscuro, [[-8, -80, 0, -85, 8, -80]]);
  }
  if (c.despeinado) pelosRevueltos(ctx, u, c.hair);
  if (mujer && c.media) {
    mechones(ctx, u, oscuro, [[10, -81, -1, -72, -15, -69], [12, -78, 7, -73, -1, -71], [-4, -84, -13, -79, -17, -70]]);
    mechones(ctx, u, brillo, [[8, -84, -3, -80, -13, -73]], 1.2);
  }
}
function mediaMelenaAtras(ctx, u, c) {
  ctx.beginPath(); ctx.moveTo(0, -88 * u); ctx.bezierCurveTo(27 * u, -89 * u, 25 * u, -60 * u, 25.5 * u, -40 * u);
  ctx.quadraticCurveTo(24 * u, -33 * u, 14 * u, -37 * u); ctx.lineTo(-14 * u, -37 * u); ctx.quadraticCurveTo(-24 * u, -33 * u, -25.5 * u, -40 * u); ctx.bezierCurveTo(-25 * u, -60 * u, -27 * u, -89 * u, 0, -88 * u); ctx.closePath();
  pintar(ctx, c.hair, 0.95 * u);
  [-1, 1].forEach((k) => mechones(ctx, u, "rgba(255,255,255,0.2)", [[k * 21, -68, k * 24, -54, k * 22, -38], [k * 18, -58, k * 21, -48, k * 19, -39]], 0.8));
}

// barba cerrada de Felipe: patillas, mandíbula y mentón, con la boca despejada
function barba(ctx, u, c) {
  ctx.beginPath(); ctx.moveTo(-19 * u, -63 * u);
  [[-21, -54], [-18.6, -49], [-18.4, -45], [-14.6, -44.6], [-12, -40], [-8, -40.6], [-4, -37], [0, -39], [4.6, -36.8], [8, -40.8], [12.6, -40], [14.6, -45], [18.6, -45.6], [18.8, -50], [21, -55], [19, -63]].forEach(([x, y]) => ctx.lineTo(x * u, y * u));
  ctx.lineTo(16.6 * u, -61 * u); ctx.bezierCurveTo(16 * u, -52 * u, 11 * u, -52.6 * u, 7 * u, -52 * u); ctx.quadraticCurveTo(0, -54 * u, -7 * u, -52 * u); ctx.bezierCurveTo(-11 * u, -52.6 * u, -16 * u, -52 * u, -16.6 * u, -61 * u); ctx.closePath();
  pintar(ctx, c.barba, 0.9 * u);
  mechones(ctx, u, "rgba(255,255,255,0.22)", [[-18, -56, -17, -51, -15, -47], [-13, -49, -12, -45, -9, -42], [18, -56, 17, -51, 15, -47], [13, -49, 12, -45, 9, -42], [-6, -42, -3, -39.6, 0, -41], [6, -42, 4, -39.6, 2, -40], [-11, -46, -9, -44, -7, -42.6]], 0.45);
  mechones(ctx, u, "rgba(0,0,0,0.25)", [[-15, -52, -13, -47, -10, -45], [15, -52, 13, -47, 10, -45], [-3, -41.4, -1, -40, 0, -38.6]], 0.45);
  ovalo(ctx, 0, -46.8 * u, 7.8 * u, 4.6 * u, tono(c.skin, -0.04), 0);
}
function bigoteBarba(ctx, u, c) {
  ctx.beginPath(); ctx.moveTo(-9 * u, -48.4 * u); ctx.quadraticCurveTo(-6 * u, -52.8 * u, 0, -51 * u); ctx.quadraticCurveTo(6 * u, -52.8 * u, 9 * u, -48.4 * u); ctx.quadraticCurveTo(4.6 * u, -50.4 * u, 0, -49.4 * u); ctx.quadraticCurveTo(-4.6 * u, -50.4 * u, -9 * u, -48.4 * u); ctx.closePath(); pintar(ctx, c.barba, 0.6 * u);
}

// ---------- cabeza ----------
/** Coloca el espacio de la cabeza (centro (0,-62)) sobre el cuello, con su inclinación. */
export function enCabeza(ctx, u, c, st) {
  ctx.translate(0, st.talk ? -Math.abs(Math.sin(st.t * 9)) * st.forma.open * 1.2 * u : 0);
  ctx.translate(0, -PROP.BARBILLA * u); ctx.rotate(st.headRot + (st.telefono ? 0.07 : 0));
  const k = PROP.CABEZA * (c.cabezon || 1); ctx.scale(k, k); ctx.translate(0, CAB_Y * u);
}
function cabeza(ctx, u, c, st, quien) {
  const { expr, t, giro = 0 } = st;
  ctx.save(); enCabeza(ctx, u, c, st);
  accCapuchaAtras(ctx, u, c);
  if (c.media) mediaMelenaAtras(ctx, u, c);
  if (c.melena) [-1, 1].forEach((k) => mechones(ctx, u, "rgba(255,255,255,0.2)", [[k * 21, -72, k * 26, -55, k * 25, -41], [k * 17, -60, k * 22, -50, k * 19, -39]], 0.8));
  [-1, 1].forEach((s) => {   // orejas con hélice, concha y lóbulo
    if (giro && s === -Math.sign(giro)) return;
    const x = s * (19.6 - Math.abs(giro) * 3);
    ovalo(ctx, x * u, -59.5 * u, 3.9 * u, 5.8 * u, c.skin, 0.95 * u, s * 0.12);
    ovalo(ctx, (x + s * 0.8) * u, -59 * u, 1.6 * u, 2.6 * u, "rgba(140,50,45,0.25)", 0, s * 0.12);
    linea(ctx, "rgba(120,50,40,0.75)", 0.6 * u, [(x - s * 0.4) * u, -63.4 * u, (x + s * 3.2) * u, -61.4 * u, (x + s * 0.4) * u, -56.6 * u]);
    linea(ctx, "rgba(120,50,40,0.6)", 0.5 * u, [(x - s * 0.8) * u, -60.4 * u, (x + s * 1.2) * u, -58.6 * u, (x - s * 0.6) * u, -57.2 * u]);
  });
  formaCara(ctx, u, c); pintar(ctx, c.skin, 0);
  ctx.save(); formaCara(ctx, u, c); ctx.clip();
  ctx.fillStyle = "rgba(150,55,50,0.14)"; ctx.beginPath(); ctx.rect(-25 * u, -90 * u, 50 * u, 55 * u); ctx.ellipse(-4.5 * u, -64 * u, 20 * u, 22.4 * u, 0, 0, TAU); ctx.fill("evenodd");
  [-1, 1].forEach((s) => {
    ovalo(ctx, s * 12.2 * u, -54.6 * u, 5 * u, 3.2 * u, "rgba(225,90,90,0.13)", 0);   // pómulo
    ovalo(ctx, s * 12 * u, -57.4 * u, 4 * u, 1.6 * u, "rgba(255,255,255,0.14)", 0, -s * 0.3);
    linea(ctx, "rgba(140,55,45,0.22)", 0.6 * u, [s * 16.6 * u, -55 * u, s * 13 * u, -49.6 * u, s * 10.4 * u, -47.6 * u]);
  });
  ovalo(ctx, -2 * u, -74 * u, 9 * u, 4 * u, "rgba(255,255,255,0.12)", 0);   // frente
  ovalo(ctx, 0, -42.8 * u, 4.4 * u, 1.6 * u, "rgba(255,255,255,0.18)", 0);   // mentón
  ctx.restore();
  pelo(ctx, u, c);
  ctx.save(); ctx.translate(giro * 3.2 * u, 0);   // tres cuartos: los rasgos se van hacia el lado al que mira
  nariz(ctx, u, c);
  ojos(ctx, u, c, st, quien);
  if (c.glasses) {
    [-1, 1].forEach((s) => { rr(ctx, s * 8.2 * u - 6.6 * u, -68.8 * u, 13.2 * u, 11 * u, 3.8 * u); pintar(ctx, "rgba(190,225,255,0.16)", 0.95 * u); linea(ctx, "rgba(255,255,255,0.75)", 0.65 * u, [s * 8.2 * u - 4.6 * u, -65.4 * u, s * 8.2 * u - 2 * u, -67.6 * u]); linea(ctx, INK, 0.75 * u, [s * 14.8 * u, -65 * u, s * 19 * u, -61.5 * u]); });
    linea(ctx, INK, 0.9 * u, [-1.6 * u, -64 * u, 0, -65.6 * u, 1.6 * u, -64 * u]);
  }
  if (c.scruffy) melenaDelante(ctx, u, c, st);
  if (c.mofletes) [-1, 1].forEach((k) => ovalo(ctx, k * 12.5 * u, -53 * u, 5 * u, 3.4 * u, "rgba(215,105,95,0.28)", 0));
  if (c.barba) barba(ctx, u, c);
  boca(ctx, u, c, st);
  if (c.barba) bigoteBarba(ctx, u, c);
  if (c.aros) [-1, 1].forEach((k) => { ctx.strokeStyle = INK; ctx.lineWidth = 1.9 * u; ctx.beginPath(); ctx.arc(k * 20.3 * u, -50.6 * u, 3.6 * u, 0, TAU); ctx.stroke(); ctx.strokeStyle = "#e8c24a"; ctx.lineWidth = 1 * u; ctx.stroke(); });
  if (c.papada) linea(ctx, "rgba(60,30,20,0.55)", 0.9 * u, [-9 * u, -43.4 * u, 0, -39.4 * u, 9 * u, -43.4 * u]);
  if ((c.belly || 1) > 1.25 || c.bun || c.tie) {   // edad: arrugas de frente, patas de gallo y surcos
    [-72.4, -74.8].forEach((y) => linea(ctx, "rgba(110,50,40,0.28)", 0.45 * u, [-7 * u, y * u, 0, (y - 1.2) * u, 7 * u, y * u]));
    [-1, 1].forEach((s) => { linea(ctx, "rgba(110,50,40,0.4)", 0.4 * u, [s * 14 * u, -63.4 * u, s * 16.4 * u, -64.4 * u]); linea(ctx, "rgba(110,50,40,0.4)", 0.4 * u, [s * 14 * u, -62 * u, s * 16.4 * u, -61 * u]); linea(ctx, "rgba(110,50,40,0.32)", 0.5 * u, [s * 4.6 * u, -54 * u, s * 8.6 * u, -51 * u, s * 8.4 * u, -46.6 * u]); });
  }
  if (expr === "enfadado") ovalo(ctx, 0, -59 * u, 17 * u, 18 * u, "rgba(220,60,60,0.15)", 0);
  if (expr === "feliz") [-1, 1].forEach((s) => ovalo(ctx, s * 12.5 * u, -54 * u, 4 * u, 2.6 * u, "rgba(255,120,130,0.3)", 0));
  if (expr === "sorprendido") { ctx.beginPath(); ctx.moveTo(20 * u, -80 * u); ctx.quadraticCurveTo(24 * u, -74 * u, 20 * u, -70 * u); ctx.quadraticCurveTo(16 * u, -74 * u, 20 * u, -80 * u); pintar(ctx, "#9fd8f5", 0.7 * u); }
  if (expr === "triste") ovalo(ctx, 10 * u, -55 * u + ((t * 9) % 7) * u, 1.4 * u, 2.2 * u, "#9fd8f5", 0.35 * u);
  accCabeza(ctx, u, c);
  ctx.restore();
  ctx.restore();
}
// Melena heavy del Nene (y su arreglo por niveles): igual que siempre, con mechones marcados.
function melenaDelante(ctx, u, c, st) {
  const sw = st.melenaSway * u, nene = st.nene;
  ctx.fillStyle = c.hair; ctx.strokeStyle = INK; ctx.lineWidth = 0.9 * u; ctx.lineJoin = "round";
  if (nene === 4) { ctx.beginPath(); ctx.moveTo(17 * u, -76 * u); ctx.quadraticCurveTo(34 * u + sw * 0.4, -74 * u, 30 * u + sw, -44 * u); ctx.quadraticCurveTo(24 * u + sw * 0.6, -56 * u, 19 * u, -64 * u); ctx.closePath(); ctx.fill(); ctx.stroke(); }
  ctx.beginPath();
  if (nene >= 5) { ctx.moveTo(-20 * u, -62 * u); ctx.bezierCurveTo(-25 * u, -90 * u, 22 * u, -94 * u, 20.5 * u, -62 * u); ctx.quadraticCurveTo(18 * u, -72 * u, 12 * u, -75 * u); ctx.quadraticCurveTo(0, -72 * u, -10 * u, -77 * u); ctx.quadraticCurveTo(-17 * u, -73 * u, -20 * u, -62 * u); }
  else { ctx.moveTo(-21 * u, -58 * u); ctx.bezierCurveTo(-30 * u, -94 * u, 30 * u, -94 * u, 21 * u, -58 * u); ctx.lineTo(19 * u, -66 * u); ctx.quadraticCurveTo(10 * u, -78 * u, 0, -76 * u); ctx.quadraticCurveTo(-10 * u, -78 * u, -19 * u, -66 * u); }
  ctx.closePath(); ctx.fill(); ctx.stroke();
  if (nene < 4) [-1, 1].forEach((k) => {
    ctx.beginPath(); ctx.moveTo(k * 18 * u, -70 * u); ctx.lineTo(k * 27 * u, -60 * u); ctx.lineTo(k * 31 * u + sw * 0.5, -42 * u); ctx.lineTo(k * 29 * u + sw, -27 * u); ctx.lineTo(k * 24 * u + sw * 0.8, -36 * u); ctx.lineTo(k * 21.5 * u + sw * 0.4, -48 * u); ctx.lineTo(k * 18.6 * u, -58 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
    linea(ctx, "rgba(255,255,255,0.18)", 0.55 * u, [k * 23 * u, -62 * u, k * 28 * u + sw * 0.4, -48 * u, k * 27 * u + sw * 0.8, -33 * u]);
    linea(ctx, "rgba(255,255,255,0.13)", 0.45 * u, [k * 21 * u, -60 * u, k * 24 * u + sw * 0.4, -50 * u, k * 24 * u + sw * 0.8, -40 * u]);
  });
  mechones(ctx, u, "rgba(255,255,255,0.24)", [[-10, -88, -16, -82, -17, -72], [0, -91, -3, -84, -4, -78], [10, -88, 15, -81, 15, -72], [-4, -89, -10, -84, -11, -78], [5, -89, 9, -84, 9, -78]], 0.6);
  if (nene < 3) {   // barba de varios días
    ctx.fillStyle = "rgba(30,30,30,0.5)";
    for (let i = 0; i < 40; i++) { const a = Math.PI * (0.08 + 0.84 * ((i * 7) % 40) / 39), r = 12 + ((i * 5) % 7); ctx.beginPath(); ctx.arc(Math.cos(a) * r * u * 1.05, (-62 + Math.sin(a) * r * 1.1) * u, 0.45 * u, 0, TAU); ctx.fill(); }
  }
}

/** Tronco, brazos, cuello y cabeza (las piernas van antes, con `piernas`). El origen es la cadera. */
export function humano(ctx, c, u, st, quien) {
  const nene = st.nene, T = PROP.TRONCO;
  if (c.scruffy && nene < 4) { ctx.save(); enCabeza(ctx, u, c, st); drawMelenaAtras(ctx, c, u, st); ctx.restore(); }
  if (c.melena) {
    ctx.save(); enCabeza(ctx, u, c, st);
    ctx.beginPath(); ctx.moveTo(-19 * u, -74 * u); ctx.bezierCurveTo(-31 * u, -60 * u, -25 * u, -40 * u, -32 * u, -20 * u); ctx.quadraticCurveTo(-22 * u, -12 * u, -13 * u, -24 * u); ctx.lineTo(13 * u, -24 * u); ctx.quadraticCurveTo(22 * u, -12 * u, 32 * u, -20 * u); ctx.bezierCurveTo(25 * u, -40 * u, 31 * u, -60 * u, 19 * u, -74 * u); ctx.closePath(); pintar(ctx, c.hair, 1.1 * u);
    [-1, 1].forEach((k) => mechones(ctx, u, "rgba(255,255,255,0.2)", [[k * 24, -50, k * 25, -34, k * 28, -20], [k * 20, -42, k * 19, -30, k * 21, -22]], 0.9));
    ctx.restore();
  }
  ctx.save(); ctx.scale(T, T);
  accAtras(ctx, u, c);
  brazoNormal(ctx, u, c, st, -1);   // brazo lejano, detrás del tronco
  cuello(ctx, u, c);
  tronco(ctx, u, c, st, nene);
  accTorso(ctx, u, c.belly || 1, c);
  if (st.merch) drawMerchChest(ctx, u, c.suit ? "#3a3e4b" : c.shirt, st.flip);
  accDelante(ctx, u, c);
  if (!st.telefono) brazoNormal(ctx, u, c, st, 1);
  ctx.restore();
  cabeza(ctx, u, c, st, quien);
  if (c.scruffy && nene < 1) {   // la mosca
    const t = st.t, fx = Math.cos(t * 2.3) * 24 * u + Math.sin(t * 5.1) * 4 * u, fy = -80 * u + Math.sin(t * 3.7) * 8 * u;
    [-1, 1].forEach((s) => ovalo(ctx, fx + s * 1.3 * u, fy - 1.1 * u, 1.4 * u, 0.8 * u, "rgba(235,235,245,0.75)", 0, s * 0.6 + Math.sin(t * 40) * 0.3));
    ovalo(ctx, fx, fy, 1.3 * u, 1 * u, INK, 0);
  }
}

// ---------- Neo: brazos articulados con tres dedos ----------
export function brazoRobot(ctx, u, c, st, s, sx, sy) {
  const { a, f } = brazo(st.pose, s, st.t, st.talk, st.energia, st.seed);
  const L = extremidad(s, a, f, 15 * u, 14 * u), ex = sx + L.ex, ey = sy + L.ey, hx = sx + L.hx, hy = sy + L.hy;
  pieza(ctx, u, [{ p: [sx, sy, 3.6 * u, ex, ey, 2.6 * u], fill: c.body2 }, { p: [ex, ey, 2.6 * u, hx, hy, 3 * u], fill: c.body2 }]);
  ovalo(ctx, ex, ey, 2.7 * u, 2.7 * u, c.body, 0.9 * u); ovalo(ctx, ex, ey, 0.9 * u, 0.9 * u, c.glow, 0);
  ctx.save(); ctx.translate(hx, hy); ctx.rotate(Math.atan2(hy - ey, hx - ex) - Math.PI / 2);
  [-0.5, 0, 0.5].forEach((g) => { const x1 = Math.sin(g) * 5.4, y1 = 3.6 + Math.cos(g) * 4; pieza(ctx, u, [{ p: [g * 4.4 * u, 3 * u, 1.3 * u, x1 * u, y1 * u, 1.05 * u], fill: c.body }], 0.75); });
  rr(ctx, -3.8 * u, -1 * u, 7.6 * u, 5 * u, 2.2 * u); pintar(ctx, c.body, 0.9 * u);
  ctx.restore();
}
