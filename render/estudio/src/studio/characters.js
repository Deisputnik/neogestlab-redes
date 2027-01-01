// Personajes originales de la serie «El Jambo que sabe» dibujados en vectores (sin imágenes externas).
// Cada personaje se dibuja con los pies en (x, y) y una altura h. Boca sincronizada con la voz (open 0..1).

import { drawNewSet, drawNewForeground, NEW_SETS, drawMerchChest } from "./sets2.js";
import { PALETTE, RADIO, PISTA } from "./brand.js";
import { parpadeo, formaDeApertura, poseDe, brazo, balanceo, geometriaPiernas, extremidad } from "./animacion.js";
import { PROP, humano, piernas, brazoTelefono, brazoRobot } from "./dibujo2.js";
import { dibujarPro, ESCALA as ESCALA_PRO, dibujarNeoPro } from "./dibujo3.js";

const INK = "#161824";
// 30/12/2026: "nuevo" = dibujo definitivo (dibujo2.js); "clasico" = el anterior (interruptor: equipo/control/dibujo.json). El Laboratorio (c.nuevo) usa el clásico.
let DIBUJO = "nuevo";
// 31/12/2026, EN PRUEBA: "pulido" y "animado" (dibujo3.js), solo para muestras; sin pedirlos expresamente no se usan.
export const dibujoPro = () => DIBUJO === "pulido" || DIBUJO === "animado";
export function configurarDibujo(v) { DIBUJO = ["clasico", "pulido", "animado"].includes(v) ? v : "nuevo"; }
const esPro = (c) => (DIBUJO === "pulido" || DIBUJO === "animado") && c.kind === "human" && !c.nuevo;
const esDefinitivo = (c) => DIBUJO === "nuevo" && c.kind === "human" && !c.nuevo;

export const CHARACTERS = {
  // Ropa de ir por casa (orden del dueño 21/11 madrugada): sin corbata ni traje de oficina,
  // acorde al set "salón". Rosa en bata/casual, Felipe en camiseta vieja, Sindy en chándal.
  rosa: { label: "Rosa Melano (jefa, humana)", kind: "human", pants: "#3c3a52", shoes: "#2b2230", skin: "#e8b48c", shirt: "#9c4f72", tie: null, hair: "#241418", belly: 0.92, lashes: true, melena: true, labios: "#c93a5e", aros: true },
  // Felipe (orden del dueño 13/12 y 19/12/2026): barba, bermudas y despeinado (rasgos barba/bermudas/despeinado).
  felipe: { label: "Felipe Lotas (empleado, humano)", kind: "human", pants: "#b4553a", shoes: "#3a2c22", skin: "#f0c39b", shirt: "#7d8a7a", tie: null, hair: "#3b2a1c", belly: 1.05, barba: "#6b4428", bermudas: true, despeinado: true },
  sindy: { label: "Sindy Entes (empleada, humana)", kind: "human", pants: "#2f5f86", shoes: "#e9e6e0", skin: "#d99b6c", shirt: "#c79a3a", tie: null, hair: "#1a1a1a", belly: 0.95, gapTeeth: true, lashes: true, coletaAlta: true, labios: "#b4485a", pipas: true },
  // Matías, tu experto en IA (orden del dueño 02/01/2027: «utiliza a Felipe, ya está dibujado, solo es retocar»): el dibujo de Felipe con gafas y sudadera con escudo.
  matias: { label: "Matías (experto en IA)", kind: "human", pants: "#46658f", shoes: "#eef0f4", skin: "#f0c39b", shirt: "#eef2f8", cazadora: "#1f2a4a", tie: null, hair: "#3b2a1c", belly: 0.98, barba: "#6b4428", glasses: true, gafasColor3: "#1f8c93", mangaLarga: true, acreditacion: true, perfilado: true },
  neo: { label: "Neo (IA)", kind: "bot", body: "#1f6f78", body2: "#123f45", glow: "#6fffe0", shape: "capsule", antenna: true },
  cliente: { label: "Cliente (humano)", kind: "human", pants: "#2b2f3b", shoes: "#14151b", skin: "#e6b08a", shirt: "#4a4f5e", tie: "#2f7d5c", hair: "#9a9a9a", bald: true, glasses: true, belly: 1.0, suit: true },
  // Concha es una mujer (10/12/2026, orden del dueño: se dibujaba como un hombre con corbata y tenía voz de mujer): moño canoso, pestañas, blusa y sin corbata.
  conchaqueton: { label: "Concha Quetón (clienta morosa, humana)", kind: "human", pants: "#5e4c3a", shoes: "#2a2018", skin: "#e0a97c", shirt: "#4f8f8c", tie: null, hair: "#8a8f9a", belly: 1.1, glasses: true, lashes: true, bun: true },
  bit: { label: "Bit (IA de trucos)", kind: "bot", body: "#caa13a", body2: "#7a5e1a", glow: "#ffe27a", shape: "ball" },
  // Jambo Reseco (vuelve al reparto 21/11, orden del dueño: tío chungo, de poca confianza, mal hablado).
  // Pinta MUY desaliñada, el que más de todo el reparto (orden del dueño 23/11 noche): melena larga heavy de los 80 (01/12/2026; antes pelo de punta),
  // párpados caídos y ojeras fijas (su estado normal es de sueño), barba de varios días, camiseta dada de sí,
  // con manchas y un roto, y una mosca rondándole. Todo eso lo activa "scruffy".
  // Padre de Rosa (~60 años, piloto 10/12/2026; aún sin nombre): algo subido de peso, pelo corto y blanco (orden del dueño 10/12/2026), chaleco de punto sobre polo, cara de caprichoso.
  padre: { label: "Padre de Rosa (humano, ~60 años)", kind: "human", pants: "#4b4a42", shoes: "#2a211c", skin: "#e6b393", shirt: "#e4dcc4", chaleco: "#7a4f3a", tie: null, hair: "#f1f1f4", belly: 1.32, papada: true, mofletes: true },
  // Vecino inspector (19/12/2026, aprobado por el dueño): administrador/portero que aplica normas absurdas. Unos 55 años, calvo con gafas,
  // bigote, camisa azul de uniforme con corbata fina (el único con corbata: es «oficial»), barriga de despacho.
  inspector: { label: "El Inspector (vecino, humano)", kind: "human", pants: "#2e3440", shoes: "#151515", skin: "#e2ad88", shirt: "#7fa7c9", tie: "#7a1f24", hair: "#5a5a5a", bald: true, glasses: true, mustache: true, belly: 1.18 },
  // Personajes nuevos (25/12/2026, en audición: dibujados pero ningún guion puede usarlos todavía).
  ojopollo: { label: "El Ojo Pollo (amigo del Nene)", kind: "human", pants: "#2f3440", shoes: "#d9d6cc", skin: "#dca883", shirt: "#5c6b3f", tie: null, hair: "#20181a", belly: 0.82, alto: 1.1, capucha: true, prismaticos: true, ojoGrande: true },
  anfeta: { label: "El Anfeta (amigo del Nene)", kind: "human", pants: "#232a44", shoes: "#f2f2f2", skin: "#e9b791", shirt: "#e8791f", tie: null, hair: "#b5521c", belly: 0.74, alto: 0.95, chandal: true, cinta: true, tupe: true },
  ruskis: { label: "El Ruskis (amigo del Nene)", kind: "human", pants: "#5a1f33", shoes: "#f2f2f2", skin: "#d3a079", shirt: "#6e2440", tie: null, hair: "#2b2320", belly: 1.28, chandalRuskis: true, mangaLarga: true, franjas: "#e8e4d8", gorraPlana: true, gafasSol: true, rinonera: true },
  nino: { label: "El niño del bloque", kind: "human", pants: "#3f5f8f", shoes: "#c0392b", skin: "#f0c39b", shirt: "#d6b13a", tie: null, hair: "#4a3020", belly: 0.8, alto: 0.7, cabezon: 1.2, gafasRedondas: true, mochila: true, bermudas: true },
  // La novia de Felipe (30/12/2026, orden del dueño: personaje completo, mandona, ojos rasgados). Nombre «Vanesa Cabó» aprobado por el dueño el 31/12/2026.
  // La gracia es su carácter y la sumisión de Felipe: nunca su origen, ni acento ni tópicos.
  novia: { label: "Vanesa Cabó (novia de Felipe, humana)", kind: "human", pants: "#35507a", shoes: "#f2f2f2", skin: "#eab992", shirt: "#e9e4f2", cazadora: "#2f2a3a", tie: null, hair: "#17131a", belly: 0.84, alto: 0.97, lashes: true, media: true, almendrados: true, labios: "#c2475c" },
  jambo: { label: "Jambo Reseco (chungo, humano)", kind: "human", pants: "#3d4350", shoes: "#1d1d1d", skin: "#c2936d", shirt: "#56564e", tie: null, hair: "#2a2a2a", belly: 0.8, mustache: true, scruffy: true },
};
// Aspecto del Nene (órdenes del dueño 23 y 25/12/2026: se va arreglando poco a poco, por Rosa). 0 = el pintas de siempre … 5 = arreglado.
// 1 sin mosca, manchas ni roto, camiseta lavada · 2 camiseta nueva · 3 afeitado y menos ojeras · 4 ojos abiertos y melena recogida · 5 pelo corto y polo.
let nivelNene = 0;
export function configurarAspectoNene(n) { nivelNene = Math.min(5, Math.max(0, Math.round(Number(n) || 0))); }
const CAMISETA_NENE = { 1: "#75828f", 2: "#3f7f86", 3: "#3f7f86", 4: "#2f6f9a", 5: "#f3efe4" };
// Personajes NUEVOS del Laboratorio de Vídeo (14/12/2026): solo se registran si el spec trae `personajes_extra`; sin él, nada cambia en el flujo.
// aspecto = {piel, camisa, pelo, pantalon, zapatos, gafas, calvo, mujer, barriga, bigote, corbata}; siempre humanos, con los colores elegidos.
export function registrarPersonajes(extra) {
  const hex = (v, d) => (typeof v === "string" && /^#[0-9a-fA-F]{6}$/.test(v) ? v : d);
  const op = (v, lista, d) => (lista.includes(v) ? v : d);
  const num = (v, lo, hi, d) => { const x = Number(v); return Number.isFinite(x) ? Math.min(hi, Math.max(lo, x)) : d; };
  for (const [slug, d] of Object.entries(extra || {})) {
    if (CHARACTERS[slug]) continue;   // nunca se pisa un personaje de la serie
    const a = d.aspecto || {};
    // Cara desde una foto (Laboratorio, 15/12/2026): laboratorio/cara_dibujo.py deja /caras/<slug>.png (cabeza ya dibujada, con pelo, barba y gafas de la foto);
    // la cabeza procedural queda calva y lisa debajo y la imagen la tapa. Solo si el dibujo existe en el motor; sin él, el personaje se dibuja como siempre.
    const conCara = typeof a.cara_url === "string" && a.cara_url.startsWith("https://") && /^[a-z0-9_]{2,30}$/.test(slug);
    const peinado = conCara ? "calvo" : op(a.peinado, ["normal", "calvo", "entradas", "mono", "largo", "cresta", "afro", "coleta", "trenzas", "flequillo", "rizos"], a.calvo ? "calvo" : "normal");
    const gafasTipo = conCara ? "ninguna" : op(a.gafasTipo, ["ninguna", "normales", "redondas", "sol"], a.gafas ? "normales" : "ninguna");
    CHARACTERS[slug] = {
      label: `${d.nombre || slug} (nuevo)`, kind: "human",
      pants: hex(a.pantalon, "#3a4252"), shoes: hex(a.zapatos, "#2a211c"), skin: hex(a.piel, "#e6b08a"), shirt: hex(a.camisa, "#5a7fa0"),
      tie: a.corbata ? hex(a.corbata, "#2f7d5c") : null, hair: hex(a.pelo, "#3b2a1c"),
      belly: Math.min(1.5, Math.max(0.7, Number(a.barriga) || 1)), bald: peinado === "calvo", entradas: peinado === "entradas", bun: peinado === "mono",
      glasses: false, mustache: conCara ? false : !!a.bigote, lashes: !!a.mujer, suit: !!a.traje, mofletes: !!a.mofletes, papada: !!a.papada, gapTeeth: !!a.dientesFaltan,
      chaleco: a.chaleco ? hex(a.chaleco, "#6b4a2f") : undefined,
      // rasgos extra del editor completo (15/12/2026): solo los leen drawHuman y humanEyes de los personajes nuevos
      nuevo: {
        cara: conCara ? `/caras/${slug}.png` : "",
        peinado, gafasTipo, gafasColor: hex(a.gafasColor, "#161824"),
        barba: conCara ? "ninguna" : op(a.barba, ["ninguna", "corta", "larga", "perilla"], "ninguna"), barbaColor: hex(a.barbaColor, hex(a.pelo, "#3b2a1c")),
        sombrero: op(a.sombrero, ["ninguno", "gorra", "sombrero", "gorro", "chistera", "boina", "casco", "corona", "pamela", "bandana"], "ninguno"), sombreroColor: hex(a.sombreroColor, "#8a2f2f"),
        manchas: conCara ? "ninguna" : op(a.manchas, ["ninguna", "pecas", "blancas_nariz", "lunares", "cicatriz"], "ninguna"), manchasColor: hex(a.manchasColor, ""),
        cejas: op(a.cejas, ["normales", "gruesas", "finas"], "normales"), estampado: op(a.estampado, ["ninguno", "rayas", "lunares"], "ninguno"),
        estampadoColor: hex(a.estampadoColor, "#ffffff"), ojos: num(a.ojos, 0.8, 1.6, 1), nariz: num(a.nariz, 0.8, 2.2, 1), narizColor: hex(a.narizColor, ""),
        iris: hex(a.iris, "#14161c"), ojeras: !!a.ojeras,
        // segunda tanda (15/12/2026): ojos, accesorios, cuello, ropa y proporciones
        parpados: op(a.parpados, ["normales", "caidos", "muy_caidos"], "normales"), ojosRojos: !!a.ojosRojos, parche: op(a.parche, ["ninguno", "izquierdo", "derecho"], "ninguno"),
        pendientes: !!a.pendientes, pendientesColor: hex(a.pendientesColor, "#d4af37"), lazo: !!a.lazo, lazoColor: hex(a.lazoColor, "#d6336c"),
        auriculares: !!a.auriculares, mascarilla: !!a.mascarilla,
        cuello: op(a.cuello, ["ninguno", "bufanda", "pajarita", "collar", "panuelo"], "ninguno"), cuelloColor: hex(a.cuelloColor, "#c0392b"),
        ropaExtra: op(a.ropaExtra, ["ninguna", "delantal", "tirantes", "bata", "chaqueta", "peto"], "ninguna"), ropaExtraColor: hex(a.ropaExtraColor, "#e8e8ec"),
        orejas: num(a.orejas, 0.7, 2.2, 1), cabeza: num(a.cabeza, 0.85, 1.3, 1), altura: num(a.altura, 0.8, 1.25, 1),
      },
    };
  }
}

// Caras desde foto: se precargan antes de renderizar (render.js las espera). Si una no carga, ese personaje se dibuja con su cabeza procedural.
const carasImg = new Map(); // ruta -> { img, promesa }
export function precargarCaras() {
  const jobs = [];
  for (const c of Object.values(CHARACTERS)) {
    const ruta = c.nuevo && c.nuevo.cara;
    if (!ruta || carasImg.has(ruta)) continue;
    const e = { img: null, promesa: null };
    e.promesa = new Promise((res) => {
      const im = new Image();
      im.onload = () => { e.img = im; res(im); };
      im.onerror = () => { console.error("Cara de foto sin cargar:", ruta); res(null); };
      im.src = ruta;
    });
    carasImg.set(ruta, e);
    jobs.push(e.promesa);
  }
  return Promise.all(jobs);
}

// ---------- rasgos extra de los personajes nuevos (siempre dentro de la cabeza, sigue su inclinación) ----------
function rasgosAtras(ctx, u, n, c) {   // pelo que va por DETRÁS de la cabeza
  ctx.lineJoin = "round"; ctx.fillStyle = c.hair; ctx.strokeStyle = INK; ctx.lineWidth = 1.6 * u;
  if (n.peinado === "afro") { ctx.beginPath(); ctx.ellipse(0, -69 * u, 28 * u, 27 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); }
  if (n.peinado === "coleta") { ctx.beginPath(); ctx.moveTo(-3 * u, -78 * u); ctx.bezierCurveTo(-30 * u, -76 * u, -38 * u, -48 * u, -26 * u, -30 * u); ctx.bezierCurveTo(-24 * u, -44 * u, -16 * u, -62 * u, 0, -66 * u); ctx.closePath(); ctx.fill(); ctx.stroke(); }
  if (n.peinado === "trenzas") {
    [-1, 1].forEach((k) => { for (let i = 0; i < 4; i++) { ctx.beginPath(); ctx.ellipse(k * (23 + i * 0.6) * u, (-54 + i * 7.5) * u, 4.4 * u, 4.2 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); } });
  }
  if (n.peinado === "largo") {
    [-1, 1].forEach((k) => { ctx.beginPath(); ctx.moveTo(k * 18 * u, -76 * u); ctx.quadraticCurveTo(k * 28 * u, -52 * u, k * 23 * u, -34 * u); ctx.lineTo(k * 12 * u, -38 * u); ctx.lineTo(k * 14 * u, -60 * u); ctx.closePath(); ctx.fill(); ctx.stroke(); });
  }
}
function rasgosBarba(ctx, u, n, c) {   // barba: se pinta antes de la boca para que la boca quede encima
  if (n.barba === "ninguna") return;
  ctx.fillStyle = n.barbaColor; ctx.strokeStyle = INK; ctx.lineWidth = 1.5 * u; ctx.lineJoin = "round";
  if (n.barba === "larga") {
    ctx.beginPath(); ctx.moveTo(-19 * u, -60 * u); ctx.bezierCurveTo(-22 * u, -38 * u, -10 * u, -30 * u, 0, -30 * u); ctx.bezierCurveTo(10 * u, -30 * u, 22 * u, -38 * u, 19 * u, -60 * u);
    ctx.bezierCurveTo(14 * u, -53 * u, 8 * u, -52 * u, 0, -53.5 * u); ctx.bezierCurveTo(-8 * u, -52 * u, -14 * u, -53 * u, -19 * u, -60 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
  } else if (n.barba === "perilla") {
    ctx.beginPath(); ctx.moveTo(-5 * u, -45 * u); ctx.quadraticCurveTo(0, -43 * u, 5 * u, -45 * u); ctx.quadraticCurveTo(6 * u, -35 * u, 0, -34 * u); ctx.quadraticCurveTo(-6 * u, -35 * u, -5 * u, -45 * u); ctx.fill(); ctx.stroke();
  } else {   // corta: barba de unos días
    ctx.fillStyle = n.barbaColor; ctx.globalAlpha = 0.6;
    for (let i = 0; i < 34; i++) { const ang = Math.PI * (0.06 + 0.88 * ((i * 7) % 34) / 33), r = 12.5 + ((i * 5) % 7); ctx.beginPath(); ctx.arc(Math.cos(ang) * r * u * 1.05, (-62 + Math.sin(ang) * r * 1.12) * u, 0.7 * u, 0, Math.PI * 2); ctx.fill(); }
    ctx.globalAlpha = 1;
  }
}
function rasgosCara(ctx, u, n, c, expr) {   // manchas, ojeras y gafas: encima de la cara, debajo de la boca
  if (n.parpados !== "normales" && expr !== "sorprendido") {   // párpados caídos: tapan parte del ojo
    const frac = n.parpados === "muy_caidos" ? 0.72 : 0.45, ko = n.ojos;
    [-1, 1].forEach((s) => {
      const rx = 4.9 * u * ko, ry = 5.7 * u * ko;
      ctx.save(); ctx.beginPath(); ctx.ellipse(s * 8 * u, -64 * u, rx, ry, 0, 0, Math.PI * 2); ctx.clip();
      ctx.fillStyle = c.skin; ctx.fillRect(s * 8 * u - rx - 1 * u, -64 * u - ry - 1 * u, rx * 2 + 2 * u, ry * 2 * frac + 1 * u);
      ctx.fillStyle = "rgba(90,40,50,0.18)"; ctx.fillRect(s * 8 * u - rx - 1 * u, -64 * u - ry - 1 * u, rx * 2 + 2 * u, ry * 2 * frac + 1 * u);
      ctx.strokeStyle = INK; ctx.lineWidth = 1.4 * u; const ly = -64 * u - ry + ry * 2 * frac; ctx.beginPath(); ctx.moveTo(s * 8 * u - rx, ly); ctx.lineTo(s * 8 * u + rx, ly); ctx.stroke();
      ctx.restore();
    });
  }
  if (n.parche !== "ninguno") {   // parche de pirata
    const k = n.parche === "izquierdo" ? -1 : 1;
    ctx.strokeStyle = "#161824"; ctx.lineWidth = 1.6 * u; ctx.beginPath(); ctx.moveTo(-19 * u, -73 * u); ctx.lineTo(k * 8 * u, -64 * u); ctx.lineTo(19 * u, -56 * u); ctx.stroke();
    ctx.fillStyle = "#1a1a22"; ctx.beginPath(); ctx.ellipse(k * 8 * u, -64 * u, 6.4 * u, 6.2 * u, 0.3, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  }
  if (n.ojeras) { ctx.strokeStyle = "rgba(70,40,95,0.7)"; ctx.lineWidth = 1.6 * u; [-1, 1].forEach((s) => { ctx.beginPath(); ctx.arc(s * 8 * u, -58.6 * u, 4.6 * u, 0.25, Math.PI - 0.25); ctx.stroke(); }); }
  if (n.manchas === "pecas") {
    ctx.fillStyle = n.manchasColor || "rgba(150,85,45,0.75)";
    [[-9, -56], [-6, -54], [-3, -57.5], [3, -57.5], [6, -54], [9, -56], [-12, -53], [12, -53], [-1.5, -53.5], [1.5, -53.5], [-7.5, -52], [7.5, -52]].forEach(([x, y]) => { ctx.beginPath(); ctx.arc(x * u, y * u, 0.8 * u, 0, Math.PI * 2); ctx.fill(); });
  } else if (n.manchas === "blancas_nariz") {   // manchas blancas repartidas por la nariz y las mejillas
    ctx.fillStyle = n.manchasColor || "rgba(255,250,240,0.92)";
    [[0, -59, 1.9, 1.4], [-2.2, -55.6, 1.6, 1.2], [2.4, -55.2, 1.7, 1.2], [-6.5, -57, 2.2, 1.5], [6.8, -56.6, 2, 1.4], [-10, -53.5, 1.8, 1.3], [10.5, -53.2, 1.9, 1.3], [0.3, -52.5, 1.3, 1]].forEach(([x, y, rx, ry]) => { ctx.beginPath(); ctx.ellipse(x * u, y * u, rx * u, ry * u, 0.4, 0, Math.PI * 2); ctx.fill(); });
  } else if (n.manchas === "lunares") {
    ctx.fillStyle = n.manchasColor || "#3a2418"; ctx.beginPath(); ctx.arc(9.5 * u, -50.5 * u, 1.3 * u, 0, Math.PI * 2); ctx.fill(); ctx.beginPath(); ctx.arc(-11 * u, -58 * u, 0.9 * u, 0, Math.PI * 2); ctx.fill();
  } else if (n.manchas === "cicatriz") {
    ctx.strokeStyle = n.manchasColor || "rgba(140,50,50,0.85)"; ctx.lineWidth = 1.5 * u; ctx.lineCap = "round";
    ctx.beginPath(); ctx.moveTo(-14 * u, -62 * u); ctx.lineTo(-9 * u, -50 * u); ctx.stroke(); ctx.lineWidth = 0.9 * u;
    [[-13, -59, -10, -60], [-12, -56, -9, -57], [-11, -53, -8, -54]].forEach(([x1, y1, x2, y2]) => { ctx.beginPath(); ctx.moveTo(x1 * u, y1 * u); ctx.lineTo(x2 * u, y2 * u); ctx.stroke(); });
  }
  if (n.gafasTipo !== "ninguna") {
    ctx.lineWidth = 1.7 * u; ctx.strokeStyle = n.gafasColor; ctx.lineJoin = "round";
    [-1, 1].forEach((s) => {
      ctx.beginPath();
      if (n.gafasTipo === "redondas") ctx.arc(s * 8 * u, -64 * u, 6.2 * u, 0, Math.PI * 2); else rr(ctx, s * 8 * u - 6.4 * u, -69.5 * u, 12.8 * u, 10.5 * u, 3 * u);
      if (n.gafasTipo === "sol") { ctx.fillStyle = "rgba(10,12,20,0.92)"; ctx.fill(); }
      ctx.stroke();
      if (n.gafasTipo === "sol") { ctx.strokeStyle = "rgba(255,255,255,0.45)"; ctx.lineWidth = 1 * u; ctx.beginPath(); ctx.moveTo(s * 8 * u - 4 * u, -67.5 * u); ctx.lineTo(s * 8 * u - 1.6 * u, -65.2 * u); ctx.stroke(); ctx.strokeStyle = n.gafasColor; ctx.lineWidth = 1.7 * u; }
    });
    ctx.beginPath(); ctx.moveTo(-1.8 * u, -64.5 * u); ctx.lineTo(1.8 * u, -64.5 * u); ctx.stroke();
    [-1, 1].forEach((s) => { ctx.beginPath(); ctx.moveTo(s * 14.4 * u, -64 * u); ctx.lineTo(s * 19 * u, -62 * u); ctx.stroke(); });
  }
}
function rasgosArriba(ctx, u, n, c) {   // cresta y sombrero: lo último que se pinta de la cabeza
  ctx.lineJoin = "round"; ctx.strokeStyle = INK; ctx.lineWidth = 1.7 * u;
  if (n.peinado === "cresta") {
    ctx.fillStyle = c.hair; ctx.beginPath(); ctx.moveTo(-9 * u, -80 * u);
    [[-8, -95], [-4, -84], [-1, -99], [2, -85], [5, -97], [8, -81]].forEach(([x, y]) => ctx.lineTo(x * u, y * u));
    ctx.lineTo(9 * u, -80 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
  }
  if (n.peinado === "flequillo") {
    ctx.fillStyle = c.hair; ctx.beginPath(); ctx.moveTo(-19 * u, -66 * u); ctx.quadraticCurveTo(-18 * u, -86 * u, 0, -85 * u); ctx.quadraticCurveTo(18 * u, -86 * u, 19 * u, -66 * u);
    ctx.lineTo(14 * u, -70 * u); ctx.lineTo(9 * u, -66 * u); ctx.lineTo(3 * u, -71 * u); ctx.lineTo(-3 * u, -66 * u); ctx.lineTo(-9 * u, -71 * u); ctx.lineTo(-14 * u, -67 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
  }
  if (n.peinado === "rizos") {
    ctx.fillStyle = c.hair; for (let i = 0; i < 9; i++) { const ang = Math.PI * (1.05 + 0.9 * i / 8); ctx.beginPath(); ctx.arc(Math.cos(ang) * 17.5 * u, (-62 + Math.sin(ang) * 20 * 1.02) * u, 5.4 * u, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); }
  }
  if (n.peinado === "coleta" || n.peinado === "trenzas") { ctx.fillStyle = n.lazoColor; ctx.beginPath(); ctx.arc(n.peinado === "coleta" ? -20 * u : 0, n.peinado === "coleta" ? -56 * u : -88 * u, 2.4 * u, 0, Math.PI * 2); if (n.peinado === "coleta") { ctx.fill(); ctx.stroke(); } }
  if (n.lazo) {   // lazo en el pelo
    ctx.fillStyle = n.lazoColor; [-1, 1].forEach((k) => { ctx.beginPath(); ctx.moveTo(10 * u, -82 * u); ctx.lineTo(10 * u + k * 9 * u + 6 * u, -88 * u); ctx.lineTo(10 * u + k * 9 * u + 6 * u, -76 * u); ctx.closePath(); ctx.fill(); ctx.stroke(); });
    ctx.beginPath(); ctx.arc(16 * u, -82 * u, 2.4 * u, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  }
  const col = n.sombreroColor;
  if (n.sombrero === "boina") {
    ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(-2 * u, -78 * u, 24 * u, 9 * u, -0.12, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-2 * u, -87 * u); ctx.lineTo(-2 * u, -91 * u); ctx.stroke();
  } else if (n.sombrero === "casco") {
    ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-21 * u, -68 * u); ctx.bezierCurveTo(-22 * u, -96 * u, 22 * u, -96 * u, 21 * u, -68 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
    rr(ctx, -25 * u, -71 * u, 50 * u, 5 * u, 2 * u); ctx.fill(); ctx.stroke(); rr(ctx, -3.5 * u, -94 * u, 7 * u, 22 * u, 2 * u); ctx.fillStyle = "rgba(255,255,255,0.28)"; ctx.fill(); ctx.stroke();
  } else if (n.sombrero === "corona") {
    ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-15 * u, -73 * u); ctx.lineTo(-16 * u, -90 * u); ctx.lineTo(-8 * u, -81 * u); ctx.lineTo(0, -93 * u); ctx.lineTo(8 * u, -81 * u); ctx.lineTo(16 * u, -90 * u); ctx.lineTo(15 * u, -73 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillStyle = "#d63031"; ctx.beginPath(); ctx.arc(0, -78 * u, 2.2 * u, 0, Math.PI * 2); ctx.fill();
  } else if (n.sombrero === "pamela") {
    ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(0, -72 * u, 36 * u, 8 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    rr(ctx, -13 * u, -88 * u, 26 * u, 18 * u, 8 * u); ctx.fill(); ctx.stroke(); ctx.fillStyle = "rgba(255,255,255,0.45)"; ctx.fillRect(-13 * u, -78 * u, 26 * u, 4 * u);
  } else if (n.sombrero === "bandana") {
    ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-19.5 * u, -66 * u); ctx.quadraticCurveTo(0, -88 * u, 19.5 * u, -66 * u); ctx.lineTo(19.5 * u, -72 * u); ctx.quadraticCurveTo(0, -94 * u, -19.5 * u, -72 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(19 * u, -69 * u); ctx.lineTo(30 * u, -62 * u); ctx.lineTo(27 * u, -72 * u); ctx.lineTo(31 * u, -78 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
  } else if (n.sombrero === "gorra") {
    ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-19.5 * u, -68 * u); ctx.bezierCurveTo(-20 * u, -93 * u, 20 * u, -93 * u, 19.5 * u, -68 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(8 * u, -69 * u); ctx.lineTo(31 * u, -66 * u); ctx.lineTo(30 * u, -62.5 * u); ctx.lineTo(8 * u, -65 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(0, -86.5 * u, 1.6 * u, 0, Math.PI * 2); ctx.fillStyle = "rgba(255,255,255,0.7)"; ctx.fill();
  } else if (n.sombrero === "sombrero") {
    ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(0, -73 * u, 31 * u, 6.5 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    rr(ctx, -14 * u, -96 * u, 28 * u, 25 * u, 9 * u); ctx.fill(); ctx.stroke();
    ctx.fillStyle = "rgba(0,0,0,0.35)"; ctx.fillRect(-14 * u, -78 * u, 28 * u, 5 * u);
  } else if (n.sombrero === "gorro") {
    ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-20.5 * u, -66 * u); ctx.bezierCurveTo(-23 * u, -96 * u, 23 * u, -96 * u, 20.5 * u, -66 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
    rr(ctx, -21 * u, -73 * u, 42 * u, 8 * u, 3 * u); ctx.fillStyle = "rgba(255,255,255,0.28)"; ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(0, -93.5 * u, 5.2 * u, 0, Math.PI * 2); ctx.fillStyle = col; ctx.fill(); ctx.stroke();
  } else if (n.sombrero === "chistera") {
    ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(0, -72 * u, 25 * u, 5.5 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    rr(ctx, -12.5 * u, -108 * u, 25 * u, 36 * u, 3 * u); ctx.fill(); ctx.stroke();
    ctx.fillStyle = "rgba(255,255,255,0.35)"; ctx.fillRect(-12.5 * u, -81 * u, 25 * u, 5 * u);
  }
  if (n.auriculares) {   // cascos grandes con diadema
    ctx.strokeStyle = INK; ctx.lineWidth = 3.2 * u; ctx.beginPath(); ctx.arc(0, -62 * u, 23 * u, Math.PI * 1.08, Math.PI * 1.92); ctx.stroke();
    ctx.fillStyle = "#2d3436"; ctx.lineWidth = 1.6 * u; [-1, 1].forEach((k) => { rr(ctx, k * 22 * u - 4 * u, -67 * u, 8 * u, 14 * u, 3 * u); ctx.fill(); ctx.stroke(); });
  }
  if (n.mascarilla) {   // mascarilla quirúrgica sobre nariz y boca, con gomas a las orejas
    ctx.strokeStyle = "rgba(0,0,0,0.5)"; ctx.lineWidth = 1 * u; [-1, 1].forEach((k) => { ctx.beginPath(); ctx.moveTo(k * 14 * u, -55 * u); ctx.lineTo(k * 19 * u, -58 * u); ctx.moveTo(k * 14 * u, -45 * u); ctx.lineTo(k * 18.5 * u, -52 * u); ctx.stroke(); });
    ctx.fillStyle = "#cfe8f3"; ctx.lineWidth = 1.4 * u; ctx.strokeStyle = INK; ctx.beginPath(); ctx.moveTo(-14 * u, -56 * u); ctx.quadraticCurveTo(0, -60 * u, 14 * u, -56 * u); ctx.lineTo(13 * u, -44 * u); ctx.quadraticCurveTo(0, -38 * u, -13 * u, -44 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.strokeStyle = "rgba(0,0,0,0.25)"; [-50, -47, -44.5].forEach((y) => { ctx.beginPath(); ctx.moveTo(-12 * u, y * u); ctx.quadraticCurveTo(0, (y + 3) * u, 12 * u, y * u); ctx.stroke(); });
  }
}
// cuello y ropa extra del editor (se pintan encima del torso, debajo de los brazos cercanos / sobre el cuello)
function rasgosRopa(ctx, u, n, c, b) {
  const col = n.ropaExtraColor; ctx.lineJoin = "round"; ctx.strokeStyle = INK; ctx.lineWidth = 1.5 * u;
  if (n.ropaExtra === "delantal") {
    ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-9 * u, -39 * u); ctx.lineTo(9 * u, -39 * u); ctx.lineTo(18 * u * b, -2 * u); ctx.lineTo(-18 * u * b, -2 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
    rr(ctx, -7 * u, -17 * u, 14 * u, 9 * u, 2 * u); ctx.stroke(); ctx.beginPath(); ctx.moveTo(-9 * u, -39 * u); ctx.lineTo(-5 * u, -47 * u); ctx.moveTo(9 * u, -39 * u); ctx.lineTo(5 * u, -47 * u); ctx.stroke();
  } else if (n.ropaExtra === "tirantes") {
    ctx.fillStyle = col; [-1, 1].forEach((k) => { ctx.beginPath(); ctx.moveTo(k * 7 * u, -42 * u); ctx.lineTo(k * 12 * u, -42 * u); ctx.lineTo(k * 12 * u * b, -2 * u); ctx.lineTo(k * 7 * u * b, -2 * u); ctx.closePath(); ctx.fill(); ctx.stroke(); });
  } else if (n.ropaExtra === "bata") {
    ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-22 * u * b, 0); ctx.lineTo(-24 * u * b, -26 * u); ctx.quadraticCurveTo(-22 * u, -42 * u, -10 * u, -42 * u); ctx.lineTo(-5 * u, -42 * u); ctx.lineTo(0, -14 * u); ctx.lineTo(5 * u, -42 * u); ctx.lineTo(10 * u, -42 * u);
    ctx.quadraticCurveTo(22 * u, -42 * u, 24 * u * b, -26 * u); ctx.lineTo(22 * u * b, 0); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillStyle = INK; [-30, -22, -14].forEach((y) => { ctx.beginPath(); ctx.arc(0, (y + 14) * u * 0.9, 1.2 * u, 0, Math.PI * 2); ctx.fill(); });
  } else if (n.ropaExtra === "chaqueta") {
    ctx.fillStyle = col; [-1, 1].forEach((k) => { ctx.beginPath(); ctx.moveTo(k * 24 * u * b, -26 * u); ctx.quadraticCurveTo(k * 22 * u, -42 * u, k * 10 * u, -42 * u); ctx.lineTo(k * 3 * u, -40 * u); ctx.lineTo(k * 2.5 * u, -2 * u); ctx.lineTo(k * 22 * u * b, 0); ctx.closePath(); ctx.fill(); ctx.stroke(); });
  } else if (n.ropaExtra === "peto") {
    ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-10 * u, -36 * u); ctx.lineTo(10 * u, -36 * u); ctx.lineTo(21 * u * b, -2 * u); ctx.lineTo(-21 * u * b, -2 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
    [-1, 1].forEach((k) => { ctx.beginPath(); ctx.moveTo(k * 7 * u, -36 * u); ctx.lineTo(k * 9 * u, -45 * u); ctx.lineTo(k * 12 * u, -45 * u); ctx.lineTo(k * 10.5 * u, -36 * u); ctx.closePath(); ctx.fill(); ctx.stroke(); });
    rr(ctx, -6 * u, -30 * u, 12 * u, 8 * u, 2 * u); ctx.stroke();
  }
}
function rasgosCuello(ctx, u, n, c) {   // bufanda, pajarita, collar o pañuelo (encima del cuello)
  const col = n.cuelloColor; ctx.lineJoin = "round"; ctx.strokeStyle = INK; ctx.lineWidth = 1.5 * u;
  if (n.cuello === "bufanda") { ctx.fillStyle = col; rr(ctx, -10 * u, -49 * u, 20 * u, 8.5 * u, 3.5 * u); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.moveTo(3 * u, -42 * u); ctx.lineTo(10 * u, -42 * u); ctx.lineTo(11 * u, -22 * u); ctx.lineTo(4 * u, -22 * u); ctx.closePath(); ctx.fill(); ctx.stroke(); }
  else if (n.cuello === "pajarita") { ctx.fillStyle = col; [-1, 1].forEach((k) => { ctx.beginPath(); ctx.moveTo(0, -42 * u); ctx.lineTo(k * 9 * u, -47 * u); ctx.lineTo(k * 9 * u, -37 * u); ctx.closePath(); ctx.fill(); ctx.stroke(); }); ctx.beginPath(); ctx.arc(0, -42 * u, 2.2 * u, 0, Math.PI * 2); ctx.fill(); ctx.stroke(); }
  else if (n.cuello === "collar") { ctx.strokeStyle = col; ctx.lineWidth = 1.8 * u; ctx.beginPath(); ctx.arc(0, -42 * u, 8 * u, 0.15, Math.PI - 0.15); ctx.stroke(); ctx.fillStyle = col; ctx.beginPath(); ctx.arc(0, -34 * u, 2.4 * u, 0, Math.PI * 2); ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 1 * u; ctx.stroke(); }
  else if (n.cuello === "panuelo") { ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-9 * u, -46 * u); ctx.lineTo(9 * u, -46 * u); ctx.lineTo(0, -31 * u); ctx.closePath(); ctx.fill(); ctx.stroke(); }
}
export const EXPRESSIONS = [["neutral", "Neutral"], ["feliz", "Feliz"], ["enfadado", "Enfadado"], ["sorprendido", "Sorprendido"], ["cansado", "Cansado"], ["chulo", "Chulo"], ["triste", "Triste"]];

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));

export function rr(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}
function fillStroke(ctx, fill, lw) {
  ctx.fillStyle = fill;
  ctx.fill();
  ctx.lineWidth = lw;
  ctx.strokeStyle = INK;
  ctx.stroke();
}
// parpadeo determinista (franjas con azar fijo por semilla; ver animacion.js)
const blinkAmount = (t, seed) => parpadeo(t, seed);

// ---------- ojos y boca humanos ----------
function humanEyes(ctx, u, expr, blink, lookX, n) {
  const ey = -64 * u, ko = n ? n.ojos : 1, iris = n ? n.iris : INK, grosor = n ? { gruesas: 4.2, finas: 1.3, normales: 2.4 }[n.cejas] : 2.4;
  [-1, 1].forEach((s) => {
    const ex = s * 8 * u;
    const open = (expr === "cansado" ? 0.45 : expr === "sorprendido" ? 1.3 : expr === "chulo" ? 0.6 : 1) * (1 - blink);
    ctx.save();
    ctx.beginPath();
    ctx.ellipse(ex, ey, 4.6 * u * ko, Math.max(0.4, 5.4 * u * ko * open), 0, 0, Math.PI * 2);
    fillStroke(ctx, n && n.ojosRojos ? "#f3c6c6" : "#ffffff", 1.4 * u);
    if (n && n.ojosRojos && open > 0.15) {   // ojos enrojecidos: venillas rojas desde los lados
      ctx.save(); ctx.clip(); ctx.strokeStyle = "rgba(205,40,50,0.85)"; ctx.lineWidth = 0.7 * u; ctx.lineCap = "round";
      [[-1, -0.55, 0.2], [-1, 0.1, 0.5], [-1, 0.6, 0.15], [1, -0.4, 0.25], [1, 0.2, 0.55], [1, 0.7, 0.1]].forEach(([q, yy, ee]) => {
        ctx.beginPath(); ctx.moveTo(ex + q * 4.8 * u * ko, ey + yy * 5 * u * ko); ctx.quadraticCurveTo(ex + q * 3 * u * ko, ey + (yy + ee) * 5 * u * ko, ex + q * 1.5 * u * ko, ey + (yy + ee * 1.6) * 4.6 * u * ko); ctx.stroke();
      });
      ctx.restore();
    }
    if (open > 0.15) {
      ctx.beginPath();
      ctx.arc(ex + lookX * 1.6 * u, ey + 0.6 * u, 2.3 * u * ko * Math.min(1, open + 0.2), 0, Math.PI * 2);
      ctx.fillStyle = iris;
      ctx.fill();
      ctx.beginPath();
      ctx.arc(ex + lookX * 1.6 * u + 0.8 * u, ey - 0.4 * u, 0.7 * u, 0, Math.PI * 2);
      ctx.fillStyle = "#fff";
      ctx.fill();
      ctx.beginPath(); ctx.arc(ex + lookX * 1.6 * u - 0.9 * u, ey + 1.6 * u, 0.35 * u, 0, Math.PI * 2); ctx.fill();
    }
    ctx.restore();
    ctx.strokeStyle = INK; ctx.lineWidth = 2 * u; ctx.lineCap = "round";   // párpado de arriba
    ctx.beginPath(); ctx.ellipse(ex, ey, 4.6 * u * ko, Math.max(0.4, 5.4 * u * ko * open), 0, Math.PI * 1.12, Math.PI * 1.88); ctx.stroke();
    // cejas
    const tilt = { enfadado: 0.35, triste: -0.3, sorprendido: 0, chulo: s === 1 ? 0.25 : -0.1, cansado: -0.1 }[expr] || 0.05;
    const by = ey - (expr === "sorprendido" ? 10.5 : 8) * u;
    ctx.save();
    ctx.translate(ex, by);
    ctx.rotate(s * tilt);
    ctx.lineCap = "round";
    ctx.lineWidth = grosor * u;
    ctx.strokeStyle = INK;
    ctx.beginPath();
    ctx.moveTo(-4.5 * u, 0);
    ctx.quadraticCurveTo(0, -1.6 * u, 4.5 * u, 0);
    ctx.stroke();
    ctx.restore();
  });
}
function humanMouth(ctx, u, expr, f, mustache, gapTeeth) {
  const my = -50 * u;
  const open = f.open;
  ctx.save();
  if (open > 0.06) {
    const h = (2 + open * 9) * u, w = 8.5 * f.wide * u;
    ctx.beginPath();
    ctx.ellipse(0, my + h * 0.25, w, h * 0.6, 0, 0, Math.PI * 2);
    fillStroke(ctx, "#5a1520", 1.4 * u);
    ctx.save();
    ctx.clip();
    if (f.tongue > 0.05) {
      ctx.beginPath();
      ctx.ellipse(0, my + h * (f.tongue >= 0.95 && open < 0.7 ? 0.45 : 0.75), w * 0.6, h * 0.35 * (0.45 + 0.55 * f.tongue), 0, 0, Math.PI * 2);
      ctx.fillStyle = "#e0606a";
      ctx.fill();
    }
    if (f.teeth > 0.2) {
      ctx.fillStyle = "#fff";
      if (gapTeeth) {
        // le faltan todos los dientes salvo 3: solo 3 piezas sueltas con huecos entre ellas
        [-0.55, 0, 0.55].forEach((p) => ctx.fillRect(w * p - w * 0.11, my - h * 0.4, w * 0.22, h * 0.22));
      } else {
        ctx.fillRect(-w * 0.7, my - h * 0.4, w * 1.4, h * 0.22 * (0.6 + 0.4 * f.teeth));
      }
    }
    if (f.lipBite > 0.5) { // F / V: el labio de abajo sube bajo los dientes de arriba
      ctx.fillStyle = "#d98074";
      ctx.fillRect(-w, my + h * 0.2, w * 2, h * 0.7);
    }
    ctx.restore();
  } else if (f.press > 0.5) {
    // labios apretados (P, B, M)
    ctx.lineCap = "round"; ctx.lineWidth = 2.6 * u; ctx.strokeStyle = INK;
    ctx.beginPath(); ctx.moveTo(-5.5 * u, my + 0.3 * u); ctx.lineTo(5.5 * u, my + 0.3 * u); ctx.stroke();
  } else {
    const curve = { feliz: 4, chulo: 2.5, enfadado: -2.5, triste: -3.5, cansado: -1, sorprendido: 0 }[expr] ?? 1;
    ctx.lineCap = "round";
    ctx.lineWidth = 2.2 * u;
    ctx.strokeStyle = INK;
    ctx.beginPath();
    if (expr === "sorprendido") { ctx.ellipse(0, my, 2.6 * u, 3.4 * u, 0, 0, Math.PI * 2); ctx.fillStyle = "#5a1520"; ctx.fill(); ctx.stroke(); }
    else if (expr === "chulo") { ctx.moveTo(-6 * u, my + 1 * u); ctx.quadraticCurveTo(0, my + 2 * u, 6 * u, my - 2 * u); ctx.stroke(); }
    else { ctx.moveTo(-6 * u, my); ctx.quadraticCurveTo(0, my + curve * u, 6 * u, my); ctx.stroke(); }
  }
  if (mustache) {
    ctx.beginPath();
    ctx.moveTo(-10 * u, my - 1 * u);
    ctx.quadraticCurveTo(-5 * u, my - 7 * u, 0, my - 4.5 * u);
    ctx.quadraticCurveTo(5 * u, my - 7 * u, 10 * u, my - 1 * u);
    ctx.quadraticCurveTo(5 * u, my - 3.2 * u, 0, my - 2.6 * u);
    ctx.quadraticCurveTo(-5 * u, my - 3.2 * u, -10 * u, my - 1 * u);
    fillStroke(ctx, "#2a1c14", 1.2 * u);
  }
  ctx.restore();
}

// brazo de dos tramos (hombro-codo-mano) con la pose de emoción y el gesto al hablar
function limb(ctx, x0, y0, x1, y1, w, fill, ol) {
  ctx.save(); ctx.lineCap = "round"; ctx.lineJoin = "round";
  ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1);
  ctx.strokeStyle = INK; ctx.lineWidth = w + 2 * ol; ctx.stroke();
  ctx.strokeStyle = fill; ctx.lineWidth = w; ctx.stroke();
  ctx.restore();
}
// acabado 25/12/2026: miembro de una pieza (contorno de los dos tramos primero y relleno después: sin costura en codo ni rodilla)
function miembro(ctx, tramos, ol) {
  ctx.save(); ctx.lineCap = "round"; ctx.lineJoin = "round";
  for (const [x0, y0, x1, y1, w] of tramos) { ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.strokeStyle = INK; ctx.lineWidth = w + 2 * ol; ctx.stroke(); }
  for (const [x0, y0, x1, y1, w, fill] of tramos) {
    ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.strokeStyle = fill; ctx.lineWidth = w; ctx.stroke();
    const d = Math.hypot(x1 - x0, y1 - y0) || 1, nx = (y1 - y0) / d, ny = -(x1 - x0) / d, k = (nx > 0 ? 1 : -1) * w * 0.27;   // sombra en el lado derecho
    ctx.beginPath(); ctx.moveTo(x0 + nx * k, y0 + ny * k); ctx.lineTo(x1 + nx * k, y1 + ny * k); ctx.strokeStyle = "rgba(20,16,50,0.16)"; ctx.lineWidth = w * 0.36; ctx.stroke();
  }
  ctx.restore();
}
// mano con pulgar y dedos marcados, orientada como el antebrazo
function mano(ctx, u, x, y, ang, r, s, piel) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang - Math.PI / 2);
  ctx.beginPath(); ctx.ellipse(-s * r * 0.85 * u, -r * 0.1 * u, r * 0.42 * u, r * 0.72 * u, s * 0.6, 0, Math.PI * 2); fillStroke(ctx, piel, 1.4 * u);
  ctx.beginPath(); ctx.ellipse(0, r * 0.3 * u, r * 0.95 * u, r * 1.12 * u, 0, 0, Math.PI * 2); fillStroke(ctx, piel, 1.6 * u);
  ctx.strokeStyle = "rgba(30,20,30,0.55)"; ctx.lineWidth = 0.9 * u; ctx.lineCap = "round";
  [-0.34, 0.14, 0.55].forEach((k) => { ctx.beginPath(); ctx.moveTo(k * r * u * s, r * 1.38 * u); ctx.lineTo(k * r * u * s, r * 0.72 * u); ctx.stroke(); });
  ctx.restore();
}
function drawArm(ctx, u, st, s, sx, sy, o) {
  const { a, f } = brazo(st.pose, s, st.t, st.talk, st.energia, st.seed);
  const L = extremidad(s, a, f, o.A * u, o.B * u);
  ctx.save(); ctx.translate(sx, sy);
  miembro(ctx, [[0, 0, L.ex, L.ey, o.w * u, o.upper], [L.ex, L.ey, L.hx, L.hy, o.w2 * u, o.fore]], 1.7 * u);
  if (o.franja) { ctx.strokeStyle = o.franja; ctx.lineWidth = 1.7 * u; ctx.lineCap = "round"; ctx.lineJoin = "round"; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(L.ex, L.ey); ctx.lineTo(L.hx * 0.9 + L.ex * 0.1, L.hy * 0.9 + L.ey * 0.1); ctx.stroke(); }
  if (o.upper !== o.fore) {   // puño de la manga
    const d = Math.hypot(L.ex, L.ey) || 1, nx = L.ey / d * o.w * 0.55 * u, ny = -L.ex / d * o.w * 0.55 * u;
    ctx.strokeStyle = INK; ctx.lineWidth = 1.4 * u; ctx.beginPath(); ctx.moveTo(L.ex + nx, L.ey + ny); ctx.lineTo(L.ex - nx, L.ey - ny); ctx.stroke();
  }
  mano(ctx, u, L.hx, L.hy, Math.atan2(L.hy - L.ey, L.hx - L.ex), o.hand, s, o.handFill);
  ctx.restore();
}
function drawLegs(ctx, c, u, st, hipY, L) {
  // dos piernas rectas y naturales (geometriaPiernas): la cadera sube/baja con la respiración y los pies se quedan en el suelo
  const human = c.kind === "human";
  const pant = human ? c.pants || "#3d4350" : c.body2, shoe = human ? c.shoes || "#222" : c.body, w = (human ? 11 : 6.4) * u;
  geometriaPiernas({ human, hipY: hipY / u, pieY: -3 }).forEach((g) => {
    if (c.bermudas) {
      // bermudas: pierna al aire desde la cadera y el pantalón hasta la rodilla, con el bajo marcado
      miembro(ctx, [[g.hx * u, g.hy * u, g.kx * u, g.ky * u, w * 0.72, c.skin], [g.kx * u, g.ky * u, g.fx * u, g.fy * u, w * 0.72, c.skin]], 1.8 * u);
      const largo = Math.hypot(g.kx - g.hx, g.ky - g.hy) * 0.9 * u;
      ctx.save(); ctx.translate(g.hx * u, g.hy * u); ctx.rotate(Math.atan2(g.ky - g.hy, g.kx - g.hx) - Math.PI / 2);
      ctx.fillStyle = pant; ctx.strokeStyle = INK; ctx.lineWidth = 1.8 * u; ctx.lineJoin = "round";
      ctx.beginPath(); ctx.moveTo(-w * 0.55, -3 * u); ctx.lineTo(w * 0.55, -3 * u); ctx.lineTo(w * 0.66, largo); ctx.lineTo(-w * 0.66, largo); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(-w * 0.63, largo - 3.2 * u); ctx.lineTo(w * 0.63, largo - 3.2 * u); ctx.stroke(); ctx.restore();
    } else {
      miembro(ctx, [[g.hx * u, g.hy * u, g.kx * u, g.ky * u, w, pant], [g.kx * u, g.ky * u, g.fx * u, g.fy * u, w * 0.95, pant]], 1.8 * u);
      if (c.franjas) { ctx.strokeStyle = c.franjas; ctx.lineWidth = 1.7 * u; ctx.lineCap = "round"; ctx.lineJoin = "round"; const ox = g.s * w * 0.26; ctx.beginPath(); ctx.moveTo(g.hx * u + ox, g.hy * u); ctx.lineTo(g.kx * u + ox, g.ky * u); ctx.lineTo(g.fx * u + ox, g.fy * u - 2 * u); ctx.stroke(); }
    }
    ctx.save(); ctx.translate(g.fx * u + g.s * 2.6 * u, -2.2 * u); ctx.rotate(g.shoeRot);
    ctx.beginPath(); ctx.ellipse(0, 0, (human ? 8.2 : 7) * u, 4 * u, 0, 0, Math.PI * 2); fillStroke(ctx, shoe, 1.8 * u);
    if (human) {
      ctx.strokeStyle = "rgba(235,232,220,0.75)"; ctx.lineWidth = 1.2 * u; ctx.lineCap = "round"; ctx.beginPath(); ctx.ellipse(0, 0.2 * u, 7 * u, 2.6 * u, 0, 0.25, Math.PI - 0.25); ctx.stroke();
      ctx.beginPath(); ctx.ellipse(g.s * 2 * u, -1.7 * u, 2.6 * u, 0.9 * u, 0, 0, Math.PI * 2); ctx.fillStyle = "rgba(255,255,255,0.28)"; ctx.fill();
    }
    ctx.restore();
  });
}

// capa de atrás de la melena de Jambo: masa de pelo detrás de la cabeza que baja por la espalda; las puntas oscilan con el balanceo, el rebote y la cabeza
export function drawMelenaAtras(ctx, c, u, st) {
  const sw = st.melenaSway * u, k = 1.35;
  ctx.save();
  ctx.translate(0, -47 * u); ctx.rotate(st.headRot * 0.5); ctx.translate(0, 47 * u);
  ctx.fillStyle = "#1d1d1d"; ctx.strokeStyle = INK; ctx.lineWidth = 1.5 * u; ctx.lineJoin = "round";
  ctx.beginPath(); ctx.moveTo(-23 * u, -70 * u);
  ctx.bezierCurveTo(-30 * u, -98 * u, 30 * u, -98 * u, 23 * u, -70 * u);
  ctx.quadraticCurveTo(33 * u + sw * 0.3, -50 * u, 31 * u + sw * 0.7, -24 * u);
  [[28, -10, 1], [22, -19, 1], [16, -8, 1], [9, -17, 0.9], [2, -9, 0.9], [-5, -17, 0.9], [-12, -8, 1], [-19, -19, 1], [-26, -10, 1]].forEach(([x, y, m]) => ctx.lineTo(x * u + sw * m * k, y * u));
  ctx.lineTo(-31 * u + sw * 0.7, -24 * u); ctx.quadraticCurveTo(-33 * u + sw * 0.3, -50 * u, -23 * u, -70 * u);
  ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.strokeStyle = "rgba(255,255,255,0.2)"; ctx.lineWidth = 1.4 * u; ctx.lineCap = "round";
  [-20, -10, 0, 10, 20].forEach((x, i) => { ctx.beginPath(); ctx.moveTo(x * u, -76 * u); ctx.quadraticCurveTo(x * 1.3 * u + sw * 0.3, -50 * u, x * 1.2 * u + sw * (0.6 + i * 0.05), -16 * u); ctx.stroke(); });
  ctx.restore();
}

// barba de Felipe: cerrada, de patilla a patilla, con la boca despejada para que se lea al hablar
export function barbaPoblada(ctx, u, color) {
  ctx.save(); ctx.lineJoin = "round"; ctx.fillStyle = color; ctx.strokeStyle = INK; ctx.lineWidth = 1.6 * u;
  ctx.beginPath(); ctx.moveTo(-19 * u, -65 * u);
  [[-21, -53], [-18.5, -45], [-15.5, -45.5], [-12.5, -39], [-8, -41], [-3.5, -36.5], [1, -40], [6, -37.5], [9.5, -41.5], [14.5, -40], [15.5, -45.5], [19.5, -46], [20.5, -54], [19, -65]].forEach(([x, y]) => ctx.lineTo(x * u, y * u));
  ctx.lineTo(16 * u, -63 * u); ctx.quadraticCurveTo(13 * u, -52 * u, 7 * u, -54.5 * u); ctx.quadraticCurveTo(0, -57 * u, -7 * u, -54.5 * u); ctx.quadraticCurveTo(-13 * u, -52 * u, -16 * u, -63 * u);
  ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.ellipse(0, -49.3 * u, 8.6 * u, 4.6 * u, 0, 0, Math.PI * 2); ctx.fillStyle = "#e9b48f"; ctx.fill();
  ctx.restore();
}
// pelo sin peinar de Felipe: mechones disparados en la coronilla y un remolino a un lado
export function pelosRevueltos(ctx, u, color) {
  ctx.save(); ctx.lineJoin = "round"; ctx.fillStyle = color; ctx.strokeStyle = INK; ctx.lineWidth = 1.5 * u;
  ctx.beginPath(); ctx.moveTo(-18 * u, -72 * u);
  [[-27, -80], [-17, -80], [-20, -93], [-9, -85], [-6, -97], [1, -86], [9, -95], [10, -84], [23, -89], [16, -79], [26, -73], [18, -71]].forEach(([x, y]) => ctx.lineTo(x * u, y * u));
  ctx.quadraticCurveTo(10 * u, -80 * u, -1 * u, -77 * u); ctx.lineTo(-4 * u, -70 * u); ctx.lineTo(-8 * u, -77 * u); ctx.quadraticCurveTo(-14 * u, -77 * u, -18 * u, -72 * u);
  ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.lineCap = "round"; ctx.beginPath(); ctx.moveTo(3 * u, -92 * u); ctx.quadraticCurveTo(9 * u, -106 * u, 17 * u, -101 * u); ctx.stroke();
  ctx.restore();
}

// sombra lateral, pliegues, cuello y bajo de la prenda
function acabadoTorso(ctx, u, b, c) {
  ctx.save(); ctx.beginPath(); ctx.moveTo(-22 * u * b, 0); ctx.lineTo(-24 * u * b, -26 * u); ctx.quadraticCurveTo(-22 * u, -42 * u, -10 * u, -42 * u); ctx.lineTo(10 * u, -42 * u);
  ctx.quadraticCurveTo(22 * u, -42 * u, 24 * u * b, -26 * u); ctx.lineTo(22 * u * b, 0); ctx.closePath(); ctx.clip();
  ctx.fillStyle = "rgba(20,16,50,0.17)"; ctx.beginPath(); ctx.moveTo(14 * u * b, -44 * u); ctx.quadraticCurveTo(10 * u * b, -20 * u, 15 * u * b, 2 * u); ctx.lineTo(30 * u * b, 2 * u); ctx.lineTo(30 * u * b, -44 * u); ctx.fill();
  ctx.fillStyle = "rgba(255,255,255,0.12)"; ctx.beginPath(); ctx.ellipse(-14 * u * b, -31 * u, 4 * u, 10 * u, 0.5, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = "rgba(20,16,30,0.4)"; ctx.lineWidth = 1.1 * u; ctx.lineCap = "round";
  ctx.beginPath(); ctx.moveTo(-22 * u * b, -3.5 * u); ctx.quadraticCurveTo(0, -1.5 * u, 22 * u * b, -3.5 * u); ctx.stroke();   // bajo
  [-1, 1].forEach((k) => { ctx.beginPath(); ctx.moveTo(k * 17 * u * b, -27 * u); ctx.quadraticCurveTo(k * 13 * u * b, -23 * u, k * 12 * u * b, -17 * u); ctx.stroke(); });   // pliegues
  if (!c.suit && !c.scruffy && !c.chaleco && !c.tie) { ctx.beginPath(); ctx.moveTo(-8.5 * u, -41.5 * u); ctx.quadraticCurveTo(0, -33.5 * u, 8.5 * u, -41.5 * u); ctx.stroke(); }   // cuello redondo
  ctx.restore();
}
// accesorios de los personajes nuevos: los de detrás, los del torso y los de la cabeza
export function accAtras(ctx, u, c) {
  if (c.mochila) [-1, 1].forEach((k) => { rr(ctx, k * 21 * u - 8 * u, -40 * u, 16 * u, 30 * u, 6 * u); fillStroke(ctx, "#b8322a", 1.8 * u); });
}
export function accTorso(ctx, u, b, c) {
  ctx.lineJoin = "round"; ctx.strokeStyle = INK; ctx.lineWidth = 1.5 * u;
  if (c.mochila) [-1, 1].forEach((k) => { ctx.beginPath(); ctx.moveTo(k * 8 * u, -41.5 * u); ctx.lineTo(k * 13 * u, -41 * u); ctx.lineTo(k * 15 * u * b, -12 * u); ctx.lineTo(k * 10.5 * u * b, -12 * u); ctx.closePath(); fillStroke(ctx, "#b8322a", 1.4 * u); });
  if (c.chandal) {
    ctx.beginPath(); ctx.moveTo(0, -40 * u); ctx.lineTo(0, -1 * u); ctx.stroke();
    ctx.fillStyle = "#fff"; [-1, 1].forEach((k) => { ctx.beginPath(); ctx.moveTo(k * 12 * u, -41 * u); ctx.lineTo(k * 16 * u, -40 * u); ctx.lineTo(k * 20 * u * b, -3 * u); ctx.lineTo(k * 16 * u * b, -3 * u); ctx.closePath(); ctx.fill(); ctx.stroke(); });
    rr(ctx, -1.8 * u, -35 * u, 3.6 * u, 5 * u, 1.5 * u); fillStroke(ctx, "#d9d9e0", 1 * u);
  }
  if (c.chandalRuskis) {   // chaqueta de chándal entreabierta: camiseta blanca, cadena y cuello subido
    ctx.beginPath(); ctx.moveTo(-8 * u, -42 * u); ctx.lineTo(0, -23 * u); ctx.lineTo(8 * u, -42 * u); ctx.closePath(); fillStroke(ctx, "#f4f1ea", 1.4 * u);
    ctx.strokeStyle = "#d4af37"; ctx.lineWidth = 1.8 * u; ctx.beginPath(); ctx.moveTo(-5.5 * u, -41 * u); ctx.quadraticCurveTo(0, -27 * u, 5.5 * u, -41 * u); ctx.stroke(); ctx.strokeStyle = INK; ctx.lineWidth = 1.5 * u;
    [-1, 1].forEach((k) => { ctx.beginPath(); ctx.moveTo(k * 8 * u, -43 * u); ctx.lineTo(k * 15 * u, -40 * u); ctx.lineTo(k * 9 * u, -33 * u); ctx.lineTo(k * 3.5 * u, -32 * u); ctx.closePath(); fillStroke(ctx, c.shirt, 1.4 * u); });
    ctx.beginPath(); ctx.moveTo(0, -23 * u); ctx.lineTo(0, -1 * u); ctx.stroke();
  }
  if (c.capucha) {
    rr(ctx, -13 * u, -17 * u, 26 * u, 11 * u, 4 * u); ctx.stroke();
    [-1, 1].forEach((k) => { ctx.beginPath(); ctx.moveTo(k * 6 * u, -41 * u); ctx.lineTo(k * 9 * u, -26 * u); ctx.stroke(); });
  }
  if (c.prismaticos) {
    ctx.beginPath(); ctx.moveTo(-9 * u, -42 * u); ctx.lineTo(-7 * u, -25 * u); ctx.moveTo(9 * u, -42 * u); ctx.lineTo(7 * u, -25 * u); ctx.stroke();
    rr(ctx, -4 * u, -23 * u, 8 * u, 5 * u, 1.5 * u); fillStroke(ctx, "#3a3d47", 1.4 * u);
    [-1, 1].forEach((k) => { rr(ctx, k * 8 * u - 5 * u, -27 * u, 10 * u, 15 * u, 4 * u); fillStroke(ctx, "#262830", 1.6 * u); ctx.beginPath(); ctx.ellipse(k * 8 * u, -13 * u, 4 * u, 2.4 * u, 0, 0, Math.PI * 2); fillStroke(ctx, "#8fd3ff", 1.2 * u); });
  }
}
export function accDelante(ctx, u, c) {   // lo que lleva en la mano: va por delante de todo el torso
  if (c.pipas) {   // objeto propio de Sindy (ficha): la bolsa de pipas
    ctx.save(); ctx.translate(-24 * u, -13 * u); ctx.rotate(-0.14); ctx.lineJoin = "round";
    ctx.beginPath(); ctx.moveTo(-7 * u, -9 * u); [[-4.5, -12], [-2, -9], [1, -12], [3.5, -9], [6, -11], [8, 11], [-8, 11]].forEach(([x, y]) => ctx.lineTo(x * u, y * u)); ctx.closePath(); fillStroke(ctx, "#f2c230", 1.6 * u);
    rr(ctx, -5.5 * u, -5 * u, 11 * u, 6 * u, 2 * u); fillStroke(ctx, "#c0392b", 1.1 * u);
    ctx.fillStyle = "#3a2a1c"; [[-3, 5], [1, 7], [3, 4]].forEach(([x, y]) => { ctx.beginPath(); ctx.ellipse(x * u, y * u, 1.1 * u, 1.9 * u, 0.5, 0, Math.PI * 2); ctx.fill(); });
    ctx.restore();
  }
  if (c.rinonera) {
    ctx.save(); ctx.lineJoin = "round"; const b = c.belly || 1;
    ctx.beginPath(); ctx.moveTo(-23.5 * u * b, -15 * u); ctx.quadraticCurveTo(0, -9 * u, 23.5 * u * b, -15 * u); ctx.lineTo(23 * u * b, -10.5 * u); ctx.quadraticCurveTo(0, -4.5 * u, -23 * u * b, -10.5 * u); ctx.closePath(); fillStroke(ctx, "#15161c", 1.3 * u);
    rr(ctx, -15 * u, -17 * u, 30 * u, 17 * u, 7 * u); fillStroke(ctx, "#23252e", 1.8 * u);
    ctx.strokeStyle = "#d9d9e0"; ctx.lineWidth = 1.3 * u; ctx.beginPath(); ctx.moveTo(-11 * u, -10.5 * u); ctx.quadraticCurveTo(0, -8 * u, 11 * u, -10.5 * u); ctx.stroke();
    rr(ctx, 8.5 * u, -11.5 * u, 3 * u, 5 * u, 1 * u); fillStroke(ctx, "#d4af37", 0.9 * u);
    ctx.restore();
  }
}
export function accCapuchaAtras(ctx, u, c) {
  ctx.lineJoin = "round"; ctx.fillStyle = c.hair; ctx.strokeStyle = INK; ctx.lineWidth = 1.7 * u;
  if (c.melena) {   // Rosa: melena larga y cuidada
    ctx.beginPath(); ctx.moveTo(-19 * u, -74 * u); ctx.bezierCurveTo(-22 * u, -91 * u, 22 * u, -91 * u, 19 * u, -74 * u);
    ctx.bezierCurveTo(30 * u, -62 * u, 24 * u, -48 * u, 31 * u, -37 * u); ctx.quadraticCurveTo(20 * u, -31 * u, 12 * u, -40 * u); ctx.lineTo(-12 * u, -40 * u);
    ctx.quadraticCurveTo(-20 * u, -31 * u, -31 * u, -37 * u); ctx.bezierCurveTo(-24 * u, -48 * u, -30 * u, -62 * u, -19 * u, -74 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
  }
  if (c.coletaAlta) {   // Sindy: coleta alta que cae por un lado, con goma
    ctx.beginPath(); ctx.moveTo(8 * u, -80 * u); ctx.bezierCurveTo(26 * u, -103 * u, 44 * u, -74 * u, 31 * u, -46 * u); ctx.bezierCurveTo(31 * u, -62 * u, 25 * u, -74 * u, 14 * u, -73 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(16.5 * u, -81 * u, 3 * u, 5 * u, 0.75, 0, Math.PI * 2); fillStroke(ctx, "#2fb8a8", 1.4 * u);
  }
  if (c.capucha) { ctx.beginPath(); ctx.ellipse(0, -63 * u, 25.5 * u, 27 * u, 0, 0, Math.PI * 2); fillStroke(ctx, "#4a5732", 1.8 * u); }
}
export function accCabeza(ctx, u, c) {
  ctx.lineJoin = "round"; ctx.strokeStyle = INK; ctx.lineWidth = 1.6 * u;
  if (c.capucha) {
    ctx.beginPath(); ctx.moveTo(-23 * u, -48 * u); ctx.bezierCurveTo(-34 * u, -98 * u, 34 * u, -98 * u, 23 * u, -48 * u); ctx.lineTo(18 * u, -54 * u);
    ctx.bezierCurveTo(26 * u, -86 * u, -26 * u, -86 * u, -18 * u, -54 * u); ctx.closePath(); fillStroke(ctx, c.shirt, 1.8 * u);
  }
  if (c.ojoGrande) {   // un ojo bien abierto que no pierde detalle y la otra ceja caída
    ctx.beginPath(); ctx.arc(8 * u, -64 * u, 7.4 * u, 0, Math.PI * 2); fillStroke(ctx, "#fff", 1.7 * u);
    ctx.beginPath(); ctx.arc(8 * u, -63.5 * u, 3 * u, 0, Math.PI * 2); ctx.fillStyle = INK; ctx.fill(); ctx.beginPath(); ctx.arc(9.3 * u, -65 * u, 1.1 * u, 0, Math.PI * 2); ctx.fillStyle = "#fff"; ctx.fill();
    ctx.lineWidth = 2.6 * u; ctx.beginPath(); ctx.moveTo(2 * u, -74.5 * u); ctx.quadraticCurveTo(8 * u, -78 * u, 15 * u, -74 * u); ctx.stroke();
  }
  if (c.cinta) { ctx.beginPath(); ctx.moveTo(-19.5 * u, -71 * u); ctx.quadraticCurveTo(0, -81 * u, 19.5 * u, -71 * u); ctx.lineTo(19 * u, -77 * u); ctx.quadraticCurveTo(0, -88 * u, -19 * u, -77 * u); ctx.closePath(); fillStroke(ctx, "#d62f2f", 1.6 * u); }
  if (c.tupe) {
    ctx.beginPath(); ctx.moveTo(-15 * u, -79 * u); [[-16, -96], [-8, -87], [-5, -106], [2, -90], [10, -108], [11, -89], [21, -97], [16, -79]].forEach(([x, y]) => ctx.lineTo(x * u, y * u));
    ctx.quadraticCurveTo(0, -87 * u, -15 * u, -79 * u); fillStroke(ctx, c.hair, 1.6 * u);
  }
  if (c.gorraPlana) {
    ctx.beginPath(); ctx.moveTo(-22 * u, -73 * u); ctx.bezierCurveTo(-24 * u, -92 * u, 18 * u, -94 * u, 24 * u, -76 * u); ctx.quadraticCurveTo(2 * u, -80 * u, -22 * u, -73 * u); fillStroke(ctx, "#4a4a52", 1.7 * u);
    ctx.beginPath(); ctx.moveTo(8 * u, -78 * u); ctx.quadraticCurveTo(24 * u, -76 * u, 29 * u, -71 * u); ctx.quadraticCurveTo(18 * u, -73 * u, 6 * u, -75 * u); ctx.closePath(); fillStroke(ctx, "#3a3a42", 1.5 * u);
  }
  if (c.gafasSol) {
    [-1, 1].forEach((s) => { rr(ctx, s * 8 * u - 7 * u, -69.5 * u, 14 * u, 10 * u, 3.5 * u); fillStroke(ctx, "#14161f", 1.5 * u); ctx.strokeStyle = "rgba(255,255,255,0.6)"; ctx.lineWidth = 1.1 * u; ctx.beginPath(); ctx.moveTo(s * 8 * u - 4 * u, -67.5 * u); ctx.lineTo(s * 8 * u - 1 * u, -65 * u); ctx.stroke(); ctx.strokeStyle = INK; });
    ctx.lineWidth = 1.6 * u; ctx.beginPath(); ctx.moveTo(-1.5 * u, -66 * u); ctx.lineTo(1.5 * u, -66 * u); ctx.stroke();
  }
  if (c.gafasRedondas) { ctx.lineWidth = 1.9 * u; [-1, 1].forEach((s) => { ctx.beginPath(); ctx.arc(s * 8.2 * u, -64 * u, 7 * u, 0, Math.PI * 2); ctx.stroke(); }); ctx.beginPath(); ctx.moveTo(-1.2 * u, -65 * u); ctx.lineTo(1.2 * u, -65 * u); ctx.stroke(); }
}
function drawHuman(ctx, c, u, st) {
  const { expr, blink, t, lookX } = st;
  const nene = c.scruffy ? nivelNene : 0;
  if (nene >= 1) c = { ...c, shirt: CAMISETA_NENE[nene] };
  const b = c.belly || 1;
  const manga = c.suit ? "#3a3e4b" : c.shirt;
  const brazoHum = (s) => drawArm(ctx, u, st, s, s * 21 * u * b, -37 * u, { A: 15, B: 14, w: 10.5, w2: 8.6, hand: 5, upper: manga, fore: c.suit || c.mangaLarga ? manga : c.skin, franja: c.franjas, handFill: c.skin });
  if (c.scruffy && nene < 4) drawMelenaAtras(ctx, c, u, st); // melena larga que cae por detrás de los hombros
  accAtras(ctx, u, c);
  brazoHum(-1); // brazo lejano, detrás del torso
  // torso
  ctx.beginPath();
  ctx.moveTo(-22 * u * b, 0);
  ctx.lineTo(-24 * u * b, -26 * u);
  ctx.quadraticCurveTo(-22 * u, -42 * u, -10 * u, -42 * u);
  ctx.lineTo(10 * u, -42 * u);
  ctx.quadraticCurveTo(22 * u, -42 * u, 24 * u * b, -26 * u);
  ctx.lineTo(22 * u * b, 0);
  ctx.closePath();
  fillStroke(ctx, c.suit ? "#3a3e4b" : (c.chaleco || c.shirt), 2 * u);
  if (c.nuevo && c.nuevo.estampado !== "ninguno") {
    ctx.save(); ctx.clip(); ctx.fillStyle = c.nuevo.estampadoColor; ctx.globalAlpha = 0.55;
    if (c.nuevo.estampado === "rayas") for (let y = -40; y < 0; y += 7) ctx.fillRect(-30 * u * b, y * u, 60 * u * b, 3 * u);
    else for (let y = -37; y < 0; y += 8) for (let x = -20; x <= 20; x += 8) { ctx.beginPath(); ctx.arc((x + ((y / 8) % 2 ? 4 : 0)) * u * b, y * u, 1.6 * u, 0, Math.PI * 2); ctx.fill(); }
    ctx.restore();
  }
  if (c.chaleco) {
    // chaleco de punto abierto en uve sobre el polo, con botones y costuras
    ctx.beginPath(); ctx.moveTo(-8 * u, -42 * u); ctx.lineTo(0, -14 * u); ctx.lineTo(8 * u, -42 * u); ctx.closePath();
    fillStroke(ctx, c.shirt, 1.4 * u);
    ctx.fillStyle = INK;
    [-9, -4, 1].forEach((y) => { ctx.beginPath(); ctx.arc(0, y * u, 1.5 * u, 0, Math.PI * 2); ctx.fill(); });
    ctx.strokeStyle = "rgba(0,0,0,0.22)"; ctx.lineWidth = 1.1 * u;
    [-1, 1].forEach((k) => { ctx.beginPath(); ctx.moveTo(k * 14 * u * b, -36 * u); ctx.lineTo(k * 15 * u * b, -2 * u); ctx.stroke(); });
  }
  if (c.suit) {
    ctx.beginPath();
    ctx.moveTo(-8 * u, -42 * u); ctx.lineTo(0, -22 * u); ctx.lineTo(8 * u, -42 * u); ctx.closePath();
    fillStroke(ctx, "#f4f4f4", 1.4 * u);
  }
  // corbata (solo si el personaje la lleva; con ropa de ir por casa no hay)
  if (c.tie) {
    ctx.beginPath();
    ctx.moveTo(-3 * u, -41 * u); ctx.lineTo(3 * u, -41 * u); ctx.lineTo(4.5 * u, -18 * u); ctx.lineTo(0, -13 * u); ctx.lineTo(-4.5 * u, -18 * u); ctx.closePath();
    fillStroke(ctx, c.tie, 1.4 * u);
  }
  if (c.scruffy) {
    // cuello de la camiseta dado de sí (desde el nivel 2, en su sitio)
    ctx.beginPath(); ctx.moveTo(-9 * u, -42 * u); ctx.quadraticCurveTo(0, (nene >= 2 ? -36 : -30) * u, 9 * u, -42 * u); ctx.closePath();
    fillStroke(ctx, c.skin, 1.4 * u);
    if (nene >= 5) {
      // polo: solapas del cuello y dos botones
      [-1, 1].forEach((k) => { ctx.beginPath(); ctx.moveTo(k * 10 * u, -43 * u); ctx.lineTo(k * 1.2 * u, -35 * u); ctx.lineTo(k * 9 * u, -31 * u); ctx.lineTo(k * 14 * u, -40 * u); ctx.closePath(); fillStroke(ctx, "#2f6f9a", 1.3 * u); });
      ctx.fillStyle = INK; [-29, -24].forEach((y) => { ctx.beginPath(); ctx.arc(0, y * u, 1.1 * u, 0, Math.PI * 2); ctx.fill(); });
    }
  }
  if (c.scruffy && nene < 1) {
    // manchas
    ctx.fillStyle = "rgba(120,96,40,0.55)";
    [[-10, -22, 5, 3.2], [9, -12, 4, 5], [-3, -8, 3, 2.2]].forEach(([x, y, rx, ry]) => { ctx.beginPath(); ctx.ellipse(x * u, y * u, rx * u, ry * u, 0.4, 0, Math.PI * 2); ctx.fill(); });
    ctx.fillStyle = "rgba(30,30,30,0.35)";
    ctx.beginPath(); ctx.ellipse(12 * u, -27 * u, 3.2 * u, 2.2 * u, -0.3, 0, Math.PI * 2); ctx.fill();
  }
  if (c.scruffy && nene < 1) {
    // roto con la piel asomando
    ctx.beginPath(); ctx.moveTo(-15 * u, -14 * u); ctx.lineTo(-11 * u, -17 * u); ctx.lineTo(-9 * u, -13 * u); ctx.lineTo(-12 * u, -9 * u); ctx.lineTo(-16 * u, -11 * u); ctx.closePath();
    fillStroke(ctx, c.skin, 1.1 * u);
  }
  if (c.nuevo) rasgosRopa(ctx, u, c.nuevo, c, b);
  acabadoTorso(ctx, u, b, c);
  accTorso(ctx, u, b, c);
  // prenda con marca (opcional, solo si el personaje del spec lleva merch: true)
  if (st.merch) drawMerchChest(ctx, u, c.suit ? "#3a3e4b" : c.shirt, st.flip);
  if (!st.telefono) brazoHum(1); // brazo cercano, delante del torso
  accDelante(ctx, u, c);
  // cuello
  rr(ctx, -6 * u, -48 * u, 12 * u, 8 * u, 3 * u);
  fillStroke(ctx, c.skin, 1.6 * u);
  if (c.nuevo) rasgosCuello(ctx, u, c.nuevo, c);
  // cabeza
  ctx.save();
  ctx.translate(0, st.talk ? -Math.abs(Math.sin(t * 9)) * st.forma.open * 1.5 * u : 0);
  ctx.translate(0, -47 * u); ctx.rotate(st.headRot); ctx.translate(0, 47 * u); // la cabeza se inclina sobre el cuello
  if (c.cabezon) { ctx.translate(0, -47 * u); ctx.scale(c.cabezon, c.cabezon); ctx.translate(0, 47 * u); }
  accCapuchaAtras(ctx, u, c);
  if (c.nuevo && c.nuevo.cabeza !== 1) { ctx.translate(0, -47 * u); ctx.scale(c.nuevo.cabeza, c.nuevo.cabeza); ctx.translate(0, 47 * u); }
  if (c.nuevo) rasgosAtras(ctx, u, c.nuevo, c);
  // orejas
  const ko2 = c.nuevo ? c.nuevo.orejas : 1;
  [-1, 1].forEach((s) => { ctx.beginPath(); ctx.ellipse(s * (c.nuevo ? 18 + 1 * ko2 : 19) * u, -60 * u, 3.5 * u * ko2, 5 * u * ko2, 0, 0, Math.PI * 2); fillStroke(ctx, c.skin, 1.6 * u);
    if (c.nuevo && c.nuevo.pendientes) { ctx.beginPath(); ctx.arc(s * (18 + 1 * ko2) * u, (-60 + 5 * ko2 + 1.6) * u, 1.9 * u, 0, Math.PI * 2); ctx.fillStyle = c.nuevo.pendientesColor; ctx.fill(); ctx.lineWidth = 1 * u; ctx.strokeStyle = INK; ctx.stroke(); } });
  ctx.beginPath();
  ctx.ellipse(0, -62 * u, 19 * u, 21 * u, 0, 0, Math.PI * 2);
  fillStroke(ctx, c.skin, 2 * u);
  // acabado: sombra del lado derecho de la cara y bajo la barbilla, e interior de las orejas
  ctx.save(); ctx.beginPath(); ctx.ellipse(0, -62 * u, 19 * u, 21 * u, 0, 0, Math.PI * 2); ctx.clip();
  ctx.fillStyle = "rgba(150,60,60,0.13)"; ctx.beginPath(); ctx.rect(-25 * u, -90 * u, 50 * u, 55 * u); ctx.ellipse(-4 * u, -65 * u, 19.5 * u, 22 * u, 0, 0, Math.PI * 2); ctx.fill("evenodd"); ctx.restore();
  ctx.strokeStyle = "rgba(120,50,40,0.6)"; ctx.lineWidth = 1 * u;
  [-1, 1].forEach((s) => { ctx.beginPath(); ctx.arc(s * 20 * u, -60 * u, 1.9 * u, s > 0 ? -1.3 : 1.85, s > 0 ? 1.3 : 4.45); ctx.stroke(); });
  // pelo
  ctx.save();
  ctx.beginPath();
  ctx.ellipse(0, -62 * u, 19 * u, 21 * u, 0, 0, Math.PI * 2);
  ctx.clip();
  ctx.fillStyle = c.hair;
  if (c.bald) { ctx.fillRect(-20 * u, -66 * u, 6 * u, 14 * u); ctx.fillRect(14 * u, -66 * u, 6 * u, 14 * u); }
  else if (c.entradas) {
    // entradas profundas: pelo canoso solo en las sienes y sobre las orejas, con un mechón peinado sobre la coronilla y brillo en la frente
    [-1, 1].forEach((k) => {
      ctx.beginPath(); ctx.moveTo(k * 20.5 * u, -47 * u); ctx.quadraticCurveTo(k * 21.5 * u, -68 * u, k * 14 * u, -76 * u);
      ctx.quadraticCurveTo(k * 16.5 * u, -66 * u, k * 16 * u, -50 * u); ctx.closePath(); ctx.fill();
    });
    ctx.beginPath(); ctx.moveTo(-12 * u, -77 * u); ctx.quadraticCurveTo(0, -86 * u, 12 * u, -77 * u); ctx.quadraticCurveTo(0, -78.5 * u, -12 * u, -77 * u); ctx.fill();
    ctx.fillStyle = "rgba(255,255,255,0.28)"; ctx.beginPath(); ctx.ellipse(-4 * u, -74 * u, 4.5 * u, 2 * u, -0.3, 0, Math.PI * 2); ctx.fill();
  } else {
    ctx.beginPath();
    ctx.moveTo(-20 * u, -60 * u);
    ctx.quadraticCurveTo(-18 * u, -86 * u, 0, -85 * u);
    ctx.quadraticCurveTo(20 * u, -86 * u, 20 * u, -60 * u);
    ctx.quadraticCurveTo(12 * u, -76 * u, -2 * u, -72 * u);
    ctx.quadraticCurveTo(-12 * u, -70 * u, -20 * u, -60 * u);
    ctx.fill();
  }
  ctx.restore();
  if (c.bun) {
    // moño canoso sobre la coronilla y mechones que enmarcan la cara (mujer mayor)
    ctx.fillStyle = c.hair; ctx.strokeStyle = INK; ctx.lineWidth = 1.5 * u; ctx.lineJoin = "round";
    ctx.beginPath(); ctx.ellipse(0, -87 * u, 9 * u, 7 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    [-1, 1].forEach((k) => {
      ctx.beginPath(); ctx.moveTo(k * 19 * u, -74 * u); ctx.quadraticCurveTo(k * 24 * u, -58 * u, k * 20 * u, -47 * u);
      ctx.quadraticCurveTo(k * 17 * u, -58 * u, k * 15 * u, -68 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
    });
  }
  ctx.beginPath();
  ctx.ellipse(0, -62 * u, 19 * u, 21 * u, 0, 0, Math.PI * 2);
  ctx.lineWidth = 2 * u; ctx.strokeStyle = INK; ctx.stroke();
  if (c.despeinado) pelosRevueltos(ctx, u, c.hair);
  if (!c.bald && !c.entradas) {   // brillo del pelo
    ctx.strokeStyle = "rgba(255,255,255,0.22)"; ctx.lineWidth = 2 * u; ctx.lineCap = "round";
    ctx.beginPath(); ctx.moveTo(-12 * u, -76 * u); ctx.quadraticCurveTo(-7 * u, -81.5 * u, 2 * u, -81.5 * u); ctx.stroke();
  }
  // nariz
  ctx.beginPath();
  ctx.ellipse(0, -56 * u, 3.2 * u, 2.6 * u, 0, 0, Math.PI * 2);
  ctx.fillStyle = "rgba(200,110,90,0.45)"; ctx.fill();
  ctx.strokeStyle = "rgba(110,45,40,0.85)"; ctx.lineWidth = 1.2 * u; ctx.lineCap = "round";
  ctx.beginPath(); ctx.moveTo(1.6 * u, -58.8 * u); ctx.quadraticCurveTo(4.6 * u, -54.6 * u, -0.6 * u, -54 * u); ctx.stroke();
  if (c.nuevo && (c.nuevo.nariz !== 1 || c.nuevo.narizColor)) { ctx.beginPath(); ctx.ellipse(0, -56 * u, 3.2 * u * c.nuevo.nariz, 2.6 * u * c.nuevo.nariz, 0, 0, Math.PI * 2); ctx.fillStyle = c.nuevo.narizColor || "rgba(200,110,90,0.8)"; ctx.fill(); ctx.lineWidth = 1.1 * u; ctx.strokeStyle = INK; ctx.stroke(); }
  humanEyes(ctx, u, expr, blink, lookX, c.nuevo);
  if (c.nuevo) rasgosCara(ctx, u, c.nuevo, c, expr);
  if (c.lashes && !c.nuevo) {
    ctx.strokeStyle = INK; ctx.lineWidth = 1.3 * u; ctx.lineCap = "round";
    const abre = Math.max(0.15, 1 - blink);
    [-1, 1].forEach((k) => [[3.2, -3.9, 6, -6.2], [4.4, -2, 7.6, -3.2]].forEach(([x1, y1, x2, y2]) => { ctx.beginPath(); ctx.moveTo(k * (8 + x1) * u, (-64 + y1 * abre) * u); ctx.lineTo(k * (8 + x2) * u, (-64 + y2 * abre) * u); ctx.stroke(); }));
  }
  if (c.glasses) {
    ctx.lineWidth = 1.6 * u; ctx.strokeStyle = INK;
    [-1, 1].forEach((s) => { rr(ctx, s * 8 * u - 6 * u, -69 * u, 12 * u, 10 * u, 3 * u); ctx.stroke(); });
    ctx.beginPath(); ctx.moveTo(-2 * u, -64 * u); ctx.lineTo(2 * u, -64 * u); ctx.stroke();
  }
  if (c.scruffy) {
    // MELENA heavy de los 80 (orden del dueño 01/12/2026, sustituye al pelo de punta): volumen en la coronilla, raya al medio con flequillo
    // que deja libres cejas y ojos, y dos mechones laterales que enmarcan la cara y caen sobre los hombros. Mismo color de pelo del personaje.
    const sw = st.melenaSway * u;
    ctx.fillStyle = c.hair; ctx.strokeStyle = INK; ctx.lineWidth = 1.3 * u; ctx.lineJoin = "round";
    if (nene === 4) {
      // coleta: asoma por un lado de la nuca y se mueve con la cabeza
      ctx.beginPath(); ctx.moveTo(17 * u, -76 * u); ctx.quadraticCurveTo(34 * u + sw * 0.4, -74 * u, 30 * u + sw, -44 * u); ctx.quadraticCurveTo(24 * u + sw * 0.6, -56 * u, 19 * u, -64 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
    }
    if (nene >= 5) {
      // pelo corto con raya al lado
      ctx.beginPath(); ctx.moveTo(-20 * u, -62 * u); ctx.bezierCurveTo(-25 * u, -90 * u, 22 * u, -94 * u, 20.5 * u, -62 * u);
      ctx.quadraticCurveTo(18 * u, -72 * u, 12 * u, -75 * u); ctx.quadraticCurveTo(0, -72 * u, -10 * u, -77 * u); ctx.quadraticCurveTo(-17 * u, -73 * u, -20 * u, -62 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
    } else {
    ctx.beginPath(); ctx.moveTo(-21 * u, -58 * u); ctx.bezierCurveTo(-30 * u, -92 * u, 30 * u, -92 * u, 21 * u, -58 * u);
    ctx.lineTo(19 * u, -66 * u); ctx.quadraticCurveTo(10 * u, -78 * u, 0, -76 * u); ctx.quadraticCurveTo(-10 * u, -78 * u, -19 * u, -66 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
    }
    if (nene < 4) [-1, 1].forEach((k) => {
      ctx.beginPath(); ctx.moveTo(k * 18 * u, -70 * u); ctx.lineTo(k * 27 * u, -60 * u); ctx.lineTo(k * (31 * u) + sw * 0.5 * 1, -42 * u);
      ctx.lineTo(k * 29 * u + sw, -27 * u); ctx.lineTo(k * 24 * u + sw * 0.8, -36 * u); ctx.lineTo(k * 21.5 * u + sw * 0.4, -48 * u); ctx.lineTo(k * 18.6 * u, -58 * u); ctx.closePath(); ctx.fill(); ctx.stroke();
    });
    ctx.strokeStyle = "rgba(255,255,255,0.24)"; ctx.lineWidth = 1.3 * u; ctx.lineCap = "round";
    if (nene < 4) [[-10, -88, -16, -72], [0, -90, -4, -78], [10, -88, 15, -72]].forEach(([x1, y1, x2, y2]) => { ctx.beginPath(); ctx.moveTo(x1 * u, y1 * u); ctx.lineTo(x2 * u, y2 * u); ctx.stroke(); });
    // párpados caídos: tapan la mitad de arriba del ojo siempre (no cuando se sorprende)
    if (expr !== "sorprendido" && nene < 4) {
      [-1, 1].forEach((s) => {
        ctx.save();
        ctx.beginPath(); ctx.ellipse(s * 8 * u, -64 * u, 5.1 * u, 5.9 * u, 0, 0, Math.PI * 2); ctx.clip();
        ctx.fillStyle = "#a9785a"; ctx.fillRect(s * 8 * u - 6 * u, -71 * u, 12 * u, 7.4 * u);
        ctx.strokeStyle = INK; ctx.lineWidth = 1.3 * u; ctx.beginPath(); ctx.moveTo(s * 8 * u - 6 * u, -63.6 * u); ctx.lineTo(s * 8 * u + 6 * u, -63.6 * u); ctx.stroke();
        ctx.restore();
      });
    }
    // ojeras fijas, marcadas (más suaves en el nivel 3; desde el 4 no hay)
    if (nene < 4) {
    ctx.strokeStyle = `rgba(70,40,95,${nene === 3 ? 0.35 : 0.75})`; ctx.lineWidth = 1.7 * u;
    [-1, 1].forEach((s) => { ctx.beginPath(); ctx.arc(s * 8 * u, -58.6 * u, 4.6 * u, 0.25, Math.PI - 0.25); ctx.stroke(); });
    ctx.fillStyle = `rgba(70,40,95,${nene === 3 ? 0.08 : 0.22})`;
    [-1, 1].forEach((s) => { ctx.beginPath(); ctx.ellipse(s * 8 * u, -56.6 * u, 4.4 * u, 2.2 * u, 0, 0, Math.PI * 2); ctx.fill(); });
    }
    // barba de varios días
    ctx.fillStyle = "rgba(30,30,30,0.5)";
    if (nene < 3) for (let i = 0; i < 26; i++) {
      const a = Math.PI * (0.08 + 0.84 * ((i * 7) % 26) / 25), r = 12.5 + ((i * 5) % 6);
      ctx.beginPath(); ctx.arc(Math.cos(a) * r * u * 1.05, (-62 + Math.sin(a) * r * 1.12) * u, 0.62 * u, 0, Math.PI * 2); ctx.fill();
    }
  }
  if (c.mofletes) { ctx.fillStyle = "rgba(215,105,95,0.30)"; [-1, 1].forEach((k) => { ctx.beginPath(); ctx.ellipse(k * 12.5 * u, -53 * u, 5 * u, 3.4 * u, 0, 0, Math.PI * 2); ctx.fill(); }); }
  if (c.barba) barbaPoblada(ctx, u, c.barba);
  if (c.nuevo) rasgosBarba(ctx, u, c.nuevo, c);
  const caraFoto = c.nuevo && c.nuevo.cara && carasImg.get(c.nuevo.cara)?.img;
  if (caraFoto) {
    // el recorte mide 2 veces el ancho de la cara (laboratorio/cara_lib.py · ESCALA) y la cara queda centrada: 76 u de lado, centro en (0, -60 u)
    ctx.drawImage(caraFoto, -38 * u, -98 * u, 76 * u, 76 * u);
    if (st.forma.open > 0.06) humanMouth(ctx, u, expr, st.forma, false, c.gapTeeth);   // la boca del dibujo está cerrada: al hablar se abre la del motor encima
  } else humanMouth(ctx, u, expr, st.forma, c.mustache, c.gapTeeth);
  if (c.labios && st.forma.open <= 0.06) {
    ctx.fillStyle = c.labios; ctx.beginPath(); ctx.moveTo(-4.6 * u, -49.6 * u); ctx.quadraticCurveTo(0, -44.6 * u, 4.6 * u, -49.6 * u); ctx.quadraticCurveTo(0, -47.6 * u, -4.6 * u, -49.6 * u); ctx.fill();
  }
  if (c.aros) [-1, 1].forEach((k) => { ctx.strokeStyle = "#d4af37"; ctx.lineWidth = 1.6 * u; ctx.beginPath(); ctx.arc(k * 20.5 * u, -52.5 * u, 3.4 * u, 0, Math.PI * 2); ctx.stroke(); });
  if (c.papada) {
    // papada: doble pliegue bajo la barbilla (la cabeza se inclina sobre el cuello, así que va con la cabeza)
    ctx.strokeStyle = "rgba(60,30,20,0.55)"; ctx.lineWidth = 1.5 * u; ctx.lineCap = "round";
    ctx.beginPath(); ctx.moveTo(-9 * u, -43.5 * u); ctx.quadraticCurveTo(0, -38.5 * u, 9 * u, -43.5 * u); ctx.stroke();
  }
  if (expr === "enfadado") { ctx.fillStyle = "rgba(220,60,60,0.18)"; ctx.beginPath(); ctx.ellipse(0, -60 * u, 18 * u, 19 * u, 0, 0, Math.PI * 2); ctx.fill(); }
  if (expr === "feliz") { ctx.fillStyle = "rgba(255,120,130,0.3)"; [-1, 1].forEach((s2) => { ctx.beginPath(); ctx.ellipse(s2 * 12.5 * u, -54 * u, 4 * u, 2.6 * u, 0, 0, Math.PI * 2); ctx.fill(); }); }
  if (expr === "sorprendido") { ctx.beginPath(); ctx.moveTo(20 * u, -80 * u); ctx.quadraticCurveTo(24 * u, -74 * u, 20 * u, -70 * u); ctx.quadraticCurveTo(16 * u, -74 * u, 20 * u, -80 * u); fillStroke(ctx, "#9fd8f5", 1.1 * u); }
  if (expr === "triste") { ctx.beginPath(); ctx.ellipse(10 * u, -54 * u + ((t * 9) % 7) * u, 1.4 * u, 2.2 * u, 0, 0, Math.PI * 2); ctx.fillStyle = "#9fd8f5"; ctx.fill(); }
  if (expr === "cansado") { ctx.strokeStyle = "rgba(90,60,120,0.5)"; ctx.lineWidth = 1.4 * u; [-1, 1].forEach((s) => { ctx.beginPath(); ctx.arc(s * 8 * u, -58 * u, 4 * u, 0.2, Math.PI - 0.2); ctx.stroke(); }); }
  if (c.nuevo) rasgosArriba(ctx, u, c.nuevo, c);
  accCabeza(ctx, u, c);
  ctx.restore();
  if (c.scruffy && nene < 1) {
    const fx = Math.cos(t * 2.3) * 27 * u + Math.sin(t * 5.1) * 4 * u, fy = -84 * u + Math.sin(t * 3.7) * 9 * u;
    ctx.fillStyle = "rgba(235,235,245,0.75)";
    [-1, 1].forEach((s) => { ctx.beginPath(); ctx.ellipse(fx + s * 1.5 * u, fy - 1.3 * u, 1.6 * u, 0.9 * u, s * 0.6 + Math.sin(t * 40) * 0.3, 0, Math.PI * 2); ctx.fill(); });
    ctx.fillStyle = INK; ctx.beginPath(); ctx.ellipse(fx, fy, 1.5 * u, 1.1 * u, 0, 0, Math.PI * 2); ctx.fill();
  }
}

// ---------- IAs (pantalla-cara brillante) ----------
function botFace(ctx, c, u, st, cx, cy, w, h) {
  const { expr, blink, lookX } = st;
  const fb = st.forma, open = fb.open;
  rr(ctx, cx - w / 2, cy - h / 2, w, h, h * 0.32);
  fillStroke(ctx, "#0e1220", 1.8 * u);
  ctx.save();
  ctx.shadowColor = c.glow;
  ctx.shadowBlur = 6 * u;
  ctx.fillStyle = c.glow;
  ctx.strokeStyle = c.glow;
  ctx.lineCap = "round";
  const ey = cy - h * 0.12;
  [-1, 1].forEach((s) => {
    const ex = cx + s * w * 0.22 + lookX * 1.2 * u;
    if (expr === "feliz" && blink < 0.5) {
      ctx.lineWidth = 2.6 * u;
      ctx.beginPath(); ctx.arc(ex, ey + 1.5 * u, 4 * u, Math.PI * 1.1, Math.PI * 1.9); ctx.stroke();
    } else {
      const eh = (expr === "sorprendido" ? 7.5 : expr === "cansado" ? 2.5 : expr === "chulo" ? 3.2 : 6) * u * (1 - blink * 0.9);
      const ew = (expr === "sorprendido" ? 5 : 4) * u;
      ctx.beginPath(); ctx.ellipse(ex, ey, ew, Math.max(0.6 * u, eh / 2), 0, 0, Math.PI * 2); ctx.fill();
      if (expr === "enfadado" || c.brows) {
        ctx.lineWidth = 2.4 * u;
        ctx.beginPath();
        const a = expr === "enfadado" || c.brows ? 2.8 : 0;
        ctx.moveTo(ex - 5 * u, ey - 6 * u - s * a * u * -0.5);
        ctx.lineTo(ex + 5 * u, ey - 6 * u + s * a * u * -0.5 * -1);
        ctx.stroke();
      }
      if (c.lashes) { ctx.lineWidth = 1.4 * u; ctx.beginPath(); ctx.moveTo(ex + s * 3.5 * u, ey - eh / 2); ctx.lineTo(ex + s * 6 * u, ey - eh / 2 - 2.5 * u); ctx.stroke(); }
    }
  });
  const my = cy + h * 0.22;
  if (open > 0.06) {
    ctx.beginPath(); ctx.ellipse(cx, my, (5.5 * fb.wide + (open > 0.5 ? 0.4 : 0)) * u, (1 + open * 5) * u, 0, 0, Math.PI * 2); ctx.fill();
  } else if (fb.press > 0.5) {
    ctx.lineWidth = 2.8 * u; ctx.beginPath(); ctx.moveTo(cx - 5 * u, my); ctx.lineTo(cx + 5 * u, my); ctx.stroke();
  } else {
    const curve = { feliz: 4, chulo: 2, enfadado: -3, triste: -3.5, cansado: -1 }[expr] ?? 1.5;
    ctx.lineWidth = 2.4 * u;
    ctx.beginPath();
    if (expr === "sorprendido") ctx.ellipse(cx, my, 2.4 * u, 3 * u, 0, 0, Math.PI * 2);
    else { ctx.moveTo(cx - 6 * u, my); ctx.quadraticCurveTo(cx, my + curve * u, cx + 6 * u, my); }
    ctx.stroke();
  }
  ctx.restore();
  if (c.blush && expr !== "enfadado") {
    ctx.fillStyle = "rgba(255,120,150,0.45)";
    [-1, 1].forEach((s) => { ctx.beginPath(); ctx.ellipse(cx + s * w * 0.36, cy + h * 0.12, 3.5 * u, 2 * u, 0, 0, Math.PI * 2); ctx.fill(); });
  }
  if (c.glasses) {
    ctx.lineWidth = 1.8 * u; ctx.strokeStyle = "#e9eef9";
    [-1, 1].forEach((s) => { rr(ctx, cx + s * w * 0.22 - 6 * u, ey - 5 * u, 12 * u, 10 * u, 2.5 * u); ctx.stroke(); });
  }
}

// los robots ya no flotan: el cuerpo sube y baja un poco sobre las piernas (la sombra y las piernas las pone drawCharacter)
const botHover = (c, t, u) => Math.sin(t * 2.2 + (c.shape === "ball" ? 1 : 0)) * 1.2 * u;
function drawBot(ctx, c, u, st) {
  const { t, talk } = st;
  const hover = botHover(c, t, u);
  const brazoBot = (s, sx, sy, A, B, w) => DIBUJO !== "clasico" ? brazoRobot(ctx, u, c, st, s, s * sx * u, sy * u) : drawArm(ctx, u, st, s, s * sx * u, sy * u, { A, B, w, w2: w * 0.9, hand: w * 0.62, upper: c.body2, fore: c.body2, handFill: c.body });
  ctx.save();
  ctx.translate(0, hover - (talk ? Math.abs(Math.sin(t * 9)) * st.forma.open * 1.5 * u : 0));
  const grad = (y0, y1) => { const g = ctx.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, c.body); g.addColorStop(1, c.body2); return g; };
  if (c.shape === "ball") {
    brazoBot(-1, 26, -38, 14, 13, 7);
    ctx.beginPath(); ctx.arc(0, -40 * u, 30 * u, 0, Math.PI * 2);
    fillStroke(ctx, grad(-70 * u, -10 * u), 2.2 * u);
    ctx.beginPath(); ctx.ellipse(-10 * u, -58 * u, 8 * u, 5 * u, -0.5, 0, Math.PI * 2); ctx.fillStyle = "rgba(255,255,255,0.28)"; ctx.fill();
    // pies
    [-1, 1].forEach((s) => { ctx.beginPath(); ctx.ellipse(s * 10 * u, -8 * u, 7 * u, 4 * u, 0, 0, Math.PI * 2); fillStroke(ctx, c.body2, 1.6 * u); });
    botFace(ctx, c, u, st, 0, -42 * u, 38 * u, 26 * u);
    brazoBot(1, 26, -38, 14, 13, 7);
    if (c.headband) {
      ctx.save(); ctx.beginPath(); ctx.arc(0, -40 * u, 30 * u, 0, Math.PI * 2); ctx.clip();
      ctx.fillStyle = "#d8283a"; ctx.fillRect(-32 * u, -66 * u, 64 * u, 7 * u); ctx.fillStyle = "#fff"; ctx.fillRect(-32 * u, -62.5 * u, 64 * u, 1.4 * u);
      ctx.restore();
      ctx.beginPath(); ctx.moveTo(28 * u, -63 * u); ctx.lineTo(38 * u, -70 * u); ctx.lineTo(36 * u, -58 * u); ctx.closePath(); fillStroke(ctx, "#d8283a", 1.2 * u);
    }
    if (c.whistle) {
      ctx.strokeStyle = "#e9e9e9"; ctx.lineWidth = 1.2 * u; ctx.beginPath(); ctx.moveTo(-12 * u, -24 * u); ctx.quadraticCurveTo(0, -14 * u, 12 * u, -24 * u); ctx.stroke();
      rr(ctx, -4 * u, -19 * u, 8 * u, 5 * u, 2 * u); fillStroke(ctx, "#cfd6e2", 1.2 * u);
    }
  } else if (c.shape === "folder") {
    brazoBot(-1, 24, -40, 15, 14, 7);
    // pestaña de carpeta
    rr(ctx, -24 * u, -84 * u, 20 * u, 10 * u, 3 * u); fillStroke(ctx, c.body2, 1.8 * u);
    rr(ctx, -24 * u, -78 * u, 48 * u, 70 * u, 6 * u); fillStroke(ctx, grad(-78 * u, -8 * u), 2.2 * u);
    // folios asomando
    ctx.save(); rr(ctx, -20 * u, -82 * u, 40 * u, 8 * u, 2 * u); ctx.fillStyle = "#f7f7f2"; ctx.fill(); ctx.restore();
    ctx.lineWidth = 1.2 * u; ctx.strokeStyle = "rgba(255,255,255,0.35)";
    for (let i = 0; i < 3; i++) { ctx.beginPath(); ctx.moveTo(-16 * u, -26 * u + i * 5 * u); ctx.lineTo(16 * u, -26 * u + i * 5 * u); ctx.stroke(); }
    [-1, 1].forEach((s) => { rr(ctx, s * 10 * u - 5 * u, -9 * u, 10 * u, 9 * u, 3 * u); fillStroke(ctx, c.body2, 1.6 * u); });
    botFace(ctx, c, u, st, 0, -54 * u, 38 * u, 26 * u);
    brazoBot(1, 24, -40, 15, 14, 7);
  } else {
    // cápsula (Jupillo)
    brazoBot(-1, 21, -46, 15, 14, 7);
    rr(ctx, -20 * u, -86 * u, 40 * u, 78 * u, 20 * u);
    fillStroke(ctx, grad(-86 * u, -8 * u), 2.2 * u);
    ctx.beginPath(); ctx.ellipse(-9 * u, -74 * u, 6 * u, 3.5 * u, -0.4, 0, Math.PI * 2); ctx.fillStyle = "rgba(255,255,255,0.3)"; ctx.fill();
    [-1, 1].forEach((s) => { rr(ctx, s * 9 * u - 5 * u, -10 * u, 10 * u, 10 * u, 4 * u); fillStroke(ctx, c.body2, 1.6 * u); });
    if (c.antenna) {
      ctx.lineWidth = 1.8 * u; ctx.strokeStyle = INK; ctx.beginPath(); ctx.moveTo(0, -86 * u); ctx.lineTo(0, -96 * u); ctx.stroke();
      ctx.save(); ctx.shadowColor = c.glow; ctx.shadowBlur = 10 * u;
      ctx.beginPath(); ctx.arc(0, -98 * u, 3.4 * u, 0, Math.PI * 2); ctx.fillStyle = talk > 0.3 ? c.glow : "#ffd5f0"; ctx.fill(); ctx.restore();
    }
    botFace(ctx, c, u, st, 0, -62 * u, 32 * u, 26 * u);
    brazoBot(1, 21, -46, 15, 14, 7);
  }
  ctx.restore();
}

/**
 * Dibuja un personaje de CUERPO ENTERO (pies en (x, y), altura total h): piernas con rodilla, tronco que respira y se balancea,
 * brazos de dos tramos que gesticulan al hablar, cabeza que se inclina y postura según la emoción (animacion.js).
 * opts: { x, y (pies), h, expr, open, forma (visema de Rhubarb ya mezclado, opcional), talk (0..1 suave), t, talking, flip, seed, lookX, merch }
 */
function drawCharacterBase(ctx, who, o) {
  const c = CHARACTERS[who];
  if (!c) return;
  const human = c.kind === "human";
  const definitivo = esDefinitivo(c);
  const K = definitivo ? PROP.K : human ? 0.7 : 0.74, LEG = definitivo ? PROP.PIERNA : human ? 46 : 30;   // el diseño de busto se reduce para dejar sitio a las piernas
  const u = (o.h / 100) * K * (c.nuevo ? c.nuevo.altura : c.alto || 1);
  const t = o.t || 0, seed = o.seed || 1;
  const expr = o.expr || "neutral";
  const pose = poseDe(expr);
  const open = clamp(o.open || 0);
  const forma = o.forma || formaDeApertura(open);
  const talk = o.talk != null ? clamp(o.talk) : (o.talking ? 1 : 0);
  const bal = balanceo(pose, t, seed);
  const st = {
    expr, open, forma, talk, pose, seed, t,
    energia: open,
    talking: !!o.talking,
    blink: blinkAmount(t, seed),
    lookX: o.lookX ?? 0,
    telefono: !!o.telefono && human,
    gestos: o.gestos || [],   // 31/12/2026: gestos del guion (equipo/control/gestos.json)
    ondas: !!o.ondas,
    nene: c.scruffy ? nivelNene : 0,
    giro: o.giro || 0,
    merch: !!o.merch,
    flip: !!o.flip,
    // solo dibujo pulido/animado: emoción de quien habla, tiempo dentro de la escena y con quién está
    emo: o.emo || "", habla: !!o.habla, lt: o.lt ?? 9, social: o.social || "", mira: o.mira ?? 0,
    // cabeza: postura de la emoción + deriva lenta + asentimiento al hablar (movimiento secundario, va con retraso respecto al tronco)
    melenaSway: Math.sin(t * 2.1 + seed) * 1.4 + (bal.sway * 90) - bal.rebote * 1.2 + talk * Math.sin(t * 4.6) * 0.9, // pelo largo: oscila con el balanceo, el rebote y el gesto al hablar
    headRot: pose.head + Math.sin(t * 1.3 + seed) * 0.02 + talk * Math.sin(t * 3.3 + seed * 2) * (0.018 + 0.03 * open) - bal.sway * 0.8,
  };
  ctx.save();
  ctx.translate(o.x, o.y);
  if (o.flip) { ctx.scale(-1, 1); st.lookX = -st.lookX; st.mira = -st.mira; }
  ctx.lineJoin = "round";
  if (who === "neo" && (DIBUJO === "pulido" || DIBUJO === "animado")) {
    dibujarNeoPro(ctx, c, u * ESCALA_PRO, st, {
      cara: (g, cx, cy, w, h) => botFace(g, c, u * ESCALA_PRO, st, cx, cy, w, h),
      brazo: (g, lado, x, y) => brazoRobot(g, u * ESCALA_PRO, c, st, lado, x, y),
      flota: botHover(c, t, u * ESCALA_PRO),
    });
    ctx.restore();
    return;
  }
  if (esPro(c)) {   // muestras: dibujo pulido o animado, con su propio cuerpo, sombra y teléfono
    const cp = c.scruffy && st.nene >= 1 ? { ...c, shirt: CAMISETA_NENE[st.nene] } : c;
    dibujarPro(ctx, cp, u * ESCALA_PRO, st, who, DIBUJO);
    ctx.restore();
    return;
  }
  // sombra de contacto en el suelo
  ctx.beginPath(); ctx.ellipse(0, 0, (human ? 24 : 21) * u, 3.6 * u, 0, 0, Math.PI * 2); ctx.fillStyle = "rgba(0,0,0,0.25)"; ctx.fill();
  // cadera: baja con la postura (cansado/triste), sube y baja al respirar y rebota si está alegre
  const hover = human ? 0 : botHover(c, t, u);
  const hipY = -LEG * u * (1 - pose.drop) + (bal.resp - 0.5) * 0.6 * u + bal.rebote * 1.6 * u * -1;
  if (definitivo) piernas(ctx, c, u, st, hipY);
  else drawLegs(ctx, c, u, st, hipY + hover - (human ? 0 : 3 * u), LEG);
  ctx.translate(0, hipY);
  ctx.rotate(pose.lean * 0.9 + bal.sway);                  // el tronco se inclina sobre la cadera
  const e = 1 + (bal.resp - 0.5) * 0.016 * pose.breath;     // respiración: el torso se estira/encoge un pelín
  ctx.scale(1, e);
  const cn = definitivo && c.scruffy && st.nene >= 1 ? { ...c, shirt: CAMISETA_NENE[st.nene] } : c;
  if (definitivo) humano(ctx, cn, u, st, who); else if (human) drawHuman(ctx, c, u, st); else drawBot(ctx, c, u, st);
  if (st.telefono) brazoTelefono(ctx, u, cn, st);   // el móvil, delante de la oreja (en los dos dibujos)
  ctx.restore();
}

// ---------- DIBUJO MEJORADO (opcional, 14/12/2026; solo si el spec trae calidad_dibujo = "mejorada", que hoy pide únicamente el Laboratorio de Vídeo) ----------
// El personaje se dibuja igual en un buffer aparte y encima se le da luz: tono cálido por la izquierda, sombra fría por la derecha y abajo.
// No cambia el diseño ni el movimiento; sin la opción activada, drawCharacter es exactamente el de siempre.
let CALIDAD = false;
export function configurarCalidad(modo) { CALIDAD = modo === "mejorada"; }
const buf = {};
function lienzo(k, w, h) {
  const cv = buf[k] || (buf[k] = document.createElement("canvas"));
  if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
  return cv;
}

export function drawCharacter(ctx, who, o) {
  if (!CALIDAD || !CHARACTERS[who]) return drawCharacterBase(ctx, who, o);
  const h = o.h, w = Math.ceil(h * 1.7), hh = Math.ceil(h * 1.45), ox = Math.round(w / 2), oy = Math.round(h * 1.28);
  const cv = lienzo("a", w, hh), g = cv.getContext("2d");
  g.clearRect(0, 0, w, hh);
  drawCharacterBase(g, who, { ...o, x: ox, y: oy });
  g.save();
  g.globalCompositeOperation = "source-atop";
  const lat = g.createLinearGradient(ox - 0.55 * h, 0, ox + 0.55 * h, 0);
  lat.addColorStop(0, "rgba(255,232,190,0.30)"); lat.addColorStop(0.45, "rgba(255,236,200,0)"); lat.addColorStop(0.7, "rgba(18,24,64,0.12)"); lat.addColorStop(1, "rgba(18,24,64,0.38)");
  g.fillStyle = lat; g.fillRect(0, 0, w, hh);
  const ver = g.createLinearGradient(0, oy - 1.1 * h, 0, oy);
  ver.addColorStop(0, "rgba(255,255,255,0.06)"); ver.addColorStop(0.6, "rgba(0,0,0,0)"); ver.addColorStop(1, "rgba(10,14,40,0.22)");
  g.fillStyle = ver; g.fillRect(0, 0, w, hh);
  g.restore();
  ctx.drawImage(cv, o.x - ox, o.y - oy);
}

// ---------- marcas de reacción sobre el personaje (04/12/2026): gota de sudor, vena de enfado y rayas de susto ----------
// Se pintan ENCIMA del personaje ya dibujado (no cambian su diseño). Solo humanos: Neo sigue impasible, que es su gracia.
export function drawReaccion(ctx, who, o) {
  const c = CHARACTERS[who];
  if (!c || c.kind !== "human" || !(o.gota > 0 || o.ira > 0 || o.susto > 0)) return;
  const h = o.h, lado = o.flip ? -1 : 1, t = o.t || 0;
  const anim = DIBUJO === "animado" && esPro(c), d = esDefinitivo(c) || esPro(c);
  const cx = o.x, cy = o.y - h * (anim ? 0.66 : esPro(c) ? 0.785 : d ? 0.81 : 0.755), R = h * (anim ? 0.14 : esPro(c) ? 0.115 : d ? 0.1 : 0.145);      // centro y radio aproximados de la cabeza
  ctx.save();
  ctx.lineJoin = "round"; ctx.lineCap = "round";
  if (o.gota > 0) {                                           // gota de sudor: resbala por la sien del lado contrario a la mirada
    const g = Math.min(1, o.gota), gx = cx - lado * R * 1.02, gy = cy - R * 0.55 + g * R * 0.9, r = h * 0.03;
    ctx.globalAlpha = Math.min(1, g * 8);
    ctx.beginPath(); ctx.moveTo(gx, gy - r * 1.9); ctx.bezierCurveTo(gx + r * 1.25, gy - r * 0.2, gx + r, gy + r, gx, gy + r); ctx.bezierCurveTo(gx - r, gy + r, gx - r * 1.25, gy - r * 0.2, gx, gy - r * 1.9); ctx.closePath();
    ctx.fillStyle = "#8fd3ff"; ctx.fill(); ctx.lineWidth = h * 0.006; ctx.strokeStyle = "#1c3550"; ctx.stroke();
    ctx.beginPath(); ctx.ellipse(gx - r * 0.3, gy + r * 0.15, r * 0.22, r * 0.4, 0.3, 0, Math.PI * 2); ctx.fillStyle = "rgba(255,255,255,0.9)"; ctx.fill();
  }
  if (o.ira > 0) {                                            // vena de enfado (marca de cómic) que late
    const k = o.ira * (1 + 0.14 * Math.sin(t * 16)), r = h * 0.042 * k, vx = cx + lado * R * 0.95, vy = cy - R * 1.0;
    ctx.globalAlpha = Math.min(1, o.ira);
    ctx.strokeStyle = "#1a0606"; ctx.lineWidth = h * 0.022 * k;
    const trazo = () => { for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + 0.25; ctx.beginPath(); ctx.arc(vx + Math.cos(a) * r * 1.3, vy + Math.sin(a) * r * 1.3, r, a + Math.PI * 0.72, a + Math.PI * 1.28); ctx.stroke(); } };
    trazo(); ctx.strokeStyle = "#ff2d2d"; ctx.lineWidth = h * 0.012 * k; trazo();
  }
  if (o.susto > 0) {                                          // rayas de susto que saltan sobre la cabeza
    ctx.globalAlpha = Math.min(1, o.susto);
    const sal = 1 + 0.25 * (1 - Math.min(1, o.susto));
    for (let i = -1; i <= 1; i++) {
      const a = -Math.PI / 2 + i * 0.5, r0 = R * 1.28 * sal, r1 = R * (i ? 1.6 : 1.75) * sal;
      const x0 = cx + Math.cos(a) * r0, y0 = cy + Math.sin(a) * r0, x1 = cx + Math.cos(a) * r1, y1 = cy + Math.sin(a) * r1;
      ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.strokeStyle = "#141414"; ctx.lineWidth = h * 0.024; ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.strokeStyle = "#ffe14a"; ctx.lineWidth = h * 0.012; ctx.stroke();
    }
  }
  ctx.restore();
}

// ---------- etiqueta de nombre completo (aparece brevemente al entrar el personaje) ----------
export const NOMBRES_COMPLETOS = {
  rosa: "Rosa Melano", felipe: "Felipe Lotas", sindy: "Sindy Entes", neo: "Neo",
  conchaqueton: "Concha Quetón", bit: "Bit", cliente: "Cliente", jambo: "Jambo Reseco", padre: "Padre de Rosa", inspector: "El Inspector",
  ojopollo: "El Ojo Pollo", anfeta: "El Anfeta", ruskis: "El Ruskis", nino: "El niño del bloque",
  novia: "Vanesa Cabó",
};

export function drawNombreTag(ctx, x, y, who, alpha, S) {
  if (alpha <= 0) return;
  const nombre = NOMBRES_COMPLETOS[who] || who;
  ctx.save();
  ctx.globalAlpha = Math.max(0, Math.min(1, alpha));
  ctx.font = `800 ${28 * S}px Montserrat, sans-serif`;
  const w = ctx.measureText(nombre).width + 32 * S;
  rr(ctx, x - w / 2, y - 20 * S, w, 40 * S, (RADIO / 2) * S);
  ctx.fillStyle = PALETTE.azul;
  ctx.fill();
  ctx.strokeStyle = PALETTE.azulClaro;
  ctx.lineWidth = PISTA * S;
  ctx.stroke();
  ctx.fillStyle = "#fff"; ctx.textAlign = "center"; ctx.textBaseline = "middle";
  ctx.fillText(nombre, x, y + 1 * S);
  ctx.restore();
}

// ---------- decorados ----------
export const SETS = [["oficina", "Oficina"], ["despacho", "Despacho del jefe"], ["bar", "Bar"], ["calle", "Calle"], ["reunion", "Sala de reuniones"], ["casa", "Fachada de casa (plano exterior, barrio)"], ["salon", "Salón de casa (interior)"], ["cocina", "Cocina de casa (interior)"], ["dormitorio", "Dormitorio de casa (interior)"], ...NEW_SETS];

function windowCity(ctx, x, y, w, h, t, night) {
  rr(ctx, x, y, w, h, 6);
  const g = ctx.createLinearGradient(0, y, 0, y + h);
  g.addColorStop(0, night ? "#1b2340" : "#9fd3f7"); g.addColorStop(1, night ? "#3b2d5c" : "#dff1fb");
  ctx.fillStyle = g; ctx.fill();
  ctx.save(); ctx.clip();
  let bx = x;
  let i = 0;
  while (bx < x + w) {
    const bw = w * (0.12 + ((i * 37) % 10) / 60), bh = h * (0.35 + ((i * 53) % 10) / 22);
    ctx.fillStyle = night ? "#232a45" : ["#7aa0c4", "#8fb1d1", "#6c90b5"][i % 3];
    ctx.fillRect(bx, y + h - bh, bw - 4, bh);
    ctx.fillStyle = night ? "rgba(255,220,120,0.8)" : "rgba(255,255,255,0.5)";
    for (let wy = y + h - bh + 8; wy < y + h - 6; wy += 14) for (let wx = bx + 5; wx < bx + bw - 10; wx += 12) if (((wx + wy + i) | 0) % 3) ctx.fillRect(wx, wy, 5, 7);
    bx += bw; i++;
  }
  ctx.restore();
  ctx.lineWidth = 8; ctx.strokeStyle = "#f2efe9"; rr(ctx, x, y, w, h, 6); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(x + w / 2, y); ctx.lineTo(x + w / 2, y + h); ctx.stroke();
}
function clock(ctx, x, y, r, t, hour) {
  ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fillStyle = "#fff"; ctx.fill(); ctx.lineWidth = r * 0.12; ctx.strokeStyle = INK; ctx.stroke();
  const hh = (hour ?? 9) + t / 60;
  const ang = (v, max) => (v / max) * Math.PI * 2 - Math.PI / 2;
  ctx.lineCap = "round";
  ctx.lineWidth = r * 0.12; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(ang(hh % 12, 12)) * r * 0.5, y + Math.sin(ang(hh % 12, 12)) * r * 0.5); ctx.stroke();
  ctx.lineWidth = r * 0.08; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(ang((hh * 60) % 60, 60)) * r * 0.75, y + Math.sin(ang((hh * 60) % 60, 60)) * r * 0.75); ctx.stroke();
}
function plant(ctx, x, y, s) {
  rr(ctx, x - 14 * s, y - 26 * s, 28 * s, 26 * s, 4 * s); fillStroke(ctx, "#c96f4a", 2 * s);
  ctx.fillStyle = "#3f9d5a";
  for (let i = 0; i < 7; i++) { ctx.save(); ctx.translate(x, y - 26 * s); ctx.rotate(-1.2 + i * 0.4); ctx.beginPath(); ctx.ellipse(0, -22 * s, 6 * s, 20 * s, 0, 0, Math.PI * 2); ctx.fill(); ctx.lineWidth = 1.6 * s; ctx.strokeStyle = INK; ctx.stroke(); ctx.restore(); }
}

export function drawSet(ctx, set, W, H, t, opt = {}) {
  if (drawNewSet(ctx, set, W, H, t, opt)) return; // decorados nuevos (sets2.js); los demás siguen igual
  const floorY = H * (opt.floor ?? 0.74);
  const night = !!opt.night;
  ctx.save();
  if (set === "casa") {
    const S = Math.min(W, H) / 1080;
    const g0 = ctx.createLinearGradient(0, 0, 0, floorY);
    g0.addColorStop(0, night ? "#1b2340" : "#9fd3f7"); g0.addColorStop(1, night ? "#3a2b58" : "#dff1fb");
    ctx.fillStyle = g0; ctx.fillRect(0, 0, W, floorY);
    // fachada desconchada
    rr(ctx, W * 0.08, H * 0.18, W * 0.84, floorY - H * 0.18, 6);
    const fg = ctx.createLinearGradient(0, H * 0.18, 0, floorY);
    fg.addColorStop(0, night ? "#5a5247" : "#d8c9a8"); fg.addColorStop(1, night ? "#3f3a32" : "#bfae88");
    ctx.fillStyle = fg; ctx.fill();
    ctx.lineWidth = 6 * S; ctx.strokeStyle = INK; rr(ctx, W * 0.08, H * 0.18, W * 0.84, floorY - H * 0.18, 6); ctx.stroke();
    // manchas de humedad
    ctx.fillStyle = "rgba(90,80,60,0.25)";
    [[0.2, 0.3, 0.07], [0.62, 0.45, 0.09], [0.4, 0.6, 0.05]].forEach(([fx, fy, fr]) => { ctx.beginPath(); ctx.ellipse(W * fx, H * fy, W * fr, H * fr * 0.6, 0.4, 0, Math.PI * 2); ctx.fill(); });
    // puerta
    rr(ctx, W * 0.44, floorY - H * 0.26, W * 0.12, H * 0.26, 3); fillStroke(ctx, "#6b4a2f", 3 * S);
    ctx.fillStyle = "#c9a227"; ctx.beginPath(); ctx.arc(W * 0.53, floorY - H * 0.13, 4 * S, 0, Math.PI * 2); ctx.fill();
    // ventana con reja
    rr(ctx, W * 0.18, H * 0.26, W * 0.16, H * 0.14, 3); fillStroke(ctx, night ? "#2a2f3c" : "#a9d6ef", 3 * S);
    ctx.strokeStyle = "#6b6b6b"; ctx.lineWidth = 3 * S;
    for (let i = 1; i < 4; i++) { ctx.beginPath(); ctx.moveTo(W * 0.18 + (W * 0.16) * (i / 4), H * 0.26); ctx.lineTo(W * 0.18 + (W * 0.16) * (i / 4), H * 0.4); ctx.stroke(); }
    // tendedero con ropa
    ctx.strokeStyle = INK; ctx.lineWidth = 2 * S;
    ctx.beginPath(); ctx.moveTo(W * 0.62, H * 0.22); ctx.lineTo(W * 0.9, H * 0.3); ctx.stroke();
    [[0.68, 0.242, "#c0504a"], [0.76, 0.258, "#f2efe9"], [0.84, 0.275, "#3982CF"]].forEach(([fx, fy, col]) => { ctx.fillStyle = col; ctx.fillRect(W * fx - 9 * S, H * fy, 18 * S, 22 * S); });
    // antena/parabólica en el tejado
    ctx.strokeStyle = "#8a8a8a"; ctx.lineWidth = 3 * S;
    ctx.beginPath(); ctx.arc(W * 0.78, H * 0.16, 10 * S, Math.PI, Math.PI * 1.9); ctx.stroke();
    // acera y bordillo
    ctx.fillStyle = "#9aa1ad"; ctx.fillRect(0, floorY, W, H - floorY);
    ctx.fillStyle = "#c8ccd4"; ctx.fillRect(0, floorY, W, H * 0.02);
    ctx.fillStyle = night ? "#2a2f3c" : "#8a8f98"; ctx.fillRect(0, floorY - H * 0.012, W, H * 0.012);
  } else if (set === "calle") {
    const g = ctx.createLinearGradient(0, 0, 0, floorY);
    g.addColorStop(0, night ? "#141b38" : "#7cc4f2"); g.addColorStop(1, night ? "#3a2b58" : "#cfeafb");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, floorY);
    windowCity(ctx, -10, H * 0.18, W + 20, floorY - H * 0.18, t, night);
    ctx.fillStyle = "#9aa1ad"; ctx.fillRect(0, floorY, W, H - floorY);
    ctx.fillStyle = "#c8ccd4"; ctx.fillRect(0, floorY, W, H * 0.02);
  } else {
    const wall = { oficina: ["#e9e2d6", "#d9cfbf"], despacho: ["#2f4a5c", "#243a49"], bar: ["#7a3b2a", "#5b2a1e"], reunion: ["#dfe6ee", "#c9d3df"], salon: ["#e8d9c3", "#d9c3a1"], cocina: ["#d7e3da", "#c3d2c7"], dormitorio: ["#d9c9c3", "#c7ada3"] }[set] || ["#e9e2d6", "#d9cfbf"];
    const g = ctx.createLinearGradient(0, 0, 0, floorY);
    g.addColorStop(0, wall[0]); g.addColorStop(1, wall[1]);
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, floorY);
    // zócalo y suelo
    const fl = { bar: "#3b2418", despacho: "#5a3d2b", salon: "#9c7752", cocina: "#b9b2a4", dormitorio: "#8a6a52" }[set] || "#a98a6a";
    ctx.fillStyle = fl; ctx.fillRect(0, floorY, W, H - floorY);
    ctx.fillStyle = "rgba(0,0,0,0.18)"; ctx.fillRect(0, floorY, W, H * 0.012);
    const S = Math.min(W, H) / 1080;
    if (set === "oficina" || set === "reunion") {
      windowCity(ctx, W * 0.08, H * 0.12, W * 0.42, H * 0.3, t, night);
      clock(ctx, W * 0.78, H * 0.18, 46 * S, t, opt.hour);
      if (set === "oficina") plant(ctx, W * 0.9, floorY, 2.2 * S);
      if (set === "reunion") {
        rr(ctx, W * 0.56, H * 0.1, W * 0.36, H * 0.2, 8); fillStroke(ctx, "#ffffff", 4 * S);
        ctx.strokeStyle = "#3982CF"; ctx.lineWidth = 6 * S; ctx.beginPath(); ctx.moveTo(W * 0.6, H * 0.26); ctx.lineTo(W * 0.68, H * 0.2); ctx.lineTo(W * 0.76, H * 0.23); ctx.lineTo(W * 0.86, H * 0.14); ctx.stroke();
      }
    }
    if (set === "salon") {
      // ventana con cortinas y luz de casa (no la ciudad de oficina)
      rr(ctx, W * 0.1, H * 0.12, W * 0.3, H * 0.3, 6);
      const wg = ctx.createLinearGradient(0, H * 0.12, 0, H * 0.42);
      wg.addColorStop(0, night ? "#1b2340" : "#bfe3f7"); wg.addColorStop(1, night ? "#3a2b58" : "#eaf6fd");
      ctx.fillStyle = wg; ctx.fill();
      ctx.lineWidth = 4 * S; ctx.strokeStyle = "#f2efe9"; rr(ctx, W * 0.1, H * 0.12, W * 0.3, H * 0.3, 6); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(W * 0.25, H * 0.12); ctx.lineTo(W * 0.25, H * 0.42); ctx.stroke();
      ctx.fillStyle = "#c0504a";
      rr(ctx, W * 0.06, H * 0.1, W * 0.06, H * 0.34, 4); ctx.fill();
      rr(ctx, W * 0.38, H * 0.1, W * 0.06, H * 0.34, 4); ctx.fill();
      [[0.56, 0.16], [0.68, 0.16]].forEach(([fx, fy]) => { rr(ctx, W * fx, H * fy, W * 0.08, H * 0.1, 3); fillStroke(ctx, "#f3e9cf", 3 * S); });
      clock(ctx, W * 0.84, H * 0.2, 40 * S, t, opt.hour);
      ctx.fillStyle = night ? "#5a4636" : "#9c7752";
      rr(ctx, W * 0.46, H * 0.5, W * 0.46, H * 0.16, 10 * S); ctx.fill();
      rr(ctx, W * 0.46, H * 0.44, W * 0.46, H * 0.1, 10 * S); ctx.fill();
    }
    if (set === "cocina") {
      // ventana sobre la pica, con vistas a la calle del barrio
      rr(ctx, W * 0.62, H * 0.1, W * 0.3, H * 0.22, 6);
      const wg = ctx.createLinearGradient(0, H * 0.1, 0, H * 0.32);
      wg.addColorStop(0, night ? "#1b2340" : "#bfe3f7"); wg.addColorStop(1, night ? "#3a2b58" : "#eaf6fd");
      ctx.fillStyle = wg; ctx.fill();
      ctx.lineWidth = 4 * S; ctx.strokeStyle = "#f2efe9"; rr(ctx, W * 0.62, H * 0.1, W * 0.3, H * 0.22, 6); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(W * 0.77, H * 0.1); ctx.lineTo(W * 0.77, H * 0.32); ctx.stroke();
      // armarios altos
      [0.06, 0.3].forEach((fx) => { rr(ctx, W * fx, H * 0.1, W * 0.2, H * 0.24, 6); fillStroke(ctx, "#eef0ea", 3 * S); ctx.strokeStyle = "#c7cabf"; ctx.lineWidth = 2 * S; ctx.beginPath(); ctx.moveTo(W * (fx + 0.1), H * 0.1); ctx.lineTo(W * (fx + 0.1), H * 0.34); ctx.stroke(); });
      // encimera de madera (contraste claro contra la pared verde-agua)
      ctx.fillStyle = "#b9894f"; ctx.fillRect(0, H * 0.46, W, H * 0.06);
      ctx.fillStyle = "rgba(0,0,0,0.18)"; ctx.fillRect(0, H * 0.46, W, H * 0.01);
      rr(ctx, W * 0.68, H * 0.47, W * 0.16, H * 0.035, 3); fillStroke(ctx, "#9aa6a1", 2 * S);
      // vitro de 4 fuegos embutida en la propia encimera (no un mueble aparte colgado en la pared)
      rr(ctx, W * 0.14, H * 0.465, W * 0.26, H * 0.045, 3); fillStroke(ctx, "#2b2f2d", 2 * S);
      [[0.19, 0.478], [0.25, 0.478], [0.19, 0.497], [0.25, 0.497]].forEach(([fx, fy]) => { ctx.beginPath(); ctx.arc(W * fx, H * fy, 8 * S, 0, Math.PI * 2); ctx.strokeStyle = "#6b6b6b"; ctx.lineWidth = 1.6 * S; ctx.stroke(); });
      // armarios bajos, debajo de la encimera
      ctx.fillStyle = "#dfe4de"; ctx.fillRect(0, H * 0.52, W, H * 0.22); ctx.strokeStyle = "#c7cabf"; ctx.lineWidth = 2 * S;
      [0.33, 0.66].forEach((fx) => { ctx.beginPath(); ctx.moveTo(W * fx, H * 0.52); ctx.lineTo(W * fx, H * 0.74); ctx.stroke(); });
      clock(ctx, W * 0.9, H * 0.18, 36 * S, t, opt.hour);
    }
    if (set === "dormitorio") {
      // ventana con dos cortinas, a la derecha del cabecero
      rr(ctx, W * 0.64, H * 0.1, W * 0.22, H * 0.22, 6);
      const wg = ctx.createLinearGradient(0, H * 0.1, 0, H * 0.32);
      wg.addColorStop(0, night ? "#1b2340" : "#bfe3f7"); wg.addColorStop(1, night ? "#3a2b58" : "#eaf6fd");
      ctx.fillStyle = wg; ctx.fill();
      ctx.lineWidth = 4 * S; ctx.strokeStyle = "#f2efe9"; rr(ctx, W * 0.64, H * 0.1, W * 0.22, H * 0.22, 6); ctx.stroke();
      ctx.fillStyle = "#c0504a"; rr(ctx, W * 0.6, H * 0.08, W * 0.045, H * 0.26, 4); ctx.fill(); rr(ctx, W * 0.875, H * 0.08, W * 0.045, H * 0.26, 4); ctx.fill();
      // cama de una pieza: cabecero, colcha y cojines encajados sin huecos entre ellos
      rr(ctx, W * 0.06, H * 0.14, W * 0.4, H * 0.3, 10 * S); fillStroke(ctx, "#8a5a3a", 3 * S);
      ctx.fillStyle = night ? "#3a3f52" : "#5f7fa6"; rr(ctx, W * 0.08, H * 0.38, W * 0.36, H * 0.16, 8 * S); fillStroke(ctx, night ? "#272b3a" : "#46618a", 2 * S);
      ctx.fillStyle = "#f2efe9"; rr(ctx, W * 0.1, H * 0.355, W * 0.13, H * 0.075, 6 * S); fillStroke(ctx, "#d8d2c4", 1.5 * S); rr(ctx, W * 0.25, H * 0.355, W * 0.13, H * 0.075, 6 * S); fillStroke(ctx, "#d8d2c4", 1.5 * S);
      // mesita y lámpara, pegada al lado de la cama
      rr(ctx, W * 0.48, H * 0.44, W * 0.1, H * 0.1, 4 * S); fillStroke(ctx, "#6b4a2f", 2 * S);
      ctx.fillStyle = "#e7b04a"; ctx.beginPath(); ctx.moveTo(W * 0.5, H * 0.34); ctx.lineTo(W * 0.58, H * 0.34); ctx.lineTo(W * 0.56, H * 0.44); ctx.lineTo(W * 0.52, H * 0.44); ctx.closePath(); ctx.fill();
      // cuadro en la pared, lejos de la ventana y de la cama
      rr(ctx, W * 0.8, H * 0.42, W * 0.14, H * 0.16, 4); fillStroke(ctx, "#f3e9cf", 3 * S);
    }
    if (set === "despacho") {
      ctx.fillStyle = "#1c2c38";
      for (let i = 0; i < 3; i++) { rr(ctx, W * (0.06 + i * 0.27), H * 0.1, W * 0.2, H * 0.3, 6); ctx.fill(); }
      // diplomas
      for (let i = 0; i < 3; i++) { rr(ctx, W * (0.1 + i * 0.27), H * 0.16, W * 0.12, H * 0.08, 4); fillStroke(ctx, "#f3e9cf", 3 * S); }
      ctx.fillStyle = "#c9a227"; ctx.font = `800 ${60 * S}px Montserrat, sans-serif`; ctx.textAlign = "center"; ctx.fillText("JEFE", W * 0.5, H * 0.08);
      clock(ctx, W * 0.86, H * 0.2, 40 * S, t, opt.hour);
    }
    if (set === "bar") {
      for (let r = 0; r < 2; r++) {
        ctx.fillStyle = "#3b1f14"; ctx.fillRect(W * 0.05, H * (0.22 + r * 0.16), W * 0.9, H * 0.015);
        for (let i = 0; i < 9; i++) { const bx = W * (0.09 + i * 0.1); const col = ["#2f7d5c", "#8b2e2e", "#c79a2b", "#4a6fa5"][(i + r) % 4]; rr(ctx, bx, H * (0.13 + r * 0.16), W * 0.035, H * 0.09, 6 * S); fillStroke(ctx, col, 2 * S); }
      }
      // lámparas
      for (let i = 0; i < 3; i++) { const lx = W * (0.2 + i * 0.3); ctx.strokeStyle = INK; ctx.lineWidth = 2 * S; ctx.beginPath(); ctx.moveTo(lx, 0); ctx.lineTo(lx, H * 0.06); ctx.stroke(); ctx.beginPath(); ctx.moveTo(lx - 40 * S, H * 0.09); ctx.lineTo(lx + 40 * S, H * 0.09); ctx.lineTo(lx + 18 * S, H * 0.06); ctx.lineTo(lx - 18 * S, H * 0.06); ctx.closePath(); fillStroke(ctx, "#e7b04a", 2 * S); const lg = ctx.createRadialGradient(lx, H * 0.1, 0, lx, H * 0.1, W * 0.25); lg.addColorStop(0, "rgba(255,210,120,0.35)"); lg.addColorStop(1, "rgba(255,210,120,0)"); ctx.fillStyle = lg; ctx.fillRect(lx - W * 0.25, H * 0.09, W * 0.5, H * 0.5); }
    }
  }
  ctx.restore();
}

// Mostrador / mesa delante de los personajes
export function drawForeground(ctx, set, W, H) {
  if (drawNewForeground(ctx, set, W, H)) return;
  const S = Math.min(W, H) / 1080;
  const top = H * 0.78;
  ctx.save();
  if (set === "calle" || set === "casa" || set === "dormitorio") { ctx.restore(); return; }
  const col = { bar: ["#6b3a22", "#4a2616"], despacho: ["#4a2f1f", "#2f1d13"], cocina: ["#cfd6d2", "#aeb8b2"] }[set] || ["#8a6a4c", "#6b5038"];
  const g = ctx.createLinearGradient(0, top, 0, H);
  g.addColorStop(0, col[0]); g.addColorStop(1, col[1]);
  ctx.fillStyle = g;
  ctx.fillRect(0, top, W, H - top);
  ctx.fillStyle = "rgba(255,255,255,0.12)";
  ctx.fillRect(0, top, W, 10 * S);
  ctx.fillStyle = "rgba(0,0,0,0.35)";
  ctx.fillRect(0, top + 10 * S, W, 6 * S);
  if (set === "oficina" || set === "despacho" || set === "reunion") {
    // portátil y taza
    ctx.save();
    ctx.translate(W * 0.72, top);
    rr(ctx, -90 * S, -10 * S, 180 * S, 12 * S, 4 * S); fillStroke(ctx, "#c7ccd6", 2 * S);
    ctx.beginPath(); ctx.moveTo(-80 * S, -10 * S); ctx.lineTo(-70 * S, -120 * S); ctx.lineTo(70 * S, -120 * S); ctx.lineTo(80 * S, -10 * S); ctx.closePath(); fillStroke(ctx, "#2b2f3a", 2 * S);
    ctx.restore();
    ctx.save(); ctx.translate(W * 0.2, top);
    rr(ctx, -22 * S, -50 * S, 44 * S, 50 * S, 6 * S); fillStroke(ctx, "#ffffff", 2 * S);
    ctx.restore();
  }
  if (set === "bar") {
    ctx.save(); ctx.translate(W * 0.75, top);
    rr(ctx, -20 * S, -70 * S, 40 * S, 70 * S, 8 * S); fillStroke(ctx, "rgba(255,200,80,0.85)", 2 * S);
    ctx.fillStyle = "#fff"; ctx.fillRect(-18 * S, -70 * S, 36 * S, 12 * S);
    ctx.restore();
  }
  ctx.restore();
}


// ---------- La cabra (orden del dueño 10/12/2026): cruza el fondo de vez en cuando, sin motivo; nadie la mira ni la comenta ----------
// Se dibuja en el decorado (detrás de los personajes), con los pies en (x, y) y altura h; dir = 1 camina hacia la derecha, -1 hacia la izquierda.
export const ADORNOS_CABRA = ["fiesta", "gafas_cadena", "tutu", "cono_obra", "chistera", "flotador", "flores", "capa", "corona", "auriculares"];
export function drawCabra(ctx, x, y, h, t, dir = 1, adorno = null) {
  const u = h / 100, paso = Math.sin(t * 9), bob = Math.abs(Math.sin(t * 9)) * 1.2 * u;
  const crema = "#f1ead9", sombra = "#d3c9b0", cuerno = "#a89870";
  ctx.save();
  ctx.translate(x, y); ctx.scale(dir, 1);
  ctx.lineJoin = "round"; ctx.lineCap = "round";
  ctx.beginPath(); ctx.ellipse(0, 0, 38 * u, 3.5 * u, 0, 0, Math.PI * 2); ctx.fillStyle = "rgba(0,0,0,0.20)"; ctx.fill();   // sombra en el suelo
  const pata = (px, fase, lejos) => {
    const sw = Math.sin(t * 9 + fase) * 6 * u, lift = Math.max(0, Math.cos(t * 9 + fase)) * 3 * u;
    ctx.beginPath(); ctx.moveTo(px * u, -34 * u - bob); ctx.lineTo(px * u + sw, -lift - 2 * u);
    ctx.lineWidth = 5.4 * u; ctx.strokeStyle = INK; ctx.stroke();
    ctx.lineWidth = 3.4 * u; ctx.strokeStyle = lejos ? sombra : crema; ctx.stroke();
    ctx.beginPath(); ctx.ellipse(px * u + sw + 1 * u, -lift - 1.6 * u, 3 * u, 2 * u, 0, 0, Math.PI * 2); ctx.fillStyle = INK; ctx.fill();   // pezuña
  };
  pata(-20, 0, true); pata(18, Math.PI, true);
  // cola corta y levantada
  ctx.beginPath(); ctx.moveTo(-32 * u, -54 * u - bob); ctx.quadraticCurveTo(-40 * u, -64 * u, -36 * u, -70 * u - bob);
  ctx.quadraticCurveTo(-31 * u, -62 * u, -29 * u, -52 * u - bob); ctx.closePath(); ctx.fillStyle = crema; ctx.fill(); ctx.lineWidth = 1.6 * u; ctx.strokeStyle = INK; ctx.stroke();
  // cuerpo
  ctx.beginPath(); ctx.ellipse(0, -48 * u - bob, 34 * u, 17 * u, 0, 0, Math.PI * 2); ctx.fillStyle = crema; ctx.fill(); ctx.lineWidth = 2.2 * u; ctx.strokeStyle = INK; ctx.stroke();
  ctx.beginPath(); ctx.ellipse(-4 * u, -40 * u - bob, 24 * u, 8 * u, 0, 0, Math.PI * 2); ctx.fillStyle = "rgba(160,140,100,0.25)"; ctx.fill();   // vientre
  pata(-26, Math.PI, false); pata(24, 0, false);
  // cuello y cabeza (mira al frente, ligeramente hacia abajo; no mira a nadie)
  const cab = Math.sin(t * 4.5) * 1.2 * u;
  ctx.beginPath(); ctx.moveTo(22 * u, -58 * u - bob); ctx.quadraticCurveTo(34 * u, -66 * u, 40 * u, -70 * u - bob + cab); ctx.lineTo(41 * u, -56 * u - bob + cab); ctx.quadraticCurveTo(34 * u, -44 * u, 24 * u, -38 * u - bob); ctx.closePath();
  ctx.fillStyle = crema; ctx.fill(); ctx.lineWidth = 2 * u; ctx.strokeStyle = INK; ctx.stroke();
  const hx = 46 * u, hy = -66 * u - bob + cab;
  // cuernos hacia atrás
  [[-3, 0], [3, -2]].forEach(([dx, dy], i) => {
    ctx.beginPath(); ctx.moveTo(hx - 4 * u + dx * u, hy - 8 * u + dy * u); ctx.quadraticCurveTo(hx - 12 * u, hy - 24 * u, hx - 24 * u, hy - 20 * u);
    ctx.lineWidth = 4.4 * u; ctx.strokeStyle = INK; ctx.stroke(); ctx.lineWidth = 2.6 * u; ctx.strokeStyle = i ? "#8e7f58" : cuerno; ctx.stroke();
  });
  // cabeza y hocico
  ctx.beginPath(); ctx.ellipse(hx, hy, 11 * u, 9 * u, 0.15, 0, Math.PI * 2); ctx.fillStyle = crema; ctx.fill(); ctx.lineWidth = 2 * u; ctx.strokeStyle = INK; ctx.stroke();
  ctx.beginPath(); ctx.ellipse(hx + 9 * u, hy + 3 * u, 6.5 * u, 5 * u, 0.2, 0, Math.PI * 2); ctx.fillStyle = sombra; ctx.fill(); ctx.stroke();
  ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(hx + 12 * u, hy + 2 * u, 1.1 * u, 0, Math.PI * 2); ctx.fill();   // nariz
  // oreja
  ctx.beginPath(); ctx.moveTo(hx - 5 * u, hy - 3 * u); ctx.quadraticCurveTo(hx - 16 * u, hy - 4 * u, hx - 15 * u, hy + 3 * u); ctx.quadraticCurveTo(hx - 9 * u, hy + 3 * u, hx - 5 * u, hy + 1 * u); ctx.closePath();
  ctx.fillStyle = sombra; ctx.fill(); ctx.lineWidth = 1.6 * u; ctx.strokeStyle = INK; ctx.stroke();
  // ojo ámbar con pupila horizontal
  ctx.beginPath(); ctx.ellipse(hx + 3 * u, hy - 2.5 * u, 2.6 * u, 2.2 * u, 0, 0, Math.PI * 2); ctx.fillStyle = "#e8b73c"; ctx.fill(); ctx.lineWidth = 1.2 * u; ctx.stroke();
  ctx.fillStyle = INK; ctx.fillRect(hx + 1.2 * u, hy - 3 * u, 3.6 * u, 1.2 * u);
  // barbita
  ctx.beginPath(); ctx.moveTo(hx + 7 * u, hy + 7 * u); ctx.lineTo(hx + 6 * u, hy + 15 * u); ctx.lineTo(hx + 10 * u, hy + 8 * u); ctx.closePath(); ctx.fillStyle = sombra; ctx.fill(); ctx.lineWidth = 1.4 * u; ctx.stroke();
  // Adorno bizarro (orden del dueño 10/12/2026): la cabra nunca pasa «desnuda»; cada pasada lleva uno distinto
  const el = (cx, cy, rx, ry, fill, rot = 0) => { ctx.beginPath(); ctx.ellipse(cx, cy, rx, ry, rot, 0, Math.PI * 2); ctx.fillStyle = fill; ctx.fill(); ctx.lineWidth = 1.5 * u; ctx.strokeStyle = INK; ctx.stroke(); };
  const tri = (a, b, c, fill) => { ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.lineTo(c[0], c[1]); ctx.closePath(); ctx.fillStyle = fill; ctx.fill(); ctx.lineWidth = 1.6 * u; ctx.strokeStyle = INK; ctx.stroke(); };
  const rect = (x0, y0, w, hh, fill) => { ctx.fillStyle = fill; ctx.fillRect(x0, y0, w, hh); ctx.lineWidth = 1.5 * u; ctx.strokeStyle = INK; ctx.strokeRect(x0, y0, w, hh); };
  const cx = hx - 2 * u, cy = hy - 8 * u, by = -48 * u - bob;
  if (adorno === "fiesta") { tri([cx - 6 * u, cy], [cx + 6 * u, cy], [cx, cy - 20 * u], "#ff4fa3"); el(cx, cy - 21 * u, 3 * u, 3 * u, "#ffd400"); [-3, 1, 4].forEach((d, i) => el(cx + d * u, cy - (5 + i * 5) * u, 1.3 * u, 1.3 * u, "#2fd3ff")); }
  else if (adorno === "gafas_cadena") { rect(hx + 0 * u, hy - 5 * u, 9 * u, 5 * u, "#111"); ctx.fillStyle = "#6cf"; ctx.fillRect(hx + 1 * u, hy - 4 * u, 3 * u, 1 * u); ctx.beginPath(); ctx.arc(26 * u, by - 12 * u, 17 * u, 0.2, Math.PI - 0.2); ctx.lineWidth = 3 * u; ctx.strokeStyle = INK; ctx.stroke(); ctx.lineWidth = 1.8 * u; ctx.strokeStyle = "#ffcc1a"; ctx.stroke(); el(26 * u, by + 5 * u, 4 * u, 4 * u, "#ffcc1a"); }
  else if (adorno === "tutu") { for (let i = -3; i <= 3; i++) el(i * 6 * u, by + 15 * u, 6 * u, 3.5 * u, i % 2 ? "#ff8ad8" : "#ffb3e8", i * 0.12); }
  else if (adorno === "cono_obra") { tri([cx - 7 * u, cy + 1 * u], [cx + 7 * u, cy + 1 * u], [cx, cy - 18 * u], "#ff7a1a"); rect(cx - 5 * u, cy - 7 * u, 10 * u, 3 * u, "#fff"); rect(cx - 9 * u, cy + 1 * u, 18 * u, 2.4 * u, "#ff7a1a"); }
  else if (adorno === "chistera") { rect(cx - 5 * u, cy - 15 * u, 10 * u, 15 * u, "#222"); rect(cx - 10 * u, cy - 1 * u, 20 * u, 3 * u, "#222"); rect(cx - 5 * u, cy - 5 * u, 10 * u, 2.4 * u, "#c0172d"); tri([hx + 3 * u, hy + 10 * u], [hx + 12 * u, hy + 8 * u], [hx + 8 * u, hy + 15 * u], "#c0172d"); tri([hx + 3 * u, hy + 10 * u], [hx - 4 * u, hy + 8 * u], [hx - 2 * u, hy + 15 * u], "#c0172d"); }
  else if (adorno === "flotador") { ctx.beginPath(); ctx.ellipse(0, by, 24 * u, 15 * u, 0, 0, Math.PI * 2); ctx.lineWidth = 9 * u; ctx.strokeStyle = INK; ctx.stroke(); ctx.lineWidth = 6.6 * u; ctx.strokeStyle = "#ffe14a"; ctx.stroke(); el(30 * u, by - 14 * u, 6 * u, 5 * u, "#ffe14a"); el(35 * u, by - 12 * u, 3 * u, 1.6 * u, "#ff8a1a"); }
  else if (adorno === "flores") { for (let i = 0; i < 6; i++) el((18 + i * 3.4) * u, by - (10 + i * 1.2) * u + 7 * u, 3.6 * u, 3.6 * u, ["#ff4f6d", "#ffd400", "#ff8a1a"][i % 3]); for (let i = 0; i < 3; i++) el(cx - 5 * u + i * 5 * u, cy + 1 * u, 3 * u, 3 * u, ["#ffd400", "#ff4fa3", "#7ee86b"][i]); }
  else if (adorno === "capa") { ctx.beginPath(); ctx.moveTo(24 * u, by - 10 * u); ctx.quadraticCurveTo(-10 * u, by - 24 * u - Math.sin(t * 9) * 5 * u, -52 * u, by - 8 * u + Math.sin(t * 9 + 1) * 6 * u); ctx.lineTo(-48 * u, by + 16 * u); ctx.quadraticCurveTo(-8 * u, by + 6 * u, 24 * u, by + 4 * u); ctx.closePath(); ctx.fillStyle = "#e0172d"; ctx.fill(); ctx.lineWidth = 1.8 * u; ctx.strokeStyle = INK; ctx.stroke(); }
  else if (adorno === "corona") { tri([cx - 8 * u, cy + 1 * u], [cx - 5 * u, cy - 10 * u], [cx - 1 * u, cy + 1 * u], "#ffcc1a"); tri([cx - 3 * u, cy + 1 * u], [cx + 1 * u, cy - 12 * u], [cx + 5 * u, cy + 1 * u], "#ffcc1a"); tri([cx + 3 * u, cy + 1 * u], [cx + 7 * u, cy - 10 * u], [cx + 10 * u, cy + 1 * u], "#ffcc1a"); el(cx + 1 * u, cy - 12 * u, 1.8 * u, 1.8 * u, "#e0172d"); rect(cx - 8 * u, cy + 1 * u, 18 * u, 3 * u, "#ffcc1a"); el(30 * u, by - 14 * u, 5 * u, 5 * u, "#ffcc1a"); }
  else if (adorno === "auriculares") { ctx.beginPath(); ctx.arc(hx - 2 * u, hy - 3 * u, 12 * u, Math.PI * 1.05, Math.PI * 1.95); ctx.lineWidth = 3.4 * u; ctx.strokeStyle = INK; ctx.stroke(); ctx.lineWidth = 1.8 * u; ctx.strokeStyle = "#444"; ctx.stroke(); el(hx - 12 * u, hy - 1 * u, 4.4 * u, 5.4 * u, "#e0172d"); el(hx + 8 * u, hy - 1 * u, 4.4 * u, 5.4 * u, "#e0172d"); }
  ctx.restore();
}
