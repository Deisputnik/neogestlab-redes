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
  // 25/12/2026. callereal solo tiene día (de noche gen_episodios.py deja el dibujo).
  ["pasilloreal", "Pasillo real (foto: puerta de entrada y consola)"],
  ["portalreal", "Portal real (foto: buzones, puerta de cristal y escalera)"],
  ["callereal", "Calle real (foto: calle de barrio con acera)"],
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

// 25/12/2026: la foto se desenfoca (sigma 3) y se oscurece un 5 % UNA vez al cargar, para que los dibujos destaquen. Si algo falla, la foto tal cual.
function suavizar(im) {
  try {
    const c = document.createElement("canvas");
    c.width = im.naturalWidth; c.height = im.naturalHeight;
    const g = c.getContext("2d");
    g.filter = "blur(3px) brightness(0.95)";
    g.drawImage(im, -9, -9, c.width + 18, c.height + 18); // margen: el desenfoque no deja el borde transparente
    return c;
  } catch { return im; }
}

// ¿La foto ya se intentó cargar y no hay imagen? El motor pinta entonces el decorado de dibujo (`background.respaldo`).
export const falloDecorado3d = (set, night) => !imgs.get(rutaImg(set, !!night))?.img;

// Precarga la imagen (la espera engine.prepare antes de renderizar). Devuelve una promesa que nunca rechaza.
export function precargarDecorado3d(set, night) {
  const url = rutaImg(set, !!night);
  if (!imgs.has(url)) {
    const e = { img: null, promesa: null };
    e.promesa = new Promise((res) => {
      const im = new Image();
      im.onload = () => { e.img = /real$/.test(set) ? suavizar(im) : im; res(im); };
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
  const iw = im.naturalWidth || im.width, ih = im.naturalHeight || im.height;
  const k = Math.max(W / iw, H / ih), w = iw * k, h = ih * k;
  ctx.drawImage(im, (W - w) / 2, (H - h) / 2, w, h);
  return true;
}
