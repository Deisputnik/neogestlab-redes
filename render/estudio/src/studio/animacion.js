// Lógica PURA de animación de los personajes (sin canvas, testeable con node --test):
// visemas de Rhubarb Lip Sync (A-H, X), parpadeo determinista, poses de emoción y gesto de brazos.
// Rhubarb: A cerrada (P B M) · B dientes casi cerrados (K S T) · C abierta (E) · D muy abierta (A) · E redonda (O) ·
// F fruncida (U W) · G dientes sobre labio (F V) · H lengua arriba (L) · X reposo.

export const VISEMAS = ["A", "B", "C", "D", "E", "F", "G", "H", "X"];

// open: apertura 0..1 · wide: ancho relativo · teeth/tongue/lipBite: detalles · press: labios apretados
export const FORMAS = {
  X: { open: 0, wide: 1, teeth: 0, tongue: 0, lipBite: 0, press: 0 },
  A: { open: 0, wide: 0.95, teeth: 0, tongue: 0, lipBite: 0, press: 1 },
  B: { open: 0.2, wide: 1.12, teeth: 1, tongue: 0, lipBite: 0, press: 0 },
  C: { open: 0.55, wide: 1.02, teeth: 1, tongue: 0.4, lipBite: 0, press: 0 },
  D: { open: 1, wide: 1.1, teeth: 1, tongue: 0.7, lipBite: 0, press: 0 },
  E: { open: 0.55, wide: 0.66, teeth: 0.3, tongue: 0.3, lipBite: 0, press: 0 },
  F: { open: 0.3, wide: 0.42, teeth: 0, tongue: 0, lipBite: 0, press: 0 },
  G: { open: 0.22, wide: 1.0, teeth: 1, tongue: 0, lipBite: 1, press: 0 },
  H: { open: 0.5, wide: 0.92, teeth: 0.6, tongue: 1, lipBite: 0, press: 0 },
};
const CLAVES = Object.keys(FORMAS.X);
const lerp = (a, b, k) => a + (b - a) * k;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));

/** JSON de Rhubarb ({mouthCues:[{start,end,value}]}) → [[ini, fin, "A"], ...] compacto y validado. */
export function normalizaCues(json) {
  const cues = Array.isArray(json) ? json : json?.mouthCues;
  if (!Array.isArray(cues)) return [];
  const out = [];
  for (const c of cues) {
    const a = Array.isArray(c) ? c : [c?.start, c?.end, c?.value];
    const s = Number(a[0]), e = Number(a[1]), v = String(a[2] || "X").toUpperCase();
    if (!Number.isFinite(s) || !Number.isFinite(e) || e < s) continue;
    out.push([Math.round(s * 1000) / 1000, Math.round(e * 1000) / 1000, VISEMAS.includes(v) ? v : "X"]);
  }
  out.sort((x, y) => x[0] - y[0]);
  return out;
}

/** Índice del cue activo en t (búsqueda binaria); -1 si t es anterior al primero. Tras el último cue devuelve el último. */
export function indiceCue(cues, t) {
  let lo = 0, hi = cues.length - 1, r = -1;
  while (lo <= hi) {
    const m = (lo + hi) >> 1;
    if (cues[m][0] <= t) { r = m; lo = m + 1; } else hi = m - 1;
  }
  return r;
}

/** Letra del visema en el instante t (segundos desde el inicio del audio). Fuera del audio: X. */
export function visemaEn(cues, t) {
  if (!cues?.length || t < 0) return "X";
  const i = indiceCue(cues, t);
  if (i < 0) return "X";
  if (t > cues[i][1] + 0.05 && i === cues.length - 1) return "X";
  return cues[i][2];
}

/** Forma de boca suavizada: mezcla con el visema anterior durante `rampa` s tras cada cambio, para que no «salte». */
export function formaBoca(cues, t, rampa = 0.05) {
  if (!cues?.length || t < 0) return { ...FORMAS.X };
  const i = indiceCue(cues, t);
  if (i < 0) return { ...FORMAS.X };
  const actual = FORMAS[visemaEn(cues, t)] || FORMAS.X;
  if (i === 0) return { ...actual };
  const k = clamp((t - cues[i][0]) / rampa);
  if (k >= 1) return { ...actual };
  const prev = FORMAS[cues[i - 1][2]] || FORMAS.X;
  const o = {};
  for (const c of CLAVES) o[c] = lerp(prev[c], actual[c], k);
  return o;
}

/** Comportamiento ANTERIOR (sin Rhubarb): boca que solo sabe abrirse según la envolvente de la voz. */
export function formaDeApertura(open) {
  const o = clamp(open);
  return { open: o, wide: (7 + o * 2) / 8.5, teeth: 1, tongue: 1, lipBite: 0, press: 0 };
}

// ---------- azar determinista ----------
export function hash01(a, b = 0) {
  let h = (Math.imul(a | 0, 374761393) + Math.imul(b | 0, 668265263)) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  h ^= h >>> 16;
  return (h >>> 0) / 4294967296;
}

/** Parpadeo 0..1 (1 = ojos cerrados). Franjas de 2,6 s con un parpadeo en un punto aleatorio fijo por (semilla, franja); 18 % doble. */
export function parpadeo(t, seed = 1) {
  const SLOT = 2.6, D = 0.17;
  const k = Math.floor(t / SLOT);
  let m = 0;
  for (let j = k - 1; j <= k; j++) {
    if (hash01(seed * 7 + 1, j) < 0.1) continue; // a veces se salta una franja: no es un metrónomo
    const t0 = j * SLOT + hash01(seed, j + 101) * (SLOT - 0.5);
    const doble = hash01(seed + 55, j) < 0.18;
    for (let n = 0; n < (doble ? 2 : 1); n++) {
      const x = (t - (t0 + n * 0.3)) / D;
      if (x >= 0 && x <= 1) m = Math.max(m, 1 - Math.abs(x * 2 - 1));
    }
  }
  return m;
}

// ---------- poses de emoción ----------
// lean: inclinación del tronco (rad, + = hacia delante) · drop: cuánto baja la cadera (fracción de pierna) ·
// head: inclinación de cabeza (rad) · gest: amplitud del gesto al hablar · tempo: velocidad del gesto ·
// breath: amplitud/velocidad de la respiración · rest[s] = {a: ángulo del brazo (+ separa del cuerpo), f: flexión del codo} ·
// bounce: rebote de rodillas (alegría)
export const POSES = {
  neutral: { lean: 0, drop: 0, head: 0, gest: 0.6, tempo: 3.4, breath: 1, bounce: 0, rest: { "-1": { a: 0.24, f: 0.12 }, "1": { a: 0.26, f: 0.15 } } },
  feliz: { lean: -0.025, drop: 0, head: 0.05, gest: 0.9, tempo: 4.4, breath: 1.1, bounce: 1, rest: { "-1": { a: 0.36, f: 0.3 }, "1": { a: 0.4, f: 0.35 } } },
  enfadado: { lean: 0.06, drop: 0.04, head: -0.04, gest: 1.0, tempo: 6.2, breath: 1.7, bounce: 0, rest: { "-1": { a: 0.75, f: 1.7 }, "1": { a: 0.7, f: 1.7 } } }, // puños a la cintura
  sorprendido: { lean: -0.06, drop: -0.02, head: -0.05, gest: 0.5, tempo: 5, breath: 1.4, bounce: 0, rest: { "-1": { a: 0.85, f: -1.45 }, "1": { a: 0.85, f: -1.45 } } }, // manos arriba (antebrazo hacia arriba)
  cansado: { lean: 0.075, drop: 0.07, head: 0.12, gest: 0.2, tempo: 2.2, breath: 1.8, bounce: 0, rest: { "-1": { a: 0.12, f: 0.05 }, "1": { a: 0.13, f: 0.06 } } }, // hombros caídos
  chulo: { lean: -0.035, drop: 0.01, head: 0.08, gest: 0.75, tempo: 3, breath: 0.9, bounce: 0, rest: { "-1": { a: 0.7, f: 1.75 }, "1": { a: 0.3, f: 0.3 } } }, // una mano en la cadera
  triste: { lean: 0.055, drop: 0.05, head: 0.14, gest: 0.15, tempo: 2, breath: 1.2, bounce: 0, rest: { "-1": { a: 0.14, f: 0.08 }, "1": { a: 0.15, f: 0.1 } } },
};
export const poseDe = (expr) => POSES[expr] || POSES.neutral;

/**
 * Ángulos de un brazo. s = ±1 (lado). hablando 0..1 (ya suavizado), energia 0..1 (envolvente de la voz).
 * Devuelve {a, f}: ángulo del brazo respecto a la vertical (+ lo aparta del cuerpo) y flexión del codo (rad).
 */
export function brazo(pose, s, t, hablando, energia, semilla = 1) {
  const r = pose.rest[String(s)] || pose.rest["1"];
  const ph = semilla * 1.7 + (s === 1 ? 0 : 2.1);
  const g = pose.gest * hablando * (0.45 + 0.75 * clamp(energia));
  // golpes de gesto: dos senos desfasados, siempre >= 0, para que el brazo suba y vuelva a su postura
  const u = 0.5 + 0.5 * Math.sin(t * pose.tempo + ph);
  const v = 0.5 + 0.5 * Math.sin(t * pose.tempo * 0.63 + ph * 1.3);
  const lado = s === 1 ? 1 : 0.55; // el brazo cercano gesticula más que el lejano
  return { a: r.a + g * lado * 0.55 * u, f: r.f + g * lado * 0.9 * v };
}

/** Respiración y balanceo (px = en unidades u): sube/baja del torso y giro lento de cadera. */
export function balanceo(pose, t, semilla = 1) {
  const w = 1.7 + (semilla % 3) * 0.15;
  return {
    resp: Math.sin(t * w * pose.breath + semilla) * 0.5 + 0.5, // 0..1
    sway: Math.sin(t * 1.15 + semilla * 1.9) * 0.012 + Math.sin(t * 0.43 + semilla) * 0.008,
    rebote: pose.bounce ? Math.abs(Math.sin(t * 5.2 + semilla)) * pose.bounce : 0,
  };
}

/** Cadera → pie con dos huesos (IK de 2 segmentos). dir = +1/-1: hacia qué lado dobla la rodilla. */
export function rodilla(hx, hy, fx, fy, a, b, dir = 1) {
  let dx = fx - hx, dy = fy - hy;
  let d = Math.hypot(dx, dy) || 1e-6;
  const dmax = a + b - 1e-6;
  if (d > dmax) { dx *= dmax / d; dy *= dmax / d; d = dmax; }
  const x = (a * a - b * b + d * d) / (2 * d);
  const h = Math.sqrt(Math.max(0, a * a - x * x));
  const ux = dx / d, uy = dy / d;
  return { kx: hx + ux * x - uy * h * dir, ky: hy + uy * x + ux * h * dir, fx: hx + dx, fy: hy + dy };
}

/** Posición del codo y la mano (relativas al hombro) de un brazo de dos tramos. s=±1, lado hacia fuera. */
export function extremidad(s, a, f, largoA, largoB) {
  const ex = s * Math.sin(a) * largoA, ey = Math.cos(a) * largoA;
  const a2 = a - f; // el antebrazo se dobla hacia el cuerpo/arriba
  return { ex, ey, hx: ex + s * Math.sin(a2) * largoB, hy: ey + Math.cos(a2) * largoB };
}

/** Risas (30/11/2026): si ALGUNA escena trae el campo `risa`, solo ríen las que lo tienen a true; sin el campo en ninguna, todo como antes. */
export const risaSilenciada = (spec, scene) => (spec?.scenes || []).some((s) => s && Object.prototype.hasOwnProperty.call(s, "risa")) && scene?.risa !== true;

/**
 * Geometría de las piernas en el plano frontal (unidades u del personaje; hipY = altura de la cadera, negativa sobre el suelo y=0).
 * Piernas casi verticales: caderas juntas, pies un poco más abiertos que las caderas (apertura simétrica) y rodilla en el punto medio
 * con un desvío mínimo hacia fuera (nunca arqueadas). Los zapatos giran algo hacia fuera (shoeRot, rad).
 */
export function geometriaPiernas({ human = true, hipY = -36, pieY = -3 } = {}) {
  const hx = human ? 6.3 : 6.6, fx = human ? 8.6 : 8.8;
  return [-1, 1].map((s) => {
    const kx = s * (hx + (fx - hx) * 0.5 + 0.5), ky = (hipY + pieY) / 2;
    return { s, hx: s * hx, hy: hipY, kx, ky, fx: s * fx, fy: pieY, shoeRot: s * 0.16 };
  });
}

/**
 * Risas de público (04/12/2026, orden del dueño: «más risas reales y no impostadas»). Lógica pura, determinista por episodio y escena.
 * Solo hay UNA grabación de risas (library.js SFX.risas): la variedad sale de «tomas» virtuales (tramo distinto de la grabación +
 * ligera variación de velocidad/tono) y de una segunda capa desfasada, como un público de verdad en el que nadie ríe igual dos veces.
 *  - toma: nunca la misma dos veces seguidas (prev = toma de la risa anterior).
 *  - intensidad según el golpe: remate > giro > golpe (volumen, duración y nº de capas).
 *  - entrada 150-300 ms DESPUÉS de la última palabra (finVoz), con ataque suave (la risa crece, no salta).
 *  - si la voz siguiente (sigVoz) llega antes de que acabe, baja a un 15 % justo antes y se apaga del todo 0,45 s después.
 *  - siempre por debajo de la voz: remate −5 dB, giro −7,5 dB y golpe −10 dB respecto a la voz medida de esa escena.
 */
// [inicio como fracción de la grabación, velocidad]. La grabación (3,97 s) trae 0,2 s de silencio y sube hasta ~0,9 s: todas las tomas
// arrancan ya dentro de la carcajada (0,22-1,25 s) para que la risa se oiga justo cuando toca y no medio segundo tarde.
export const TOMAS_RISA = [[0.055, 1], [0.155, 0.94], [0.25, 1.06], [0.105, 0.9], [0.315, 1.1], [0.2, 1.03]];
// db = cuántos dB por DEBAJO de la voz de esa escena suena la risa (audio.js mide la voz y la risa y ajusta); g = ganancia de respaldo si no se puede medir.
export const INTENSIDAD_RISA = { remate: { db: -5, g: 0.16, largo: 2.6, capas: 2 }, giro: { db: -7.5, g: 0.12, largo: 1.9, capas: 2 }, golpe: { db: -10, g: 0.09, largo: 1.3, capas: 1 } };
export function semillaRisa(txt) { let h = 2166136261; for (const ch of String(txt)) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); } return (h >>> 0) / 4294967296; }
export function planRisa({ semilla = "", tipo = "golpe", finVoz = 0, sigVoz = Infinity, durBuf = 4, prev = -1, total = Infinity } = {}) {
  const r = (k) => semillaRisa(semilla + "|" + k);
  const I = INTENSIDAD_RISA[tipo] || INTENSIDAD_RISA.golpe;
  let toma = Math.floor(r("toma") * TOMAS_RISA.length) % TOMAS_RISA.length;
  if (toma === prev) toma = (toma + 1 + Math.floor(r("otra") * (TOMAS_RISA.length - 1))) % TOMAS_RISA.length;
  const at = finVoz + 0.15 + r("entrada") * 0.15;                                  // 150-300 ms tras la última palabra
  const g = I.g * (0.9 + r("vol") * 0.2);
  const capas = [];
  for (let k = 0; k < I.capas; k++) {
    const [f, v] = TOMAS_RISA[(toma + k * 2) % TOMAS_RISA.length];
    const rate = v * (0.985 + r("rate" + k) * 0.03);
    const offset = Math.max(0, Math.min(f * durBuf, durBuf - 0.6));
    capas.push({ offset, rate, g: k ? g * 0.5 : g, retraso: k ? 0.05 + r("ret" + k) * 0.07 : 0, pan: k ? (r("pan" + k) < 0.5 ? -0.35 : 0.35) : (r("pan0") - 0.5) * 0.3 });
  }
  const disponible = Math.max(0.5, (durBuf - capas[0].offset) / capas[0].rate);
  const fin = Math.min(at + Math.min(I.largo, disponible), total);
  const ataque = tipo === "remate" ? 0.05 : 0.11;
  // envolvente [tiempo absoluto, nivel 0..1]; la cola siempre funde a 0
  const env = [[at, 0], [at + ataque, 1]];
  if (sigVoz > at && sigVoz < fin) {                                               // ducking: la voz siguiente manda
    const bajada = Math.max(at + ataque, sigVoz - 0.12);
    env.push([bajada, 1], [Math.max(bajada + 0.02, sigVoz - 0.01), 0.15], [Math.min(fin, sigVoz + 0.45), 0]);
  } else {
    const cola = Math.min(0.7, (fin - at) * 0.45);
    env.push([Math.max(at + ataque, fin - cola), 1], [fin, 0]);
  }
  return { toma, at, fin: env[env.length - 1][0], g, db: I.db + (r("vol") - 0.5) * 1.5, capas, env };
}

/**
 * Reacciones exageradas en los golpes (04/12/2026, orden del dueño: «dibujos más graciosos»). ADITIVO: solo transforma y añade
 * marcas encima del personaje ya dibujado; sin los campos del guion (emo, golpe, risa) devuelve la reacción nula y todo sale como antes.
 *  - quien GRITA o se enfada: «squash» de anticipación + estirón al arrancar la frase, temblor breve y vena de enfado.
 *  - SORPRESA (o quien escucha un grito): saltito y rayas de susto sobre la cabeza.
 *  - quien susurra/ruega/miente, o escucha el remate: gota de sudor que resbala por la sien.
 *  - tras el golpe con risa (tRisa = cuando entra la risa): mirada a cámara de todos (cam 0..1) y gota en quien escucha.
 * Devuelve { sx, sy, dx, dy, cam, gota, ira, susto } (dx/dy en fracción de la altura del personaje; gota/ira/susto 0..1).
 */
const EMO_GRITO = new Set(["grita", "enfado", "enfadado", "indignada", "indignado", "bronca"]);
const EMO_SUSTO = new Set(["sorpresa", "susto", "asustado", "asustada", "panico", "pánico"]);
const EMO_SUDOR = new Set(["susurra", "ruega", "nervioso", "nerviosa", "miente", "excusa", "duda", "verguenza", "vergüenza"]);
export const REACCION_NULA = Object.freeze({ sx: 1, sy: 1, dx: 0, dy: 0, cam: 0, gota: 0, ira: 0, susto: 0 });
export function reaccion({ emo = "", golpe = "", risa = false, expr = "neutral", habla = false, hayHablante = false, lt = 0, t = 0, tRisa = null, vozIni = 0.25, seed = 1 } = {}) {
  const c01 = (x) => Math.min(1, Math.max(0, x));
  const r = { ...REACCION_NULA };
  const k = lt - vozIni;                                     // segundos desde que arranca la frase
  const grito = EMO_GRITO.has(emo), sustoEmo = EMO_SUSTO.has(emo), sudor = EMO_SUDOR.has(emo);
  if (habla && grito && k > 0) {
    if (k < 0.42) { const w = k / 0.42; const o = Math.sin(2 * Math.PI * w) * (1 - 0.45 * w); r.sy = 1 - 0.085 * o; r.sx = 1 + 0.06 * o; }
    if (k < 0.9) r.dx = Math.sin(t * 46 + seed) * 0.0045 * (1 - k / 0.9);
    r.ira = c01(k / 0.12) * c01((2.2 - k) / 0.4);
  }
  const seAsusta = (habla && sustoEmo) || (!habla && hayHablante && (grito || (expr === "sorprendido" && golpe !== "remate")));
  if (seAsusta) {
    const j = lt - (habla ? vozIni : vozIni + 0.18);         // quien escucha reacciona con un pelín de retraso
    if (j > 0 && j < 0.36) r.dy = -0.035 * Math.sin(Math.PI * j / 0.36);
    r.susto = c01(j / 0.08) * c01((1.1 - j) / 0.3);
  }
  if (habla && sudor && k > 0.2) r.gota = c01((k - 0.2) / 2.2) || 0.01;
  if (tRisa != null && lt > tRisa) {
    r.cam = c01((lt - tRisa - 0.1) / 0.18);                  // mirada a cámara tras el golpe
    if (!habla && hayHablante) r.gota = Math.max(r.gota, c01((lt - tRisa) / 1.6) || 0.01);
  }
  if (!habla && hayHablante && golpe === "remate" && k > 0.6) r.gota = Math.max(r.gota, c01((k - 0.6) / 2.4) || 0.01);
  return r;
}
