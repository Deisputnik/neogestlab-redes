// Motor de render de Neogest Studio: dibuja cualquier instante del vídeo en un canvas.
import { isSet3d, precargarDecorado3d, esNoche3d, falloDecorado3d } from "./decorados3d.js";
import { FONT, LOGO_URL, PALETTE, RADIO, PISTA } from "./brand";
import { formaBoca, formaDeApertura, risaSilenciada, reaccion } from "./animacion.js";
import { drawCharacter, drawSet, drawForeground, drawNombreTag, drawReaccion, drawCabra, ADORNOS_CABRA, dibujoPro } from "./characters";
import { planoEn, presentes, ENCUADRES, CIMA_PERSONAJE } from "./planos.js";
import { tieneDecoradoLinea, dibujarDecoradoLinea } from "./sets3.js";
import { voiceEnvelope } from "./audio";
import { drawAtrezo } from "./atrezo.js";

export const FORMATS = { "9:16": [1080, 1920], "16:9": [1920, 1080], "1:1": [1080, 1080] };
export const TRANSITION = 0.5;

// ---------- tiempos ----------
export function sceneDuration(s) {
  const v = s.voice?.url && s.voice?.duration ? (s.voice.offset ?? 0.25) + s.voice.duration + (s.voice.tail ?? 0.35) : 0;
  return Math.max(Number(s.duration) || 3, v);
}
export function timeline(spec) {
  let t = 0;
  return (spec.scenes || []).map((scene, i) => {
    const dur = sceneDuration(scene);
    const o = { scene, index: i, start: t, dur };
    t += dur;
    return o;
  });
}
export function totalDuration(spec) {
  const tl = timeline(spec);
  return tl.length ? tl[tl.length - 1].start + tl[tl.length - 1].dur : 0;
}

// ---------- easing ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const easeOut = (x) => 1 - Math.pow(1 - clamp(x), 3);
const easeInOut = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const backOut = (x) => {
  x = clamp(x);
  const c1 = 1.70158, c3 = c1 + 1;
  return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
};

// ---------- caché de medios ----------
export class MediaCache {
  constructor() {
    this.map = new Map();
    this.env = new Map();
  }
  load(url, kind) {
    if (!url) return Promise.resolve(null);
    if (this.map.has(url)) return this.map.get(url).promise;
    const entry = { el: null, promise: null };
    entry.promise = new Promise((resolve) => {
      if (kind === "video") {
        const v = document.createElement("video");
        v.crossOrigin = "anonymous";
        v.muted = true;
        v.playsInline = true;
        v.preload = "auto";
        v.loop = true;
        v.onloadeddata = () => resolve((entry.el = v));
        v.onerror = () => resolve(null);
        v.src = url;
        v.load();
      } else {
        const img = new Image();
        img.crossOrigin = "anonymous";
        img.onload = () => resolve((entry.el = img));
        img.onerror = () => resolve(null);
        img.src = url;
      }
    });
    this.map.set(url, entry);
    return entry.promise;
  }
  get(url) {
    return this.map.get(url)?.el || null;
  }
}

// ---------- utilidades de dibujo ----------
function roundRect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}
function drawCover(ctx, el, x, y, w, h, scale = 1, panX = 0, panY = 0) {
  const iw = el.videoWidth || el.naturalWidth || el.width;
  const ih = el.videoHeight || el.naturalHeight || el.height;
  if (!iw || !ih) return;
  const s = Math.max(w / iw, h / ih) * scale;
  const dw = iw * s, dh = ih * s;
  const dx = x + (w - dw) / 2 + panX * (dw - w) / 2;
  const dy = y + (h - dh) / 2 + panY * (dh - h) / 2;
  ctx.drawImage(el, dx, dy, dw, dh);
}

// Cámara sobre una grabación: keyframes [{t, x, y, zoom}] (x,y 0..1 del vídeo) con transiciones suaves.
function camAt(cam, lt) {
  if (!cam?.length) return null;
  const k = [...cam].sort((a, b) => a.t - b.t);
  if (lt <= k[0].t) return k[0];
  for (let i = 0; i < k.length - 1; i++) {
    const a = k[i], b = k[i + 1];
    if (lt >= a.t && lt <= b.t) {
      const tr = Math.min(b.t - a.t, b.move ?? 0.7);
      const p = easeInOut(clamp((lt - (b.t - tr)) / tr));
      return { x: a.x + (b.x - a.x) * p, y: a.y + (b.y - a.y) * p, zoom: a.zoom + (b.zoom - a.zoom) * p };
    }
  }
  return k[k.length - 1];
}
// Dibuja el medio centrado en un punto (fx, fy) con zoom, sin salirse del marco. Devuelve la transformación.
function drawFocus(ctx, el, x, y, w, h, fx, fy, zoom) {
  const iw = el.videoWidth || el.naturalWidth || el.width;
  const ih = el.videoHeight || el.naturalHeight || el.height;
  if (!iw || !ih) return null;
  const s = Math.max(w / iw, h / ih) * Math.max(1, zoom);
  const dw = iw * s, dh = ih * s;
  let dx = x + w / 2 - fx * dw, dy = y + h / 2 - fy * dh;
  dx = Math.min(x, Math.max(x + w - dw, dx));
  dy = Math.min(y, Math.max(y + h - dh, dy));
  ctx.drawImage(el, dx, dy, dw, dh);
  return { dx, dy, dw, dh };
}
// Onda de clic y puntero sobre la grabación.
function drawClicks(ctx, clicks, lt, tf, size) {
  if (!clicks?.length || !tf) return;
  for (const c of clicks) {
    const dt = lt - c.t;
    if (dt < -0.35 || dt > 0.8) continue;
    const px = tf.dx + c.x * tf.dw, py = tf.dy + c.y * tf.dh;
    ctx.save();
    if (dt >= 0) {
      const p = clamp(dt / 0.6);
      ctx.beginPath();
      ctx.arc(px, py, size * (0.3 + 1.4 * easeOut(p)), 0, Math.PI * 2);
      ctx.lineWidth = size * 0.18 * (1 - p);
      ctx.strokeStyle = `rgba(18,184,200,${0.9 * (1 - p)})`;
      ctx.stroke();
    }
    // puntero
    const a = clamp(1 - Math.abs(dt) / 0.8);
    ctx.globalAlpha = a;
    ctx.beginPath();
    ctx.arc(px, py, size * (dt >= 0 && dt < 0.15 ? 0.32 : 0.4), 0, Math.PI * 2);
    ctx.fillStyle = "rgba(255,255,255,0.92)";
    ctx.fill();
    ctx.lineWidth = size * 0.08;
    ctx.strokeStyle = PALETTE.magenta;
    ctx.stroke();
    ctx.restore();
  }
}

// Placa plana de la norma «oscuro pero propio»: marino, radio 6 px (en vídeo ×3), sin sombra; con filo de pista y nodo en la esquina.
function drawPlate(ctx, x, y, w, h, S, { filo = true } = {}) {
  ctx.save();
  roundRect(ctx, x, y, w, h, RADIO * S);
  ctx.fillStyle = PALETTE.azul;
  ctx.fill();
  if (filo) {
    ctx.strokeStyle = PALETTE.azulClaro;
    ctx.lineWidth = PISTA * S;
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(x, y, PISTA * 3 * S, 0, Math.PI * 2);
    ctx.fillStyle = PALETTE.azulClaro;
    ctx.fill();
  }
  ctx.restore();
}

// Fondo de marca: azul noche liso y pistas finas con nodos, como la «N» de circuitos.
function drawCircuit(ctx, W, H) {
  const S = Math.min(W, H) / 1080;
  ctx.save();
  ctx.fillStyle = PALETTE.fondo;
  ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = ctx.strokeStyle = PALETTE.azul;
  ctx.lineWidth = PISTA * S;
  for (const [x0, x1, y] of [[0, 0.22, 0.09], [1, 0.79, 0.17], [0, 0.34, 0.86], [1, 0.64, 0.92]]) {
    ctx.beginPath(); ctx.moveTo(x0 * W, y * H); ctx.lineTo(x1 * W, y * H); ctx.stroke();
    ctx.beginPath(); ctx.arc(x1 * W, y * H, PISTA * 3 * S, 0, Math.PI * 2); ctx.fill();
  }
  ctx.restore();
}

// Texto con *palabras resaltadas* en turquesa.
function tokenize(text) {
  const out = [];
  String(text || "").split(/\n/).forEach((line, li) => {
    if (li > 0) out.push({ br: true });
    let hl = false;
    line.split(/(\*)/).forEach((part) => {
      if (part === "*") { hl = !hl; return; }
      part.split(/\s+/).filter(Boolean).forEach((w) => {
        // la puntuación suelta se pega a la palabra anterior («mano…», no «mano …»)
        const prev = out[out.length - 1];
        if (/^[.,;:!?…»)"]+$/.test(w) && prev && !prev.br) prev.w += w;
        else out.push({ w, hl });
      });
    });
  });
  return out;
}
function layoutWords(ctx, tokens, maxW) {
  const lines = [[]];
  let lw = 0;
  const space = ctx.measureText(" ").width;
  for (const t of tokens) {
    if (t.br) { lines.push([]); lw = 0; continue; }
    const w = ctx.measureText(t.w).width;
    const cur = lines[lines.length - 1];
    if (cur.length && lw + space + w > maxW) { lines.push([]); lw = 0; }
    const line = lines[lines.length - 1];
    line.push({ ...t, width: w });
    lw += (line.length > 1 ? space : 0) + w;
  }
  return { lines: lines.filter((l) => l.length), space };
}

export const TEXT_STYLES = {
  title: { weight: 800, size: 0.088, color: "#ffffff", lh: 1.12 },
  subtitle: { weight: 600, size: 0.052, color: "#ffffff", lh: 1.25 },
  badge: { weight: 700, size: 0.04, color: "#ffffff", lh: 1.2 },
  caption: { weight: 500, size: 0.036, color: "#ffffff", lh: 1.3 },
  number: { weight: 800, size: 0.2, color: "#ffffff", lh: 1, accent: true },
  hook: { weight: 800, size: 0.072, color: "#ffffff", lh: 1.15 },
};

function drawTextBlock(ctx, item, lt, sceneDur, W, H, marca) {
  const st = TEXT_STYLES[item.style] || TEXT_STYLES.title;
  const start = Number(item.start ?? 0);
  const end = item.end != null && item.end !== "" ? Number(item.end) : sceneDur;
  if (lt < start || lt > end) return;
  const local = lt - start;
  const inDur = 0.45;
  const pIn = clamp(local / inDur + (item.inmediato ? 0.5 : 0)); // inmediato (04/12/2026): el título del gancho ya se lee en el fotograma 0
  const pOut = clamp((end - lt) / 0.25);
  const base = Math.min(W, H);
  const size = Math.round(base * st.size * (item.scale || 1) * (W > H ? 0.9 : 1));
  ctx.save();
  ctx.font = `${st.weight} ${size}px ${FONT}, sans-serif`;
  ctx.textBaseline = "alphabetic";
  const maxW = W * (item.maxWidth || 0.86);
  const { lines, space } = layoutWords(ctx, tokenize(item.text), maxW);
  const lineH = size * st.lh;
  const blockH = lines.length * lineH;
  let cy = H * (item.y ?? 0.5);
  const align = item.align || "center";
  const anim = item.anim || "pop";

  // placa plana detrás de todo rótulo (un emoji suelto va sin placa)
  const widest = Math.max(0, ...lines.map((l) => l.reduce((a, w) => a + w.width, 0) + space * (l.length - 1)));
  const padX = size * 0.6, padY = size * 0.35;
  const bw = widest + padX * 2, bh = blockH + padY * 2 - size * (st.lh - 1);
  const bx = align === "center" ? W / 2 - bw / 2 : W * 0.07 - padX;
  const conPlaca = lines.length > 0 && !/^[\p{Extended_Pictographic}\uFE0F\u200D\s]+$/u.test(String(item.text || ""));
  // la placa no pisa el logotipo de la esquina: si coinciden, baja hasta quedar debajo
  if (conPlaca && marca) {
    const hueco = base * 0.015;
    const chocaX = marca.izquierda ? bx < marca.x + marca.w + hueco : bx + bw > marca.x - hueco;
    if (chocaX && cy - bh / 2 < marca.y + marca.h + hueco) cy = marca.y + marca.h + hueco + bh / 2;
  }
  let y0 = cy - blockH / 2 + size * 0.85;

  let alpha = pOut, dy = 0, sc = 1;
  if (anim === "fade") alpha *= easeOut(pIn);
  if (anim === "slide-up") { alpha *= easeOut(pIn); dy = (1 - easeOut(pIn)) * size * 1.2; }
  if (anim === "pop") { alpha *= clamp(pIn * 2); sc = 0.6 + 0.4 * backOut(pIn); }
  if (anim === "zoom") { alpha *= easeOut(pIn); sc = 1.35 - 0.35 * easeOut(pIn); }
  ctx.globalAlpha = clamp(alpha) * (item.opacity ?? 1);
  ctx.translate(W / 2, cy + dy);
  ctx.scale(sc, sc);
  ctx.translate(-W / 2, -cy);

  const allWords = lines.flat().length;
  const typeChars = anim === "typewriter" ? Math.floor(local * 28) : Infinity;
  const wordsShown = anim === "words" ? Math.floor(local / 0.18) + 1 : Infinity;

  if (conPlaca) drawPlate(ctx, bx, cy - bh / 2, bw, bh, Math.min(W, H) / 1080);

  let count = 0, chars = 0;
  for (const line of lines) {
    const lw = line.reduce((a, w) => a + w.width, 0) + space * (line.length - 1);
    let x = align === "center" ? W / 2 - lw / 2 : W * 0.07;
    for (const word of line) {
      count++;
      if (count > wordsShown) break;
      let txt = word.w;
      if (typeChars !== Infinity) {
        if (chars >= typeChars) break;
        txt = word.w.slice(0, Math.max(0, typeChars - chars));
        chars += word.w.length + 1;
      }
      ctx.save();
      if (anim === "words") {
        const wp = clamp((local - (count - 1) * 0.18) / 0.25);
        ctx.globalAlpha *= wp;
        ctx.translate(0, (1 - easeOut(wp)) * size * 0.4);
      }
      ctx.fillStyle = word.hl || st.accent ? PALETTE.azulClaro : item.color || st.color;
      ctx.fillText(txt, x, y0);
      ctx.restore();
      x += word.width + space;
    }
    y0 += lineH;
    if (count >= allWords) continue;
  }
  ctx.restore();
}

// Subtítulos palabra a palabra (estilo reel), sincronizados con la voz.
function drawSubtitles(ctx, scene, lt, W, H, cfg) {
  const words = scene.voice?.words;
  if (!words?.length || cfg?.enabled === false || scene.voice?.subtitles === false) return;
  const t = lt - (scene.voice.offset ?? 0.25);
  if (t < 0) return;
  const groupSize = cfg?.words || 3;
  let idx = words.findIndex((w) => t >= w.s && t < w.e + 0.15);
  if (idx < 0) {
    const last = words.length - 1;
    if (t > words[last].e && t < words[last].e + 0.4) idx = last; else return;
  }
  const g0 = Math.floor(idx / groupSize) * groupSize;
  const group = words.slice(g0, g0 + groupSize);
  const base = Math.min(W, H);
  const style = CAPTION_STYLES[cfg?.style] || CAPTION_STYLES.karaoke;
  const size = Math.round(base * (cfg?.size || 0.075) * (style.sizeMul || 1));
  ctx.save();
  ctx.font = `${style.weight || 800} ${size}px ${FONT}, sans-serif`;
  const upper = (cfg?.uppercase ?? style.upper) !== false;
  const items = group.map((w) => ({ ...w, txt: upper ? w.w.toUpperCase() : w.w }));
  // hueco entre palabras: espacio + margen para que la palabra activa al crecer no pise a sus vecinas
  const space = ctx.measureText(" ").width + size * 0.22 + size * (style.popScale ?? 0.12) * 2.4;
  const groupIn = clamp((t - group[0].s) / 0.15);
  const widths = items.map((w) => ctx.measureText(w.txt).width);
  // si no cabe, partir en dos líneas
  const total = widths.reduce((a, b) => a + b, 0) + space * (items.length - 1);
  const lines = total > W * 0.88 && items.length > 1
    ? [items.slice(0, Math.ceil(items.length / 2)), items.slice(Math.ceil(items.length / 2))]
    : [items];
  const framed = scene.background?.frame && (scene.background.type === "image" || scene.background.type === "video");
  const stage = scene.background?.type === "set";
  const cy = H * (cfg?.y || (stage ? (H > W ? (scene.cuerpo !== false ? CUERPO_SUBS_Y : 0.875) : 0.9) : framed ? (H > W ? 0.84 : 0.9) : (H > W ? 0.7 : 0.82)));
  const active1 = style.active;
  ctx.globalAlpha = style.groupPop ? groupIn : 1;
  lines.forEach((line, li) => {
    const lw = line.reduce((a, w) => a + ctx.measureText(w.txt).width, 0) + space * (line.length - 1);
    let x = W / 2 - lw / 2;
    const y = cy + (li - (lines.length - 1) / 2) * size * 1.18;
    // placa plana detrás de todo el grupo
    if (li === 0) {
      const bw = Math.max(...lines.map((l) => l.reduce((a, w) => a + ctx.measureText(w.txt).width, 0) + space * (l.length - 1))) + size * 1.2;
      const bh = lines.length * size * 1.18 + size * 0.4;
      drawPlate(ctx, W / 2 - bw / 2, cy - bh / 2 - size * 0.32, bw, bh, base / 1080, { filo: false });
    }
    for (const w of line) {
      const ww = ctx.measureText(w.txt).width;
      const active = t >= w.s && t < w.e + 0.05;
      const past = t >= w.e + 0.05;
      const pop = active ? backOut(clamp((t - w.s) / 0.12)) : 1;
      ctx.save();
      ctx.translate(x + ww / 2, y);
      const s = active ? 1 + (style.popScale ?? 0.12) * pop : 1;
      ctx.scale(s, s);
      if (active && style.wordBox) {
        roundRect(ctx, -ww / 2 - size * 0.18, -size * 0.86, ww + size * 0.36, size * 1.12, RADIO * (base / 1080));
        ctx.fillStyle = active1;
        ctx.fill();
      }
      const hidden = style.reveal && !active && !past;
      ctx.globalAlpha *= hidden ? 0.35 : 1;
      ctx.fillStyle = active ? (style.wordBox ? PALETTE.fondo : active1) : "#ffffff";
      ctx.fillText(w.txt, -ww / 2, 0);
      ctx.restore();
      x += ww + space;
    }
  });
  ctx.restore();
}

// Estilos de subtítulos (inspirados en los más usados en reels: karaoke, caja, neón, revelado, limpio)
// Todos comparten placa marino, texto blanco y palabra activa en turquesa (norma «oscuro pero propio»); cambia el ritmo de cada uno.
export const CAPTION_STYLES = {
  karaoke: { label: "Karaoke (palabra activa en color)", active: PALETTE.azulClaro, upper: true },
  caja: { label: "Caja de color en la palabra", active: PALETTE.azulClaro, wordBox: true, upper: true, popScale: 0.08 },
  neon: { label: "Palabra activa en turquesa", active: PALETTE.azulClaro, upper: true },
  revelado: { label: "Revelado progresivo", active: PALETTE.azulClaro, reveal: true, upper: true },
  limpio: { label: "Limpio con fondo", active: PALETTE.azulClaro, weight: 700, upper: false, sizeMul: 0.8, popScale: 0.04 },
  amarillo: { label: "Viral (palabra activa grande)", active: PALETTE.azulClaro, upper: true, popScale: 0.18, groupPop: true },
};

function drawBackground(ctx, scene, lt, dur, W, H, cache, absT) {
  const bg = scene.background || { type: "gradient" };
  const p = clamp(lt / Math.max(dur, 0.01));
  ctx.save();
  if (bg.type === "color") {
    ctx.fillStyle = bg.color || PALETTE.fondo;
    ctx.fillRect(0, 0, W, H);
  } else {
    drawCircuit(ctx, W, H);
  }

  const el = (bg.type === "image" || bg.type === "video") ? cache.get(bg.url) : null;
  if (el) {
    const motion = bg.motion || "kenburns-in";
    let scale = 1, panX = 0, panY = 0;
    const e = easeInOut(p);
    if (motion === "kenburns-in") scale = 1 + 0.14 * e;
    if (motion === "kenburns-out") scale = 1.14 - 0.14 * e;
    if (motion === "pan-left") { scale = 1.15; panX = 1 - 2 * e; }
    if (motion === "pan-right") { scale = 1.15; panX = -1 + 2 * e; }
    if (motion === "pan-up") { scale = 1.15; panY = 1 - 2 * e; }
    // zoom de impacto automático en cada grupo de subtítulos (estilo Captions/CapCut)
    if (bg.punch !== false && scene.voice?.words?.length && !bg.frame) {
      const vt = lt - (scene.voice.offset ?? 0.25);
      const gs = 3;
      const gi = scene.voice.words.findIndex((w) => vt >= w.s && vt < w.e + 0.15);
      if (gi >= 0 && Math.floor(gi / gs) % 2 === 1) {
        const gStart = scene.voice.words[Math.floor(gi / gs) * gs].s;
        scale *= 1 + 0.06 * backOut(clamp((vt - gStart) / 0.25));
      }
    }
    const cam = camAt(bg.camera, lt + (bg.trimStart || 0));
    if (bg.frame === "phone" || bg.frame === "laptop") {
      drawDevice(ctx, el, bg.frame, lt, W, H, bg);
    } else if (cam) {
      const tf = drawFocus(ctx, el, 0, 0, W, H, cam.x, cam.y, cam.zoom);
      drawClicks(ctx, bg.clicks, lt + (bg.trimStart || 0), tf, Math.min(W, H) * 0.045);
    } else {
      drawCover(ctx, el, 0, 0, W, H, scale, panX, panY);
      const dim = bg.dim ?? 0.25;
      if (dim > 0) {
        ctx.fillStyle = `rgba(0,0,0,${dim})`;
        ctx.fillRect(0, 0, W, H);
      }
    }
  }
  ctx.restore();
}

function drawDevice(ctx, el, frame, lt, W, H, bg) {
  const float = Math.sin(lt * 1.6) * Math.min(W, H) * 0.008;
  const enter = backOut(clamp(lt / 0.6));
  ctx.save();
  if (frame === "phone") {
    const h = H * (W > H ? 0.86 : 0.6) * (bg.deviceScale || 1);
    const w = h * 0.485;
    const x = W / 2 - w / 2;
    const y = H * (bg.deviceY ?? (W > H ? 0.5 : 0.47)) - h / 2 + float + (1 - enter) * H * 0.3;
    const r = w * 0.13;
    roundRect(ctx, x - w * 0.035, y - w * 0.035, w * 1.07, h + w * 0.07, r * 1.15);
    ctx.fillStyle = PALETTE.azul;
    ctx.fill();
    ctx.lineWidth = w * 0.012;
    ctx.strokeStyle = PALETTE.azulClaro;
    ctx.stroke();
    ctx.save();
    roundRect(ctx, x, y, w, h, r);
    ctx.clip();
    ctx.fillStyle = "#000";
    ctx.fillRect(x, y, w, h);
    const cam = camAt(bg.camera, lt + (bg.trimStart || 0));
    if (cam) { const tf = drawFocus(ctx, el, x, y, w, h, cam.x, cam.y, cam.zoom); drawClicks(ctx, bg.clicks, lt + (bg.trimStart || 0), tf, w * 0.07); }
    else drawCover(ctx, el, x, y, w, h, 1, 0, bg.scrollY ? -1 + 2 * easeInOut(clamp(lt / 5)) : 0);
    ctx.restore();
    // isla (bg.island: false la quita: en tomas de app tapaba la cabecera o el aviso superior de la app)
    if (bg.island !== false) {
      roundRect(ctx, x + w * 0.36, y + w * 0.035, w * 0.28, w * 0.075, w * 0.04);
      ctx.fillStyle = "#000";
      ctx.fill();
    }
  } else {
    const w = W * (W > H ? 0.7 : 0.9) * (bg.deviceScale || 1);
    const h = w * 0.625;
    const x = W / 2 - w / 2;
    const y = H * (bg.deviceY ?? 0.47) - h / 2 + float + (1 - enter) * H * 0.3;
    roundRect(ctx, x - w * 0.02, y - w * 0.02, w * 1.04, h + w * 0.04, w * 0.025);
    ctx.fillStyle = PALETTE.azul;
    ctx.fill();
    ctx.save();
    roundRect(ctx, x, y, w, h, w * 0.012);
    ctx.clip();
    drawCover(ctx, el, x, y, w, h, 1, 0, bg.scrollY ? -1 + 2 * easeInOut(clamp(lt / 5)) : 0);
    ctx.restore();
    roundRect(ctx, x - w * 0.08, y + h + w * 0.02, w * 1.16, w * 0.03, w * 0.012);
    ctx.fillStyle = PALETTE.azul;
    ctx.fill();
  }
  ctx.restore();
}

function drawOutro(ctx, scene, lt, W, H, cache) {
  const logo = cache.get(LOGO_URL);
  const p = easeOut(clamp(lt / 0.8));
  ctx.save();
  if (logo) {
    // el logo oficial se presenta en placa plana, sin halo (no se redibuja)
    const lw = Math.min(W * 0.78, H * 0.9 * (1100 / 600) * 0.45);
    const lh = lw * (600 / 1100);
    const s = 0.85 + 0.15 * backOut(clamp(lt / 0.7));
    ctx.globalAlpha = p;
    ctx.translate(W / 2, H * 0.42);
    ctx.scale(s, s);
    roundRect(ctx, -lw / 2, -lh / 2, lw, lh, RADIO * (Math.min(W, H) / 1080));
    ctx.clip();
    ctx.drawImage(logo, -lw / 2, -lh / 2, lw, lh);
  }
  ctx.restore();
}

// Intro corporativa (1,2-1,6 s): logo en placa plana y firma.
function drawIntro(ctx, lt, dur, W, H, cache) {
  ctx.save();
  drawCircuit(ctx, W, H);
  const p = clamp(lt / dur);
  const logo = cache.get(LOGO_URL);
  if (logo) {
    const lw = Math.min(W * 0.7, H * 0.7 * 1.83 * 0.5);
    const lh = lw * (600 / 1100);
    const s = 0.7 + 0.3 * backOut(clamp(lt / 0.5));
    ctx.save();
    ctx.globalAlpha = clamp(lt / 0.25) * (p > 0.85 ? 1 - (p - 0.85) / 0.15 : 1);
    ctx.translate(W / 2, H / 2);
    ctx.scale(s, s);
    roundRect(ctx, -lw / 2, -lh / 2, lw, lh, RADIO * (Math.min(W, H) / 1080));
    ctx.clip();
    ctx.drawImage(logo, -lw / 2, -lh / 2, lw, lh);
    ctx.restore();
  }
  ctx.restore();
}

// Elementos gráficos animados sobre la escena: flechas, círculos, emojis, check/cruz.
function drawOverlays(ctx, list, lt, W, H) {
  if (!list?.length) return;
  const base = Math.min(W, H);
  for (const o of list) {
    const start = Number(o.start ?? 0.3);
    const end = o.end != null ? Number(o.end) : Infinity;
    if (lt < start || lt > end) continue;
    const p = clamp((lt - start) / (o.dur || 0.45));
    const out = end === Infinity ? 1 : clamp((end - lt) / 0.2);
    const x = (o.x ?? 0.5) * W, y = (o.y ?? 0.5) * H;
    const color = o.color || PALETTE.azulClaro;
    ctx.save();
    ctx.globalAlpha = out;
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    if (o.type === "circle") {
      const rx = (o.w ?? 0.3) * W / 2, ry = (o.h ?? 0.08) * H / 2;
      ctx.strokeStyle = color;
      ctx.lineWidth = base * 0.012;
      ctx.beginPath();
      // trazo de rotulador: algo más de una vuelta, dibujado progresivamente
      const a0 = -Math.PI * 0.6, a1 = a0 + Math.PI * 2.15 * easeOut(p);
      for (let a = a0; a <= a1; a += 0.04) {
        const wob = 1 + 0.04 * Math.sin(a * 3);
        const px = x + Math.cos(a) * rx * wob, py = y + Math.sin(a) * ry * wob;
        if (a === a0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.stroke();
    } else if (o.type === "arrow") {
      const tx = (o.to?.x ?? 0.5) * W, ty = (o.to?.y ?? 0.6) * H;
      const e = easeOut(p);
      const cx = x + (tx - x) * e, cy = y + (ty - y) * e;
      // curva suave
      const mx = (x + tx) / 2 + (ty - y) * 0.2, my = (y + ty) / 2 - (tx - x) * 0.2;
      ctx.strokeStyle = color;
      ctx.lineWidth = base * 0.014;
      ctx.beginPath();
      ctx.moveTo(x, y);
      ctx.quadraticCurveTo(x + (mx - x) * e, y + (my - y) * e, cx, cy);
      ctx.stroke();
      if (p > 0.6) {
        const ang = Math.atan2(cy - (y + (my - y) * e), cx - (x + (mx - x) * e));
        const L = base * 0.045;
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.lineTo(cx - L * Math.cos(ang - 0.5), cy - L * Math.sin(ang - 0.5));
        ctx.moveTo(cx, cy);
        ctx.lineTo(cx - L * Math.cos(ang + 0.5), cy - L * Math.sin(ang + 0.5));
        ctx.stroke();
      }
    } else {
      // emoji / check / cross / texto corto con rebote
      const glyph = o.type === "check" ? "✅" : o.type === "cross" ? "❌" : (o.text || "🔥");
      const size = base * (o.size ?? 0.12);
      const s = backOut(p);
      const wob = Math.sin((lt - start) * 6) * 0.06 * (1 - clamp((lt - start) / 1.5));
      ctx.translate(x, y);
      ctx.rotate(wob);
      ctx.scale(s, s);
      ctx.font = `${size}px "Noto Color Emoji", "Apple Color Emoji", "Segoe UI Emoji", ${FONT}, sans-serif`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(glyph, 0, 0);
    }
    ctx.restore();
  }
}

// Emoji automático sobre los subtítulos según palabras clave.
const EMOJI_WORDS = [[/dinero|euros?|pago|pagar|cobr|precio|barato/i, "💸"], [/\bhoras?\b|tiempo|reloj|momentito|minutos?\b/i, "⏰"], [/factura|papel|trámite|documento/i, "🧾"], [/jefe|reunión|empresa/i, "👔"], [/trabaj|tarea|curro/i, "💼"], [/gratis|regalo/i, "🎁"], [/rápid|segundos|al instante/i, "⚡"], [/error|fallo|\bmal\b/i, "❌"], [/perfecto|hecho|listo|hechas/i, "✅"], [/idea|truco/i, "💡"], [/móvil|\bapps?\b|aplicación/i, "📱"], [/inspección|ley|multa/i, "🚨"], [/\bias?\b|inteligencia|robot/i, "🤖"], [/risa|jaja|broma/i, "😂"]];
function drawCaptionEmoji(ctx, scene, lt, W, H, cfg) {
  if (!cfg?.emojis) return;
  const words = scene.voice?.words;
  if (!words?.length) return;
  const t = lt - (scene.voice.offset ?? 0.25);
  const idx = words.findIndex((w) => t >= w.s && t < w.e + 0.15);
  if (idx < 0) return;
  const gs = cfg.words || 3;
  const g0 = Math.floor(idx / gs) * gs;
  const group = words.slice(g0, g0 + gs);
  let emoji = null;
  for (const w of group) { const m = EMOJI_WORDS.find(([re]) => re.test(w.w)); if (m) { emoji = m[1]; break; } }
  if (!emoji) return;
  const stage = scene.background?.type === "set";
  const cy = H * (cfg.y || (stage ? (H > W ? (scene.cuerpo !== false ? CUERPO_SUBS_Y : 0.875) : 0.9) : H > W ? 0.7 : 0.82)) - Math.min(W, H) * 0.13;
  const p = backOut(clamp((t - group[0].s) / 0.25));
  ctx.save();
  ctx.translate(W / 2, cy);
  ctx.scale(p, p);
  ctx.font = `${Math.min(W, H) * 0.1}px "Noto Color Emoji", "Apple Color Emoji", "Segoe UI Emoji", sans-serif`;
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(emoji, 0, 0);
  ctx.restore();
}

// Caja del logotipo de esquina (la usan el propio logotipo y los rótulos para no pisarlo).
function cajaMarca(W, H, cfg) {
  if (!cfg || cfg.watermark === false) return null;
  const w = Math.min(W, H) * 0.2;
  const h = w * (600 / 1100);
  const m = Math.min(W, H) * 0.04;
  const x = cfg.watermarkPos === "left" ? m : W - w - m;
  const y = m * (H > W ? 1.6 : 1);
  return { x, y, w, h, izquierda: cfg.watermarkPos === "left" };
}
function drawWatermark(ctx, W, H, cache, cfg) {
  const caja = cajaMarca(W, H, cfg);
  const logo = caja && cache.get(LOGO_URL);
  if (!logo) return;
  const { x, y, w, h } = caja;
  ctx.save();
  ctx.globalAlpha = cfg.watermarkOpacity ?? 0.9;
  roundRect(ctx, x, y, w, h, RADIO * (Math.min(W, H) / 1080));
  ctx.fillStyle = PALETTE.fondo;
  ctx.fill();
  roundRect(ctx, x, y, w, h, RADIO * (Math.min(W, H) / 1080));
  ctx.clip();
  ctx.drawImage(logo, x, y, w, h);
  ctx.restore();
}

function drawProgress(ctx, t, total, W, H, cfg) {
  if (!cfg?.progress) return;
  const h = Math.max(6, H * 0.004);
  ctx.save();
  ctx.fillStyle = PALETTE.azul;
  ctx.fillRect(0, 0, W, h);
  ctx.fillStyle = PALETTE.azulClaro;
  ctx.fillRect(0, 0, W * clamp(t / total), h);
  ctx.restore();
}

// Cuerpo entero: pies en CUERPO_PIES_Y del alto y subtítulos (centro de la caja) en CUERPO_SUBS_Y, justo debajo de los zapatos.
const CUERPO_PIES_Y = 0.865, CUERPO_SUBS_Y = 0.925;

// Apertura de boca del personaje que habla: envolvente real de la voz o, si no hay, tiempos de palabras.
function mouthOpen(scene, lt, cache) {
  const v = scene.voice;
  if (!v?.url) return 0;
  const vt = lt - (v.offset ?? 0.25);
  if (vt < 0 || vt > (v.duration || 0)) return 0;
  const env = cache.env.get(v.url);
  if (env) return env[Math.min(env.length - 1, Math.floor(vt * 60))] || 0;
  const w = (v.words || []).find((x) => vt >= x.s && vt <= x.e);
  return w ? 0.45 + 0.4 * Math.abs(Math.sin(vt * 18)) : 0;
}

// Sincronía de labios (Rhubarb): voice.visemes = [[ini, fin, "A".."H"|"X"], ...] en segundos desde el inicio del audio.
// Sin visemas (Rhubarb no disponible o falló) devuelve null y el personaje usa la apertura por envolvente de siempre.
function mouthForma(scene, lt) {
  const v = scene.voice;
  if (!v?.url || !Array.isArray(v.visemes) || !v.visemes.length) return null;
  const vt = lt - (v.offset ?? 0.25);
  return formaBoca(v.visemes, vt);
}
// 0..1 suave: 1 mientras suena la réplica (rampas de 0,15 s), para que los gestos de brazos entren y salgan sin saltos.
function talkLevel(scene, lt) {
  const v = scene.voice;
  if (!v?.url) return 0;
  const vt = lt - (v.offset ?? 0.25), d = v.duration || 0;
  return Math.max(0, Math.min(1, Math.min(vt + 0.05, d + 0.1 - vt) / 0.15));
}

// Escena con decorado ilustrado, personajes y plano de cámara.
function drawStage(ctx, item, lt, W, H, cache, absT, spec) {
  const { scene, dur, index } = item;
  const bg = scene.background || {};
  const chars = scene.characters || [];
  const speakerId = scene.voice?.speaker || (scene.voice?.url ? chars.find((c) => c.talking !== false)?.who : null);
  const speaker = chars.find((c) => c.who === speakerId);
  const vertical = H > W;
  // CUERPO ENTERO (30/11/2026): los personajes llevan piernas y brazos; el encuadre ya no recorta los pies. «scene.cuerpo === false» vuelve al
  // plano de busto anterior (zoom 1,25/1,7 con los pies fuera de cuadro).
  const cuerpo = scene.cuerpo !== false;
  const feetY = H * (vertical ? (cuerpo ? CUERPO_PIES_Y : 0.97) : 1.0); // 30/11: pies sobre el suelo del decorado y POR ENCIMA de los subtítulos (CUERPO_SUBS_Y)
  const crowd = chars.length >= 3 ? 0.78 : 1;
  const ch = H * (vertical ? 0.6 : 0.72) * crowd;
  // plano de cámara
  let shot = scene.shot || "auto";
  if (shot === "auto") shot = chars.length <= 1 ? "medio" : speaker ? (index % 3 === 0 ? "general" : "primerplano") : "general";
  const zoom = (cuerpo ? { general: 1, medio: 1.08, primerplano: chars.length > 1 ? 1.15 : 1.3 } : { general: 1, medio: 1.25, primerplano: 1.7 })[shot] || 1;
  // con dos personajes el plano se centra entre ambos para no cortar al otro por el borde
  const mediaX = chars.length ? chars.reduce((a, c) => a + (c.x ?? 0.5), 0) / chars.length : 0.5;
  const focusX = (speaker ? (cuerpo && chars.length > 1 ? mediaX : speaker.x) : mediaX) * W;
  const focusY = feetY - ch * (cuerpo ? 0.5 : zoom > 1.4 ? 0.72 : 0.55);
  const push = 1 + 0.035 * easeInOut(clamp(lt / Math.max(dur, 0.1)));
  const s = zoom * push;
  // DIBUJO PULIDO: planos propios (planos.js). El fondo se acerca menos que los personajes (profundidad).
  const pro = dibujoPro() && !!spec;
  let PL = null, gente = null;
  if (pro) {
    const i = (spec.scenes || []).indexOf(scene), p = planoEn(spec, i, lt), e = ENCUADRES[p.plano];
    gente = presentes(spec, i);
    const xDe = (c) => (chars.length === 1 ? 0.5 : chars.length === 2 ? (c.x ?? 0.5) < 0.5 ? 0.31 : 0.69 : c.x ?? 0.5);
    const foco = chars.find((c) => c.who === p.foco);
    const fx = (foco ? xDe(foco) : chars.length ? chars.reduce((a, c) => a + xDe(c), 0) / chars.length : 0.5) * W;
    const z = e.z * push, zb = (1 + (e.z - 1) * 0.42) * push;
    const cima = feetY - ch * CIMA_PERSONAJE * (foco?.scale || 1);
    PL = { plano: p.plano, xDe, z, zb, subs: e.subs,
      tx: clamp(W / 2 - fx * z, W - W * z, 0), ty: e.cima == null ? clamp(H * 0.62 - H * 0.62 * z, H - H * z, 0) : H * (e.cima + (i === 0 ? 0.035 : 0)) - cima * z,   // en el arranque, sitio para el título
      bx: clamp(W / 2 - fx * zb, W - W * zb, 0), by: clamp(H * 0.4 - H * 0.42 * zb, H - H * zb, 0) };
    scene._subsY = PL.subs;
  }
  ctx.save();
  if (pro) { ctx.translate(PL.bx, PL.by); ctx.scale(PL.zb, PL.zb); }
  else if (s > 1.001) {
    const tx = clamp(W / 2 - focusX * s, W - W * s, 0);
    let ty = clamp(H * (vertical ? 0.42 : 0.5) - focusY * s, H - H * s, 0);
    if (cuerpo) ty = Math.min(ty, H * (CUERPO_SUBS_Y - 0.06) - feetY * s); // los pies siempre dentro del cuadro y sobre los subtítulos
    ctx.translate(tx, ty);
    ctx.scale(s, s);
  }
  // 25/12/2026: si la foto del decorado no cargó, se pinta el decorado de dibujo equivalente (`bg.respaldo`).
  const set = bg.respaldo && isSet3d(bg.set) && falloDecorado3d(bg.set, esNoche3d(bg)) ? bg.respaldo : bg.set;
  const linea = pro && spec.decorados !== "foto" && tieneDecoradoLinea(set);
  if (linea) dibujarDecoradoLinea(ctx, set, W, H, esNoche3d(bg), spec.sinMarcaCasa === true);
  else drawSet(ctx, set || "oficina", W, H, absT, { night: isSet3d(set) ? esNoche3d(bg) : bg.night, hour: bg.hour, logo: cache.get(LOGO_URL) });
  if (pro) {
    if (!linea) drawForeground(ctx, set || "oficina", W, H);
    ctx.restore(); ctx.save();
    ctx.translate(PL.tx, PL.ty); ctx.scale(PL.z, PL.z);
  }
  const open = mouthOpen(scene, lt, cache);
  const forma = mouthForma(scene, lt);
  const talk = talkLevel(scene, lt);
  const introChars = [];
  const txRisa = scene.risa === true || !Object.prototype.hasOwnProperty.call(scene, "risa") ? (scene.texts || []).find((x) => x.sfx === "risas") : null;
  const tRisa = txRisa ? Number(txRisa.start || 0) : null;   // instante en que entra la risa: desde ahí, mirada a cámara
  // Orden de dibujo: los personajes con `detras` (p. ej. Rosa asomando por el hombro del padre) van primero, detrás de los demás. La semilla sigue siendo la posición original.
  const orden = chars.map((c, i) => [c, i]).sort((a, b) => (b[0].detras ? 1 : 0) - (a[0].detras ? 1 : 0));
  orden.forEach(([c, i]) => {
    const isSpk = c.who === speakerId;
    // `anim` = {t0, t1, x1}: el personaje se desplaza en horizontal de c.x a x1 entre t0 y t1 (p. ej. el padre se aleja con la mano en el pecho)
    const mv = c.anim ? easeInOut(clamp((lt - c.anim.t0) / Math.max(0.1, c.anim.t1 - c.anim.t0))) : 0;
    const x0 = pro ? PL.xDe(c) : c.x ?? 0.5;
    const xNow = c.anim ? x0 + (c.anim.x1 - (c.x ?? 0.5)) * mv : x0;
    const andando = c.anim && mv > 0.001 && mv < 0.999;
    const enter = pro || c.enter === false ? 1 : backOut(clamp(lt / 0.45));
    const look = isSpk ? (chars.length > 1 ? Math.sign((chars.find((o) => o.who !== c.who)?.x ?? 0.5) - (c.x ?? 0.5)) * 0.6 : 0) : speaker ? Math.sign(speaker.x - (c.x ?? 0.5)) : 0;
    // 04/12/2026: reacción exagerada en los golpes (animacion.js reaccion): aditiva y gobernada por emo/golpe/risa del guion
    const cx0 = xNow * W, cy0 = feetY + (index === 0 || c.enter ? (1 - enter) * ch * (index === 0 && !c.enter ? 0.2 : 0.6) : 0) - (andando ? Math.abs(Math.sin(absT * 8)) * ch * 0.012 : 0), chh = ch * (c.scale || 1);
    const R = reaccion({ emo: scene.emo, golpe: scene.golpe, risa: scene.risa === true, expr: c.expr, habla: isSpk, hayHablante: !!speaker, lt, t: absT, tRisa, vozIni: scene.voice?.offset ?? 0.25, seed: i + 1 });
    ctx.save();
    if (R.sx !== 1 || R.sy !== 1 || R.dx || R.dy) { ctx.translate(cx0 + R.dx * chh, cy0 + R.dy * chh); ctx.scale(R.sx, R.sy); ctx.translate(-cx0, -cy0); }
    drawCharacter(ctx, c.who, {
      x: cx0,
      y: cy0,
      h: chh,
      expr: pro && scene.respuesta_a && lt > dur * 0.5 ? "sorprendido" : c.expr || "neutral",   // la cara cambia al oír el golpe
      ...(pro ? {
        emo: isSpk ? scene.emo : "", habla: isSpk, lt,
        social: c.who === "jambo" && gente.has("rosa") ? "nervioso" : c.who === "rosa" && gente.has("jambo") ? "disimula" : "",
        mira: c.mira ?? (chars.length > 1 ? Math.sign(PL.xDe(chars.find((o) => o.who !== c.who)) - PL.xDe(c)) : (c.x ?? 0.5) > 0.5 ? -1 : 1),
      } : {}),
      open: isSpk ? open : 0,
      talking: isSpk && open > 0.05,
      forma: isSpk ? forma : null,
      talk: isSpk ? talk : 0,
      t: absT,
      flip: c.flip ?? ((c.x ?? 0.5) > 0.5),
      seed: i + 1,
      lookX: look * (1 - R.cam),
      merch: c.merch,
      telefono: c.telefono,   // 30/12/2026: móvil en la oreja durante la llamada
      gestos: (c.gestos || []).filter((g) => lt >= (g.desde || 0) * dur).map((g) => g.que),   // 31/12/2026: gestos del guion
      ondas: c.ondas,         // habla la persona del otro lado
    });
    drawReaccion(ctx, c.who, { x: cx0, y: cy0, h: chh, flip: c.flip ?? ((c.x ?? 0.5) > 0.5), t: absT, gota: R.gota, ira: R.ira, susto: R.susto });
    ctx.restore();
    if (c.intro) introChars.push(c);
  });
  // La cabra (10/12/2026): campo opcional scene.cabra = {t0, dur, dir}. Cruza el fondo de lado a lado, POR DELANTE de los personajes (11/12: detrás quedaba oculta tras las piernas y no se veía el adorno), sin voz ni subtítulo. 11/12: `dur` (0,5 s desde gen_episodios) gobierna TODA la velocidad (x = f(p), p = (lt - t0) / dur); el mínimo baja de 0,5 a 0,3 s para no recortar el pase fugaz.
  if (scene.cabra) {
    const cb = scene.cabra, dir = cb.dir === -1 ? -1 : 1, dur = Math.max(0.3, Number(cb.dur) || 3), p = (lt - (Number(cb.t0) || 0)) / dur;
    if (p > -0.001 && p < 1.001) {
      const h = H * 0.23, x = W * (dir === 1 ? -0.16 + 1.32 * p : 1.16 - 1.32 * p);
      if (pro) { ctx.restore(); ctx.save(); }   // en plano corto la cabra cruza por delante, en espacio de pantalla
      drawCabra(ctx, x, H * (cb.y ?? 0.80), h, absT * 1.6, dir, cb.adorno || ADORNOS_CABRA[Math.abs(Math.round((Number(cb.t0) || 0) * 10) + (scene.id | 0) + Math.round(dur * 7)) % ADORNOS_CABRA.length]);
    }
  }
  if (!pro) drawForeground(ctx, set || "oficina", W, H);
  ctx.restore();
  drawAtrezo(ctx, scene, lt, W, H, absT); // atrezo del capítulo (campo «atrezo» del guion); sin él no pinta nada
  // Etiqueta con nombre y apellido, breve al entrar: en espacio de pantalla, FUERA del
  // zoom de cámara, para que un primer plano no la recorte (corrección orden del dueño 20/11 noche).
  if (introChars.length) {
    const S = Math.min(W, H) / 1080;
    // mas tiempo visible (orden del dueño 21/11: "sigue sin salir" -> se nota poco con 1.1s de fundido
    // puro; ahora se mantiene fijo 1.3s y luego se desvanece 1s, 2.3s totales).
    const introAlpha = clamp(lt < 1.3 ? 1 : 1 - (lt - 1.3) / 1.0);
    introChars.forEach((c) => {
      const tx = introChars.length > 1 ? ((c.x ?? 0.5) < 0.5 ? W * 0.27 : W * 0.73) : W * 0.5;
      // dibujo pulido: el rótulo va abajo, bajo su personaje y por encima del subtítulo (nunca pisa pelo ni cara)
      if (PL) drawNombreTag(ctx, clamp(PL.tx + PL.xDe(c) * W * PL.z, W * 0.2, W * 0.8), H * 0.83, c.who, introAlpha, S);
      else drawNombreTag(ctx, tx, H * 0.15, c.who, introAlpha, S);
    });
  }
}


// Título del capítulo (30/11/2026): «CAPÍTULO N» pequeño arriba y debajo el título, SOLO en el plano de la casa por fuera (nunca en el fotograma 0).
// Fuente: scene.capitulo = {n, titulo} (lo puede poner el generador) o, si no, spec.capitulo + spec.titulo_capitulo aplicados a la primera escena
// de cabecera (índice ≥ 1, sin personajes, sin voz y ≤ 2,5 s, o con set «casa»). Sin datos no se pinta nada. Entra deslizando y se desvanece.
function chapterOf(item, spec) {
  const sc = item.scene;
  if (item.index < 1) return null;
  let c = sc.capitulo && typeof sc.capitulo === "object" ? sc.capitulo : null;
  if (!c && spec?.titulo_capitulo != null && spec?.capitulo != null) {
    const casa = sc.background?.type === "set" ? sc.background.set === "casa" : sc.background?.type === "video";
    const esCabecera = casa && !(sc.characters || []).length && !sc.voice && Number(sc.duration) <= 2.5;
    const primera = (spec.scenes || []).findIndex((s, i) => i >= 1 && s.background && !(s.characters || []).length && !s.voice && Number(s.duration) <= 2.5 && (s.background.type === "video" || s.background.set === "casa"));
    if (esCabecera && primera === item.index) c = { n: spec.capitulo, titulo: spec.titulo_capitulo };
  }
  if (!c || c.titulo == null || String(c.titulo).trim() === "" || c.n == null || c.n === "") return null;
  return { n: c.n, titulo: String(c.titulo).trim() };
}
function drawChapterTitle(ctx, c, lt, dur, W, H) {
  const pIn = easeOut((lt - 0.12) / 0.35), pOut = clamp((dur - 0.08 - lt) / 0.25);
  const a = Math.min(pIn, pOut); if (a <= 0) return;
  const S = Math.min(W, H) / 1080, maxW = W * 0.8;
  ctx.save();
  ctx.globalAlpha = a; ctx.translate(0, (1 - pIn) * -28 * S); ctx.textAlign = "center"; ctx.textBaseline = "alphabetic";
  const tSize = Math.round(62 * S); ctx.font = `800 ${tSize}px ${FONT}, sans-serif`;
  const { lines } = layoutWords(ctx, tokenize(c.titulo), maxW - 60 * S);
  const lh = tSize * 1.15, kSize = Math.round(30 * S);
  const bh = kSize * 1.6 + lines.length * lh + 44 * S, bw = Math.min(maxW, Math.max(...lines.map((l) => ctx.measureText(l.map((t) => t.w).join(" ")).width), 300 * S) + 90 * S);
  const x0 = W / 2 - bw / 2, y0 = H * 0.115;
  drawPlate(ctx, x0, y0, bw, bh, S);
  ctx.font = `700 ${kSize}px ${FONT}, sans-serif`; ctx.fillStyle = PALETTE.azulClaro;
  if ("letterSpacing" in ctx) ctx.letterSpacing = `${Math.round(5 * S)}px`;
  ctx.fillText(`CAPÍTULO ${c.n}`, W / 2, y0 + 22 * S + kSize);
  if ("letterSpacing" in ctx) ctx.letterSpacing = "0px";
  ctx.font = `800 ${tSize}px ${FONT}, sans-serif`; ctx.fillStyle = "#ffffff";
  lines.forEach((l, i) => { const t = l.map((w) => w.w).join(" "), y = y0 + 22 * S + kSize * 1.6 + tSize * 0.85 + i * lh; ctx.fillText(t, W / 2, y); });
  ctx.restore();
}

/** Llamada entrante (Matías, 02/01/2027): aviso que entra en el primer fotograma y cierra el bucle. `scene.llamada` = {t0, quien}. */
function drawLlamada(ctx, ll, lt, W, H) {
  const t = lt - Number(ll.t0 || 0); if (t < 0) return;
  const w = W * 0.86, h = H * 0.115, x = (W - w) / 2, y = H * 0.705, r = h * 0.3;
  const vibra = Math.sin(t * 48) * W * 0.006 * (t % 0.8 < 0.45 ? 1 : 0);
  ctx.save(); ctx.translate(x + vibra, y);
  ctx.shadowColor = "rgba(0,0,0,0.55)"; ctx.shadowBlur = W * 0.03; ctx.fillStyle = "#101522"; ctx.beginPath(); ctx.roundRect(0, 0, w, h, r); ctx.fill(); ctx.shadowBlur = 0;
  ctx.lineWidth = W * 0.005; ctx.strokeStyle = "#5fe0d2"; ctx.stroke();
  ctx.textAlign = "left"; ctx.textBaseline = "middle"; ctx.fillStyle = "#9fb0c8"; ctx.font = `600 ${Math.round(h * 0.2)}px ${FONT}, sans-serif`; ctx.fillText(ll.titulo || "Llamada entrante…", w * 0.07, h * 0.3, ll.botones === false ? w * 0.86 : w * 0.54);
  ctx.fillStyle = "#ffffff"; ctx.font = `800 ${Math.round(h * 0.34)}px ${FONT}, sans-serif`; ctx.fillText(ll.quien || "HIJO", w * 0.07, h * 0.66, ll.botones === false ? w * 0.86 : w * 0.54);
  (ll.botones === false ? [] : [["#ff4d4f", w - h * 1.35, 2.35], ["#2fd06a", w - h * 0.55, 0]]).forEach(([c, cx, giro]) => {
    const p = 1 + 0.09 * Math.sin(t * 9 + giro);
    ctx.save(); ctx.translate(cx, h / 2); ctx.scale(p, p); ctx.fillStyle = c; ctx.beginPath(); ctx.arc(0, 0, h * 0.32, 0, Math.PI * 2); ctx.fill();
    ctx.rotate(giro); ctx.strokeStyle = "#fff"; ctx.lineWidth = h * 0.085; ctx.lineCap = "round"; ctx.beginPath(); ctx.arc(h * 0.1, -h * 0.1, h * 0.22, Math.PI * 0.55, Math.PI * 0.98); ctx.stroke(); ctx.restore();
  });
  ctx.restore();
}

function drawScene(ctx, item, lt, W, H, cache, spec, absT) {
  const { scene, dur } = item;
  if (scene.kind === "intro") { drawIntro(ctx, lt, dur, W, H, cache); return; }
  if (scene.background?.type === "set") drawStage(ctx, item, lt, W, H, cache, absT, spec);
  else drawBackground(ctx, scene, lt, dur, W, H, cache, absT);
  if (scene.kind === "outro") drawOutro(ctx, scene, lt, W, H, cache);
  const limpio = dibujoPro() && scene.background?.type === "set";
  if (!limpio) drawOverlays(ctx, scene.overlays, lt, W, H);
  const cap = chapterOf(item, spec); if (cap) drawChapterTitle(ctx, cap, lt, dur, W, H);
  const sinRisa = risaSilenciada(spec, scene); // sin risa:true no se pinta ni suena la risa
  const marca = scene.kind === "outro" ? null : cajaMarca(W, H, spec.brand);
  (scene.texts || []).forEach((tx) => { if (!(tx.sfx === "risas" && sinRisa)) drawTextBlock(ctx, tx, lt, dur, W, H, marca); });
  if (!limpio) drawCaptionEmoji(ctx, scene, lt, W, H, spec.subtitles);
  drawSubtitles(ctx, scene, lt, W, H, limpio && scene._subsY ? { ...spec.subtitles, y: scene._subsY } : spec.subtitles);
  if (scene.llamada) drawLlamada(ctx, scene.llamada, lt, W, H);
}

export class Renderer {
  constructor(canvas, spec) {
    this.canvas = canvas;
    this.ctx = canvas.getContext("2d");
    this.cache = new MediaCache();
    this.setSpec(spec);
  }
  setSpec(spec) {
    this.spec = spec;
    const [W, H] = FORMATS[spec.format] || FORMATS["9:16"];
    if (this.canvas.width !== W) this.canvas.width = W;
    if (this.canvas.height !== H) this.canvas.height = H;
    this.W = W; this.H = H;
    this.tl = timeline(spec);
    this.total = totalDuration(spec);
  }
  async prepare() {
    const jobs = [this.cache.load(LOGO_URL, "image")];
    for (const s of this.spec.scenes || []) {
      const bg = s.background;
      if (bg?.type === "set" && isSet3d(bg.set)) jobs.push(precargarDecorado3d(bg.set, esNoche3d(bg))); // decorados 3D: esperar a la imagen
      if (bg?.type === "set" && isSet3d(bg.respaldo)) jobs.push(precargarDecorado3d(bg.respaldo, esNoche3d(bg)));
      if (bg?.url && (bg.type === "image" || bg.type === "video")) jobs.push(this.cache.load(bg.url, bg.type));
    }
    try { await document.fonts.load(`800 80px ${FONT}`); await document.fonts.load(`600 40px ${FONT}`); } catch { /* fuentes del sistema */ }
    // envolventes de voz para el movimiento de boca
    for (const s of this.spec.scenes || []) {
      if (s.voice?.url && s.characters?.length && !this.cache.env.has(s.voice.url)) {
        jobs.push(voiceEnvelope(s.voice.url).then((e) => this.cache.env.set(s.voice.url, e)).catch(() => {}));
      }
    }
    await Promise.all(jobs);
  }
  at(t) {
    const tl = this.tl;
    let i = tl.findIndex((x) => t >= x.start && t < x.start + x.dur);
    if (i < 0) i = tl.length - 1;
    return i;
  }
  // Sitúa los vídeos de fondo en el instante t. exact=true espera al fotograma (exportación).
  async syncVideos(t, { exact = false, playing = false } = {}) {
    const i = this.at(t);
    const list = [this.tl[i], this.tl[i - 1]].filter(Boolean);
    for (const item of list) {
      const bg = item.scene.background;
      if (bg?.type !== "video") continue;
      const v = this.cache.get(bg.url);
      if (!v) continue;
      const lt = clamp(t - item.start, 0, item.dur);
      const target = ((bg.trimStart || 0) + lt) % (v.duration || 1);
      if (exact) {
        v.pause();
        if (Math.abs(v.currentTime - target) > 0.001) {
          await new Promise((r) => { const done = () => { v.removeEventListener("seeked", done); r(); }; v.addEventListener("seeked", done); v.currentTime = target; setTimeout(done, 1500); });
        }
      } else {
        if (Math.abs(v.currentTime - target) > 0.3) v.currentTime = target;
        if (playing && v.paused) v.play().catch(() => {});
        if (!playing && !v.paused) v.pause();
      }
    }
  }
  draw(t) {
    const { ctx, W, H, tl } = this;
    if (!tl.length) { ctx.fillStyle = PALETTE.fondo; ctx.fillRect(0, 0, W, H); return; }
    const i = this.at(t);
    const cur = tl[i];
    const lt = clamp(t - cur.start, 0, cur.dur);
    ctx.save();
    ctx.clearRect(0, 0, W, H);
    const tr = cur.scene.transition || "fade";
    if (i > 0 && lt < TRANSITION && tr !== "none") {
      const prev = tl[i - 1];
      drawScene(ctx, prev, prev.dur - 0.001 + lt, W, H, this.cache, this.spec, t);
      const p = easeInOut(lt / TRANSITION);
      ctx.save();
      if (tr === "fade") ctx.globalAlpha = p;
      if (tr === "slide") ctx.translate(W * (1 - p), 0);
      if (tr === "slide-up") ctx.translate(0, H * (1 - p));
      if (tr === "zoom") { ctx.globalAlpha = p; const s = 1.25 - 0.25 * p; ctx.translate(W / 2, H / 2); ctx.scale(s, s); ctx.translate(-W / 2, -H / 2); }
      if (tr === "wipe") { ctx.beginPath(); ctx.rect(0, 0, W * p, H); ctx.clip(); }
      if (tr === "flash") { /* se dibuja encima */ }
      drawScene(ctx, cur, lt, W, H, this.cache, this.spec, t);
      ctx.restore();
      if (tr === "flash" || tr === "wipe") {
        ctx.save();
        ctx.globalAlpha = tr === "flash" ? 0.75 * (1 - Math.abs(p * 2 - 1)) : 0.9;
        if (tr === "flash") { ctx.fillStyle = "#fff"; ctx.fillRect(0, 0, W, H); }
        else { ctx.fillStyle = PALETTE.azulClaro; ctx.fillRect(W * p - 12, 0, 24, H); }
        ctx.restore();
      }
    } else {
      drawScene(ctx, cur, lt, W, H, this.cache, this.spec, t);
    }
    if (cur.scene.kind !== "outro" && cur.scene.kind !== "intro") drawWatermark(ctx, W, H, this.cache, this.spec.brand);
    drawProgress(ctx, t, this.total, W, H, this.spec.brand);
    ctx.restore();
  }
}
