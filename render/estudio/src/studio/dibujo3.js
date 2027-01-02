// DIBUJO «PRO» de los humanos, EN PRUEBA (31/12/2026, muestras para que el dueño elija). No sustituye a nada:
// solo se usa si equipo/control/dibujo.json dice "pulido" (B: mismas proporciones, acabado profesional) o
// "animado" (C: proporciones de serie animada para adultos). Con "nuevo" y "clasico" este archivo no pinta nada.
// Acabado común: contorno exterior grueso y líneas interiores finas, sombra plana con una sola luz (arriba a la
// izquierda), peso en una pierna, manos relajadas y cara que actúa (párpados, cejas y boca).
// Coordenadas: origen en los pies, y negativa hacia arriba, u = unidad del personaje. La cabeza usa el espacio
// de siempre (centro (0,-62)), así valen los accesorios de characters.js (gafas, gorras, coleta, capucha…).
import { mano, tono } from "./dibujo2.js";
import { rodilla } from "./animacion.js";
import { accAtras, accTorso, accDelante, accCapuchaAtras, accCabeza } from "./characters.js";
import { drawMerchChest } from "./sets2.js";

const INK = "#1b1626";
export const ESCALA = 0.9;   // para que B y C ocupen en pantalla lo mismo que el dibujo actual
const TAU = Math.PI * 2;
const SOMBRA = "rgba(62,22,88,0.23)";
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;

export const PRO = {
  pulido: { cadera: -62, barbilla: -112.5, hombro: -103, cabeza: 0.76, ancho: 1, mano: 1.08, brazoA: 22, brazoB: 20, zapato: 1, cartoon: false },
  animado: { cadera: -46, barbilla: -91, hombro: -83.5, cabeza: 1.06, ancho: 0.95, mano: 1.3, brazoA: 18.5, brazoB: 17, zapato: 1.22, cartoon: true },
};

// Lo que distingue a cada personaje. Lo que no esté aquí sale con los valores por defecto.
const PERFIL = {
  jambo: { cara: { w: 17.4, sien: 18.2, menton: -36.5, j: 0.74 }, hombros: 13.5, cintura: 11, caderas: 11, iris: "#6a5236", nariz: "larga", postura: "arrastrado", piernas: 1 },
  rosa: { cara: { w: 19.4, sien: 19.6, menton: -40, j: 0.68 }, hombros: 14.5, cintura: 9, caderas: 14.5, iris: "#7a4f28", nariz: "chata", postura: "jefa", piernas: 0.9 },
  felipe: { cara: { w: 21, sien: 19.4, menton: -39, j: 1.22 }, hombros: 19, cintura: 19.5, caderas: 15, iris: "#547a52", nariz: "patata", postura: "pasmado", piernas: 1.15 },
};
PERFIL.matias = PERFIL.felipe;   // mismo cuerpo y cara
const perfilDe = (c, quien) => PERFIL[quien] || {
  cara: { w: c.belly > 1.15 ? 21 : 19, sien: 19, menton: -40, j: c.lashes ? 0.8 : c.belly > 1.15 ? 1.2 : 1 },
  hombros: (c.lashes ? 14.5 : 17) * Math.pow(c.belly || 1, 0.7), cintura: (c.lashes ? 10.5 : 14) * Math.pow(c.belly || 1, 1.3), caderas: (c.lashes ? 14 : 13) * Math.pow(c.belly || 1, 0.8),
  iris: "#4a3222", nariz: c.lashes ? "chata" : "patata", postura: c.lashes ? "jefa" : "pasmado", piernas: 1,
};

// ---------- herramientas de trazo ----------
let LUZ = 1;   // +1: luz por la izquierda del lienzo local; -1 con el personaje volteado, para que la luz no cambie de lado
function P(d) { const p = new Path2D(); d(p); return p; }
/** Pieza con relleno, sombra plana en el lado contrario a la luz y contorno fino. */
let GRUESO = 1;   // personajes con `perfilado`: contorno más marcado
function forma(ctx, u, path, fill, { lw = 0.62, sombra = 2.2, color = SOMBRA } = {}) {
  ctx.fillStyle = fill; ctx.fill(path);
  if (sombra) {
    ctx.save(); ctx.clip(path);
    const s = new Path2D(); s.rect(-900 * u, -900 * u, 1800 * u, 1800 * u);
    s.addPath(path, new DOMMatrix().translate(-LUZ * sombra * u, -sombra * 0.72 * u));
    ctx.fillStyle = color; ctx.fill(s, "evenodd"); ctx.restore();
  }
  if (lw) { ctx.lineJoin = "round"; ctx.lineCap = "round"; ctx.strokeStyle = INK; ctx.lineWidth = lw * u * GRUESO; ctx.stroke(path); }
}
function trazo(ctx, u, color, lw, pts) {   // [x0,y0,x1,y1] · [x0,y0,cx,cy,x1,y1] · [x0,y0,c1x,c1y,c2x,c2y,x1,y1], en unidades u
  const q = pts.map((v) => v * u);
  ctx.strokeStyle = color; ctx.lineWidth = lw * u; ctx.lineCap = "round"; ctx.lineJoin = "round"; ctx.beginPath(); ctx.moveTo(q[0], q[1]);
  if (q.length === 8) ctx.bezierCurveTo(q[2], q[3], q[4], q[5], q[6], q[7]); else if (q.length === 6) ctx.quadraticCurveTo(q[2], q[3], q[4], q[5]); else ctx.lineTo(q[2], q[3]);
  ctx.stroke();
}
function elipse(ctx, x, y, rx, ry, fill, rot = 0) { ctx.beginPath(); ctx.ellipse(x, y, Math.max(0.01, rx), Math.max(0.01, ry), rot, 0, TAU); ctx.fillStyle = fill; ctx.fill(); }
function sinHombro(ctx, u, path, S, radio, lw = 0.62) {   // contorno del brazo sin la tapa redonda del hombro
  ctx.save(); const fuera = new Path2D(); fuera.rect(-900 * u, -900 * u, 1800 * u, 1800 * u); fuera.arc(S[0], S[1], radio, 0, TAU); ctx.clip(fuera, "evenodd");
  ctx.lineJoin = "round"; ctx.strokeStyle = INK; ctx.lineWidth = lw * u; ctx.stroke(path); ctx.restore();
}
function costura(ctx, u, pts, color = "rgba(255,255,255,0.34)") { ctx.save(); ctx.setLineDash([1.3 * u, 1.1 * u]); trazo(ctx, u, color, 0.36, pts); ctx.restore(); }
/** Silueta de un miembro (hombro-codo-mano o cadera-rodilla-tobillo) con la articulación redondeada. Puntos en px, radios en px. */
function miembro(A, B, C, ra, rb, rc, bulto = 0) {
  const k = 0.34, a = [B[0] + (A[0] - B[0]) * k, B[1] + (A[1] - B[1]) * k], c = [B[0] + (C[0] - B[0]) * k, B[1] + (C[1] - B[1]) * k];
  const eje = [];
  const recta = (p, q, n, r0, r1, t0, t1, b) => { for (let i = 0; i <= n; i++) { const t = i / n; eje.push([lerp(p[0], q[0], t), lerp(p[1], q[1], t), lerp(r0, r1, t) + b * Math.sin(Math.PI * clamp(t * 1.15)), lerp(t0, t1, t)]); } };
  recta(A, a, 8, ra, lerp(ra, rb, 0.66), 0, 0.33, 0);
  for (let i = 1; i < 8; i++) { const t = i / 8, m = 1 - t; eje.push([m * m * a[0] + 2 * m * t * B[0] + t * t * c[0], m * m * a[1] + 2 * m * t * B[1] + t * t * c[1], rb]); }
  recta(c, C, 9, lerp(rb, rc, 0.2), rc, 0.66, 1, bulto);
  const iz = [], de = [];
  eje.forEach((p, i) => {
    const q = eje[Math.max(0, i - 1)], s = eje[Math.min(eje.length - 1, i + 1)], th = Math.atan2(s[1] - q[1], s[0] - q[0]);
    iz.push([p[0] - Math.sin(th) * p[2], p[1] + Math.cos(th) * p[2]]); de.push([p[0] + Math.sin(th) * p[2], p[1] - Math.cos(th) * p[2]]);
  });
  const t0 = Math.atan2(eje[1][1] - eje[0][1], eje[1][0] - eje[0][0]), n = eje.length - 1, t1 = Math.atan2(eje[n][1] - eje[n - 1][1], eje[n][0] - eje[n - 1][0]);
  return P((p) => {
    iz.forEach(([x, y], i) => i ? p.lineTo(x, y) : p.moveTo(x, y));
    p.arc(C[0], C[1], rc, t1 + Math.PI / 2, t1 - Math.PI / 2, true);
    for (let i = n; i >= 0; i--) p.lineTo(de[i][0], de[i][1]);
    p.arc(A[0], A[1], ra, t0 - Math.PI / 2, t0 + Math.PI / 2, true);
    p.closePath();
  });
}

// ---------- actuación ----------
// La emoción efectiva: quien habla actúa la del guion (campo emo); quien escucha, la cara que le pone el spec.
const DE_GUION = { grita: "grito", enfado: "enfadado", sorpresa: "sorprendido", miedo: "miedo", chulea: "chulo", ironia: "ironia", cansado: "cansado", susurra: "susurra", llora: "triste", rie: "risa", seco: "seco", asco: "asco", verguenza: "verguenza" };
export const emocionDe = (st) => (st.habla && DE_GUION[st.emo]) || st.expr || "neutral";
const FUERTE = new Set(["grito", "enfadado", "miedo", "sorprendido", "risa", "asco"]);
/** Cómo cambia según quién tiene delante: el Nene con Rosa se recoloca y se pone nervioso; Rosa disimula que le gusta. */
function socialDe(st, e) {
  if (st.social === "nervioso" && ["neutral", "chulo", "seco", "feliz"].includes(e)) return { tipo: "nervioso", fase: Math.floor((st.t + st.seed * 0.7) / 0.9) % 3 };
  if (st.social === "disimula" && !FUERTE.has(e)) return { tipo: "disimula", corta: (st.t * 0.55 + st.seed) % 1 > 0.62 };
  return null;
}

// ---------- postura ----------
/** Cómo se planta cada uno: peso en una pierna, hombros en contra de la cadera y manos según carácter y emoción. */
function postura(c, pf, K, st, e, soc) {
  const resp = Math.sin(st.t * 1.8 + st.seed), vaiven = Math.sin(st.t * 1.05 + st.seed * 1.9);
  const base = {
    arrastrado: { px: -3.2, cad: 2.4, hom: -2.2, pecho: 1.6, cab: 0.075, hundido: 3.2, izq: "bolsillo", der: "bolsillo" },
    jefa: { px: 3.6, cad: -3, hom: 2, pecho: -0.6, cab: -0.075, hundido: 0, izq: "relajada", der: "cadera" },
    pasmado: { px: -1.6, cad: 1.2, hom: -0.8, pecho: -0.5, cab: 0.04, hundido: 1.6, izq: "relajada", der: "bolsillo" },
  }[pf.postura];
  const o = { ...base }, pon = (v) => Object.assign(o, v), jefa = pf.postura === "jefa";
  if (e === "grito") pon({ izq: "puno", der: "senala", cab: -0.07, hundido: -2.5, pecho: 4.2, px: 0, cad: 0, hom: 0 });
  if (e === "enfadado") pon({ izq: jefa ? "cadera" : "puno", der: st.habla ? "senala" : "puno", cab: 0.05, hundido: -0.5, pecho: 2.6, px: base.px * 0.3, cad: base.cad * 0.3, hom: 0 });
  if (e === "sorprendido") pon({ izq: "arriba", der: "arriba", cab: -0.07, hundido: -3.5, pecho: -3, px: 0, cad: 0, hom: 0 });
  if (e === "miedo") pon({ izq: "boca", der: "boca", cab: 0.06, hundido: -2, pecho: -3.6, px: -2, cad: 0, hom: 0 });
  if (e === "asco") pon({ izq: "relajada", der: "aparta", cab: -0.13, hundido: 0.5, pecho: -3.8 });
  if (e === "verguenza") pon({ izq: "juntas", der: "juntas", cab: 0.16, hundido: 3, pecho: 0.6, px: 0, cad: 0 });
  if (e === "risa") pon({ izq: "barriga", der: "barriga", cab: -0.16, hundido: -1 + Math.abs(Math.sin(st.t * 11)) * 2.4, pecho: -2.4 });
  if (e === "chulo") pon(jefa ? { izq: "cadera", der: "cadera", cab: -0.13, pecho: -1.6, hundido: -1 } : { izq: "bolsillo", der: "pecho", cab: -0.12, pecho: -2.8, hundido: -1.5, px: base.px * 1.35, cad: base.cad * 1.3 });
  if (e === "ironia") pon({ izq: jefa ? "cadera" : "bolsillo", der: "palma", cab: 0.13, pecho: -1, px: base.px * 1.3, cad: base.cad * 1.25 });
  if (e === "seco") pon({ izq: "cruzados", der: "cruzados", cab: -0.04, pecho: -1, hundido: 0 });
  if (e === "susurra") pon({ izq: jefa ? "cadera" : "bolsillo", der: "boca", cab: 0.16, pecho: 3.4, hundido: 2, px: base.px * 0.5 });
  if (e === "feliz") pon({ der: jefa ? "cadera" : "arribita", izq: "relajada", hundido: -1.5, cab: 0.07 });
  if (e === "triste") pon({ izq: "relajada", der: "relajada", cab: 0.18, hundido: 4.8, pecho: 1.8 });
  if (e === "cansado") pon({ izq: "relajada", der: jefa ? "frente" : "relajada", cab: 0.15, hundido: 4.5, pecho: 1.5 });
  if (soc?.tipo === "nervioso") {   // se estira, se arregla el pelo, se estira la camiseta, no sabe qué hacer con las manos
    pon({ hundido: -0.8, pecho: -1.8, cab: [0.1, -0.02, 0.06][soc.fase], px: base.px * 0.25, cad: base.cad * 0.25, hom: Math.sin(st.t * 3) * 0.9 });
    pon([{ izq: "relajada", der: "pelo" }, { izq: "camiseta", der: "camiseta" }, { izq: "juntas", der: "juntas" }][soc.fase]);
  }
  if (c.pipas && !["arriba", "boca"].includes(o.izq)) o.izq = "objeto";
  // gestos pedidos por el guion (equipo/control/gestos.json); mandan sobre la emoción
  const gs = new Set(st.gestos || []);
  if (gs.has("dormido")) pon({ izq: "relajada", der: "relajada", cab: 0.24, hundido: 4.8, pecho: 2, px: base.px * 0.3 });
  if (gs.has("hipnotizado")) pon({ izq: "relajada", der: "relajada", cab: 0.11, hundido: 1, pecho: 0, px: 0, cad: 0, hom: 0 });
  if (gs.has("senala")) o.der = "senala";
  if (gs.has("alfrente")) o.der = "alfrente";
  if (gs.has("reloj")) o.der = "reloj";
  if (gs.has("movil")) o.der = "movil";
  if (gs.has("ensena_movil")) o.der = "ensena";
  if (gs.has("mano_al_pelo")) o.izq = "pelo";
  for (const g of gs) { const [lado, t] = g.split(":"); if (t && (lado === "der" || lado === "izq")) o[lado] = t; }   // Matías 02/01/2027
  o.resp = resp * 0.5; o.vaiven = vaiven * 0.5;
  return o;
}

// ---------- brazos ----------
/** Destino de la mano. s = lado (+1 derecha de la pantalla); S = hombro; devuelve {x, y, gesto, ang}. Todo en unidades u. */
function destino(tipo, s, S, K, pf, o, st) {
  const L = K.brazoA + K.brazoB, cad = K.cadera, barb = K.barbilla + o.hundido;
  switch (tipo) {
    // señala AL ESPECTADOR: puño de frente con el índice hacia la cámara
    case "alfrente": return { x: o.px + s * 11, y: S[1] + 15 + 0.9 * Math.sin(st.t * 7), gesto: "alfrente", dir: s, ang: 0 };
    case "reloj": return { x: S[0] + s * L * 0.7, y: S[1] + L * 0.22, gesto: "puno", dir: s, ang: s > 0 ? -0.2 : Math.PI + 0.2 };
    case "movil": return { x: S[0] + s * L * 0.42, y: S[1] + L * 0.42, gesto: "puno", dir: s, ang: s > 0 ? -0.9 : Math.PI + 0.9 };
    case "ensena": return { x: S[0] + s * L * 0.8, y: S[1] + L * 0.16, gesto: "puno", dir: s, ang: s > 0 ? -0.2 : Math.PI + 0.2 };
    case "objeto": return { x: o.px + s * (pf.caderas * K.ancho + 5), y: cad - 14, gesto: "puno", dir: s, ang: s > 0 ? -0.4 : Math.PI + 0.4 };
    case "cadera": return { x: o.px + s * (pf.caderas * K.ancho + 0.8), y: cad - (K.cartoon ? 4 : 7), gesto: "agarra", dir: s };
    case "bolsillo": return { x: o.px + s * (pf.caderas * K.ancho * 0.52), y: cad + 4.5, gesto: "bolsillo", dir: s };
    case "puno": return { x: o.px + s * (pf.caderas * K.ancho + (K.cartoon ? 4 : 5)), y: cad - (K.cartoon ? 3 : 5), gesto: "puno", dir: s };
    case "arriba": return { x: S[0] + s * L * 0.55, y: S[1] - L * 0.12, gesto: "abierta", dir: s, ang: -Math.PI / 2 + s * 0.3 };
    case "arribita": return { x: S[0] + s * L * 0.55, y: S[1] + L * 0.2, gesto: "abierta", dir: s, ang: -Math.PI / 2 + s * 0.5 };
    case "explica": return { x: S[0] + s * L * 0.56, y: S[1] + L * (0.4 + 0.07 * Math.sin(st.t * 4.2)), gesto: "abierta", dir: s, ang: s > 0 ? -0.35 : Math.PI + 0.35 };
    case "palma": return { x: S[0] + s * L * 0.62, y: S[1] + L * (0.22 + 0.05 * Math.sin(st.t * 3.4)), gesto: "abierta", dir: s, ang: s > 0 ? -0.55 : Math.PI + 0.55 };
    case "senala": return { x: S[0] + s * L * 0.78, y: S[1] + L * (0.1 + 0.09 * Math.sin(st.t * 7)), gesto: "senala", dir: s, ang: s > 0 ? -0.18 : Math.PI + 0.18 };
    case "aparta": return { x: S[0] + s * L * 0.66, y: S[1] + L * 0.16, gesto: "abierta", dir: s, ang: -Math.PI / 2 };
    case "pecho": return { x: o.px + s * 3, y: S[1] + 13, gesto: "puno", dir: s, ang: s > 0 ? Math.PI + 0.25 : -0.25 };
    case "cruzados": return { x: o.px - s * pf.hombros * K.ancho * 0.6, y: S[1] + (s > 0 ? 17 : 20), gesto: "relajada", dir: s, ang: s > 0 ? Math.PI - 0.15 : 0.15 };
    case "boca": return { x: o.px * 0.55 + s * pf.cara.w * K.cabeza * 0.95, y: barb - 3, gesto: "abierta", dir: s, ang: -Math.PI / 2 - s * 0.35, sobre: true };
    case "frente": return { x: o.px * 0.55 + s * 13, y: barb - 31, gesto: "relajada", dir: s, ang: -Math.PI / 2 - s * 0.9, sobre: true };
    case "pelo": return { x: o.px * 0.55 + s * (pf.cara.sien * K.cabeza + 2), y: barb - 27 + Math.sin(st.t * 9) * 1.6, gesto: "relajada", dir: s, ang: -Math.PI / 2 - s * 0.5, sobre: true };
    case "camiseta": return { x: o.px + s * 6.5, y: cad - 9 + Math.max(0, Math.sin(st.t * 7)) * 3, gesto: "relajada", dir: s, ang: Math.PI / 2 + s * 0.2 };
    case "juntas": return { x: o.px + s * 2.4, y: cad - 23 + s * Math.sin(st.t * 8) * 1.2, gesto: "relajada", dir: s, ang: s > 0 ? Math.PI - 0.7 : 0.7 };
    case "barriga": return { x: o.px + s * 6, y: cad - 11 + Math.abs(Math.sin(st.t * 11)) * 1.5, gesto: "abierta", dir: s, ang: s > 0 ? Math.PI - 0.2 : 0.2 };
    default: return { x: S[0] + s * L * (K.cartoon ? 0.2 : 0.14) + o.vaiven * 0.8, y: S[1] + L * 0.93 + o.resp * 0.5, gesto: "relajada", dir: s };
  }
}
const backOut = (k) => 1 + 2.7 * (k - 1) ** 3 + 1.7 * (k - 1) ** 2;
function brazoCalc(K, pf, o, st, e, soc, s, tipo) {
  const S = [o.px + o.pecho * 0.3 + s * (pf.hombros * K.ancho - 3.2), K.hombro + o.hundido + s * o.hom - o.resp * 0.6 + 4.8];
  let d = destino(tipo, s, S, K, pf, o, st);
  if (st.talk > 0.02 && s === 1 && !soc && !st.gestos?.some((g) => g === "dormido" || g === "hipnotizado") && ["relajada", "bolsillo", "cadera"].includes(tipo) && e !== "triste" && e !== "cansado") {
    // gesticula al hablar: gesto amplio (la mano sale del bolsillo), sube y baja sin saltos según cuánto está hablando
    const g = destino(["explica", "senala", "palma"][Math.floor(st.t / 1.5 + st.seed) % 3], s, S, K, pf, o, st), k = clamp(st.talk * 1.15);
    d = { ...(k > 0.45 ? g : d), x: lerp(d.x, g.x, k), y: lerp(d.y, g.y, k - (k > 0.8 ? st.energia * 0.04 : 0)) };
  }
  // al entrar en la pose: la mano viene desde abajo, se pasa un poco y vuelve (no son muñecos tiesos)
  if (st.lt < 0.34 && !st.telefono) {
    const r = destino("relajada", s, S, K, pf, o, st), k = backOut(clamp(st.lt / 0.34));
    d = { ...d, x: lerp(r.x, d.x, k), y: lerp(r.y, d.y, k) };
  }
  const a = rodilla(S[0], S[1], d.x, d.y, K.brazoA, K.brazoB, 1), b = rodilla(S[0], S[1], d.x, d.y, K.brazoA, K.brazoB, -1);
  const arriba = ["arriba", "arribita", "explica", "senala", "palma"].includes(tipo) || (st.talk > 0.45 && s === 1 && !soc);
  const codo = tipo !== "cruzados" && arriba ? (a.ky > b.ky ? a : b) : (a.kx * s > b.kx * s ? a : b);
  return { s, S, E: [codo.kx, codo.ky], H: [codo.fx, codo.fy], gesto: d.gesto, ang: d.ang, sobre: !!d.sobre, tipo };
}
function manoRelajada(ctx, u, x, y, ang, th, piel, k, unas) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang - Math.PI / 2); ctx.scale(k * th, k);
  forma(ctx, u, P((p) => {   // palma, dedos juntos y curvados hacia el muslo, meñique detrás
    p.moveTo(-2.3 * u, -0.8 * u); p.bezierCurveTo(-3.6 * u, 2 * u, -3.9 * u, 6 * u, -3.5 * u, 9 * u);
    p.bezierCurveTo(-3.3 * u, 10.8 * u, -1.9 * u, 11 * u, -1.6 * u, 9.4 * u); p.bezierCurveTo(-1.7 * u, 11.9 * u, 0.3 * u, 12.2 * u, 0.5 * u, 10 * u);
    p.bezierCurveTo(0.6 * u, 12 * u, 2.6 * u, 11.8 * u, 2.5 * u, 9.6 * u); p.bezierCurveTo(3.6 * u, 10.4 * u, 4 * u, 8.4 * u, 3.2 * u, 6 * u);
    p.lineTo(2.4 * u, -0.8 * u); p.closePath();
  }), piel, { sombra: 1.2 });
  [-1.55, 0.45, 2.4].forEach((dx) => trazo(ctx, u, "rgba(70,25,35,0.65)", 0.4, [dx, 9.6, dx - 0.5, 7.6, dx - 0.3, 5.4]));
  forma(ctx, u, P((p) => { p.moveTo(1.6 * u, 0.6 * u); p.bezierCurveTo(4.6 * u, 1.6 * u, 5.4 * u, 4.6 * u, 4.6 * u, 6.8 * u); p.bezierCurveTo(3.9 * u, 8.4 * u, 2.4 * u, 7.8 * u, 2.7 * u, 6 * u); p.bezierCurveTo(2.8 * u, 4.6 * u, 2.2 * u, 3.6 * u, 1 * u, 3 * u); }), piel, { sombra: 0.7 });
  if (unas) elipse(ctx, 4.1 * u, 6.4 * u, 0.45 * u, 0.8 * u, "rgba(255,210,220,0.85)", 0.3);
  ctx.restore();
}
// mano vista de frente señalando a la cámara: puño, tres dedos recogidos, pulgar y la yema del índice en primer término
function manoAlFrente(ctx, u, x, y, th, piel, k) {
  ctx.save(); ctx.translate(x, y); ctx.scale(k * th, k);
  forma(ctx, u, P((p) => { p.moveTo(-6 * u, -1 * u); p.bezierCurveTo(-6.4 * u, -5.4 * u, 4.4 * u, -6 * u, 5.8 * u, -1.6 * u); p.bezierCurveTo(7 * u, 3 * u, 4.6 * u, 7.4 * u, 0, 7.4 * u); p.bezierCurveTo(-4.6 * u, 7.4 * u, -6 * u, 3.6 * u, -6 * u, -1 * u); p.closePath(); }), piel, { sombra: 1.6, lw: 0.75 });
  [2.2, 4.6].forEach((dy) => trazo(ctx, u, "rgba(70,25,35,0.7)", 0.5, [-5.4, dy - 0.4, -1, dy + 0.8, 3.6, dy - 0.2]));   // dedos recogidos
  forma(ctx, u, P((p) => { p.moveTo(3.6 * u, -3.4 * u); p.bezierCurveTo(7.6 * u, -2.6 * u, 6.8 * u, 3.4 * u, 3.4 * u, 3.6 * u); p.bezierCurveTo(1.6 * u, 3.4 * u, 2 * u, 1 * u, 3 * u, -0.2 * u); p.closePath(); }), piel, { sombra: 0.6, lw: 0.55 });   // pulgar
  forma(ctx, u, P((p) => p.ellipse(-1.6 * u, -1.8 * u, 3.1 * u, 3.3 * u, 0, 0, TAU)), piel, { sombra: 1.1, lw: 0.85 });   // yema del índice, hacia la cámara
  trazo(ctx, u, "rgba(255,240,230,0.85)", 0.8, [-3, -3, -1.8, -4, -0.4, -3.4]);
  ctx.restore();
}
function brazoPro(ctx, u, c, K, br, { larga, manga }) {
  const px = (p) => [p[0] * u, p[1] * u], S = px(br.S), E = px(br.E), H = px(br.H), mujer = !!c.lashes;
  const g = (mujer ? 0.82 : 1) * clamp(Math.pow(c.belly || 1, 0.55), 0.86, 1.2) * (K.cartoon ? 1.1 : 1);
  const todo = miembro(S, E, H, 3.9 * u * g, 2.65 * u * g, 1.85 * u * g, 0.35 * u);
  forma(ctx, u, todo, larga ? manga : c.skin, { sombra: 1.5, lw: 0 }); sinHombro(ctx, u, todo, S, 5.6 * u * g);
  if (larga) {
    if (c.sudadera) {   // puño de canalé
      const d = [H[0] - E[0], H[1] - E[1]], n = Math.hypot(d[0], d[1]) || 1, q = [H[0] - d[0] / n * 5 * u, H[1] - d[1] / n * 5 * u];
      forma(ctx, u, miembro(q, [(q[0] + H[0]) / 2, (q[1] + H[1]) / 2], H, 2.9 * u * g, 2.6 * u * g, 2.4 * u * g), tono(manga, -0.14), { sombra: 0.6, lw: 0.5 });
    }
    trazo(ctx, u, "rgba(20,8,35,0.5)", 0.42, [br.E[0] - 2 * br.s, br.E[1] - 1.4, br.E[0], br.E[1], br.E[0] + 1.6 * br.s, br.E[1] + 1.2]);
  } else {
    const k = 0.62, M = [lerp(S[0], E[0], k), lerp(S[1], E[1], k)];
    const m = miembro(S, [(S[0] + M[0]) / 2, (S[1] + M[1]) / 2], M, 4.3 * u * g, 3.8 * u * g, 3.45 * u * g);
    forma(ctx, u, m, manga, { sombra: 1.7, lw: 0 }); sinHombro(ctx, u, m, S, 6 * u * g);
    trazo(ctx, u, "rgba(120,55,45,0.55)", 0.4, [br.E[0] - 1.1, br.E[1] - 0.2, br.E[0], br.E[1] + 0.8, br.E[0] + 1.1, br.E[1] - 0.4]);
  }
  const ang = br.ang ?? Math.atan2(br.H[1] - br.E[1], br.H[0] - br.E[0]), k = K.mano * (mujer ? 0.86 : 1);
  if (br.gesto === "relajada") manoRelajada(ctx, u, H[0], H[1], ang, -br.s, c.skin, k, mujer);
  else if (br.gesto === "agarra") manoRelajada(ctx, u, H[0], H[1], br.s > 0 ? 2.25 : 0.9, -br.s, c.skin, k * 0.95, mujer);
  else if (br.gesto === "bolsillo") {   // la muñeca entra en el pantalón: bulto de la mano, boca del bolsillo y el pulgar fuera
    const s = br.s, [x, y] = br.H, p = (dx, dy) => [(x + s * dx) * u, (y + dy) * u];
    // bulto suave de la tela (mismo color, sin contorno cerrado: un contorno entero lo hacía parecer un guante)
    ctx.fillStyle = c.pants || "#3d4350"; ctx.fill(P((q) => { q.moveTo(...p(-3.6, -0.4)); q.bezierCurveTo(...p(-4.6, 4), ...p(-2.6, 8), ...p(0.4, 7.8)); q.bezierCurveTo(...p(3.4, 7.6), ...p(4.4, 4.6), ...p(3.6, 2)); q.closePath(); }));
    trazo(ctx, u, "rgba(12,4,28,0.6)", 0.5, [x - s * 2.8, y + 6.6, x + s * 0.4, y + 8.6, x + s * 3.4, y + 5.6]);
    trazo(ctx, u, "rgba(255,255,255,0.22)", 0.9, [x - s * 2.2, y + 3.4, x, y + 5.2, x + s * 2, y + 4.8]);
    trazo(ctx, u, INK, 1.2, [x - s * 5, y - 1.8, x - s * 0.4, y + 0.2, x + s * 4.8, y + 3.2]);
    trazo(ctx, u, "rgba(255,255,255,0.45)", 0.5, [x - s * 4.6, y - 0.3, x - s * 0.4, y + 1.7, x + s * 4.2, y + 4.5]);
    forma(ctx, u, P((q) => { q.moveTo(...p(-2.6, -1.4)); q.bezierCurveTo(...p(-5.4, -0.8), ...p(-5.8, 4), ...p(-4.2, 4.4)); q.bezierCurveTo(...p(-2.8, 4.4), ...p(-3, 1.6), ...p(-1.2, -0.2)); }), c.skin, { sombra: 0.5, lw: 0.5 });
  } else if (br.gesto === "alfrente") manoAlFrente(ctx, u, H[0], H[1], -br.s, c.skin, k * 1.1);
  else mano(ctx, u, H[0], H[1], ang, br.gesto, -br.s, c.skin, k * 0.98, mujer);
}

// ---------- piernas y zapatos ----------
function zapatoPro(ctx, u, x, y, s, color, k) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s * k, k);
  const claro = ["#f2f2f2", "#e9e6e0", "#d9d6cc"].includes(color);
  forma(ctx, u, P((p) => { p.moveTo(-4.3 * u, -1.6 * u); p.bezierCurveTo(-4.8 * u, -5.6 * u, -3 * u, -7.2 * u, 0, -6.8 * u); p.bezierCurveTo(2.2 * u, -6.4 * u, 3 * u, -5 * u, 6 * u, -4.5 * u); p.bezierCurveTo(10.6 * u, -3.8 * u, 11.6 * u, -0.6 * u, 9.6 * u, -0.2 * u); p.lineTo(-3.8 * u, 0.2 * u); p.closePath(); }), color, { sombra: 1.3 });
  forma(ctx, u, P((p) => { p.moveTo(-4.7 * u, -1.5 * u); p.bezierCurveTo(0, -0.8 * u, 6 * u, -1.1 * u, 10.4 * u, -1.6 * u); p.bezierCurveTo(11.8 * u, 0.8 * u, 9.4 * u, 1.7 * u, 6 * u, 1.6 * u); p.lineTo(-3 * u, 1.6 * u); p.bezierCurveTo(-5.4 * u, 1.6 * u, -5.4 * u, -0.6 * u, -4.7 * u, -1.5 * u); p.closePath(); }), claro ? "#9b9ba8" : "#ece8dc", { sombra: 0.8 });
  trazo(ctx, u, claro ? "#6c6e7a" : "rgba(255,255,255,0.55)", 0.42, [5.2, -4.2, 8.6, -3, 8, -1.4]);
  [[0, -5.9], [1.5, -5.1], [3, -4.5]].forEach(([px, py]) => trazo(ctx, u, claro ? "#44465a" : "#f4f1e8", 0.55, [px - 1, py + 0.8, px + 1.1, py - 0.3]));
  ctx.restore();
}
function piernasPro(ctx, u, c, K, pf, o) {
  const pant = c.pants || "#3d4350", gordo = clamp(Math.pow(c.belly || 1, 0.5), 0.88, 1.18) * pf.piernas * (K.cartoon ? 1.04 : 1);
  const tobillo = -6.6 * K.zapato, apoyo = o.px <= 0 ? -1 : 1;   // la pierna que carga el peso
  const patas = [-apoyo, apoyo].map((s) => {
    const carga = s === apoyo, hx = o.px + s * pf.caderas * K.ancho * 0.5, hy = K.cadera + s * o.cad * 0.6 + 1;
    const fx = carga ? o.px * 0.55 + s * 5.6 : s * (K.cartoon ? 10.5 : 11.5);
    const kx = lerp(hx, fx, 0.5) + (carga ? s * 0.5 : -s * 1.6), ky = lerp(hy, tobillo, carga ? 0.5 : 0.53);
    return { s, carga, H: [hx * u, hy * u], R: [kx * u, ky * u], T: [fx * u, tobillo * u], fx, kx, ky, hx, hy };
  });
  patas.forEach((l) => {
    if (c.bermudas) {
      forma(ctx, u, miembro(l.H, l.R, l.T, 5.6 * u * gordo, 3.3 * u * gordo, 2 * u * gordo, 0.9 * u), c.skin, { sombra: 1.8 });
      trazo(ctx, u, "rgba(110,45,35,0.6)", 0.45, [l.kx - 1.8, l.ky - 0.2, l.kx, l.ky + 1.6, l.kx + 1.8, l.ky - 0.2]);
      for (let i = 0; i < 6; i++) trazo(ctx, u, "rgba(70,40,20,0.45)", 0.28, [lerp(l.kx, l.fx, 0.2 + i * 0.1) + (i % 3 - 1) * 1.3, lerp(l.ky, tobillo, 0.2 + i * 0.1), lerp(l.kx, l.fx, 0.2 + i * 0.1) + (i % 3 - 1) * 1.3 + l.s * 0.8, lerp(l.ky, tobillo, 0.2 + i * 0.1) + 1]);
      forma(ctx, u, miembro([l.fx * u, (tobillo - 3) * u], [l.fx * u, (tobillo - 1) * u], [l.fx * u, (tobillo + 1.5) * u], 2.5 * u * gordo, 2.4 * u * gordo, 2.3 * u * gordo), "#f0ede4", { sombra: 0.8 });
      const bx = lerp(l.hx, l.kx, 0.8), by = lerp(l.hy, l.ky, 0.8);
      forma(ctx, u, P((p) => { p.moveTo((l.hx - 7 * gordo) * u, (l.hy - 4) * u); p.lineTo((l.hx + 7 * gordo) * u, (l.hy - 4) * u); p.lineTo((bx + 5.2 * gordo) * u, by * u); p.quadraticCurveTo(bx * u, (by + 1.8) * u, (bx - 5.2 * gordo) * u, by * u); p.closePath(); }), pant, { sombra: 2 });
      trazo(ctx, u, "rgba(20,8,35,0.5)", 0.42, [bx - 4.8 * gordo, by - 2, bx, by - 0.5, bx + 4.8 * gordo, by - 2]);
    } else {
      forma(ctx, u, miembro(l.H, l.R, l.T, 6 * u * gordo, 3.9 * u * gordo, 2.9 * u * gordo, l.carga ? 0.2 * u : 0.5 * u), pant, { sombra: 2 });
      trazo(ctx, u, "rgba(12,4,28,0.55)", 0.45, [l.kx - 2.8, l.ky - 0.6, l.kx - 0.4, l.ky + 1.4, l.kx + 2.6, l.ky + 0.2]);
      trazo(ctx, u, "rgba(12,4,28,0.4)", 0.42, [l.fx - 2.6, tobillo - 3.4, l.fx - 0.4, tobillo - 1.8, l.fx + 2.6, tobillo - 3]);
      trazo(ctx, u, "rgba(255,255,255,0.16)", 1.3, [l.hx - l.s * 1.6, l.hy + 7, l.kx - l.s * 1, l.ky - 4]);
      costura(ctx, u, [l.hx + l.s * 3.6 * gordo, l.hy + 4, l.kx + l.s * 2.3 * gordo, l.ky, l.fx + l.s * 1.6 * gordo, tobillo - 2]);
      if (c.franjas) trazo(ctx, u, c.franjas, 1.3, [l.hx + l.s * 3.6, l.hy, l.kx + l.s * 2.4, l.ky, l.fx + l.s * 1.6, tobillo - 1]);
    }
  });
  patas.forEach((l) => zapatoPro(ctx, u, (l.fx - l.s * 0.8) * u, -0.6 * u * K.zapato, l.s, c.shoes || "#222", K.zapato * (c.lashes ? 0.86 : 1)));
  // cadera y cinturilla, inclinadas con el peso
  const w = pf.caderas * K.ancho + 0.6, y = K.cadera, izq = y - o.cad, der = y + o.cad, x = o.px;
  forma(ctx, u, P((p) => { p.moveTo((x - w + 1.2) * u, (izq - 5) * u); p.lineTo((x + w - 1.2) * u, (der - 5) * u); p.bezierCurveTo((x + w + 1) * u, (der - 1) * u, (x + w) * u, (der + 4) * u, (x + w - 1.5) * u, (der + 6) * u); p.quadraticCurveTo((x + w * 0.35) * u, (y + 5) * u, x * u, (y + 9.5) * u); p.quadraticCurveTo((x - w * 0.35) * u, (y + 5) * u, (x - w + 1.5) * u, (izq + 6) * u); p.bezierCurveTo((x - w) * u, (izq + 4) * u, (x - w - 1) * u, (izq - 1) * u, (x - w + 1.2) * u, (izq - 5) * u); p.closePath(); }), pant, { sombra: 2 });
  trazo(ctx, u, INK, 0.5, [x + 0.2, y + 1, x, y + 9]);
  [-1, 1].forEach((s) => trazo(ctx, u, "rgba(12,4,28,0.55)", 0.45, [x + s * w * 0.3, y + s * o.cad * 0.3 - 0.5, x + s * w * 0.55, y + 4.6, x + s * w * 0.96, y + s * o.cad + 2.6]));
}

// ---------- tronco ----------
function torsoPath(u, c, K, pf, o) {
  const x = o.px, hy = K.hombro + o.hundido - o.resp * 0.6, hx = x + o.pecho * 0.3, H = pf.hombros * K.ancho, C = pf.cintura * K.ancho, B = (pf.caderas + 1) * K.ancho;
  const bajo = K.cadera - 0.5, yc = lerp(hy, bajo, 0.62), i = hy - o.hom, d = hy + o.hom, bi = bajo - o.cad, bd = bajo + o.cad, gordo = (c.belly || 1) > 1.02 && !c.lashes;
  const flojo = c.scruffy ? 1.8 : 0;
  return P((p) => {
    p.moveTo((hx - 6) * u, (i - 3) * u);
    p.bezierCurveTo((hx - H * 0.7) * u, (i - 2) * u, (hx - H) * u, (i - 0.5) * u, (hx - H) * u, (i + 6.5) * u);
    p.bezierCurveTo((hx - H * 1.02) * u, (i + 13) * u, (x - C) * u, (yc - 6) * u, (x - C) * u, yc * u);
    p.bezierCurveTo((x - C * (gordo ? 1.14 : 1)) * u, (yc + 7) * u, (x - B - flojo) * u, (bi - 6) * u, (x - B - flojo * 0.6) * u, bi * u);
    p.quadraticCurveTo(x * u, (bajo + (gordo ? 7 : 3.4) + flojo) * u, (x + B + flojo * 0.6) * u, bd * u);
    p.bezierCurveTo((x + B + flojo) * u, (bd - 6) * u, (x + C * (gordo ? 1.14 : 1)) * u, (yc + 7) * u, (x + C) * u, yc * u);
    p.bezierCurveTo((x + C) * u, (yc - 6) * u, (hx + H * 1.02) * u, (d + 13) * u, (hx + H) * u, (d + 6.5) * u);
    p.bezierCurveTo((hx + H) * u, (d - 0.5) * u, (hx + H * 0.7) * u, (d - 2) * u, (hx + 6) * u, (d - 3) * u);
    p.quadraticCurveTo(hx * u, (hy + 2) * u, (hx - 6) * u, (i - 3) * u);
    p.closePath();
  });
}
function cuelloPro(ctx, u, c, K, o) {
  const w = (c.lashes ? 3.7 : c.scruffy ? 4.4 : 5.6) * (K.cartoon ? 1.05 : 1), x = o.px + o.pecho * 0.4, top = K.barbilla - 6 + o.hundido, bot = K.hombro + o.hundido + 3;
  forma(ctx, u, P((p) => { p.moveTo((x - w) * u, top * u); p.bezierCurveTo((x - w * 0.85) * u, (bot - 6) * u, (x - w * 1.1) * u, (bot - 3) * u, (x - w * 1.6) * u, bot * u); p.lineTo((x + w * 1.6) * u, bot * u); p.bezierCurveTo((x + w * 1.1) * u, (bot - 3) * u, (x + w * 0.85) * u, (bot - 6) * u, (x + w) * u, top * u); p.closePath(); }), c.skin, { sombra: 0 });
  elipse(ctx, (x + LUZ * 1) * u, (K.barbilla + o.hundido + 1) * u, w * 1.1 * u, 3.6 * u, "rgba(90,30,60,0.28)");
}
function capuchaPro(ctx, u, c, K, pf, o) {   // capucha caída de la sudadera, detrás del cuello
  const hx = o.px + o.pecho * 0.3, hy = K.hombro + o.hundido - o.resp * 0.6, H = pf.hombros * K.ancho;
  forma(ctx, u, curvas(u, [hx - H * 0.82, hy + 2], [[hx - H * 1.08, hy - 4, hx - 12, hy - 7.5, hx - 7, hy - 7], [hx + 7, hy - 7], [hx + 12, hy - 7.5, hx + H * 1.08, hy - 4, hx + H * 0.82, hy + 2], [hx + 6, hy + 7, hx - 6, hy + 7, hx - H * 0.82, hy + 2]]), tono(c.shirt, 0.06), { sombra: 2.4, lw: 0.65 });
}
function troncoPro(ctx, u, c, K, pf, o, st) {
  const tela = c.suit ? "#3a3e4b" : c.chaleco || c.shirt, path = torsoPath(u, c, K, pf, o);
  const x = o.px, hx = x + o.pecho * 0.3, hy = K.hombro + o.hundido - o.resp * 0.6, bajo = K.cadera - 0.5, alto = bajo - hy, B = (pf.caderas + 1) * K.ancho, C = pf.cintura * K.ancho, H = pf.hombros * K.ancho;
  const Y = (k) => hy + alto * k;
  forma(ctx, u, path, tela, { sombra: 4.5 });
  ctx.save(); ctx.clip(path);
  elipse(ctx, (hx - LUZ * H * 0.45) * u, Y(0.22) * u, H * 0.3 * u, alto * 0.15 * u, "rgba(255,246,225,0.13)", 0.5 * LUZ);
  if (c.lashes) [-1, 1].forEach((k) => trazo(ctx, u, "rgba(30,8,45,0.4)", 0.5, [hx + k * H * 0.68, Y(0.34), hx + k * H * 0.36, Y(0.47), hx + k * 0.8, Y(0.38)]));
  trazo(ctx, u, "rgba(30,8,45,0.38)", 0.5, [x - C * 1.05, Y(0.66), x - C * 0.6, Y(0.69), x - C * 0.25, Y(0.64)]);
  trazo(ctx, u, "rgba(30,8,45,0.32)", 0.45, [x + C * 1.05, Y(0.74), x + C * 0.55, Y(0.8), x + C * 0.2, Y(0.77)]);
  trazo(ctx, u, "rgba(30,8,45,0.38)", 0.45, [x - B, bajo - o.cad - 2.4, x, bajo + 1, x + B, bajo + o.cad - 2.4]);
  [-1, 1].forEach((k) => trazo(ctx, u, "rgba(30,8,45,0.35)", 0.45, [hx + k * H * 0.82, hy + 2, hx + k * H * 0.68, Y(0.2), hx + k * H * 0.6, Y(0.33)]));
  [-1, 1].forEach((k) => costura(ctx, u, [hx + k * H * 0.5, hy - 0.5, hx + k * H * 0.82, hy + 2, hx + k * H * 0.95, hy + 8]));
  costura(ctx, u, [x - B, bajo - o.cad - 0.8, x, bajo + 2.8, x + B, bajo + o.cad - 0.8]);
  if (c.scruffy && st.nene < 1) {
    [[-6, 0.45, 4.6, 3], [7, 0.7, 3.6, 4.4], [-2, 0.82, 2.8, 2]].forEach(([dx, k, rx, ry]) => elipse(ctx, (x + dx) * u, Y(k) * u, rx * u, ry * u, "rgba(120,96,40,0.55)", 0.4));
    forma(ctx, u, P((p) => { p.moveTo((x - 11) * u, Y(0.66) * u); p.lineTo((x - 7) * u, Y(0.6) * u); p.lineTo((x - 5) * u, Y(0.7) * u); p.lineTo((x - 8) * u, Y(0.79) * u); p.lineTo((x - 12) * u, Y(0.74) * u); p.closePath(); }), c.skin, { sombra: 0, lw: 0.45 });
  }
  ctx.restore();
  if (c.cazadora) {
    [-1, 1].forEach((k) => {
      forma(ctx, u, P((p) => { p.moveTo((hx + k * 5.4) * u, (hy - 3) * u); p.bezierCurveTo((hx + k * H * 0.9) * u, (hy - 1) * u, (hx + k * H * 1.12) * u, (hy + 4) * u, (hx + k * H * 1.04) * u, (hy + 9) * u); p.bezierCurveTo((x + k * C * 1.12) * u, Y(0.55) * u, (x + k * C * 1.14) * u, Y(0.66) * u, (x + k * B * 1.08) * u, (bajo - 1) * u); p.lineTo((x + k * B * 0.52) * u, (bajo + 1) * u); p.lineTo((x + k * C * 0.46) * u, Y(0.6) * u); p.lineTo((hx + k * H * 0.34) * u, Y(0.3) * u); p.closePath(); }), c.cazadora, { sombra: 2, lw: 0.75 });
      forma(ctx, u, P((p) => { p.moveTo((hx + k * 5.4) * u, (hy - 3.4) * u); p.lineTo((hx + k * H * 0.72) * u, (hy + 3) * u); p.lineTo((hx + k * H * 0.5) * u, (hy + 6) * u); p.lineTo((hx + k * H * 0.62) * u, (hy + 9) * u); p.lineTo((hx + k * H * 0.34) * u, Y(0.32) * u); p.closePath(); }), tono(c.cazadora, 0.14), { sombra: 1, lw: 0.55 });
      trazo(ctx, u, "#c9ccd6", 0.55, [hx + k * H * 0.3, Y(0.36), x + k * C * 0.5, Y(0.62), x + k * B * 0.52, bajo]);
    });
  }
  const banda = (hondo, color) => {
    forma(ctx, u, P((p) => { p.moveTo((hx - 6.4) * u, (hy - 3 - o.hom) * u); p.quadraticCurveTo(hx * u, (hy + hondo) * u, (hx + 6.4) * u, (hy - 3 + o.hom) * u); p.lineTo((hx + 8.2) * u, (hy - 2.2 + o.hom) * u); p.quadraticCurveTo(hx * u, (hy + hondo + 4.6) * u, (hx - 8.2) * u, (hy - 2.2 - o.hom) * u); p.closePath(); }), color, { sombra: 1, lw: 0.5 });
  };
  if (c.lashes && !c.chaleco && !c.suit && !c.chandalRuskis) {
    forma(ctx, u, P((p) => { p.moveTo((hx - 7) * u, (hy - 3) * u); p.bezierCurveTo((hx - 5) * u, (hy + 6) * u, (hx - 2) * u, (hy + 8) * u, hx * u, (hy + 8.4) * u); p.bezierCurveTo((hx + 2) * u, (hy + 8) * u, (hx + 5) * u, (hy + 6) * u, (hx + 7) * u, (hy - 3) * u); p.quadraticCurveTo(hx * u, (hy + 1) * u, (hx - 7) * u, (hy - 3) * u); }), c.skin, { sombra: 1.6, lw: 0.5 });
    [-1, 1].forEach((k) => trazo(ctx, u, "rgba(120,45,45,0.45)", 0.4, [hx + k * 1.2, hy + 1.6, hx + k * 3, hy + 0.6, hx + k * 5.2, hy]));
    if (c.melena) { trazo(ctx, u, "#f0c94a", 0.6, [hx - 5.4, hy - 1.6, hx, hy + 9.6, hx + 5.4, hy - 1.6]); forma(ctx, u, P((p) => p.arc(hx * u, (hy + 4.6) * u, 1.35 * u, 0, TAU)), "#f0c94a", { sombra: 0.5, lw: 0.35 }); }
  } else if (c.chaleco || c.suit) {
    forma(ctx, u, P((p) => { p.moveTo((hx - 6.6) * u, (hy - 3) * u); p.lineTo(hx * u, Y(0.55) * u); p.lineTo((hx + 6.6) * u, (hy - 3) * u); p.quadraticCurveTo(hx * u, (hy + 1) * u, (hx - 6.6) * u, (hy - 3) * u); }), c.suit ? "#f4f4f4" : c.shirt, { sombra: 1.4, lw: 0.55 });
    [0.66, 0.79].forEach((k) => forma(ctx, u, P((p) => p.arc(x * u, Y(k) * u, 1.2 * u, 0, TAU)), "#3a2618", { sombra: 0, lw: 0.4 }));
  } else if (c.tie) {
    [-1, 1].forEach((k) => forma(ctx, u, P((p) => { p.moveTo((hx + k * 6) * u, (hy - 3.4) * u); p.lineTo((hx + k * 0.6) * u, (hy + 2) * u); p.lineTo((hx + k * 6) * u, (hy + 6) * u); p.lineTo((hx + k * 10) * u, (hy - 1) * u); p.closePath(); }), tono(c.shirt, 0.2), { sombra: 0.8, lw: 0.5 }));
    forma(ctx, u, P((p) => { p.moveTo((hx - 2) * u, (hy + 2) * u); p.lineTo((hx + 2) * u, (hy + 2) * u); p.lineTo((hx + 1.3) * u, (hy + 5) * u); p.lineTo((x + 3.4) * u, Y(0.62) * u); p.lineTo(x * u, Y(0.74) * u); p.lineTo((x - 3.4) * u, Y(0.62) * u); p.lineTo((hx - 1.3) * u, (hy + 5) * u); p.closePath(); }), c.tie, { sombra: 1.2, lw: 0.5 });
  } else if (c.scruffy && st.nene >= 5) {
    [-1, 1].forEach((k) => forma(ctx, u, P((p) => { p.moveTo((hx + k * 5.6) * u, (hy - 3.4) * u); p.lineTo((hx + k * 0.4) * u, (hy + 2.4) * u); p.lineTo((hx + k * 7.6) * u, (hy + 4.6) * u); p.lineTo((hx + k * 9.6) * u, (hy - 1.4) * u); p.closePath(); }), "#2f6f9a", { sombra: 0.8, lw: 0.5 }));
  } else if (c.sudadera) {   // cuello, cordones, bolsillo, cinturilla y escudo luminoso
    forma(ctx, u, curvas(u, [x - B, bajo - o.cad - 4], [[x, bajo - 2, x + B, bajo + o.cad - 4], [x + B - 0.4, bajo + o.cad], [x, bajo + 3.4, x - B + 0.4, bajo - o.cad]]), tono(c.shirt, -0.14), { sombra: 0, lw: 0.5 });
    [-1, 1].forEach((k) => forma(ctx, u, curvas(u, [hx + k * 2, hy + 3], [[hx + k * 9, hy + 2, hx + k * 11.5, hy - 3, hx + k * 7, hy - 5], [hx + k * 15, hy - 3, hx + k * 14, hy + 7, hx + k * 2, hy + 3]]), tono(c.shirt, 0.12), { sombra: 1, lw: 0.55 }));
    [-1, 1].forEach((k) => { trazo(ctx, u, "#dfe6f5", 0.8, [hx + k * 3.4, hy + 3.6, hx + k * 4.6, Y(0.26), hx + k * 3.8, Y(0.46)]); elipse(ctx, (hx + k * 3.8) * u, Y(0.48) * u, 0.8 * u, 1.7 * u, "#aab4cc"); });
    [-1, 1].forEach((k) => trazo(ctx, u, "rgba(5,8,25,0.6)", 0.7, [x + k * C * 0.85, bajo - 4, x + k * C * 0.62, Y(0.64), x + k * C * 0.4, Y(0.61)]));
    trazo(ctx, u, "rgba(5,8,25,0.6)", 0.7, [x - C * 0.4, Y(0.61), x + C * 0.4, Y(0.61)]);
    const sx = hx + H * 0.45, sy = Y(0.27);
    ctx.save(); ctx.shadowColor = "#7ffff6"; ctx.shadowBlur = 11 * u;
    const esc = curvas(u, [sx, sy - 4.8], [[sx + 2, sy - 3.4, sx + 3.6, sy - 3.2, sx + 4.4, sy - 3.2], [sx + 4.4, sy + 2, sx + 2.6, sy + 4, sx, sy + 5.6], [sx - 2.6, sy + 4, sx - 4.4, sy + 2, sx - 4.4, sy - 3.2], [sx - 3.6, sy - 3.2, sx - 2, sy - 3.4, sx, sy - 4.8]]);
    ctx.fillStyle = "rgba(47,185,189,0.42)"; ctx.fill(esc); ctx.lineWidth = 1.1 * u; ctx.strokeStyle = "#8ffcf4"; ctx.lineJoin = "round"; ctx.stroke(esc);
    ctx.restore();
  } else if (!c.chandal && !c.chandalRuskis && !c.capucha) {
    banda(c.scruffy ? (st.nene >= 2 ? 3.6 : 7.6) : 3, tono(c.shirt, -0.2));
    if (c.barba) { trazo(ctx, u, "rgba(20,8,35,0.5)", 0.45, [hx, hy + 6, hx, hy + 15]); [8.4, 12.4].forEach((d) => forma(ctx, u, P((p) => p.arc(hx * u, (hy + d) * u, 0.9 * u, 0, TAU)), "#f1ede2", { sombra: 0, lw: 0.35 })); }
  }
  if (c.acreditacion) {   // acreditación con cordón y escudo: el experto
    const ax = hx + H * 0.5, ay = Y(0.42);
    trazo(ctx, u, "#2fb9bd", 1.3, [hx + 6, hy - 1, ax - 3, Y(0.28), ax, ay - 1]);
    forma(ctx, u, P((p) => p.roundRect((ax - 5) * u, (ay - 1) * u, 10 * u, 13 * u, 1.4 * u)), "#ffffff", { sombra: 0.8, lw: 0.55 });
    forma(ctx, u, curvas(u, [ax, ay + 1.4], [[ax + 1.4, ay + 2.4, ax + 2.4, ay + 2.4, ax + 3, ay + 2.4], [ax + 3, ay + 5.6, ax + 1.8, ay + 7.2, ax, ay + 8.2], [ax - 1.8, ay + 7.2, ax - 3, ay + 5.6, ax - 3, ay + 2.4], [ax - 2.4, ay + 2.4, ax - 1.4, ay + 2.4, ax, ay + 1.4]]), "#2fb9bd", { sombra: 0, lw: 0.4 });
    trazo(ctx, u, "#1f2a4a", 0.7, [ax - 3, ay + 10, ax + 3, ay + 10]);
  } else if ((c.barba && !c.sudadera) || c.tie) forma(ctx, u, P((p) => { p.moveTo((hx + 5) * u, Y(0.34) * u); p.lineTo((hx + 12) * u, Y(0.34) * u); p.lineTo((hx + 11.6) * u, Y(0.5) * u); p.lineTo((hx + 8.5) * u, Y(0.55) * u); p.lineTo((hx + 5.4) * u, Y(0.5) * u); p.closePath(); }), tela, { sombra: 0.9, lw: 0.45 });
  // accesorios del torso (cordones, gafas colgando, riñonera…): se escriben con el origen en la cadera y hombros en -40
  ctx.save(); ctx.translate(x * u, bajo * u); ctx.scale((H * K.ancho) / 20, alto / 41);
  accTorso(ctx, u, c.belly || 1, c);
  if (st.merch) drawMerchChest(ctx, u, tela, st.flip);
  accDelante(ctx, u, c.pipas ? { ...c, pipas: false } : c);
  ctx.restore();
}

// ---------- cara ----------
function caraPath(u, f) {
  const { w, sien, menton, j } = f, base = -62;
  return P((p) => {
    p.moveTo(-sien * u, base * u);
    p.bezierCurveTo(-sien * u, -76 * u, -11 * u, -84 * u, 0, -84 * u);
    p.bezierCurveTo(11 * u, -84 * u, sien * u, -76 * u, sien * u, base * u);
    p.bezierCurveTo(sien * u, -55 * u, w * u, -55 * u, w * 0.94 * j ** 0.3 * u, -50 * u);
    p.bezierCurveTo(w * 0.86 * j * u, -43 * u, 8 * j * u, menton * u, 0, menton * u);
    p.bezierCurveTo(-8 * j * u, menton * u, -w * 0.86 * j * u, -43 * u, -w * 0.94 * j ** 0.3 * u, -50 * u);
    p.bezierCurveTo(-w * u, -55 * u, -sien * u, -55 * u, -sien * u, base * u);
    p.closePath();
  });
}
const OJO = (K, c) => K.cartoon ? { x: 8.5, y: -62.6, rx: c.lashes ? 6.7 : c.scruffy ? 6.8 : 7, ry: c.lashes ? 7.5 : 7.8 } : { x: 8.1, y: -63, rx: 5.5, ry: 5.4 };
// Por emoción: párpado de arriba y de abajo (parte del ojo tapada), inclinación (+ enfado, - pena), tamaño del ojo y del iris,
// cejas [izquierda, derecha] = [altura sobre el ojo, giro (+ baja el lado de la nariz), curva] y boca en silencio.
const CARA = {
  neutral:     { cejas: [[2.4, 0, 1.9]], boca: { sube: -0.9 } },
  feliz:       { abajo: 0.3, cejas: [[4, -0.08, 2.8]], boca: { abre: 0.6, ancho: 1.28, dientes: 1, lengua: 0.7, sube: -3.6 } },
  risa:        { cerrados: true, cejas: [[5, -0.16, 3.4]], boca: { abre: 1.15, ancho: 1.35, dientes: 1, lengua: 1, sube: -3.6 } },
  enfadado:    { arriba: 0.32, abajo: 0.12, inc: 0.36, iris: 0.8, cejas: [[-1.2, 0.52, 0.5]], boca: { apretados: true, sube: 2 } },
  grito:       { arriba: 0.14, inc: 0.34, iris: 0.66, ojo: 1.08, cejas: [[0.4, 0.56, 0.4]], boca: { abre: 1.1, ancho: 1.16, dientes: 1, lengua: 1, sube: 2.2 } },
  sorprendido: { arriba: 0, iris: 0.66, ojo: 1.22, cejas: [[7.4, -0.08, 3.8]], boca: { abre: 0.85, ancho: 0.62, dientes: 0, lengua: 0.4, sube: 0 } },
  miedo:       { arriba: 0, inc: -0.18, iris: 0.5, ojo: 1.18, cejas: [[5.4, -0.46, 1.4]], boca: { abre: 0.45, ancho: 0.98, dientes: 1, lengua: 0, sube: 2.6 } },
  cansado:     { arriba: 0.56, cejas: [[0.8, -0.16, 0.8]], boca: { sube: 1.2 } },
  chulo:       { arriba: 0.42, arriba2: 0.26, abajo: 0.08, cejas: [[0.2, 0.14, 0.8], [6.2, -0.18, 3.2]], boca: { sube: -1.2, lado: true } },
  ironia:      { arriba: 0.36, arriba2: 0.16, cejas: [[0.6, 0.18, 0.6], [6.8, -0.1, 3.6]], boca: { sube: -1.4, lado: true } },
  seco:        { arriba: 0.44, cejas: [[0.6, 0.08, 0.2]], boca: { sube: 0.4, recta: true } },
  susurra:     { arriba: 0.3, abajo: 0.1, cejas: [[3.6, -0.14, 1.8]], boca: { sube: -1.6 } },
  triste:      { arriba: 0.3, inc: -0.3, cejas: [[1.8, -0.46, 0.8]], boca: { sube: 3.6 } },
  asco:        { arriba: 0.42, arriba2: 0.3, abajo: 0.3, inc: 0.16, cejas: [[-0.4, 0.3, 0.6], [3.4, 0.06, 1.6]], boca: { abre: 0.25, ancho: 0.9, dientes: 1, lengua: 0, sube: 3, torcida: true } },
  verguenza:   { arriba: 0.36, inc: -0.2, cejas: [[2.6, -0.34, 1]], boca: { sube: 0.6, ondulada: true } },
  nervioso:    { arriba: 0.06, inc: -0.14, cejas: [[5, -0.34, 1.6]], boca: { sube: -2.4, ondulada: true } },
  disimula:    { arriba: 0.34, cejas: [[2.8, -0.04, 2]], boca: { sube: -2.4, lado: true } },
  dormido:     { dormido: true, cejas: [[3.4, -0.14, 2]], boca: { abre: 0.24, ancho: 0.55, dientes: 0, lengua: 0.3, sube: 0.6 } },
  ojos_cerrados: { dormido: true, cejas: [[2.4, 0, 1.9]], boca: { sube: -0.9 } },
  hipnotizado: { espiral: true, ojo: 1.14, cejas: [[5.2, -0.12, 2.6]], boca: { abre: 0.42, ancho: 1.3, dientes: 1, lengua: 0.6, sube: -3.4 } },
};
const caraDe = (e, soc) => {
  if (soc?.tipo === "nervioso") return CARA.nervioso;
  if (soc?.tipo === "disimula") return soc.corta ? CARA.seco : CARA.disimula;
  return CARA[e] || CARA.neutral;
};
function ojosPro(ctx, u, c, K, pf, st, e, soc) {
  const O = OJO(K, c), nene = !!c.scruffy && st.nene < 4, F = caraDe(e, soc);
  // mirada: a quien tiene delante; nervioso, la busca y la aparta; disimulando, de reojo
  let mx = st.mira * 0.75 + st.lookX * 0.35, my = 0;
  if (soc?.tipo === "nervioso") { mx = [1, -0.9, 0.2][soc.fase] * (st.mira || 1) * 0.9; my = [0, 0.5, 0.65][soc.fase]; }
  if (soc?.tipo === "disimula") mx = (soc.corta ? -0.7 : 1) * (st.mira || 1);
  if (e === "verguenza" || e === "triste") my = 0.55;
  if (e === "ironia" || e === "cansado") my = -0.4;
  if (e === "seco" || e === "chulo" || (st.mira === 0)) mx *= 0.2;
  const reojo = st.gestos?.includes("reojo");
  if (reojo) { mx = -(st.mira || 1); my = 0.1; }   // de reojo: aparta la vista de quien tiene delante (hacia la puerta)
  [-1, 1].forEach((s) => {
    const cx = s * O.x, cy = O.y, k = F.ojo || 1, rx = O.rx * k, ry = O.ry * k;
    if (F.dormido) {   // párpados caídos: arco hacia abajo y dos pestañas
      trazo(ctx, u, INK, 1.6, [cx - rx, cy, cx - rx * 0.4, cy + ry * 0.75, cx + rx * 0.4, cy + ry * 0.75, cx + rx, cy]);
      [-0.45, 0.45].forEach((q) => trazo(ctx, u, INK, 0.7, [cx + rx * q, cy + ry * 0.55, cx + rx * q * 1.25, cy + ry * 1.05]));
      return;
    }
    if (F.espiral) {   // hipnotizado: el ojo en blanco con una espiral que gira
      const ojo = P((p) => p.ellipse(cx * u, cy * u, rx * u, ry * u, 0, 0, TAU));
      ctx.fillStyle = "#fffdf7"; ctx.fill(ojo); ctx.strokeStyle = INK; ctx.lineWidth = 0.8 * u; ctx.stroke(ojo);
      ctx.beginPath();
      for (let i = 0; i <= 48; i++) { const q = i / 48, a = q * TAU * 2.4 - st.t * 5 * s; const x = (cx + Math.cos(a) * rx * 0.82 * q) * u, y = (cy + Math.sin(a) * ry * 0.82 * q) * u; if (i) ctx.lineTo(x, y); else ctx.moveTo(x, y); }
      ctx.lineWidth = 0.95 * u; ctx.stroke();
      return;
    }
    if (F.cerrados) {   // ojos de risa: dos arcos
      trazo(ctx, u, INK, 1.5, [cx - rx, cy + 1.6, cx - rx * 0.4, cy - ry * 0.9, cx + rx * 0.4, cy - ry * 0.9, cx + rx, cy + 1.6]);
      trazo(ctx, u, "rgba(120,50,45,0.45)", 0.5, [cx - rx * 0.7, cy + ry * 0.7, cx, cy + ry * 1.1, cx + rx * 0.7, cy + ry * 0.7]);
      return;
    }
    let arriba = F.arriba ?? (c.lashes ? 0.2 : 0.08);
    if (s > 0 && F.arriba2 != null) arriba = F.arriba2;
    const abajo = F.abajo || 0, inc = F.inc || 0;
    if (nene && !["sorprendido", "miedo", "grito", "nervioso"].includes(e) && soc?.tipo !== "nervioso") arriba = Math.max(arriba, 0.36);
    if (reojo) arriba = Math.max(arriba, 0.3);
    arriba = lerp(arriba, 1 - abajo, st.blink);
    const ojo = P((p) => p.ellipse(cx * u, cy * u, rx * u, ry * u, 0, 0, TAU));
    ctx.fillStyle = "#fffdf7"; ctx.fill(ojo);
    ctx.save(); ctx.clip(ojo);
    const ri = Math.min(rx, ry) * (c.lashes ? 0.64 : 0.57) * (F.iris || 1), ix = cx + mx * (rx - ri) * 0.9, iy = cy + ry * (nene ? 0.18 : 0.06) + my * (ry - ri) * 0.8;
    elipse(ctx, ix * u, iy * u, ri * u, ri * 1.06 * u, pf.iris);
    ctx.strokeStyle = "rgba(20,10,20,0.75)"; ctx.lineWidth = 0.55 * u; ctx.stroke();
    elipse(ctx, ix * u, iy * u, ri * 0.56 * u, ri * 0.6 * u, "#0d0a12");
    elipse(ctx, (ix + ri * 0.38) * u, (iy - ri * 0.42) * u, ri * 0.3 * u, ri * 0.3 * u, "#ffffff");
    elipse(ctx, (ix - ri * 0.4) * u, (iy + ri * 0.42) * u, ri * 0.14 * u, ri * 0.14 * u, "rgba(255,255,255,0.85)");
    ctx.fillStyle = "rgba(80,70,140,0.16)"; ctx.fillRect((cx - rx) * u, (cy - ry) * u, 2 * rx * u, (2 * ry * arriba + 2) * u);
    // párpados
    const yA = cy - ry + 2 * ry * arriba, dy = inc * ry, yi = yA - dy * s * 0.9, yd = yA + dy * s * 0.9;
    const tapa = P((p) => { p.moveTo((cx - rx - 1) * u, (cy - ry - 4) * u); p.lineTo((cx + rx + 1) * u, (cy - ry - 4) * u); p.lineTo((cx + rx + 1) * u, yd * u); p.quadraticCurveTo(cx * u, (yA + (arriba > 0.2 ? 1.2 : -ry * 0.25)) * u, (cx - rx - 1) * u, yi * u); p.closePath(); });
    const piel = tono(c.skin, -0.07);
    if (arriba > 0.01) { ctx.fillStyle = c.lashes ? tono(c.skin, -0.13) : piel; ctx.fill(tapa); ctx.strokeStyle = INK; ctx.lineWidth = (c.lashes ? 1.5 : 1.15) * u; ctx.stroke(tapa); }
    if (abajo > 0.01) {
      const yB = cy + ry - 2 * ry * abajo;
      const bajo = P((p) => { p.moveTo((cx - rx - 1) * u, (cy + ry + 4) * u); p.lineTo((cx - rx - 1) * u, (yB + 1.4) * u); p.quadraticCurveTo(cx * u, (yB - 2.4) * u, (cx + rx + 1) * u, (yB + 1.4) * u); p.lineTo((cx + rx + 1) * u, (cy + ry + 4) * u); p.closePath(); });
      ctx.fillStyle = piel; ctx.fill(bajo); ctx.strokeStyle = INK; ctx.lineWidth = 0.7 * u; ctx.stroke(bajo);
    }
    ctx.restore();
    ctx.strokeStyle = INK; ctx.lineWidth = 0.75 * u; ctx.stroke(ojo);
    if (st.blink > 0.7) trazo(ctx, u, INK, 1, [cx - rx * 0.92, cy + 0.6, cx, cy + ry * 0.55, cx + rx * 0.92, cy + 0.6]);
    if (st.blink < 0.6 && arriba < 0.12) { ctx.beginPath(); ctx.ellipse(cx * u, cy * u, rx * u, ry * u, 0, Math.PI * 1.1, Math.PI * 1.9); ctx.lineWidth = (c.lashes ? 1.7 : 1.25) * u; ctx.stroke(); }
    if (c.lashes) {
      const yp = cy - ry + 2 * ry * arriba;
      [[1, 0.2, 2.6, -1.6], [0.82, -0.2, 2.2, -2.5], [0.55, -0.45, 1.2, -2.8]].forEach(([px, py, ox, oy]) => { const x0 = cx + s * rx * px, y0 = Math.max(yp + py, cy - ry * Math.sqrt(1 - px * px * 0.9)) + 0.4; trazo(ctx, u, INK, 0.85, [x0, y0, x0 + s * ox * 0.6, y0 + oy * 0.35, x0 + s * ox, y0 + oy]); });
    }
    if (nene) trazo(ctx, u, `rgba(80,38,105,${st.nene >= 3 ? 0.35 : 0.6})`, 0.9, [cx - rx * 0.7, cy + ry + 0.9, cx, cy + ry + 3, cx + rx * 0.7, cy + ry + 0.9]);
    else trazo(ctx, u, "rgba(120,50,45,0.3)", 0.4, [cx - rx * 0.55, cy + ry + 1, cx, cy + ry + 2.1, cx + rx * 0.55, cy + ry + 1]);
  });
}
function cejasPro(ctx, u, c, K, st, e, soc) {
  const O = OJO(K, c), color = c.cejas || (["#f1f1f4", "#8a8f9a"].includes(c.hair) ? tono(c.hair, -0.3) : tono(c.hair, -0.05));
  const gr = (c.lashes ? 1.6 : c.barba ? 3.1 : c.scruffy ? 2.5 : 2.5) * (K.cartoon ? 1.15 : 0.95), k = K.cartoon ? 1 : 0.78, F = caraDe(e, soc);
  const golpe = st.habla ? st.energia * 1.3 : 0;   // las cejas acentúan lo que dice
  [-1, 1].forEach((s) => {
    const [alto, giro, curva] = F.cejas[s > 0 ? F.cejas.length - 1 : 0];
    ctx.save(); ctx.translate(s * (O.x + 0.2) * u, (O.y - O.ry * (F.ojo || 1) - (alto + golpe) * k) * u); ctx.rotate(-s * giro); ctx.scale(s * (O.rx / 6.2), 1);
    forma(ctx, u, P((p) => { p.moveTo(-6 * u, 0.6 * u); p.quadraticCurveTo(-0.4 * u, (-curva - gr) * u, 6.6 * u, 0.7 * u); p.quadraticCurveTo(0.4 * u, (-curva + gr * 0.5) * u, -5.6 * u, (0.6 + gr * 0.9) * u); p.closePath(); }), color, { sombra: 0, lw: 0.4 });
    ctx.restore();
  });
}
function narizPro(ctx, u, c, K, pf) {
  const g = K.cartoon ? 1 : 0.8, piel = tono(c.skin, -0.035);
  const luz = (x, y) => elipse(ctx, (x - LUZ * 0.8) * u, y * u, 0.9 * u, 0.65 * u, "rgba(255,255,255,0.45)");
  ctx.save(); ctx.translate(0, -54 * u); ctx.scale(g, g); ctx.translate(0, 54 * u);
  if (pf.nariz === "chata") {
    trazo(ctx, u, "rgba(130,45,45,0.75)", 0.6, [1.2, -57.4, 3.6, -53.6, 0.6, -52.8]);
    elipse(ctx, 0, -54.4 * u, 2.4 * u, 1.8 * u, "rgba(225,100,95,0.2)"); luz(0.2, -55.6);
    [-1, 1].forEach((s) => elipse(ctx, s * 1.2 * u, -52.6 * u, 0.65 * u, 0.35 * u, "rgba(90,25,30,0.75)"));
  } else if (pf.nariz === "larga") {
    forma(ctx, u, P((p) => { p.moveTo(-1.6 * u, -62 * u); p.bezierCurveTo(-1.2 * u, -58 * u, -3.8 * u, -55.5 * u, -3.8 * u, -53.4 * u); p.bezierCurveTo(-3.8 * u, -50 * u, 4.4 * u, -49.4 * u, 4.6 * u, -53.6 * u); p.bezierCurveTo(4.8 * u, -56 * u, 2.2 * u, -57.5 * u, 1.8 * u, -62 * u); }), piel, { sombra: 1.3, lw: 0 });
    trazo(ctx, u, INK, 0.62, [1.6, -61.5, 2.2, -57.4, 4.4, -55.4, 4.5, -53.4]);
    trazo(ctx, u, INK, 0.62, [4.5, -53.4, 4.2, -50, -3.2, -49.8, -3.7, -53]);
    [-1.7, 2].forEach((x) => elipse(ctx, x * u, -51.6 * u, 0.9 * u, 0.5 * u, "rgba(90,25,30,0.8)")); luz(0.6, -54.6);
  } else {
    forma(ctx, u, P((p) => { p.moveTo(-1.8 * u, -59.5 * u); p.bezierCurveTo(-2 * u, -57 * u, -5.4 * u, -56 * u, -5.2 * u, -53.4 * u); p.bezierCurveTo(-5 * u, -49.6 * u, 5 * u, -49.6 * u, 5.2 * u, -53.4 * u); p.bezierCurveTo(5.4 * u, -56 * u, 2 * u, -57 * u, 1.8 * u, -59.5 * u); }), tono(c.skin, -0.07), { sombra: 1.4, lw: 0 });
    trazo(ctx, u, INK, 0.62, [1.8, -59.5, 2, -56.6, 7.2, -55.6, 4.6, -51.8]);
    trazo(ctx, u, INK, 0.62, [4.6, -51.8, 2.6, -50, -2.6, -50, -4.6, -51.8]);
    trazo(ctx, u, INK, 0.5, [-4.6, -51.8, -6, -53.4, -4.4, -55.4]); luz(0, -54.4);
  }
  ctx.restore();
}
function bocaPro(ctx, u, c, K, st, pf, e, soc) {
  const f = st.forma, g = K.cartoon ? 1 : 0.86, F = caraDe(e, soc), B = F.boca;
  const my = pf.nariz === "larga" ? (K.cartoon ? -43.6 : -44.6) : -45.8;
  const labio = c.labios || tono(c.skin, c.lashes ? -0.3 : -0.24), dentro = "#4d0f22";
  const hablando = f.open > 0.06 || f.press > 0.5 || (st.habla && st.talk > 0.4);
  let abre = f.open, ancho = f.wide || 1, dientes = f.teeth, lengua = f.tongue;
  if (!hablando && B.abre) { abre = B.abre; ancho = B.ancho; dientes = B.dientes; lengua = B.lengua; }
  else if (hablando && f.press <= 0.5) {   // al hablar la emoción manda en el tamaño de la boca
    if (e === "grito") { abre = Math.min(1.15, f.open * 1.35 + 0.28); ancho = Math.max(ancho, 1.05); dientes = 1; lengua = 1; }
    else if (e === "risa" || e === "feliz") { ancho *= 1.18; }
    else if (e === "susurra" || e === "seco") { abre *= 0.6; ancho *= 0.85; }
    else if (e === "sorprendido" || e === "miedo") { abre = Math.min(1, abre * 1.15 + 0.1); }
  }
  const sube = B.sube;
  ctx.save(); ctx.translate(0, my * u); ctx.scale(g, g);
  if (B.torcida) ctx.rotate(-0.12);
  if (!hablando && B.apretados) {   // dientes apretados
    const boca = P((p) => { p.moveTo(-8.4 * u, 1.6 * u); p.bezierCurveTo(-7 * u, -2.6 * u, -3 * u, -3 * u, 0, -2.2 * u); p.bezierCurveTo(3 * u, -3 * u, 7 * u, -2.6 * u, 8.4 * u, 1.6 * u); p.bezierCurveTo(6 * u, 4.4 * u, -6 * u, 4.4 * u, -8.4 * u, 1.6 * u); p.closePath(); });
    forma(ctx, u, boca, "#fdfaf0", { sombra: 1, lw: 0.9 });
    trazo(ctx, u, INK, 0.5, [-7.8, 1.3, 0, 0.6, 7.8, 1.3]); [-4.4, -1.5, 1.5, 4.4].forEach((x) => trazo(ctx, u, INK, 0.32, [x, -1.8, x * 0.96, 3.4]));
  } else if (abre > 0.06) {
    const h = 2.2 + abre * 9.6, w = 7.8 * ancho, ci = clamp(sube, -3, 2.6) * (ancho > 0.7 ? 1 : 0.2), lado = B.lado ? -2 : 0;
    const boca = P((p) => {
      p.moveTo(-w * u, ci * 0.7 * u);
      p.bezierCurveTo(-w * 0.55 * u, -h * 0.28 * u, -w * 0.18 * u, -h * 0.2 * u, 0, -h * 0.13 * u);
      p.bezierCurveTo(w * 0.18 * u, -h * 0.2 * u, w * 0.55 * u, -h * 0.28 * u, w * u, (ci * 0.7 + lado) * u);
      p.bezierCurveTo(w * 0.86 * u, h * 0.98 * u, -w * 0.86 * u, h * 0.98 * u, -w * u, ci * 0.7 * u);
      p.closePath();
    });
    ctx.strokeStyle = labio; ctx.lineWidth = (c.lashes ? 2.6 : 1.9) * u; ctx.lineJoin = "round"; ctx.stroke(boca);
    ctx.fillStyle = dentro; ctx.fill(boca);
    ctx.save(); ctx.clip(boca);
    if (lengua > 0.05) { elipse(ctx, 0, h * 0.7 * u, w * 0.66 * u, h * 0.34 * u, "#e0606f"); trazo(ctx, u, "#a93a50", 0.4, [0, h * 0.46, 0, h * 0.7]); }
    if (dientes > 0.2) {
      const alto = clamp(h * 0.3, 1.4, 3.2);
      forma(ctx, u, P((p) => { p.moveTo(-w * u, -h * u); p.lineTo(w * u, -h * u); p.lineTo(w * u, (ci * 0.5 + alto * 0.45) * u); p.quadraticCurveTo(0, (alto - h * 0.12) * u, -w * u, (ci * 0.5 + alto * 0.45) * u); p.closePath(); }), "#fdfaf0", { sombra: 0, lw: 0.45 });
      if (c.gapTeeth) [-0.3, 0.3].forEach((x) => { ctx.fillStyle = dentro; ctx.fillRect((w * x - w * 0.11) * u, -h * u, w * 0.22 * u, (h + alto * 1.2) * u); });
      else [-0.36, 0, 0.36].forEach((x) => trazo(ctx, u, "rgba(120,100,110,0.45)", 0.3, [w * x, -h * 0.2, w * x, alto * 0.75]));
      if (e === "grito" || e === "miedo") forma(ctx, u, P((p) => { p.moveTo(-w * u, h * u); p.lineTo(-w * u, h * 0.66 * u); p.quadraticCurveTo(0, h * 0.8 * u, w * u, h * 0.66 * u); p.lineTo(w * u, h * u); p.closePath(); }), "#fdfaf0", { sombra: 0, lw: 0.45 });
    }
    if (f.lipBite > 0.5) { ctx.fillStyle = labio; ctx.fillRect(-w * u, h * 0.2 * u, 2 * w * u, h * u); }
    ctx.restore();
    ctx.strokeStyle = INK; ctx.lineWidth = 0.85 * u; ctx.stroke(boca);
    if (e === "feliz" || e === "risa") [-1, 1].forEach((s) => trazo(ctx, u, INK, 0.55, [s * (w + 1.8), ci * 0.7 - 3, s * (w + 0.4), ci * 0.7, s * (w + 1.2), ci * 0.7 + 3]));
  } else {
    const press = f.press > 0.5, w = press ? 6 : 7.4;
    let yi = sube, yd = sube;
    if (B.lado) { yi = 1.2; yd = -3.8; }
    if (e === "neutral" && c.scruffy && !soc) { yi = 0.8; yd = -1.4; }
    const medio = B.recta ? 0 : sube > 2 || e === "enfadado" ? -1 : 2;
    if (B.ondulada && !press) {
      trazo(ctx, u, INK, 1, [-w, yi, -w * 0.45, 4.4, -w * 0.1, -0.6, w * 0.25, 2.4]); trazo(ctx, u, INK, 1, [w * 0.25, 2.4, w * 0.55, 4.4, w * 0.8, 1.2, w, yd - 0.6]);
    } else if (c.lashes) {
      forma(ctx, u, P((p) => { p.moveTo(-w * u, yi * u); p.bezierCurveTo(-w * 0.5 * u, (medio - 4.6) * u, -w * 0.22 * u, (medio - 4) * u, 0, (medio - 2.8) * u); p.bezierCurveTo(w * 0.22 * u, (medio - 4) * u, w * 0.5 * u, (medio - 4.6) * u, w * u, yd * u); p.bezierCurveTo(w * 0.5 * u, (medio + 4) * u, -w * 0.5 * u, (medio + 4) * u, -w * u, yi * u); p.closePath(); }), labio, { sombra: 1.2, lw: 0.45 });
      elipse(ctx, 0, (medio + 1.3) * u, 2.2 * u, 0.6 * u, "rgba(255,255,255,0.45)");
      trazo(ctx, u, INK, 0.95, [-w, yi, 0, medio * 1.6 - (yi + yd) * 0.3, w, yd]);
    } else {
      trazo(ctx, u, "rgba(110,40,40,0.4)", 0.6, [-3, medio + 2.6, 0, medio + 3.6, 3, medio + 2.6]);
      trazo(ctx, u, INK, 1.05, [-w, yi, 0, medio * 1.6 - (yi + yd) * 0.3, w, yd]);
    }
    trazo(ctx, u, INK, 0.5, [-w - 0.9, yi - 1.2, -w - 0.1, yi, -w - 0.7, yi + 1.1]);
    trazo(ctx, u, INK, 0.5, [w + 0.9, yd - 1.2, w + 0.1, yd, w + 0.7, yd + 1.1]);
  }
  ctx.restore();
  if (c.mustache) {   // el bigote va SIEMPRE, encima de la boca y debajo de la nariz (en el susto sube con ella)
    const y = my - (abre > 0.06 ? 4.4 : 3) - (e === "sorprendido" ? 0.8 : 0);
    forma(ctx, u, P((p) => { p.moveTo(-11.6 * u, (y + 5.4) * u); p.bezierCurveTo(-8 * u, (y - 0.4) * u, -4.6 * u, (y - 2.6) * u, 0, (y - 0.8) * u); p.bezierCurveTo(4.6 * u, (y - 2.6) * u, 8 * u, (y - 0.4) * u, 11.6 * u, (y + 5.4) * u); p.bezierCurveTo(7 * u, (y + 3) * u, 3 * u, (y + 1.6) * u, 0, (y + 2) * u); p.bezierCurveTo(-3 * u, (y + 1.6) * u, -7 * u, (y + 3) * u, -11.6 * u, (y + 5.4) * u); p.closePath(); }), "#2a1c16", { sombra: 0.8, lw: 0.55 });
    [-1, 1].forEach((s) => trazo(ctx, u, "rgba(255,255,255,0.25)", 0.35, [s * 1.6, y, s * 5, y - 0.4, s * 8, y + 2.6]));
  }
}

// ---------- pelo ----------
const brillo = "rgba(255,255,255,0.2)";
function curvas(u, inicio, lista) { return P((p) => { p.moveTo(inicio[0] * u, inicio[1] * u); lista.forEach((q) => { const v = q.map((n) => n * u); if (v.length === 6) p.bezierCurveTo(...v); else if (v.length === 4) p.quadraticCurveTo(...v); else p.lineTo(...v); }); p.closePath(); }); }
/** Pelo que va detrás del cuerpo (melenas). */
function peloAtras(ctx, u, c, st) {
  const sw = st.melenaSway * 0.8, h = c.hair;
  if (c.melena) {
    forma(ctx, u, curvas(u, [0, -94], [[20, -95, 29, -80, 27, -64], [25, -50, 36 + sw, -44, 32 + sw, -30], [31 + sw, -21, 38 + sw, -17, 36 + sw, -16], [26 + sw, -11, 18 + sw * 0.5, -18, 16, -30], [-16, -30], [-18 + sw * 0.5, -18, -26 + sw, -11, -36 + sw, -16], [-30 + sw, -22, -33 + sw, -34, -28 + sw * 0.6, -46], [-23, -56, -29, -66, -27, -74], [-23, -89, -12, -94, 0, -94]]), h, { sombra: 3.5, lw: 0.7 });
    [-1, 1].forEach((k) => { trazo(ctx, u, brillo, 1.5, [k * 24, -62, k * 22, -48, k * 30 + sw, -38, k * 29 + sw, -24]); trazo(ctx, u, "rgba(0,0,0,0.35)", 0.6, [k * 20, -46, k * 19, -36, k * 25 + sw, -28, k * 23 + sw, -19]); });
  } else if (c.scruffy && st.nene < 4) {
    forma(ctx, u, curvas(u, [0, -92], [[24, -93, 28, -70, 26, -56], [32 + sw, -44], [27 + sw, -42], [34 + sw * 1.4, -26], [25 + sw, -31], [27 + sw * 1.6, -13], [18 + sw, -24], [13, -18], [8, -34], [-8, -34], [-13, -18], [-18 + sw, -24], [-27 + sw * 1.6, -13], [-25 + sw, -31], [-34 + sw * 1.4, -26], [-27 + sw, -42], [-32 + sw, -44], [-26, -56], [-28, -70, -24, -93, 0, -92]]), tono(h, 0.02), { sombra: 3, lw: 0.7 });
    [-1, 1].forEach((k) => { trazo(ctx, u, brillo, 0.8, [k * 24, -56, k * 27 + sw, -42, k * 29 + sw, -30]); trazo(ctx, u, brillo, 0.6, [k * 20, -48, k * 21 + sw * 0.6, -36, k * 22 + sw, -22]); });
  } else if (c.media) {
    forma(ctx, u, curvas(u, [0, -90], [[27, -91, 26, -60, 27, -40], [18, -32, 13, -40, 12, -44], [-12, -44], [-13, -40, -18, -32, -27, -40], [-26, -60, -27, -91, 0, -90]]), h, { sombra: 3, lw: 0.7 });
  }
}
function peloDelante(ctx, u, c, st, f) {
  const sw = st.melenaSway * 0.8, h = c.hair, sien = f.sien;
  if (c.melena) {   // raya a un lado, flequillo que barre la frente y dos mechones que enmarcan la cara
    forma(ctx, u, curvas(u, [-sien - 1.6, -58], [[-sien - 6, -84, -15, -94, 0, -93], [16, -94, sien + 6, -82, sien + 1.4, -58], [sien - 0.4, -68, sien - 3, -73, 12, -74], [10, -79, 8, -83, 6.5, -85], [3, -77, -6, -70.5, -13.5, -70], [-17, -69, -18.6, -66, -sien - 1.6, -58]]), h, { sombra: 2, lw: 0.65 });
    trazo(ctx, u, brillo, 1.8, [-15, -79, -9, -87, 1, -88.6, 4, -87]); trazo(ctx, u, brillo, 1.1, [9, -87, 14, -85, 17, -80, 18, -74]);
    trazo(ctx, u, "rgba(0,0,0,0.4)", 0.55, [5, -83.6, 1, -76, -8, -72, -15, -69.6]);
    [-1, 1].forEach((k) => forma(ctx, u, curvas(u, [k * (sien - 2), -73], [[k * (sien + 4), -66, k * (sien - 0.5), -55, k * (sien + 2.4) + sw * 0.4, -46], [k * (sien + 3.6) + sw * 0.6, -40, k * (sien + 8) + sw, -38, k * (sien + 8.6) + sw, -40], [k * (sien + 3) + sw * 0.5, -46, k * (sien + 8), -58, k * (sien + 1.6), -73]]), h, { sombra: 1.4, lw: 0.6 }));
  } else if (c.scruffy) {
    if (st.nene >= 5) {
      forma(ctx, u, curvas(u, [-sien, -62], [[-sien - 6, -92, sien + 4, -96, sien + 0.6, -62], [sien - 2, -74, 13, -76], [2, -73, -10, -78], [-16, -74, -sien, -62]]), h, { sombra: 2, lw: 0.65 });
      return;
    }
    if (st.nene === 4) forma(ctx, u, curvas(u, [15, -80], [[36 + sw * 0.4, -80, 34 + sw, -58, 30 + sw, -40], [26 + sw * 0.6, -56, 22, -66, 18, -68]]), h, { sombra: 1.6, lw: 0.65 });
    forma(ctx, u, curvas(u, [-sien - 2, -55], [[-sien - 8, -80, -14, -93, 1, -92], [16, -93, sien + 8, -80, sien + 2, -55], [sien - 0.6, -66], [13.6, -64], [12, -74], [6.4, -68], [3, -79], [-4, -71], [-5, -80], [-13, -70], [-13.4, -75], [-sien + 1, -66]]), h, { sombra: 2.2, lw: 0.65 });
    trazo(ctx, u, brillo, 1.2, [-13, -81, -8, -87, 0, -88]); trazo(ctx, u, brillo, 0.7, [5, -86, 13, -83, 17, -74]); trazo(ctx, u, brillo, 0.7, [-16, -77, -17, -72, -18, -66]);
    trazo(ctx, u, "rgba(0,0,0,0.5)", 0.5, [-2, -86, -4, -80, -4, -73]);
    if (st.nene < 4) [-1, 1].forEach((k) => {
      forma(ctx, u, curvas(u, [k * (sien - 1.4), -73], [[k * (sien + 5), -66, k * (sien + 2), -58, k * (sien + 4) + sw * 0.4, -48], [k * (sien + 8) + sw, -34], [k * (sien + 3) + sw * 0.6, -42], [k * (sien + 4) + sw * 0.8, -27], [k * (sien - 0.4) + sw * 0.4, -46], [k * (sien - 2.6), -58, k * (sien - 0.6), -66, k * (sien - 1.4), -73]]), h, { sombra: 1.4, lw: 0.6 });
      trazo(ctx, u, brillo, 0.55, [k * (sien + 1), -62, k * (sien + 4) + sw * 0.5, -48, k * (sien + 4) + sw * 0.8, -36]);
    });
  } else if (c.despeinado) {
    forma(ctx, u, curvas(u, [-sien - 0.6, -61], [[-sien - 7, -74], [-sien - 1, -74], [-sien - 3, -87], [-13, -83], [-13, -99], [-5, -87], [1, -103], [5.4, -88], [15, -98], [14, -84], [sien + 6, -88], [sien + 0.4, -75], [sien + 7, -71], [sien + 0.6, -61], [sien - 2, -72], [12, -75.6], [8, -69.5], [5, -76], [-2, -70], [-4, -76.6], [-11, -72], [-13, -76], [-sien + 1.4, -68]]), h, { sombra: 2.4, lw: 0.65 });
    trazo(ctx, u, brillo, 0.9, [-13, -80, -10, -88, -11, -94]); trazo(ctx, u, brillo, 0.9, [-2, -86, 1, -92, 0.6, -98]); trazo(ctx, u, brillo, 0.8, [10, -83, 13, -88, 13, -93]);
    trazo(ctx, u, INK, 0.75, [4, -97, 9, -116, 22, -111]); elipse(ctx, 22 * u, -111 * u, 1.1 * u, 1.1 * u, INK);
  } else if (c.bald) {
    [-1, 1].forEach((k) => forma(ctx, u, curvas(u, [k * (sien - 0.4), -73], [[k * (sien + 3), -66, k * (sien + 1), -52], [k * (sien - 3), -60, k * (sien - 4), -68]]), h, { sombra: 1, lw: 0.55 }));
    elipse(ctx, -5 * u, -78 * u, 5 * u, 2.2 * u, "rgba(255,255,255,0.3)", -0.35);
  } else if (!c.entradas) {
    forma(ctx, u, curvas(u, [-sien - 0.4, -60], [[-sien - 5, -92, sien + 5, -92, sien + 0.4, -60], [sien - 1.4, -70, 12, -75], [4, -72, -3, -74], [-13, -72, -sien - 0.4, -60]]), h, { sombra: 2, lw: 0.65 });
    trazo(ctx, u, brillo, 1.1, [-13, -79, -6, -86, 4, -85]);
    if (c.bun) forma(ctx, u, P((p) => p.ellipse(0, -90 * u, 9.5 * u, 7.4 * u, 0, 0, TAU)), h, { sombra: 2, lw: 0.65 });
  }
}
function barbaPro(ctx, u, c, f) {
  const w = f.w;
  forma(ctx, u, curvas(u, [-w + 1.4, -64], [[-w - 1.6, -55], [-w + 0.4, -51], [-w, -45], [-w + 5, -45], [-12, -37.6], [-7.6, -39], [-4, -33.6], [0, -36.4], [4.4, -33.4], [8, -39], [13, -37.4], [w - 4.6, -45], [w, -45.4], [w - 0.4, -51], [w + 1.6, -55], [w - 1.4, -64], [w - 3.6, -60], [w - 5, -51, 8, -52.6, 6, -52.4], [0, -55, -6, -52.4], [-8, -52.6, -w + 5, -51, -w + 3.6, -60]]), c.barba, { sombra: 2.4, lw: 0.65 });
  [[-14, -52, -13, -46, -9, -42], [14, -52, 13, -46, 9, -42], [-6, -40, -4, -37, -1, -38], [6, -40, 4, -37, 2, -38]].forEach((q) => trazo(ctx, u, "rgba(255,230,200,0.3)", 0.45, q));
  elipse(ctx, 0, -45.6 * u, 8.6 * u, 4.6 * u, tono(c.skin, -0.05));
}

// ---------- cabeza ----------
function colocarCabeza(ctx, u, K, o, st, f) {
  const x = o.px * 0.55 + o.pecho * 0.5, y = K.barbilla + o.hundido - o.resp * 0.5 - (st.talk ? Math.abs(Math.sin(st.t * 9)) * st.forma.open * 1.4 : 0);
  ctx.translate(x * u, y * u);
  ctx.rotate(o.cab + Math.sin(st.t * 1.3 + st.seed) * 0.018 + st.talk * Math.sin(st.t * 3.3 + st.seed * 2) * (0.02 + 0.035 * st.forma.open) + (st.telefono ? 0.07 : 0));
  ctx.scale(K.cabeza, K.cabeza);
  ctx.translate(0, -f.menton * u);
}
function cabezaPro(ctx, u, c, K, pf, o, st, quien, e, soc) {
  const f = pf.cara;
  ctx.save(); colocarCabeza(ctx, u, K, o, st, f);
  if (!c.melena) accCapuchaAtras(ctx, u, c);
  [-1, 1].forEach((s) => {
    const x = s * (f.sien + 0.6);
    forma(ctx, u, P((p) => p.ellipse(x * u, -58.5 * u, (c.scruffy || c.barba ? 4.8 : 3.8) * u, (c.scruffy ? 7 : 5.8) * u, s * 0.16, 0, TAU)), c.skin, { sombra: 1.4 });
    trazo(ctx, u, "rgba(130,50,45,0.75)", 0.6, [x - s * 0.4, -62, x + s * 3, -60.4, x, -55.6]);
  });
  const cara = caraPath(u, f);
  forma(ctx, u, cara, c.skin, { sombra: 4.2, color: "rgba(120,35,70,0.17)", lw: 0.7 });
  ctx.save(); ctx.clip(cara);
  [-1, 1].forEach((s) => elipse(ctx, s * (f.w - 6) * u, -52.5 * u, 4.6 * u, 3 * u, e === "enfadado" || e === "grito" ? "rgba(225,60,60,0.36)" : e === "verguenza" || soc?.tipo === "nervioso" ? "rgba(240,70,90,0.36)" : e === "feliz" || e === "risa" || soc ? "rgba(255,95,110,0.33)" : "rgba(235,90,95,0.17)"));
  elipse(ctx, -LUZ * 6 * u, -75 * u, 7.6 * u, 3.6 * u, "rgba(255,248,230,0.16)", -0.3 * LUZ);
  if (e === "enfadado" || e === "grito") elipse(ctx, 0, -74 * u, 20 * u, 12 * u, "rgba(220,50,50,0.16)");
  ctx.restore();
  if (c.scruffy && st.nene < 3) for (let i = 0; i < 46; i++) { const a = Math.PI * (0.14 + 0.72 * ((i * 7) % 46) / 45), r = 12 + ((i * 5) % 6); elipse(ctx, Math.cos(a) * r * u * 0.9, (-54 + Math.sin(a) * r * 0.95) * u, 0.42 * u, 0.42 * u, "rgba(45,28,30,0.55)"); }
  if (c.mofletes) [-1, 1].forEach((k) => elipse(ctx, k * 13 * u, -52 * u, 5 * u, 3.4 * u, "rgba(215,105,95,0.28)"));
  if (c.papada) trazo(ctx, u, "rgba(70,30,25,0.6)", 0.8, [-9, -42, 0, -38, 9, -42]);
  if (c.barba) barbaPro(ctx, u, c, f);
  ojosPro(ctx, u, c, K, pf, st, e, soc);
  if (c.glasses) [-1, 1].forEach((s) => { const O = OJO(K, c); ctx.strokeStyle = c.gafasColor3 || INK; ctx.lineWidth = (c.gafasColor3 ? 1.15 : 0.9) * u; ctx.beginPath(); ctx.ellipse(s * O.x * u, O.y * u, (O.rx + (c.gafasColor3 ? 1.9 : 1.3)) * u, (O.ry + (c.gafasColor3 ? 1.3 : 1)) * u, 0, 0, TAU); ctx.stroke(); trazo(ctx, u, c.gafasColor3 || INK, 0.9, [s * (O.x + O.rx + 1.2), O.y, s * f.sien, -60]); trazo(ctx, u, "rgba(255,255,255,0.8)", 0.7, [s * O.x - 4.6, O.y - 1, s * O.x - 2, O.y - 4]); });
  narizPro(ctx, u, c, K, pf);
  bocaPro(ctx, u, c, K, st, pf, e, soc);
  if (c.barba) forma(ctx, u, curvas(u, [-9.4, -47.6], [[-7, -52.6, -2, -52.4, 0, -50.8], [2, -52.4, 7, -52.6, 9.4, -47.6], [5, -50.4, 2, -48.8, 0, -49], [-2, -48.8, -5, -50.4, -9.4, -47.6]]), c.barba, { sombra: 0.8, lw: 0.5 });
  peloDelante(ctx, u, c, st, f);
  cejasPro(ctx, u, c, K, st, e, soc);
  // arrugas de expresión
  if (e === "enfadado" || e === "grito") [-1, 1].forEach((s) => trazo(ctx, u, INK, 0.6, [s * 1.2, -73, s * 2.2, -70, s * 1.4, -67]));
  if (e === "sorprendido" || e === "miedo") [-77, -79.6].forEach((y) => trazo(ctx, u, "rgba(110,50,40,0.5)", 0.55, [-7, y, 0, y - 1.6, 7, y]));
  if (e === "asco") [-56.6, -58.4].forEach((y) => [-1, 1].forEach((s) => trazo(ctx, u, "rgba(90,30,30,0.6)", 0.55, [s * 2.6, y, s * 4.6, y - 1.4])));
  if (c.aros) [-1, 1].forEach((k) => { ctx.strokeStyle = INK; ctx.lineWidth = 2.1 * u; ctx.beginPath(); ctx.arc(k * (f.sien + 1.6) * u, -48.6 * u, 4.2 * u, 0, TAU); ctx.stroke(); ctx.strokeStyle = "#f0c94a"; ctx.lineWidth = 1.15 * u; ctx.stroke(); });
  if ((c.belly || 1) > 1.25 || c.bun || c.tie) [-73.4, -76].forEach((y) => trazo(ctx, u, "rgba(110,50,40,0.3)", 0.45, [-7, y, 0, y - 1.2, 7, y]));
  if (e === "sorprendido" || e === "miedo" || (soc?.tipo === "nervioso" && soc.fase === 1)) forma(ctx, u, curvas(u, [22, -82], [[27, -74, 22, -70], [17, -74, 22, -82]]), "#9fd8f5", { sombra: 0.8, lw: 0.6 });
  if (e === "triste") elipse(ctx, 11 * u, (-52 + ((st.t * 9) % 7)) * u, 1.4 * u, 2.2 * u, "#9fd8f5");
  if (c.gafasSol) {
    const O = OJO(K, c);
    [-1, 1].forEach((s) => {
      const x = s * O.x, w = O.rx + 1.9, h = O.ry + 1.3;
      forma(ctx, u, P((p) => { p.moveTo((x - w) * u, (O.y - h) * u); p.lineTo((x + w) * u, (O.y - h) * u); p.bezierCurveTo((x + w) * u, (O.y + h * 0.7) * u, (x + w * 0.5) * u, (O.y + h) * u, x * u, (O.y + h) * u); p.bezierCurveTo((x - w * 0.5) * u, (O.y + h) * u, (x - w) * u, (O.y + h * 0.7) * u, (x - w) * u, (O.y - h) * u); p.closePath(); }), "#14161f", { sombra: 0, lw: 0.9 });
      trazo(ctx, u, "rgba(255,255,255,0.6)", 1.1, [x - w * 0.55, O.y - h * 0.45, x - w * 0.1, O.y + h * 0.15]);
      trazo(ctx, u, INK, 1, [x + s * w, O.y - h * 0.6, s * f.sien, -61]);
    });
    trazo(ctx, u, INK, 1.1, [-O.x + O.rx, O.y - 2.4, 0, O.y - 3.8, O.x - O.rx, O.y - 2.4]);
    cejasPro(ctx, u, c, K, st, e, soc);   // las cejas siguen actuando por encima de las gafas
  }
  accCabeza(ctx, u, c.gafasSol ? { ...c, gafasSol: false } : c);
  ctx.restore();
}
function mosca(ctx, u, K, st) {
  const fx = Math.cos(st.t * 2.3) * 27 + Math.sin(st.t * 5.1) * 4, fy = K.barbilla - 34 + Math.sin(st.t * 3.7) * 9;
  [-1, 1].forEach((s) => elipse(ctx, (fx + s * 1.3) * u, (fy - 1.1) * u, 1.4 * u, 0.8 * u, "rgba(235,235,245,0.75)", s * 0.6 + Math.sin(st.t * 40) * 0.3));
  elipse(ctx, fx * u, fy * u, 1.3 * u, 1 * u, INK);
}

// ---------- teléfono ----------
function telefonoPro(ctx, u, c, K, pf, o, st, ropa) {
  // Todo se calcula en coordenadas de la CABEZA (oreja en sien, -58.5): el móvil sigue sus giros y nunca se va a la cara.
  const f = pf.cara, m = { x: o.px * 0.55 + o.pecho * 0.5, y: K.barbilla + o.hundido - o.resp * 0.5 - (st.talk ? Math.abs(Math.sin(st.t * 9)) * st.forma.open * 1.4 : 0) };
  const giro = o.cab + Math.sin(st.t * 1.3 + st.seed) * 0.018 + st.talk * Math.sin(st.t * 3.3 + st.seed * 2) * (0.02 + 0.035 * st.forma.open) + 0.07;
  const enCuerpo = (x, y) => [m.x + K.cabeza * (x * Math.cos(giro) - (y - f.menton) * Math.sin(giro)), m.y + K.cabeza * (x * Math.sin(giro) + (y - f.menton) * Math.cos(giro))];
  const S = [o.px + o.pecho * 0.3 + pf.hombros * K.ancho - 2.2, K.hombro + o.hundido + o.hom + 2.5];
  const H = enCuerpo(f.sien + 7.5, -41), E = [Math.max(S[0] + 9, H[0] + 2), lerp(S[1], H[1], 0.3) + (K.cartoon ? 13 : 18)];
  const px = (p) => [p[0] * u, p[1] * u], g = c.lashes ? 0.84 : 1;
  forma(ctx, u, miembro(px(S), px(E), px(H), 3.9 * u * g, 2.7 * u * g, 1.9 * u * g), ropa.larga ? ropa.manga : c.skin, { sombra: 1.5 });
  if (!ropa.larga) { const M = [lerp(S[0], E[0], 0.6), lerp(S[1], E[1], 0.6)]; forma(ctx, u, miembro(px(S), px([(S[0] + M[0]) / 2, (S[1] + M[1]) / 2]), px(M), 4.5 * u * g, 3.8 * u * g, 3.4 * u * g), ropa.manga, { sombra: 1.7 }); }
  // el móvil: tapa la oreja y parte de la mejilla, con la parte de abajo hacia la boca
  ctx.save(); colocarCabeza(ctx, u, K, o, st, f); ctx.translate((f.sien + 1.6) * u, -53 * u); ctx.rotate(0.4);
  forma(ctx, u, P((p) => p.roundRect(-4.8 * u, -11.5 * u, 9.6 * u, 23 * u, 2.6 * u)), "#2a2e39", { sombra: 1.8, lw: 0.9 });
  forma(ctx, u, P((p) => p.roundRect(-3.4 * u, -9.4 * u, 6.8 * u, 18.2 * u, 1.4 * u)), "#46557a", { sombra: 0, lw: 0.35 });
  elipse(ctx, 1.4 * u, -6.6 * u, 1.3 * u, 1.3 * u, "#0d0f15");
  ctx.restore();
  mano(ctx, u, H[0] * u, H[1] * u, Math.atan2(-9, -5), "agarra", 1, c.skin, K.mano * 0.95, !!c.lashes);
  if (st.ondas) {
    const [ox, oy] = enCuerpo(f.sien + 4, -58.5);
    ctx.lineCap = "round";
    for (let i = 0; i < 3; i++) {
      const q = (st.t * 1.8 + i / 3) % 1;
      ctx.globalAlpha = 1 - q * 0.8;
      ctx.beginPath(); ctx.arc((ox + 4) * u, (oy - 2) * u, (6 + q * 10) * u, -0.85, 0.3); ctx.strokeStyle = INK; ctx.lineWidth = 2.6 * u; ctx.stroke();
      ctx.strokeStyle = "#ffffff"; ctx.lineWidth = 1.4 * u; ctx.stroke();
    }
    ctx.globalAlpha = 1;
  }
}

// ---------- objeto en la mano ----------
function pipasPro(ctx, u, br) {
  ctx.save(); ctx.translate(br.H[0] * u, (br.H[1] - 3) * u); ctx.rotate(-0.14);
  forma(ctx, u, P((p) => { p.moveTo(-6 * u, -7 * u); [[-3.8, -9.6], [-1.7, -7], [0.8, -9.6], [3, -7], [5, -9], [6.8, 8.5], [-6.8, 8.5]].forEach(([x, y]) => p.lineTo(x * u, y * u)); p.closePath(); }), "#f2c230", { sombra: 1.4, lw: 0.75 });
  forma(ctx, u, P((p) => p.roundRect(-4.6 * u, -4 * u, 9.2 * u, 5 * u, 1.6 * u)), "#c0392b", { sombra: 0, lw: 0.45 });
  [[-2.6, 4.4], [0.6, 6], [2.8, 3.6]].forEach(([x, y]) => elipse(ctx, x * u, y * u, 0.9 * u, 1.6 * u, "#3a2a1c", 0.5));
  ctx.restore();
}

// ---------- reloj de bolsillo, móvil en la mano y «zzz» ----------
function relojPro(ctx, u, br, st) {
  const lento = st.gestos.includes("dormido"), a = Math.sin(st.t * (lento ? 1.7 : 3.6)) * (lento ? 0.3 : 0.62), L = 21;
  const [x, y] = br.H, cx = x + Math.sin(a) * L, cy = y + Math.cos(a) * L;
  trazo(ctx, u, INK, 1.5, [x, y, cx, cy - 6]); trazo(ctx, u, "#f0c94a", 0.8, [x, y, cx, cy - 6]);
  for (let i = 1; i < 6; i++) elipse(ctx, lerp(x, cx, i / 6.6) * u, lerp(y, cy - 6, i / 6.6) * u, 0.8 * u, 0.8 * u, "#f0c94a", 0.35);
  forma(ctx, u, P((p) => p.ellipse(cx * u, cy * u, 6.6 * u, 6.6 * u, 0, 0, TAU)), "#f0c94a", { sombra: 1.3, lw: 0.9 });
  elipse(ctx, cx * u, cy * u, 4.6 * u, 4.6 * u, "#fffdf7", 0.5);
  trazo(ctx, u, INK, 0.8, [cx, cy - 3.2, cx, cy, cx + 2.6, cy + 1.2]);
}
function movilPro(ctx, u, br, ensena) {
  const k = ensena ? 1.25 : 1, [x, y] = br.H;
  ctx.save(); ctx.translate((x + br.s * 1.5) * u, (y - 6 * k) * u); ctx.rotate(br.s * 0.12); ctx.scale(k, k);
  forma(ctx, u, P((p) => p.roundRect(-5.4 * u, -10 * u, 10.8 * u, 19 * u, 2.4 * u)), "#2a2e39", { sombra: 1.6, lw: 0.9 });
  forma(ctx, u, P((p) => p.roundRect(-4 * u, -8.2 * u, 8 * u, 15.4 * u, 1.3 * u)), ensena ? "#e8f7e0" : "#46557a", { sombra: 0, lw: 0.35 });
  if (ensena) [-5, -1.6, 1.8].forEach((py) => trazo(ctx, u, "#2f7d4f", 1.1, [-2.6, py, 2.4, py]));
  ctx.restore();
}
function zzzPro(ctx, u, K, o, st) {
  ctx.save(); ctx.translate((o.px * 0.55) * u, (K.barbilla + o.hundido - 40) * u); if (st.flip) ctx.scale(-1, 1);
  for (let i = 0; i < 3; i++) {
    const q = (st.t * 0.55 + i / 3) % 1, x = 16 + q * 18, y = -q * 26, r = 2.4 + q * 3.2;
    ctx.globalAlpha = Math.min(1, (1 - q) * 2.2);
    trazo(ctx, u, INK, 2.6, [x - r, y - r, x + r, y - r, x - r, y + r, x + r, y + r]);
    trazo(ctx, u, "#ffffff", 1.3, [x - r, y - r, x + r, y - r, x - r, y + r, x + r, y + r]);
  }
  ctx.restore();
}

// ---------- contorno exterior ----------
const capas = [];
function capa(i, w, h) {
  let cv = capas[i];
  if (!cv) cv = capas[i] = document.createElement("canvas");
  if (cv.width < w || cv.height < h) { cv.width = Math.max(cv.width, w); cv.height = Math.max(cv.height, h); }
  return cv;
}
/** Luz de estudio sobre el muñeco ya dibujado: cálida por la izquierda, sombra fría a la derecha y un filo turquesa de contraluz. */
function volumen(a, ga, w, h, r) {
  const f = capa(3, w, h), gf = f.getContext("2d");
  gf.globalCompositeOperation = "source-over"; gf.clearRect(0, 0, f.width, f.height);
  gf.drawImage(a, 0, 0, w, h, 0, 0, w, h); gf.globalCompositeOperation = "destination-out"; gf.drawImage(a, 0, 0, w, h, -r * 1.5, r * 0.4, w, h);
  gf.globalCompositeOperation = "source-in"; gf.fillStyle = "#8ffcf4"; gf.fillRect(0, 0, w, h);
  ga.save(); ga.setTransform(1, 0, 0, 1, 0, 0); ga.globalCompositeOperation = "source-atop";
  const l = ga.createLinearGradient(w * 0.15, 0, w * 0.85, h * 0.35);
  l.addColorStop(0, "rgba(255,222,175,0.24)"); l.addColorStop(0.5, "rgba(255,214,160,0)"); l.addColorStop(1, "rgba(8,14,58,0.14)");
  ga.fillStyle = l; ga.fillRect(0, 0, w, h);
  ga.globalAlpha = 0.6; ga.drawImage(f, 0, 0, w, h, 0, 0, w, h);
  ga.restore();
}
/** Dibuja en una capa aparte y le pone alrededor un contorno grueso: así el borde exterior pesa más que las líneas de dentro. */
function conContorno(ctx, u, dibujar, relieve = false) {
  const m = ctx.getTransform(), esc = Math.hypot(m.a, m.b), r = 0.72 * u * esc;
  const esq = [[-75, -175], [75, -175], [-75, 8], [75, 8]].map(([x, y]) => [m.a * x * u + m.c * y * u + m.e, m.b * x * u + m.d * y * u + m.f]);
  const x0 = Math.floor(Math.max(-r, Math.min(...esq.map((p) => p[0])))), y0 = Math.floor(Math.max(-r, Math.min(...esq.map((p) => p[1]))));
  const x1 = Math.ceil(Math.min(ctx.canvas.width + r, Math.max(...esq.map((p) => p[0])))), y1 = Math.ceil(Math.min(ctx.canvas.height + r, Math.max(...esq.map((p) => p[1]))));
  const w = x1 - x0, h = y1 - y0;
  if (w <= 0 || h <= 0) return;
  const a = capa(0, w, h), ga = a.getContext("2d");
  ga.setTransform(1, 0, 0, 1, 0, 0); ga.clearRect(0, 0, a.width, a.height);
  ga.setTransform(m.a, m.b, m.c, m.d, m.e - x0, m.f - y0); ga.lineJoin = "round";
  dibujar(ga);
  if (relieve) volumen(a, ga, w, h, r);
  // la silueta se calcula a media resolución (4 veces menos píxeles): el borde queda igual y cuesta mucho menos
  const mw = Math.ceil(w / 2), mh = Math.ceil(h / 2), borde = Math.ceil(r / 2) + 1, W = mw + 2 * borde, H = mh + 2 * borde;
  const sil = capa(1, mw, mh), gs = sil.getContext("2d");
  gs.globalCompositeOperation = "source-over"; gs.clearRect(0, 0, sil.width, sil.height);
  gs.drawImage(a, 0, 0, w, h, 0, 0, w / 2, h / 2); gs.globalCompositeOperation = "source-in"; gs.fillStyle = INK; gs.fillRect(0, 0, mw, mh); gs.globalCompositeOperation = "source-over";
  const b = capa(2, W, H), gb = b.getContext("2d");
  gb.clearRect(0, 0, b.width, b.height);
  for (let i = 0; i < 8; i++) gb.drawImage(sil, 0, 0, mw, mh, borde + Math.cos(i * TAU / 8) * r / 2, borde + Math.sin(i * TAU / 8) * r / 2, mw, mh);
  // el borde se mete DEBAJO del dibujo en la misma capa y se pinta una sola vez: así los fundidos entre escenas no lo oscurecen
  ga.setTransform(1, 0, 0, 1, 0, 0); ga.globalCompositeOperation = "destination-over";
  ga.drawImage(b, 0, 0, W, H, -2 * borde, -2 * borde, 2 * W, 2 * H); ga.globalCompositeOperation = "source-over";
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.drawImage(a, 0, 0, w, h, x0, y0, w, h);
  ctx.restore();
}

/** Dibuja un humano completo. El contexto ya está en los pies del personaje (y volteado si hace falta). */
export function dibujarPro(ctx, c, u, st, quien, modo) {
  GRUESO = c.perfilado ? 1.4 : 1;
  const K = PRO[modo], pf = perfilDe(c, quien), e = emocionDe(st), soc = socialDe(st, e), o = postura(c, pf, K, st, e, soc);
  // anticipación al empezar la escena: un pequeño agachón antes de la pose; y al reír, el cuerpo entero rebota
  if (st.lt < 0.2) o.hundido += Math.sin(Math.PI * clamp(st.lt / 0.2)) * 3;
  LUZ = st.flip ? -1 : 1;
  elipse(ctx, o.px * 0.4 * u, 0.4 * u, 26 * u, 3.8 * u, "rgba(30,10,40,0.2)");
  const ropa = { larga: !!(c.suit || c.mangaLarga || c.cazadora), manga: c.cazadora || (c.suit ? "#3a3e4b" : c.shirt) };
  const lejos = brazoCalc(K, pf, o, st, e, soc, -1, o.izq), cerca = brazoCalc(K, pf, o, st, e, soc, 1, o.der);
  // los brazos doblados o levantados pasan por delante del tronco; los que cuelgan del lado lejano, por detrás
  const delante = (br) => br.tipo === "objeto" || br.H[1] < K.cadera - 6 || br.gesto === "bolsillo" || br.gesto === "agarra" || ["juntas", "camiseta", "barriga"].includes(br.tipo);
  const bolsa = (g) => { if (c.pipas && lejos.tipo === "objeto") { pipasPro(g, u, lejos); mano(g, u, lejos.H[0] * u, lejos.H[1] * u, lejos.ang, "agarra", 1, c.skin, K.mano * 0.8, true); } };
  conContorno(ctx, u, (g) => {
    g.save(); colocarCabeza(g, u, K, o, st, pf.cara); peloAtras(g, u, c, st); if (c.melena) accCapuchaAtras(g, u, { ...c, melena: false }); g.restore();
    g.save(); g.translate(o.px * u, (K.cadera - 0.5) * u); accAtras(g, u, c); g.restore();
    if (!delante(lejos)) brazoPro(g, u, c, K, lejos, ropa);
    piernasPro(g, u, c, K, pf, o);
    if (c.sudadera) capuchaPro(g, u, c, K, pf, o);
    cuelloPro(g, u, c, K, o);
    troncoPro(g, u, c, K, pf, o, st);
    if (delante(lejos) && !lejos.sobre) brazoPro(g, u, c, K, lejos, ropa);
    bolsa(g);
    if (!st.telefono && !cerca.sobre) brazoPro(g, u, c, K, cerca, ropa);
    const gs = st.gestos || [], cara = ["hipnotizado", "dormido", "ojos_cerrados"].find((x) => gs.includes(x));
    cabezaPro(g, u, c, K, pf, o, st, quien, cara || e, cara ? null : soc);
    if (lejos.sobre) brazoPro(g, u, c, K, lejos, ropa);
    if (!st.telefono && cerca.sobre) brazoPro(g, u, c, K, cerca, ropa);
    if (st.telefono) telefonoPro(g, u, c, K, pf, o, st, ropa);
    if (cerca.tipo === "reloj") relojPro(g, u, cerca, st);
    if (cerca.tipo === "movil" || cerca.tipo === "ensena") movilPro(g, u, cerca, cerca.tipo === "ensena");
  }, !!c.perfilado);
  if (st.gestos?.includes("dormido")) zzzPro(ctx, u, K, o, st);
  if (c.scruffy && st.nene < 1) mosca(ctx, u, K, st);
}

// ---------- Neo en el mismo acabado que los humanos (31/12/2026: el cierre de Neo vuelve a ser obligatorio) ----------
// Robot cápsula con colores planos, una sola sombra, líneas interiores finas y el mismo contorno exterior grueso. `cara` pinta la pantalla
// (botFace de characters.js) y `brazo` el brazo articulado (brazoRobot). Origen en los pies; altura total ≈ 128 unidades.
export function dibujarNeoPro(ctx, c, u, st, { cara, brazo, flota = 0 }) {
  LUZ = st.flip ? -1 : 1;
  elipse(ctx, 0, 0.4 * u, 24 * u, 3.8 * u, "rgba(30,10,40,0.2)");
  const alto = flota - (st.talk ? Math.abs(Math.sin(st.t * 9)) * st.forma.open * 1.5 : 0) * u;
  conContorno(ctx, u, (g) => {
    const caja = (x, y, w, h, r) => P((p) => p.roundRect(x * u, y * u, w * u, h * u, r * u));
    [-1, 1].forEach((s) => {   // piernas y botas
      forma(g, u, caja(s * 9 - 3, -34, 6, 30, 3), c.body2, { sombra: 1.2 });
      elipse(g, s * 9 * u, -19 * u, 3.6 * u, 3.6 * u, c.body);
      forma(g, u, P((p) => { p.moveTo((s * 9 - 8) * u, 0); p.quadraticCurveTo((s * 9 - 8) * u, -8 * u, s * 9 * u, -8 * u); p.quadraticCurveTo((s * 9 + 8) * u, -8 * u, (s * 9 + 8) * u, 0); p.closePath(); }), c.body, { sombra: 1.4 });
    });
    g.save(); g.translate(0, alto);
    brazo(g, -1, -22 * u, -68 * u);
    forma(g, u, caja(-23, -108, 46, 78, 22), c.body, { sombra: 6 });
    forma(g, u, caja(-23, -48, 46, 8, 1), c.body2, { sombra: 6, lw: 0.55 });
    forma(g, u, caja(-7, -38, 14, 5, 2.5), c.glow, { sombra: 0, lw: 0.55 });
    trazo(g, u, "rgba(255,255,255,0.4)", 2.4, [-16, -92, -15, -101, -6, -103]);
    [-1, 1].forEach((s) => forma(g, u, caja(s * 24.5 - 3.5, -92, 7, 17, 3.5), c.body2, { sombra: 1 }));
    trazo(g, u, INK, 1.6, [0, -108, 0, -119]);
    forma(g, u, P((p) => p.arc(0, -122 * u, 4.2 * u, 0, TAU)), st.talk > 0.3 ? c.glow : "#ff8fc8", { sombra: 1 });
    cara(g, 0, -80 * u, 36 * u, 30 * u);
    brazo(g, 1, 22 * u, -68 * u);
    g.restore();
  });
}
