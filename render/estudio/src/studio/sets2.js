// Decorados NUEVOS con profundidad (27/11/2026, orden del dueño): salon2, cocina2, portal, terraza.
// Son ADITIVOS: no tocan ningún decorado existente. Cada uno tiene fondo lejano, plano medio con muebles
// y un primer término que tapa un poco los bordes (nunca la zona central de personajes ni los subtítulos).
// Cada decorado lleva UN objeto discreto de marca (logo oficial 2026 si está cargado, o texto NEOGEST LAB).
import { SETS_3D, isSet3d, drawSet3d } from "./decorados3d.js";
const INK = "#161824";
const TAU = Math.PI * 2;

export const NEW_SETS = [
  ["salon2", "Salón 2 (interior con pasillo y ventana al patio)"],
  ["cocina2", "Cocina 2 (suelo de damero, nevera y patio de luces)"],
  ["portal", "Portal de escalera (buzones, escalera y calle al fondo)"],
  ["terraza", "Terraza / balcón de piso (toldo, barandilla y azoteas)"],
  ...SETS_3D, // 29/11/2026: estancias 3D (imagen precargada, ver decorados3d.js)
];
export const isNewSet = (set) => NEW_SETS.some(([id]) => id === set);

// estado del último drawSet, para que el primer término (drawNewForeground) use la misma luz
let LAST = { night: false, hour: 17, logo: null };

function rr(ctx, x, y, w, h, r) {
  r = Math.max(0, Math.min(r, w / 2, h / 2));
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}
function fs(ctx, fill, lw, stroke = INK) {
  ctx.fillStyle = fill; ctx.fill();
  if (lw > 0) { ctx.lineWidth = lw; ctx.strokeStyle = stroke; ctx.stroke(); }
}
function poly(ctx, pts) {
  ctx.beginPath();
  pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
  ctx.closePath();
}
const hexRgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const mix = (a, b, k) => {
  const A = hexRgb(a), B = hexRgb(b);
  return "#" + A.map((v, i) => Math.round(v + (B[i] - v) * k).toString(16).padStart(2, "0")).join("");
};
// color de día / de noche (noche = más oscuro y azulado)
const mkP = (night) => (c) => (night ? mix(c, "#0e1433", 0.58) : c);

// Suelo en perspectiva: punto de fuga común; modo "checker" (damero), "planks" (tarima) o "terrazo".
function perspFloor(ctx, W, H, floorY, A, B, mode, P, S) {
  const zf = 2.6;
  const vy = (zf * floorY - H) / (zf - 1);
  const pt = (xb, z) => [W / 2 + (xb - W / 2) / z, vy + (H - vy) / z];
  const g = ctx.createLinearGradient(0, floorY, 0, H);
  g.addColorStop(0, P(A)); g.addColorStop(1, P(B));
  ctx.fillStyle = g; ctx.fillRect(0, floorY, W, H - floorY);
  const rows = mode === "planks" ? 1 : 9;
  const step = mode === "planks" ? W * 0.26 : W * 0.3;
  const zs = []; for (let j = 0; j <= rows; j++) zs.push(1 + (j * (zf - 1)) / rows);
  const x0 = -W * 1.5;
  const cols = Math.ceil((W * 4) / step);
  if (mode === "checker") {
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
      if ((i + j) % 2) continue;
      const xa = x0 + i * step, xb = xa + step;
      poly(ctx, [pt(xa, zs[j]), pt(xb, zs[j]), pt(xb, zs[j + 1]), pt(xa, zs[j + 1])]);
      ctx.fillStyle = night(P) ? "rgba(255,255,255,0.07)" : "rgba(255,255,255,0.32)"; ctx.fill();
    }
  }
  if (mode === "terrazo") {
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
      const xa = x0 + i * step, xb = xa + step;
      poly(ctx, [pt(xa, zs[j]), pt(xb, zs[j]), pt(xb, zs[j + 1]), pt(xa, zs[j + 1])]);
      ctx.fillStyle = ((i * 7 + j * 3) % 5 === 0) ? "rgba(255,255,255,0.14)" : ((i + j) % 2 ? "rgba(0,0,0,0.06)" : "rgba(0,0,0,0)"); ctx.fill();
    }
  }
  // juntas
  ctx.strokeStyle = "rgba(20,16,12,0.22)"; ctx.lineWidth = Math.max(1, 2 * S);
  for (let i = 0; i <= cols; i++) { const xb = x0 + i * step; const a = pt(xb, zf), b = pt(xb, 1); ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke(); }
  if (mode !== "planks") for (let j = 0; j <= rows; j++) { const y = pt(0, zs[j])[1]; ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
  // sombra de pared sobre el suelo
  const sg = ctx.createLinearGradient(0, floorY, 0, floorY + H * 0.05);
  sg.addColorStop(0, "rgba(0,0,0,0.28)"); sg.addColorStop(1, "rgba(0,0,0,0)");
  ctx.fillStyle = sg; ctx.fillRect(0, floorY, W, H * 0.05);
  return pt;
}
const night = (P) => P("#ffffff") !== "#ffffff";

// Paisaje lejano (cielo + 3 capas de edificios) dentro de un rectángulo
function view(ctx, x, y, w, h, nightF, seed, S) {
  ctx.save();
  rr(ctx, x, y, w, h, 3 * S); ctx.clip();
  const g = ctx.createLinearGradient(0, y, 0, y + h);
  g.addColorStop(0, nightF ? "#141b3a" : "#8fcdf2"); g.addColorStop(1, nightF ? "#3a2b58" : "#e9f5fb");
  ctx.fillStyle = g; ctx.fillRect(x, y, w, h);
  const layers = [
    { c: nightF ? "#262c54" : "#b9d2e6", base: 0.0, hmin: 0.3, hmax: 0.62, bw: 0.09 },
    { c: nightF ? "#1b2040" : "#93b2cc", base: 0.0, hmin: 0.2, hmax: 0.48, bw: 0.12 },
    { c: nightF ? "#12162e" : "#6f8fae", base: 0.0, hmin: 0.1, hmax: 0.3, bw: 0.16 },
  ];
  layers.forEach((L, li) => {
    let bx = x - w * 0.02, i = 0;
    while (bx < x + w) {
      const bw = w * (L.bw + (((i * 37 + seed * 11 + li * 5) % 10) / 100));
      const bh = h * (L.hmin + (((i * 53 + seed * 7 + li * 3) % 10) / 10) * (L.hmax - L.hmin));
      ctx.fillStyle = L.c; ctx.fillRect(bx, y + h - bh, bw - 2 * S, bh);
      if (li < 2) {
        ctx.fillStyle = nightF ? "rgba(255,214,120,0.75)" : "rgba(255,255,255,0.4)";
        for (let wy = y + h - bh + 6 * S; wy < y + h - 8 * S; wy += 13 * S) for (let wx = bx + 4 * S; wx < bx + bw - 9 * S; wx += 11 * S) if (((wx + wy + i * 3) | 0) % 3 === 0) ctx.fillRect(wx, wy, 4 * S, 6 * S);
      }
      bx += bw; i++;
    }
  });
  ctx.restore();
}

// Logo oficial 2026 (imagen cargada en la caché del motor) o, si no hay, texto NEOGEST LAB.
function logoCard(ctx, logo, x, y, w, S, nightF) {
  const h = w * (600 / 1100);
  if (logo) {
    ctx.save(); rr(ctx, x, y, w, h, w * 0.05); ctx.clip();
    ctx.fillStyle = "#071226"; ctx.fillRect(x, y, w, h);
    ctx.drawImage(logo, x, y, w, h);
    ctx.restore();
  } else {
    rr(ctx, x, y, w, h, w * 0.05); ctx.fillStyle = "#071226"; ctx.fill();
    ctx.fillStyle = "#12B8C8"; ctx.fillRect(x + w * 0.1, y + h * 0.66, w * 0.8, Math.max(1, h * 0.05));
    ctx.fillStyle = "#ffffff"; ctx.font = `800 ${h * 0.27}px Montserrat, sans-serif`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText("NEOGEST LAB", x + w / 2, y + h * 0.42, w * 0.9);
    ctx.textBaseline = "alphabetic";
  }
  return h;
}
function tiny(ctx, txt, x, y, px, color, weight = 700) {
  ctx.fillStyle = color; ctx.font = `${weight} ${px}px Montserrat, sans-serif`; ctx.textAlign = "center"; ctx.textBaseline = "alphabetic";
  ctx.fillText(txt, x, y);
}

function lampGlow(ctx, x, y, r, a) {
  const g = ctx.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, `rgba(255,210,120,${a})`); g.addColorStop(1, "rgba(255,210,120,0)");
  ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2);
}
// rayo de sol de la ventana sobre el suelo (solo de día)
function sunShaft(ctx, W, H, floorY, x0, x1, hour, a = 0.2) {
  const sh = (hour - 13) * 0.05 * W;
  poly(ctx, [[x0, floorY], [x1, floorY], [x1 + W * 0.16 + sh, H * 0.97], [x0 - W * 0.04 + sh, H * 0.97]]);
  ctx.fillStyle = `rgba(255,243,200,${a})`; ctx.fill();
}

// ------------------------------------------------------------------ SALON2
function salon2(ctx, W, H, t, o, P) {
  const { floorY, night: nf, S, hour, logo } = o;
  let g = ctx.createLinearGradient(0, 0, 0, floorY);
  g.addColorStop(0, P("#e1d3b5")); g.addColorStop(1, P("#cdb990"));
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, floorY);
  // gotelé
  ctx.fillStyle = nf ? "rgba(255,255,255,0.03)" : "rgba(120,90,50,0.07)";
  for (let i = 0; i < 320; i++) { ctx.beginPath(); ctx.arc(((i * 97) % 1000) / 1000 * W, ((i * 61) % 1000) / 1000 * floorY, (1.2 + (i % 3)) * S, 0, TAU); ctx.fill(); }
  const pt = perspFloor(ctx, W, H, floorY, "#a4784f", "#7d5a3c", "planks", P, S);
  // rodapié
  ctx.fillStyle = P("#6b4a2f"); ctx.fillRect(0, floorY - H * 0.012, W, H * 0.014);
  // alfombra en perspectiva
  const r = [pt(W * 0.02, 1.18), pt(W * 0.98, 1.18), pt(W * 0.98, 1.95), pt(W * 0.02, 1.95)];
  poly(ctx, r); ctx.fillStyle = P("#8c4b45"); ctx.fill();
  const ri = [pt(W * 0.08, 1.24), pt(W * 0.92, 1.24), pt(W * 0.92, 1.88), pt(W * 0.08, 1.88)];
  poly(ctx, ri); ctx.lineWidth = 2 * S; ctx.strokeStyle = P("#e2c58a"); ctx.stroke();

  // PASILLO (izquierda): puerta abierta con profundidad
  const ox = W * 0.05, oy = H * 0.13, ow = W * 0.17, oh = floorY - oy - H * 0.012;
  const fx = ox + ow * 0.28, fw = ow * 0.44, fy = oy + oh * 0.2, fh = oh * 0.6;
  poly(ctx, [[ox, oy], [fx, fy], [fx, fy + fh], [ox, oy + oh]]); ctx.fillStyle = P("#b9a47c"); ctx.fill();
  poly(ctx, [[ox + ow, oy], [fx + fw, fy], [fx + fw, fy + fh], [ox + ow, oy + oh]]); ctx.fillStyle = P("#c8b48c"); ctx.fill();
  poly(ctx, [[ox, oy], [ox + ow, oy], [fx + fw, fy], [fx, fy]]); ctx.fillStyle = P("#a99770"); ctx.fill();
  poly(ctx, [[ox, oy + oh], [ox + ow, oy + oh], [fx + fw, fy + fh], [fx, fy + fh]]); ctx.fillStyle = P("#a5805a"); ctx.fill();
  rr(ctx, fx, fy, fw, fh, 2 * S); ctx.fillStyle = P("#f2e8cf"); ctx.fill();
  // luz del fondo del pasillo y puerta lejana
  rr(ctx, fx + fw * 0.2, fy + fh * 0.18, fw * 0.6, fh * 0.82, 2 * S); fs(ctx, P("#8a5c3a"), 1.5 * S);
  if (!nf) { ctx.fillStyle = "rgba(255,244,205,0.28)"; ctx.fillRect(fx, fy, fw, fh * 0.2); }
  ctx.fillStyle = P("#e7b04a"); ctx.beginPath(); ctx.arc(fx + fw * 0.12, fy + fh * 0.3, 3 * S, 0, TAU); ctx.fill();
  // marco
  ctx.lineWidth = 7 * S; ctx.strokeStyle = P("#6b4a2f"); rr(ctx, ox, oy, ow, oh, 2 * S); ctx.stroke();
  ctx.lineWidth = 1.5 * S; ctx.strokeStyle = INK; rr(ctx, ox - 3.5 * S, oy - 3.5 * S, ow + 7 * S, oh + 7 * S, 2 * S); ctx.stroke();

  // VENTANA (derecha) con vistas al patio
  const wx = W * 0.6, wy = H * 0.12, ww = W * 0.28, wh = H * 0.28;
  view(ctx, wx, wy, ww, wh, nf, 3, S);
  // persiana medio subida
  ctx.fillStyle = P("#d8cfb8"); ctx.fillRect(wx, wy, ww, wh * 0.16);
  ctx.strokeStyle = "rgba(0,0,0,0.18)"; ctx.lineWidth = 1.2 * S;
  for (let k = 1; k < 5; k++) { ctx.beginPath(); ctx.moveTo(wx, wy + wh * 0.032 * k); ctx.lineTo(wx + ww, wy + wh * 0.032 * k); ctx.stroke(); }
  ctx.lineWidth = 6 * S; ctx.strokeStyle = P("#f2efe9"); rr(ctx, wx, wy, ww, wh, 3 * S); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(wx + ww / 2, wy); ctx.lineTo(wx + ww / 2, wy + wh); ctx.stroke();
  ctx.lineWidth = 1.5 * S; ctx.strokeStyle = INK; rr(ctx, wx - 3 * S, wy - 3 * S, ww + 6 * S, wh + 6 * S, 3 * S); ctx.stroke();
  // cortina izquierda y alféizar con macetas
  ctx.fillStyle = P("#b5483f"); rr(ctx, wx - W * 0.03, wy - H * 0.01, W * 0.05, wh + H * 0.03, 4 * S); ctx.fill();
  rr(ctx, wx + ww * 0.96, wy - H * 0.01, W * 0.035, wh + H * 0.03, 4 * S); ctx.fill();
  ctx.fillStyle = P("#f2efe9"); ctx.fillRect(wx - W * 0.01, wy + wh + 3 * S, ww + W * 0.02, 7 * S);
  [[0.66, "#c96f4a"], [0.8, "#c9a24a"]].forEach(([fxp, col], k) => {
    const px = W * fxp, py = wy + wh + 3 * S;
    rr(ctx, px - 14 * S, py - 24 * S, 28 * S, 24 * S, 3 * S); fs(ctx, P(col), 2 * S);
    ctx.fillStyle = P("#3f9d5a"); for (let i = 0; i < 5; i++) { ctx.save(); ctx.translate(px, py - 24 * S); ctx.rotate(-0.9 + i * 0.45 + k * 0.1); ctx.beginPath(); ctx.ellipse(0, -15 * S, 5 * S, 15 * S, 0, 0, TAU); ctx.fill(); ctx.restore(); }
  });
  if (!nf) sunShaft(ctx, W, H, floorY, wx, wx + ww, hour);

  // APARADOR + TV (plano medio) — queda tras los personajes
  rr(ctx, W * 0.26, floorY - H * 0.1, W * 0.28, H * 0.1, 4 * S); fs(ctx, P("#7a4f33"), 3 * S);
  ctx.strokeStyle = "rgba(0,0,0,0.3)"; ctx.lineWidth = 2 * S;
  [0.4].forEach((f) => { ctx.beginPath(); ctx.moveTo(W * f, floorY - H * 0.1); ctx.lineTo(W * f, floorY); ctx.stroke(); });
  rr(ctx, W * 0.29, floorY - H * 0.23, W * 0.17, H * 0.13, 5 * S); fs(ctx, P("#20232b"), 3 * S);
  rr(ctx, W * 0.298, floorY - H * 0.222, W * 0.154, H * 0.114, 3 * S); ctx.fillStyle = nf ? "#3c5f8f" : P("#30343e"); ctx.fill();
  if (nf) { const tg = ctx.createRadialGradient(W * 0.375, floorY - H * 0.16, 0, W * 0.375, floorY - H * 0.16, W * 0.25); tg.addColorStop(0, "rgba(120,170,255,0.25)"); tg.addColorStop(1, "rgba(120,170,255,0)"); ctx.fillStyle = tg; ctx.fillRect(W * 0.1, floorY - H * 0.4, W * 0.55, H * 0.5); }
  // cuadro de paisaje
  rr(ctx, W * 0.27, H * 0.19, W * 0.1, H * 0.1, 3 * S); fs(ctx, P("#f3e9cf"), 3 * S);
  ctx.fillStyle = P("#8fc0a0"); ctx.fillRect(W * 0.278, H * 0.2, W * 0.084, H * 0.045); ctx.fillStyle = P("#6f9a7a"); poly(ctx, [[W * 0.278, H * 0.245], [W * 0.31, H * 0.215], [W * 0.34, H * 0.245]]); ctx.fill();

  // MARCA: calendario de pared
  const cx = W * 0.455, cy = H * 0.215, cw = W * 0.105;
  ctx.strokeStyle = "#555"; ctx.lineWidth = 1.5 * S; ctx.beginPath(); ctx.moveTo(cx + cw / 2, cy - 7 * S); ctx.lineTo(cx + cw / 2, cy); ctx.stroke();
  rr(ctx, cx, cy, cw, cw * 1.42, 2 * S); fs(ctx, P("#f6f1e4"), 2 * S);
  const lw = cw * 0.84, lh = logoCard(ctx, logo, cx + cw * 0.08, cy + cw * 0.07, lw, S, nf);
  tiny(ctx, "APPS CON IA", cx + cw / 2, cy + cw * 0.07 + lh + cw * 0.11, cw * 0.075, P("#13305A"));
  ctx.fillStyle = P("#cfc6b0");
  for (let rrw = 0; rrw < 4; rrw++) for (let cc = 0; cc < 6; cc++) ctx.fillRect(cx + cw * 0.1 + cc * cw * 0.135, cy + cw * 0.07 + lh + cw * 0.2 + rrw * cw * 0.11, cw * 0.1, cw * 0.07);
  ctx.fillStyle = P("#b5483f"); ctx.beginPath(); ctx.arc(cx + cw * 0.1 + 3.5 * cw * 0.135 + cw * 0.05, cy + cw * 0.07 + lh + cw * 0.2 + 2.5 * cw * 0.11 + cw * 0.035, cw * 0.055, 0, TAU); ctx.fill();
  // moldura de techo y lámpara colgante (profundidad hacia el techo)
  ctx.fillStyle = P("#efe6d0"); ctx.fillRect(0, 0, W, H * 0.028);
  ctx.fillStyle = "rgba(0,0,0,0.2)"; ctx.fillRect(0, H * 0.028, W, 4 * S);
  ctx.strokeStyle = INK; ctx.lineWidth = 2 * S; ctx.beginPath(); ctx.moveTo(W * 0.4, H * 0.028); ctx.lineTo(W * 0.4, H * 0.075); ctx.stroke();
  poly(ctx, [[W * 0.37, H * 0.1], [W * 0.43, H * 0.1], [W * 0.415, H * 0.075], [W * 0.385, H * 0.075]]); fs(ctx, nf ? "#f0cf86" : P("#e6d6a8"), 2 * S);
  // luz de noche
  if (nf) { lampGlow(ctx, W * 0.955, H * 0.28, W * 0.3, 0.3); lampGlow(ctx, W * 0.4, H * 0.1, W * 0.35, 0.3); }
}

// ------------------------------------------------------------------ COCINA2
function cocina2(ctx, W, H, t, o, P) {
  const { floorY, night: nf, S, hour, logo } = o;
  let g = ctx.createLinearGradient(0, 0, 0, floorY);
  g.addColorStop(0, P("#e8dfc4")); g.addColorStop(1, P("#d8ccaa"));
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, floorY);
  const pt = perspFloor(ctx, W, H, floorY, "#c9b99a", "#a89677", "checker", P, S);
  ctx.fillStyle = P("#7e6e55"); ctx.fillRect(0, floorY - H * 0.01, W, H * 0.012);

  // azulejos de pared (zona de trabajo)
  const tileY = H * 0.3, tileH = H * 0.2;
  ctx.fillStyle = P("#eef0ea"); ctx.fillRect(0, tileY, W * 0.62, tileH);
  ctx.strokeStyle = "rgba(60,80,90,0.22)"; ctx.lineWidth = 1.3 * S;
  for (let x = 0; x <= W * 0.62; x += W * 0.04) { ctx.beginPath(); ctx.moveTo(x, tileY); ctx.lineTo(x, tileY + tileH); ctx.stroke(); }
  for (let y = tileY; y <= tileY + tileH + 1; y += H * 0.028) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W * 0.62, y); ctx.stroke(); }
  ctx.fillStyle = P("#5f93b5"); for (let x = 0; x < W * 0.62; x += W * 0.08) ctx.fillRect(x + W * 0.04, tileY + H * 0.056, W * 0.04, H * 0.028);

  // NEVERA (izquierda) con imán de marca
  const nx = W * 0.03, nw = W * 0.19, ny = H * 0.09;
  rr(ctx, nx, ny, nw, floorY - ny, 7 * S); fs(ctx, P("#e9ecee"), 3 * S);
  ctx.strokeStyle = "rgba(0,0,0,0.3)"; ctx.lineWidth = 2.5 * S; ctx.beginPath(); ctx.moveTo(nx, ny + H * 0.2); ctx.lineTo(nx + nw, ny + H * 0.2); ctx.stroke();
  ctx.fillStyle = P("#9aa3ab"); rr(ctx, nx + nw * 0.84, ny + H * 0.03, 5 * S, H * 0.1, 2 * S); ctx.fill(); rr(ctx, nx + nw * 0.84, ny + H * 0.23, 5 * S, H * 0.16, 2 * S); ctx.fill();
  // imanes y notas (señuelos)
  rr(ctx, nx + nw * 0.12, ny + H * 0.04, nw * 0.3, H * 0.05, 2 * S); fs(ctx, P("#fff6c9"), 1.2 * S);
  ctx.fillStyle = P("#d9534f"); ctx.beginPath(); ctx.arc(nx + nw * 0.27, ny + H * 0.04, 4 * S, 0, TAU); ctx.fill();
  ctx.fillStyle = P("#3f9d5a"); rr(ctx, nx + nw * 0.55, ny + H * 0.075, nw * 0.16, H * 0.022, 3 * S); ctx.fill();
  // MARCA: imán con el logo
  const mw = nw * 0.5, mh = logoCard(ctx, logo, nx + nw * 0.14, ny + H * 0.255, mw, S, nf);
  ctx.strokeStyle = "rgba(0,0,0,0.5)"; ctx.lineWidth = 1.3 * S; rr(ctx, nx + nw * 0.14, ny + H * 0.255, mw, mh, mw * 0.05); ctx.stroke();
  tiny(ctx, "APPS CON IA", nx + nw * 0.14 + mw / 2, ny + H * 0.255 + mh + nw * 0.075, nw * 0.062, P("#13305A"));
  ctx.fillStyle = P("#e8a838"); ctx.beginPath(); ctx.arc(nx + nw * 0.7, ny + H * 0.33, 4.5 * S, 0, TAU); ctx.fill();

  // ARMARIOS ALTOS + campana
  [0.26, 0.4].forEach((f) => { rr(ctx, W * f, H * 0.07, W * 0.13, H * 0.2, 4 * S); fs(ctx, P("#c9b27a"), 3 * S); ctx.strokeStyle = "rgba(0,0,0,0.25)"; ctx.lineWidth = 2 * S; rr(ctx, W * f + 6 * S, H * 0.07 + 6 * S, W * 0.13 - 12 * S, H * 0.2 - 12 * S, 2 * S); ctx.stroke(); ctx.fillStyle = P("#6b4a2f"); ctx.fillRect(W * (f + 0.1), H * 0.24, 5 * S, H * 0.025); });
  poly(ctx, [[W * 0.545, H * 0.28], [W * 0.625, H * 0.28], [W * 0.6, H * 0.2], [W * 0.57, H * 0.2]]); fs(ctx, P("#b8bdc4"), 2.5 * S);
  // ENCIMERA: plano superior en perspectiva + frente
  poly(ctx, [[0, H * 0.5], [W * 0.62, H * 0.5], [W * 0.62, H * 0.532], [0, H * 0.532]]); ctx.fillStyle = P("#b9894f"); ctx.fill();
  ctx.fillStyle = "rgba(255,255,255,0.18)"; ctx.fillRect(0, H * 0.5, W * 0.62, 4 * S);
  ctx.fillStyle = P("#d8d0bd"); ctx.fillRect(0, H * 0.532, W * 0.62, floorY - H * 0.532 - H * 0.01);
  ctx.strokeStyle = "rgba(0,0,0,0.22)"; ctx.lineWidth = 2 * S;
  [0.3, 0.46].forEach((f) => { ctx.beginPath(); ctx.moveTo(W * f, H * 0.532); ctx.lineTo(W * f, floorY - H * 0.01); ctx.stroke(); });
  ctx.fillStyle = P("#6b4a2f"); [0.28, 0.44, 0.6].forEach((f) => ctx.fillRect(W * f, H * 0.552, 4 * S, H * 0.04));
  // fregadero, cafetera, tostadora y cacerola sobre la encimera
  rr(ctx, W * 0.36, H * 0.495, W * 0.13, H * 0.012, 3 * S); fs(ctx, P("#9aa6a1"), 2 * S);
  rr(ctx, W * 0.29, H * 0.43, W * 0.045, H * 0.07, 4 * S); fs(ctx, P("#d9534f"), 2.2 * S);
  rr(ctx, W * 0.52, H * 0.465, W * 0.06, H * 0.035, 4 * S); fs(ctx, P("#c9ccd2"), 2.2 * S);
  rr(ctx, W * 0.1, H * 0.455, W * 0.1, H * 0.045, 4 * S); fs(ctx, P("#5f6b73"), 2.2 * S);

  // PUERTA/VENTANA al patio (derecha) con vistas
  const wx = W * 0.68, wy = H * 0.1, ww = W * 0.27, wh = H * 0.3;
  rr(ctx, wx, wy, ww, wh, 4 * S); ctx.save(); ctx.clip();
  const sk = ctx.createLinearGradient(0, wy, 0, wy + wh); sk.addColorStop(0, nf ? "#16204a" : "#a8d8f2"); sk.addColorStop(1, nf ? "#2d2a52" : "#e9f5fb");
  ctx.fillStyle = sk; ctx.fillRect(wx, wy, ww, wh);
  // patio de luces: pared del edificio de enfrente con ventanas y tendedero
  ctx.fillStyle = P("#d3b58f"); ctx.fillRect(wx, wy + wh * 0.28, ww, wh * 0.72);
  for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) { const wxx = wx + ww * (0.07 + c * 0.24), wyy = wy + wh * (0.34 + r * 0.22); ctx.fillStyle = nf && (r + c) % 2 ? "rgba(255,214,120,0.85)" : P("#7d9cb3"); ctx.fillRect(wxx, wyy, ww * 0.14, wh * 0.14); ctx.strokeStyle = P("#6b4a2f"); ctx.lineWidth = 1.5 * S; ctx.strokeRect(wxx, wyy, ww * 0.14, wh * 0.14); }
  ctx.strokeStyle = INK; ctx.lineWidth = 1.5 * S; ctx.beginPath(); ctx.moveTo(wx, wy + wh * 0.6); ctx.lineTo(wx + ww, wy + wh * 0.56); ctx.stroke();
  [[0.2, "#c0504a"], [0.38, "#f2efe9"], [0.55, "#3982CF"], [0.78, "#e8c84a"]].forEach(([f, col]) => { ctx.fillStyle = P(col); ctx.fillRect(wx + ww * f, wy + wh * 0.58, ww * 0.07, wh * 0.14); });
  ctx.restore();
  ctx.lineWidth = 6 * S; ctx.strokeStyle = P("#f2efe9"); rr(ctx, wx, wy, ww, wh, 4 * S); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(wx + ww / 2, wy); ctx.lineTo(wx + ww / 2, wy + wh); ctx.stroke();
  ctx.lineWidth = 1.5 * S; ctx.strokeStyle = INK; rr(ctx, wx - 3 * S, wy - 3 * S, ww + 6 * S, wh + 6 * S, 4 * S); ctx.stroke();
  // reja de la ventana y cortinilla
  ctx.strokeStyle = P("#5f6b73"); ctx.lineWidth = 2.5 * S; for (let i = 1; i < 6; i++) { const xx = wx + ww * (i / 6); ctx.beginPath(); ctx.moveTo(xx, wy); ctx.lineTo(xx, wy + wh); ctx.stroke(); }
  if (!nf) sunShaft(ctx, W, H, floorY, wx, wx + ww, hour, 0.16);
  // mesa de cocina al fondo (plano medio) con mantel
  poly(ctx, [[W * 0.66, floorY - H * 0.01], [W * 0.98, floorY - H * 0.01], [W * 0.97, floorY - H * 0.07], [W * 0.67, floorY - H * 0.07]]); fs(ctx, P("#d7c27a"), 2 * S);
  ctx.fillStyle = P("#8a6a4c"); ctx.fillRect(W * 0.68, floorY - H * 0.01, 5 * S, H * 0.05); ctx.fillRect(W * 0.95, floorY - H * 0.01, 5 * S, H * 0.05);
  if (nf) lampGlow(ctx, W * 0.5, H * 0.03, W * 0.45, 0.28);
}

// ------------------------------------------------------------------ PORTAL
function portal(ctx, W, H, t, o, P) {
  const { floorY, night: nf, S, hour, logo } = o;
  // pared: friso verde abajo, pintura desconchada arriba
  let g = ctx.createLinearGradient(0, 0, 0, floorY);
  g.addColorStop(0, P("#e6dcc2")); g.addColorStop(1, P("#d4c7a4"));
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, floorY);
  ctx.fillStyle = P("#4d8a6e"); ctx.fillRect(0, H * 0.5, W, floorY - H * 0.5);
  ctx.fillStyle = P("#2f6a50"); ctx.fillRect(0, H * 0.5, W, 6 * S);
  ctx.fillStyle = "rgba(90,70,40,0.14)"; [[0.15, 0.18, 0.08], [0.5, 0.42, 0.06], [0.9, 0.3, 0.09]].forEach(([a, b, r]) => { ctx.beginPath(); ctx.ellipse(W * a, H * b, W * r, H * r * 0.7, 0.3, 0, TAU); ctx.fill(); });
  // suelo hidráulico
  const pt = perspFloor(ctx, W, H, floorY, "#b79a73", "#8f7455", "terrazo", P, S);
  ctx.fillStyle = P("#3a5a4b"); ctx.fillRect(0, floorY - H * 0.012, W, H * 0.014);

  // PUERTA DE LA CALLE (centro-izquierda) con cristal y calle al fondo
  const dx = W * 0.33, dw = W * 0.26, dy = H * 0.1, dh = floorY - dy - H * 0.012;
  ctx.lineWidth = 8 * S; ctx.strokeStyle = P("#5a3a24"); rr(ctx, dx, dy, dw, dh, 3 * S); ctx.stroke();
  // calle vista por el cristal
  ctx.save(); rr(ctx, dx, dy, dw, dh, 3 * S); ctx.clip();
  const sg = ctx.createLinearGradient(0, dy, 0, dy + dh); sg.addColorStop(0, nf ? "#18204a" : "#9fd3f2"); sg.addColorStop(0.6, nf ? "#3a2b58" : "#e0f1f8"); sg.addColorStop(1, nf ? "#2a2f3c" : "#9aa1ad");
  ctx.fillStyle = sg; ctx.fillRect(dx, dy, dw, dh);
  view(ctx, dx, dy + dh * 0.28, dw, dh * 0.36, nf, 5, S);
  ctx.fillStyle = P("#9aa1ad"); ctx.fillRect(dx, dy + dh * 0.64, dw, dh * 0.36);
  ctx.fillStyle = "rgba(255,255,255,0.55)"; ctx.fillRect(dx, dy + dh * 0.64, dw, 4 * S);
  // coche aparcado lejano
  rr(ctx, dx + dw * 0.55, dy + dh * 0.6, dw * 0.3, dh * 0.07, 5 * S); ctx.fillStyle = P("#a8433b"); ctx.fill();
  ctx.restore();
  // cristales con barrotes y reflejos
  ctx.strokeStyle = P("#5a3a24"); ctx.lineWidth = 5 * S;
  ctx.beginPath(); ctx.moveTo(dx + dw / 2, dy); ctx.lineTo(dx + dw / 2, dy + dh); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(dx, dy + dh * 0.62); ctx.lineTo(dx + dw, dy + dh * 0.62); ctx.stroke();
  ctx.fillStyle = "rgba(255,255,255,0.16)"; poly(ctx, [[dx + dw * 0.1, dy], [dx + dw * 0.22, dy], [dx + dw * 0.06, dy + dh * 0.6], [dx, dy + dh * 0.6]]); ctx.fill();
  ctx.fillStyle = "#c9a227"; ctx.beginPath(); ctx.arc(dx + dw * 0.46, dy + dh * 0.66, 5 * S, 0, TAU); ctx.fill();
  if (!nf) { poly(ctx, [[dx, floorY], [dx + dw, floorY], [dx + dw + W * 0.1, H * 0.97], [dx - W * 0.06, H * 0.97]]); ctx.fillStyle = "rgba(255,243,200,0.22)"; ctx.fill(); }

  // BUZONES (izquierda)
  const bx = W * 0.03, by = H * 0.27, bw = W * 0.25, bh = H * 0.2;
  rr(ctx, bx, by, bw, bh, 3 * S); fs(ctx, P("#7c828c"), 3 * S);
  for (let r = 0; r < 2; r++) for (let c = 0; c < 5; c++) {
    const x = bx + 5 * S + c * (bw - 10 * S) / 5, y = by + 5 * S + r * (bh - 10 * S) / 2, w = (bw - 10 * S) / 5 - 3 * S, h = (bh - 10 * S) / 2 - 3 * S;
    rr(ctx, x, y, w, h, 2 * S); fs(ctx, P(["#9ba1ab", "#a9aeb6", "#8b929c"][(r + c) % 3]), 1.5 * S);
    ctx.fillStyle = "#222"; ctx.fillRect(x + w * 0.2, y + h * 0.38, w * 0.6, 2.5 * S);
    ctx.fillStyle = P("#f4efe0"); ctx.fillRect(x + w * 0.18, y + h * 0.66, w * 0.64, h * 0.2);
  }
  // publicidad en el suelo junto a los buzones
  ctx.fillStyle = P("#f4efe0"); poly(ctx, [[bx + bw * 0.1, floorY + H * 0.02], [bx + bw * 0.35, floorY + H * 0.015], [bx + bw * 0.38, floorY + H * 0.035], [bx + bw * 0.13, floorY + H * 0.04]]); ctx.fill();

  // ESCALERA (derecha), peldaños en perspectiva ascendente
  const sx0 = W * 0.66, sy0 = floorY, n = 7, stepW = W * 0.05, stepH = H * 0.045;
  for (let i = 0; i < n; i++) {
    const x = sx0 + i * stepW, yTop = sy0 - (i + 1) * stepH;
    ctx.fillStyle = P(i % 2 ? "#b8a98e" : "#c4b698"); ctx.fillRect(x, yTop, W - x + 4, floorY - yTop);
    ctx.fillStyle = P("#8f8267"); ctx.fillRect(x, yTop, stepW, 5 * S);
    ctx.fillStyle = "rgba(0,0,0,0.18)"; ctx.fillRect(x, yTop + 5 * S, 4 * S, floorY - yTop);
  }
  // hueco bajo la escalera con puertecilla de contadores
  const ux = sx0 + stepW * 2.2, uy = sy0 - stepH * 1.7;
  rr(ctx, ux, uy, stepW * 1.8, stepH * 1.7, 2 * S); fs(ctx, P("#6a5740"), 2 * S);
  // barandilla de hierro
  ctx.strokeStyle = P("#1f2430"); ctx.lineWidth = 4 * S; ctx.beginPath(); ctx.moveTo(sx0, sy0 - H * 0.2); ctx.lineTo(sx0 + n * stepW, sy0 - (n + 1) * stepH - H * 0.2); ctx.stroke();
  ctx.lineWidth = 2 * S; for (let i = 0; i < n; i++) { const x = sx0 + i * stepW + stepW * 0.4; ctx.beginPath(); ctx.moveTo(x, sy0 - (i + 1) * stepH); ctx.lineTo(x, sy0 - H * 0.2 - ((i + 0.4) / n) * (n + 1) * stepH + stepH * 0.4); ctx.stroke(); }

  // TABLÓN DE ANUNCIOS con la hoja de marca
  const tx = W * 0.62, ty = H * 0.19, tw = W * 0.16, th = H * 0.15;
  rr(ctx, tx, ty, tw, th, 3 * S); fs(ctx, P("#b08a5a"), 3 * S, P("#6b4a2f"));
  [["#fff6c9", 0.08, 0.1, 0.3, 0.3], ["#d9e8f5", 0.5, 0.12, 0.38, 0.28], ["#ffd9d9", 0.12, 0.6, 0.28, 0.3]].forEach(([c, a, b, w, h]) => { ctx.fillStyle = P(c); ctx.fillRect(tx + tw * a, ty + th * b, tw * w, th * h); ctx.fillStyle = "rgba(0,0,0,0.22)"; ctx.fillRect(tx + tw * (a + 0.02), ty + th * (b + 0.07), tw * (w - 0.04), 1.2 * S); ctx.fillRect(tx + tw * (a + 0.02), ty + th * (b + 0.15), tw * (w - 0.1), 1.2 * S); });
  // MARCA: folleto pegado
  const fw2 = tw * 0.4, fx2 = tx + tw * 0.52, fy2 = ty + th * 0.5;
  ctx.fillStyle = P("#f8f8f2"); ctx.fillRect(fx2 - 2 * S, fy2 - 2 * S, fw2 + 4 * S, th * 0.46);
  const flh = logoCard(ctx, logo, fx2 + fw2 * 0.04, fy2 + 1 * S, fw2 * 0.92, S, nf);
  tiny(ctx, "APPS CON IA", fx2 + fw2 / 2, fy2 + flh + fw2 * 0.17, fw2 * 0.11, P("#13305A"), 800);
  ctx.fillStyle = "#d33"; ctx.beginPath(); ctx.arc(fx2 + fw2 / 2, fy2 - 2 * S, 3 * S, 0, TAU); ctx.fill();

  // bombilla de pared con luz
  const lx = W * 0.5, ly = H * 0.02;
  ctx.strokeStyle = INK; ctx.lineWidth = 2 * S; ctx.beginPath(); ctx.moveTo(lx, 0); ctx.lineTo(lx, ly + H * 0.05); ctx.stroke();
  ctx.fillStyle = "#ffe6a0"; ctx.beginPath(); ctx.arc(lx, ly + H * 0.06, 9 * S, 0, TAU); ctx.fill(); ctx.stroke();
  lampGlow(ctx, lx, ly + H * 0.06, W * 0.6, nf ? 0.38 : 0.16);
}

// ------------------------------------------------------------------ TERRAZA
function terraza(ctx, W, H, t, o, P) {
  const { floorY, night: nf, S, hour, logo } = o;
  // vista completa al fondo
  view(ctx, -4, H * 0.04, W + 8, floorY - H * 0.04, nf, 9, S);
  // sol / luna (según hora)
  const h = ((hour % 24) + 24) % 24;
  if (nf) {
    ctx.fillStyle = "#f3f0d8"; ctx.beginPath(); ctx.arc(W * 0.8, H * 0.14, W * 0.03, 0, TAU); ctx.fill();
    ctx.fillStyle = "#e8e6ff"; for (let i = 0; i < 22; i++) { ctx.beginPath(); ctx.arc(((i * 211) % 1000) / 1000 * W, H * (0.06 + ((i * 97) % 100) / 100 * 0.18), (1 + i % 2) * S, 0, TAU); ctx.fill(); }
  } else {
    const sxp = W * (0.15 + 0.7 * Math.min(1, Math.max(0, (h - 8) / 11)));
    const sg = ctx.createRadialGradient(sxp, H * 0.12, 0, sxp, H * 0.12, W * 0.2); sg.addColorStop(0, "rgba(255,244,200,0.85)"); sg.addColorStop(1, "rgba(255,244,200,0)"); ctx.fillStyle = sg; ctx.fillRect(0, 0, W, H * 0.4);
  }
  // azoteas lejanas con depósito y antenas (plano medio)
  ctx.fillStyle = P("#7d8fa3"); ctx.fillRect(W * 0.52, H * 0.4, W * 0.18, floorY - H * 0.4);
  ctx.fillStyle = P("#65788c"); rr(ctx, W * 0.56, H * 0.345, W * 0.05, H * 0.058, 4 * S); ctx.fill();
  ctx.strokeStyle = P("#4d5b6a"); ctx.lineWidth = 2 * S; ctx.beginPath(); ctx.moveTo(W * 0.66, H * 0.4); ctx.lineTo(W * 0.66, H * 0.33); ctx.moveTo(W * 0.64, H * 0.35); ctx.lineTo(W * 0.68, H * 0.35); ctx.stroke();
  // suelo de terrazo
  const pt = perspFloor(ctx, W, H, floorY, "#c3b8a6", "#9d927f", "terrazo", P, S);
  // BARANDILLA de hierro (detrás de los personajes)
  const ry = H * 0.52;
  ctx.fillStyle = P("#2b2f38"); ctx.fillRect(0, ry, W, 7 * S); ctx.fillRect(0, floorY - H * 0.045, W, 6 * S);
  ctx.strokeStyle = P("#2b2f38"); ctx.lineWidth = 3 * S;
  for (let x = W * 0.01; x < W; x += W * 0.04) { ctx.beginPath(); ctx.moveTo(x, ry); ctx.lineTo(x, floorY - H * 0.04); ctx.stroke(); }
  ctx.fillStyle = P("#c8c0ae"); ctx.fillRect(0, floorY - H * 0.04, W, H * 0.04);
  ctx.fillStyle = "rgba(0,0,0,0.2)"; ctx.fillRect(0, floorY - H * 0.04, W, 4 * S);
  // macetas colgadas de la barandilla
  [0.2, 0.46, 0.78].forEach((f, k) => {
    const px = W * f, py = ry;
    rr(ctx, px - 22 * S, py - 4 * S, 44 * S, 28 * S, 4 * S); fs(ctx, P(["#c96f4a", "#b5483f", "#c9a24a"][k]), 2.5 * S);
    ctx.fillStyle = P(k === 1 ? "#d8497a" : "#3f9d5a");
    for (let i = 0; i < 7; i++) { ctx.beginPath(); ctx.arc(px - 21 * S + i * 7 * S, py - 8 * S - ((i * 5) % 7) * S, 7 * S, 0, TAU); ctx.fill(); }
    ctx.strokeStyle = INK; ctx.lineWidth = 1.5 * S; for (let i = 0; i < 7; i++) { ctx.beginPath(); ctx.arc(px - 21 * S + i * 7 * S, py - 8 * S - ((i * 5) % 7) * S, 7 * S, 0, TAU); ctx.stroke(); }
  });
  // TOLDO a rayas arriba
  const tH = H * 0.085;
  for (let i = 0; i < 14; i++) { ctx.fillStyle = P(i % 2 ? "#f4efe0" : "#3e8e6a"); ctx.fillRect(i * W / 14, 0, W / 14 + 1, tH); ctx.beginPath(); ctx.arc((i + 0.5) * W / 14, tH, W / 28, 0, Math.PI); ctx.fill(); }
  ctx.strokeStyle = INK; ctx.lineWidth = 2 * S; for (let i = 0; i < 14; i++) { ctx.beginPath(); ctx.arc((i + 0.5) * W / 14, tH, W / 28, 0, Math.PI); ctx.stroke(); }
  const ts = ctx.createLinearGradient(0, tH, 0, tH + H * 0.1); ts.addColorStop(0, "rgba(0,0,0,0.28)"); ts.addColorStop(1, "rgba(0,0,0,0)"); ctx.fillStyle = ts; ctx.fillRect(0, tH + W / 28, W, H * 0.1);
  // TENDEDERO con ropa
  ctx.strokeStyle = INK; ctx.lineWidth = 1.8 * S; ctx.beginPath(); ctx.moveTo(W * 0.1, H * 0.22); ctx.quadraticCurveTo(W * 0.3, H * 0.26, W * 0.5, H * 0.225); ctx.stroke();
  [[0.16, "#c0504a", 0.245], [0.24, "#f2efe9", 0.253], [0.32, "#3982CF", 0.256], [0.4, "#e8c84a", 0.25]].forEach(([f, col, yy]) => { ctx.fillStyle = P(col); rr(ctx, W * f - 12 * S, H * yy, 24 * S, 34 * S, 3 * S); fs(ctx, P(col), 1.5 * S); });
  // PARED LATERAL derecha con gancho y bolsa de tela (MARCA)
  const px = W * 0.9;
  poly(ctx, [[px, 0], [W, 0], [W, floorY], [px - W * 0.015, floorY]]); ctx.fillStyle = P("#d8c6a3"); ctx.fill();
  ctx.fillStyle = "rgba(0,0,0,0.15)"; poly(ctx, [[px, 0], [px + 6 * S, 0], [px + 6 * S - W * 0.015, floorY], [px - W * 0.015, floorY]]); ctx.fill();
  const bw = W * 0.075, bx = px + W * 0.012, by = H * 0.3;
  ctx.fillStyle = "#555"; ctx.beginPath(); ctx.arc(bx + bw / 2, by - H * 0.03, 3.5 * S, 0, TAU); ctx.fill();
  ctx.strokeStyle = P("#8a7a5a"); ctx.lineWidth = 3 * S; ctx.beginPath(); ctx.moveTo(bx + bw * 0.28, by); ctx.quadraticCurveTo(bx + bw / 2, by - H * 0.045, bx + bw * 0.72, by); ctx.stroke();
  rr(ctx, bx, by, bw, bw * 1.12, 3 * S); fs(ctx, P("#efe3c4"), 2 * S);
  const lg = logoCard(ctx, logo, bx + bw * 0.1, by + bw * 0.14, bw * 0.8, S, nf);
  tiny(ctx, "APPS CON IA", bx + bw / 2, by + bw * 0.14 + lg + bw * 0.12, bw * 0.095, P("#13305A"), 800);
  if (nf) lampGlow(ctx, W * 0.5, H * 0.1, W * 0.6, 0.22);
}

const DRAWERS = { salon2, cocina2, portal, terraza };

// ---------- luz ambiente coherente con la hora + textura (04/12/2026, orden del dueño: «escenarios más realistas») ----------
// Pasada ADITIVA encima del decorado ya dibujado (no cambia su diseño ni mueve objetos): sombra de rincón (pared-suelo y techo),
// temperatura y dirección de la luz según `hour` y, en el salón, el sol de la ventana en el suelo.
// (Sin grano de pared: no se midió su coste en tasa de bits y el máster tiene tope de tamaño; queda pendiente.)
const VENTANA = { salon2: [0.6, 0.8] };                       // tramo del suelo bajo la ventana (fracción del ancho) donde cae el sol
export function luzAmbiente(ctx, set, W, H, o) {
  const { floorY, night, hour } = o;
  const interior = set !== "terraza";
  ctx.save();
  if (interior) {                                              // sombra de rincón: da volumen a la habitación
    let g = ctx.createLinearGradient(0, floorY - H * 0.035, 0, floorY + H * 0.05);
    g.addColorStop(0, "rgba(0,0,0,0)"); g.addColorStop(0.42, "rgba(20,12,6,0.24)"); g.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = g; ctx.fillRect(0, floorY - H * 0.035, W, H * 0.085);
    g = ctx.createLinearGradient(0, 0, 0, H * 0.16);
    g.addColorStop(0, "rgba(20,12,6,0.26)"); g.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H * 0.16);
  }
  const k = Math.max(-1, Math.min(1, (hour - 13.5) / 6.5));    // −1 primera hora de la mañana … 0 mediodía … +1 atardecer
  if (!night) {
    const rasante = Math.abs(k);
    const v = VENTANA[set];
    if (v && hour >= 8 && hour <= 20) {                        // sol de la ventana sobre el suelo: más largo y cálido cuanto más rasante
      const largo = H * (0.07 + 0.09 * rasante), caida = -W * (0.1 + 0.16 * k);
      const x0 = W * v[0], x1 = W * v[1], y0 = floorY + H * 0.012, y1 = y0 + largo;
      const g = ctx.createLinearGradient(0, y0, 0, y1);
      const col = k > 0.35 ? "255,190,110" : "255,244,205";
      g.addColorStop(0, `rgba(${col},0.34)`); g.addColorStop(1, `rgba(${col},0.1)`);
      ctx.fillStyle = g;
      const mx = (x0 + x1) / 2, hueco = (x1 - x0) * 0.03;      // dos hojas de ventana: el travesaño deja su sombra en medio
      poly(ctx, [[x0, y0], [mx - hueco, y0], [mx - hueco * 1.5 + caida * 1.15, y1], [x0 + caida * 1.3, y1]]); ctx.fill();
      poly(ctx, [[mx + hueco, y0], [x1, y0], [x1 + caida, y1], [mx + hueco * 1.5 + caida * 1.15, y1]]); ctx.fill();
    }
    // temperatura de color: por la mañana luz clara, al mediodía neutra, por la tarde anaranjada; el lado opuesto queda en penumbra fría
    const lado = v ? W : (k <= 0 ? 0 : W);
    const g = ctx.createLinearGradient(lado, H * 0.1, W - lado, H * 0.9);
    const col = k > 0.35 ? "255,160,80" : k < -0.35 ? "255,238,196" : "255,250,236";
    g.addColorStop(0, `rgba(${col},${0.18 + 0.2 * rasante})`); g.addColorStop(0.55, `rgba(${col},0)`); g.addColorStop(1, `rgba(28,24,64,${0.1 + 0.14 * rasante})`);
    ctx.globalCompositeOperation = "soft-light"; ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.globalCompositeOperation = "source-over";
  } else if (interior) {                                       // noche: charco cálido de la lámpara y penumbra azulada alrededor
    const g = ctx.createRadialGradient(W * 0.5, H * 0.28, W * 0.05, W * 0.5, H * 0.42, W * 0.95);
    g.addColorStop(0, "rgba(255,196,110,0.2)"); g.addColorStop(0.45, "rgba(255,180,90,0.05)"); g.addColorStop(1, "rgba(6,8,30,0.3)");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  }
  ctx.restore();
}

export function drawNewSet(ctx, set, W, H, t, opt = {}) {
  if (isSet3d(set)) return drawSet3d(ctx, set, W, H, opt);
  const fn = DRAWERS[set];
  if (!fn) return false;
  const nf = !!opt.night;
  const o = { floorY: H * (opt.floor ?? 0.74), night: nf, S: Math.min(W, H) / 1080, hour: opt.hour ?? 17, logo: opt.logo || null };
  LAST = { night: nf, hour: o.hour, logo: o.logo };
  ctx.save();
  fn(ctx, W, H, t, o, mkP(nf));
  luzAmbiente(ctx, set, W, H, o);
  // viñeta suave en los bordes: refuerza la sensación de profundidad sin tapar nada
  const vg = ctx.createRadialGradient(W / 2, H * 0.42, Math.min(W, H) * 0.35, W / 2, H * 0.42, Math.max(W, H) * 0.75);
  vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, nf ? "rgba(0,0,10,0.34)" : "rgba(30,20,10,0.24)");
  ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
  ctx.restore();
  return true;
}

// Primer término: solo en los BORDES (no tapa a los personajes centrales ni los subtítulos).
export function drawNewForeground(ctx, set, W, H) {
  if (isSet3d(set)) return true; // decorados 3D: sin primer término (la imagen ya es el fondo completo)
  if (!DRAWERS[set]) return false;
  const S = Math.min(W, H) / 1080;
  const P = mkP(LAST.night);
  ctx.save();
  if (set === "salon2") {
    // respaldo de sofá (izquierda) y lámpara de pie (derecha)
    rr(ctx, -W * 0.04, H * 0.7, W * 0.12, H * 0.34, 12 * S); fs(ctx, P("#7b3f3f"), 3.5 * S);
    ctx.strokeStyle = "rgba(0,0,0,0.3)"; ctx.lineWidth = 2.5 * S; ctx.beginPath(); ctx.moveTo(W * 0.0, H * 0.72); ctx.lineTo(W * 0.0, H * 1.0); ctx.moveTo(W * 0.03, H * 0.72); ctx.lineTo(W * 0.03, H * 1.0); ctx.stroke();
    rr(ctx, W * 0.012, H * 0.7, W * 0.07, H * 0.045, 8 * S); fs(ctx, P("#c9a24a"), 2.5 * S);
    ctx.strokeStyle = P("#2b2f38"); ctx.lineWidth = 4 * S; ctx.beginPath(); ctx.moveTo(W * 0.955, H * 0.34); ctx.lineTo(W * 0.955, H * 0.95); ctx.stroke();
    ctx.fillStyle = P("#2b2f38"); ctx.beginPath(); ctx.ellipse(W * 0.955, H * 0.95, W * 0.03, H * 0.008, 0, 0, TAU); ctx.fill();
    poly(ctx, [[W * 0.915, H * 0.34], [W * 0.995, H * 0.34], [W * 0.98, H * 0.27], [W * 0.93, H * 0.27]]); fs(ctx, LAST.night ? "#e8c777" : P("#efe0b4"), 3 * S);
  } else if (set === "cocina2") {
    // respaldo de silla (izquierda) y esquina de mesa con frutero (derecha)
    ctx.fillStyle = P("#8a6a4c"); rr(ctx, -W * 0.02, H * 0.74, W * 0.08, H * 0.26, 8 * S); fs(ctx, P("#8a6a4c"), 3 * S);
    rr(ctx, W * 0.94, H * 0.9, W * 0.1, H * 0.12, 6 * S); fs(ctx, P("#d7c27a"), 3 * S);
    ctx.fillStyle = P("#d9534f"); ctx.beginPath(); ctx.arc(W * 0.965, H * 0.895, 9 * S, 0, TAU); ctx.fill(); ctx.fillStyle = P("#e8a838"); ctx.beginPath(); ctx.arc(W * 0.985, H * 0.9, 8 * S, 0, TAU); ctx.fill();
  } else if (set === "portal") {
    // rueda de bici (izquierda) y macetón (derecha)
    ctx.strokeStyle = P("#20232b"); ctx.lineWidth = 7 * S; ctx.beginPath(); ctx.arc(-W * 0.02, H * 0.9, H * 0.1, 0, TAU); ctx.stroke();
    ctx.lineWidth = 1.6 * S; for (let i = 0; i < 12; i++) { const a = (i / 12) * TAU; ctx.beginPath(); ctx.moveTo(-W * 0.02, H * 0.9); ctx.lineTo(-W * 0.02 + Math.cos(a) * H * 0.1, H * 0.9 + Math.sin(a) * H * 0.1); ctx.stroke(); }
    ctx.lineWidth = 6 * S; ctx.beginPath(); ctx.moveTo(-W * 0.02, H * 0.9); ctx.lineTo(W * 0.06, H * 0.76); ctx.stroke();
    rr(ctx, W * 0.93, H * 0.9, W * 0.07, H * 0.1, 6 * S); fs(ctx, P("#c96f4a"), 3 * S);
    ctx.fillStyle = P("#3f9d5a"); for (let i = 0; i < 5; i++) { ctx.save(); ctx.translate(W * 0.965, H * 0.9); ctx.rotate(-0.9 + i * 0.45); ctx.beginPath(); ctx.ellipse(0, -H * 0.04, 9 * S, H * 0.04, 0, 0, TAU); ctx.fill(); ctx.stroke(); ctx.restore(); }
  } else if (set === "terraza") {
    // silla de plástico (izquierda) y tiesto (derecha)
    rr(ctx, -W * 0.02, H * 0.77, W * 0.075, H * 0.03, 6 * S); fs(ctx, P("#f4efe0"), 3 * S);
    rr(ctx, -W * 0.02, H * 0.69, W * 0.02, H * 0.1, 6 * S); fs(ctx, P("#f4efe0"), 3 * S);
    ctx.strokeStyle = P("#d9d4c4"); ctx.lineWidth = 6 * S; [0.0, 0.045].forEach((f) => { ctx.beginPath(); ctx.moveTo(W * f, H * 0.8); ctx.lineTo(W * (f + 0.01), H * 0.96); ctx.stroke(); });
    rr(ctx, W * 0.925, H * 0.88, W * 0.08, H * 0.12, 8 * S); fs(ctx, P("#b5483f"), 3 * S);
    ctx.fillStyle = P("#3f9d5a"); for (let i = 0; i < 6; i++) { ctx.save(); ctx.translate(W * 0.965, H * 0.88); ctx.rotate(-1.0 + i * 0.4); ctx.beginPath(); ctx.ellipse(0, -H * 0.045, 9 * S, H * 0.045, 0, 0, TAU); ctx.fill(); ctx.stroke(); ctx.restore(); }
  }
  ctx.restore();
  return true;
}

// Prenda con marca (opcional): «NEOGEST LAB» pequeño en el pecho de la camiseta. Se llama dentro del
// dibujo del torso, con el origen en los pies del personaje y u = altura/100. No se llama si merch es falso.
export function drawMerchChest(ctx, u, shirtHex, flip) {
  const lum = (() => { try { const [r, g, b] = hexRgb(shirtHex); return 0.299 * r + 0.587 * g + 0.114 * b; } catch { return 100; } })();
  const dark = lum < 140;
  ctx.save();
  if (flip) ctx.scale(-1, 1); // el dibujo del personaje va espejado cuando mira a la izquierda: el texto debe leerse bien
  ctx.translate(0, -24 * u);
  ctx.textAlign = "center"; ctx.textBaseline = "middle";
  ctx.fillStyle = dark ? "rgba(255,255,255,0.92)" : "rgba(19,48,90,0.95)";
  ctx.font = `800 ${3.1 * u}px Montserrat, sans-serif`;
  ctx.fillText("NEOGEST LAB", 0, 0, 27 * u);
  ctx.fillStyle = "#12B8C8"; ctx.fillRect(-11 * u, 2.4 * u, 22 * u, 0.55 * u);
  ctx.font = `700 ${1.9 * u}px Montserrat, sans-serif`;
  ctx.fillStyle = dark ? "rgba(255,255,255,0.8)" : "rgba(19,48,90,0.85)";
  ctx.fillText("Apps con IA", 0, 4.9 * u, 22 * u);
  ctx.restore();
}
