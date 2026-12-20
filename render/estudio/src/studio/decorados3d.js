// Decorados 3D (29/11/2026): estancias de la casa renderizadas offline con three.js (scripts/decorados3d.mjs) y guardadas como PNG
// verticales 1080x1920 en public/decorados3d/ (Vite los copia a dist/decorados3d/). Son ADITIVOS: no tocan ningún decorado existente.
// Se pintan a pantalla completa como fondo (PNG de 1620x2880: el zoom de cámara hasta ~1,8x no pixela); el primer término ya va dentro del PNG.
// El id del decorado es el `set` de la escena; el _dia/_noche lo elige esNoche3d(background).
export const SETS_3D = [
  ["salon3d", "Salón 3D (sofá, tele y ventana)"],
  ["cocina3d", "Cocina 3D (damero, nevera y ventana)"],
  ["dormitorio3d", "Dormitorio 3D (cama, armario y ventana)"],
  ["bano3d", "Baño 3D (bañera, lavabo e inodoro)"],
  ["pasillo3d", "Pasillo 3D (puerta de entrada y consola)"],
  ["portal3d", "Portal 3D (buzones, puerta de cristal y escalera)"],
  // Fotorrealistas por IA (19/12/2026): se crean UNA vez y se guardan para siempre (equipo/decorados_biblioteca.md).
  ["salonreal", "Salón real (foto: sofá rojo, tele, ventana y alfombra)"],
  ["cocinareal", "Cocina real (foto: damero, nevera y ventana)"],
  ["dormitorioreal", "Dormitorio real (foto: cama, armario y ventana)"],
  ["banoreal", "Baño real (foto: bañera, lavabo e inodoro)"],
];
// Decorados con FOTO del Laboratorio de Vídeo (15/12/2026): `foto_<id>`; laboratorio/decorados_foto.py deja su PNG de dibujo (_dia/_noche) en dist/decorados3d/ antes del render. El flujo nunca los usa.
export const isSet3d = (set) => SETS_3D.some(([id]) => id === set) || /^foto_[a-z0-9]{3,20}$/.test(String(set || ""));

// Día o noche del decorado (30/11/2026). Orden: bg.luz explícita ("noche"/"dia", la pone el guion) > hora de salida en Madrid
// (noche de 20:00 a 06:59) > bg.night (el generador lo activa desde las 21 h). Sin hora ni night: día.
export const esNoche3d = (bg = {}) => {
  if (bg.luz === "noche" || bg.luz === "dia") return bg.luz === "noche";
  const h = Number(bg.hour);
  if (bg.hour != null && Number.isFinite(h)) return h >= 20 || h < 7 || !!bg.night;
  return !!bg.night;
};

// Los decorados fotorrealistas (id acabado en «real», 19/12/2026) van en JPG (una foto pesa 8x menos); los 3D de dibujo, en PNG.
const rutaImg = (set, night) => `/decorados3d/${set}_${night ? "noche" : "dia"}.${/real$/.test(set) ? "jpg" : "png"}`;
const imgs = new Map(); // url -> { img, promesa }

// Precarga la imagen (la espera engine.prepare antes de renderizar). Devuelve una promesa que nunca rechaza.
export function precargarDecorado3d(set, night) {
  const url = rutaImg(set, !!night);
  if (!imgs.has(url)) {
    const e = { img: null, promesa: null };
    e.promesa = new Promise((res) => {
      const im = new Image();
      im.onload = () => { e.img = im; res(im); };
      im.onerror = () => { console.error("Decorado 3D sin cargar:", url); res(null); };
      im.src = url;
    });
    imgs.set(url, e);
  }
  return imgs.get(url).promesa;
}

// Pinta el fondo (cover). Si la imagen aún no cargó, la pide y deja un color liso para no romper nada.
export function drawSet3d(ctx, set, W, H, opt = {}) {
  const url = rutaImg(set, !!opt.night);
  precargarDecorado3d(set, opt.night);
  const im = imgs.get(url).img;
  if (!im) { ctx.fillStyle = opt.night ? "#2a2236" : "#d9b98c"; ctx.fillRect(0, 0, W, H); return true; }
  const k = Math.max(W / im.naturalWidth, H / im.naturalHeight), w = im.naturalWidth * k, h = im.naturalHeight * k;
  ctx.drawImage(im, (W - w) / 2, (H - h) / 2, w, h);
  return true;
}
