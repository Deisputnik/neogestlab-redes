// Las estancias de la casa (cada una recibe el Constructor B y construye día o noche según B.noche).
import * as THREE from "three";
import { BACK, ALTO, rng, ctex, tono, habitacion, cuadro, reloj, libros, planta, florero, cojin, lamparaMesa, lamparaPie, colgante, cortinas, placa, interruptor, puerta, taza,
  texTarima, texCamino, texHidraulica, texBaldosa, texAzulejo, texPapel, texAlfombra, texCielo, texCalle, texArte, luces } from "./lib.js";

// ---------- atrezo con gracia ----------
// Gato dormido hecho un ovillo (cuerpo, cabeza, orejas, cola y rayas).
function gato(B, x, y, z, o = {}) {
  const c = o.color ?? 0xe8934a, s = o.s ?? 1, g = B.grupo(x, y, z, o.ry || 0);
  B.sph(0.16 * s, c, 0, 0.1 * s, 0, { parent: g, sx: 1.25, sy: 0.72, sz: 1, rough: 0.95, ao: false });
  B.sph(0.095 * s, c, 0.17 * s, 0.1 * s, 0.05 * s, { parent: g, rough: 0.95, ao: false });
  for (const sx of [-1, 1]) { const e = new THREE.Mesh(new THREE.ConeGeometry(0.035 * s, 0.07 * s, 4), B.mat(c, { rough: 0.95 })); e.position.set(0.19 * s, 0.2 * s, 0.05 * s + sx * 0.055 * s); e.rotation.x = sx * 0.25; e.castShadow = true; g.add(e); }
  const cola = new THREE.Mesh(new THREE.TorusGeometry(0.15 * s, 0.032 * s, 10, 24, 4), B.mat(c, { rough: 0.95 })); cola.position.set(-0.02 * s, 0.05 * s, 0.0); cola.rotation.x = Math.PI / 2; cola.rotation.z = 2.5; cola.castShadow = true; g.add(cola);
  for (let i = 0; i < 3; i++) B.box(0.012 * s, 0.02 * s, 0.1 * s, tono(c, 0.7), -0.02 * s + i * 0.05 * s, 0.17 * s, 0, { parent: g, ao: false, r: 0.004, cast: false });
  B.sph(0.012 * s, 0x222222, 0.245 * s, 0.11 * s, 0.075 * s, { parent: g, ao: false, cast: false }); B.sph(0.012 * s, 0x222222, 0.245 * s, 0.11 * s, 0.025 * s, { parent: g, ao: false, cast: false });
  B.sph(0.014 * s, 0xf08ab0, 0.26 * s, 0.085 * s, 0.05 * s, { parent: g, ao: false, cast: false });
  B.sombra(x, z, 0.62 * s, 0.5 * s, 0.25);
  return g;
}
// Guitarra española apoyada (cuerpo con boca, mástil y clavijero).
function guitarra(B, x, z, ry = 0, rz = 0.18) {
  const g = B.grupo(x, 0, z, ry), madera = 0xc47a38;
  const cuerpo = B.grupo(0, 0.38, 0); cuerpo.rotation.z = rz; g.add(cuerpo);
  B.cyl(0.19, 0.08, madera, 0, -0.1, 0, { parent: cuerpo, rot: [Math.PI / 2, 0, 0], rough: 0.35, metal: 0.05, ao: false, seg: 32 });
  B.cyl(0.14, 0.08, madera, 0, 0.18, 0, { parent: cuerpo, rot: [Math.PI / 2, 0, 0], rough: 0.35, metal: 0.05, ao: false, seg: 32 });
  B.cyl(0.055, 0.005, 0x1b1410, 0, -0.07, 0.042, { parent: cuerpo, rot: [Math.PI / 2, 0, 0], ao: false, cast: false });
  B.box(0.045, 0.62, 0.035, 0x4a2a18, 0, 0.3, 0, { parent: cuerpo, r: 0.008, ao: false });
  B.box(0.07, 0.13, 0.03, 0x4a2a18, 0, 0.9, 0, { parent: cuerpo, r: 0.01, ao: false });
  B.box(0.18, 0.025, 0.035, 0x2a1810, 0, -0.2, 0.01, { parent: cuerpo, r: 0.006, ao: false, cast: false });
  B.sombra(x, z, 0.5, 0.4, 0.22);
}
// Plato decorativo de pared (cerámica de pueblo).
function platoDeco(B, x, y, z, r, c1 = 0x2f7f8f, c2 = 0xe8b64a, ry = 0) {
  const t = ctex(256, 256, (g) => { g.fillStyle = tmp(c1); g.beginPath(); g.arc(128, 128, 118, 0, 7); g.fill(); g.fillStyle = "#fffaf0"; g.beginPath(); g.arc(128, 128, 98, 0, 7); g.fill(); g.save(); g.translate(128, 128); for (let i = 0; i < 8; i++) { g.rotate(Math.PI / 4); g.fillStyle = i % 2 ? tmp(c1) : tmp(c2); g.beginPath(); g.ellipse(0, -52, 17, 40, 0, 0, 7); g.fill(); } g.fillStyle = tmp(c2); g.beginPath(); g.arc(0, 0, 22, 0, 7); g.fill(); g.restore(); }, { clamp: true });
  const gr = B.grupo(x, y, z, ry);
  B.cyl(r, 0.025, 0xfffaf0, 0, 0, 0, { parent: gr, rot: [Math.PI / 2, 0, 0], rough: 0.2, ao: false, rt: r * 0.96 });
  B.plano(r * 1.9, r * 1.9, t, 0, 0, 0.0135, { parent: gr, lit: true, rough: 0.2, transp: true });
}
const tmp = (n) => "#" + n.toString(16).padStart(6, "0");
// Botijo de barro.
function botijo(B, x, y, z) { B.lathe([[0, 0], [0.07, 0], [0.11, 0.07], [0.115, 0.14], [0.08, 0.2], [0.04, 0.22], [0.0, 0.22]], 0xc98a5a, x, y, z, { rough: 0.7, ao: false }); B.cyl(0.015, 0.1, 0xc98a5a, x + 0.1, y + 0.1, z, { rot: [0, 0, -0.9], ao: false }); B.cyl(0.015, 0.09, 0xc98a5a, x, y + 0.22, z, { ao: false }); B.sph(0.04, 0xc98a5a, x - 0.02, y + 0.32, z, { sy: 0.4, ao: false }); }
// Jamón ibérico en jamonero (pezuña, caña y corte).
function jamon(B, x, y, z, ry = 0) {
  const g = B.grupo(x, y, z, ry);
  B.box(0.62, 0.04, 0.22, 0x6b4a2f, 0, 0, 0, { parent: g, r: 0.018, ao: false, rough: 0.5 }); B.box(0.06, 0.3, 0.05, 0x4a3320, -0.16, 0.04, 0, { parent: g, r: 0.012, ao: false }); B.box(0.18, 0.03, 0.06, 0x4a3320, -0.16, 0.3, 0, { parent: g, r: 0.012, ao: false });
  const pata = B.grupo(0.02, 0.23, 0); pata.rotation.z = 0.12; g.add(pata);
  B.sph(0.12, 0x9a3a2e, 0.08, 0, 0, { parent: pata, sx: 1.5, sy: 1.0, sz: 0.95, rough: 0.5, ao: false });
  B.sph(0.095, 0xf0c9b8, -0.03, 0.045, 0.0, { parent: pata, sx: 1.4, sy: 0.7, sz: 0.88, rough: 0.5, ao: false });
  B.sph(0.07, 0xd96a58, 0.22, 0.0, 0.06, { parent: pata, sx: 0.4, sy: 1.0, sz: 0.5, rough: 0.35, ao: false });
  const cana = B.cyl(0.032, 0.24, 0x6a3b2a, -0.12, 0.13, 0, { parent: pata, rot: [0, 0, 0.75], rt: 0.045, ao: false, rough: 0.5 });
  void cana;
  B.box(0.075, 0.05, 0.05, 0x1f1812, -0.27, 0.27, 0, { parent: pata, r: 0.018, ao: false, rot: [0, 0, 0.75] });
  B.box(0.04, 0.04, 0.3, 0x4a3320, 0.24, 0.04, 0, { parent: g, r: 0.01, ao: false });
}
// Cuenco de fruta.
function frutero(B, x, y, z, s = 1) {
  B.lathe([[0, 0], [0.07 * s, 0], [0.16 * s, 0.07 * s], [0.165 * s, 0.075 * s]], 0xd9a05b, x, y, z, { rough: 0.45, ao: false });
  [[0xd9534f, 0, 0], [0xe8a838, 0.07, 0.02], [0x7bc24a, -0.06, 0.03], [0xf0c030, 0.02, -0.06], [0xd9534f, -0.04, -0.04]].forEach(([c, dx, dz], i) => B.sph(0.055 * s, c, x + dx * s, y + 0.1 * s + (i % 2) * 0.03, z + dz * s, { rough: 0.35, ao: false }));
}

// Estantería abierta: laterales, baldas, fondo y libros/objetos por hueco. objetos: {índiceDeHueco: (x,y,z)=>...}
function estanteria(B, x, z, w, h, d, o = {}) {
  const c = o.color ?? 0x8a5430, n = o.baldas ?? 5, r = rng(o.seed ?? 4);
  B.box(0.03, h, d, c, x - w / 2 + 0.015, 0, z, { r: 0.008, rough: 0.5 }); B.box(0.03, h, d, c, x + w / 2 - 0.015, 0, z, { r: 0.008, rough: 0.5 });
  B.box(w - 0.06, h, 0.012, tono(c, 0.7), x, 0, z - d / 2 + 0.006, { r: 0.002, ao: false, cast: false });
  for (let i = 0; i <= n; i++) B.box(w - 0.06, 0.03, d, tono(c, 0.92), x, i * (h - 0.03) / n, z, { r: 0.008, ao: false, rough: 0.5 });
  const alto = (h - 0.03) / n;
  for (let i = 0; i < n; i++) {
    const y = i * alto + 0.03;
    if (o.objetos?.[i]) { o.objetos[i](x, y, z); if (i !== 4 || !o.todoLibros) continue; }
    const nl = Math.max(3, Math.floor((w - 0.1) / 0.058)); libros(B, x - w / 2 + 0.045, y, z, nl, { seed: (o.seed ?? 4) * 7 + i, alto: Math.min(0.3, alto - 0.1), fondo: d * 0.65, inclinado: r() > 0.5 });
  }
}
const win = (x, y0, w, h) => ({ x, y0, w, h, cy: y0 + h / 2 });

// ============================== SALÓN ==============================
function salon3d(B) {
  const noche = B.noche, W0 = win(-0.3, 1.0, 0.95, 1.1);
  const wallTex = texPapel("#f6e2b4", "#f0cf8e", "rayas", 3);
  habitacion(B, { hw: 1.65, wall: 0xffffff, wallTex, wallS: 0.5, floorTex: texTarima("#c98f5a", 3), win: W0, cielo: texCielo(noche ? "noche" : "dia"), zocalo: 0xfff8ec, dado: { h: 0.82, color: 0x2f7f8f } });
  luces(B, { win: W0, puntos: [[0.0, 1.85, -1.7, 10], [1.5, 1.5, BACK + 0.5, 7]], sombras: 2, sunX: 0.12 });
  cortinas(B, -0.3, 1.4, 0.3, 2.3, 0xc7553a, BACK + 0.16, 0.24);
  // sofá de terciopelo bajo la ventana
  const sc = 0xc24e3a, sc2 = 0xa63f2e, sx0 = -0.3;
  B.box(1.5, 0.2, 0.84, sc2, sx0, 0.08, BACK + 0.5, { r: 0.04, tela: true });
  B.box(0.62, 0.16, 0.66, sc, sx0 - 0.33, 0.26, BACK + 0.55, { r: 0.07, seg: 5, tela: true }); B.box(0.62, 0.16, 0.66, sc, sx0 + 0.33, 0.26, BACK + 0.55, { r: 0.07, seg: 5, tela: true });
  B.box(1.5, 0.5, 0.2, sc, sx0, 0.3, BACK + 0.21, { r: 0.08, seg: 5, tela: true });
  B.box(0.2, 0.34, 0.84, sc2, sx0 - 0.65, 0.2, BACK + 0.5, { r: 0.07, seg: 5, tela: true }); B.box(0.2, 0.34, 0.84, sc2, sx0 + 0.65, 0.2, BACK + 0.5, { r: 0.07, seg: 5, tela: true });
  for (const dx of [-0.68, 0.68]) for (const dz of [0.1, 0.85]) B.cyl(0.03, 0.08, 0x4a2f1c, sx0 + dx, 0, BACK + dz, { rt: 0.022, ao: false });
  cojin(B, -0.78, 0.34, BACK + 0.4, 0xe8b64a, { rot: [-0.15, 0.3, 0.1] }); cojin(B, -0.54, 0.34, BACK + 0.42, 0x2f7f8f, { rot: [-0.12, -0.15, -0.05], w: 0.3 }); cojin(B, 0.12, 0.34, BACK + 0.4, 0xf3e8cc, { rot: [-0.14, 0.2, 0.08] });
  B.box(0.4, 0.04, 0.46, 0x2f7f8f, 0.28, 0.54, BACK + 0.5, { r: 0.015, tela: true, rot: [0, 0.2, 0.12], ao: false }); // manta en el brazo
  gato(B, -0.12, 0.42, BACK + 0.62, { ry: 0.3, s: 0.9 });
  // estantería alta en la esquina izquierda (abierta, con libros y objetos)
  estanteria(B, -1.38, BACK + 0.2, 0.52, 2.0, 0.34, { baldas: 5, seed: 21, objetos: { 1: (x, y, z) => planta(B, x + 0.08, y, z, { tipo: "colgante", s: 0.4 }), 4: (x, y, z) => { florero(B, x - 0.08, y, z, { color: 0xc24e3a, s: 0.9 }); botijo(B, x + 0.12, y, z); } } });
  // mueble de la tele con patas, tele, altavoz y marquitos
  const tx = 0.98;
  B.box(1.0, 0.46, 0.42, 0x8a5430, tx, 0.14, BACK + 0.26, { r: 0.02, rough: 0.5 });
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) B.cyl(0.02, 0.14, 0x4a2f1c, tx + sx * 0.44, 0, BACK + 0.26 + sz * 0.15, { rt: 0.014, ao: false });
  for (const dx of [-0.24, 0.24]) { B.box(0.46, 0.38, 0.01, 0x6f4222, tx + dx, 0.18, BACK + 0.475, { r: 0.006, ao: false, cast: false }); B.sph(0.014, 0xe8c36a, tx + dx * 0.25, 0.4, BACK + 0.485, { metal: 0.8, rough: 0.3, ao: false }); }
  B.box(0.8, 0.46, 0.05, 0x14171f, tx, 0.62, BACK + 0.2, { r: 0.012, rough: 0.2, metal: 0.3, em: noche ? 0x6f9cff : 0x1a2540, emi: noche ? 0.8 : 0.35 });
  B.box(0.7, 0.38, 0.005, noche ? 0x8fb4ff : 0x25314f, tx, 0.66, BACK + 0.226, { r: 0.004, ao: false, cast: false, em: noche ? 0x7fa6ff : 0x1c2845, emi: noche ? 1.2 : 0.25 });
  planta(B, 1.4, 0.6, BACK + 0.28, { tipo: "cactus", s: 0.5 }); florero(B, 0.6, 0.6, BACK + 0.28, { color: 0xe8b64a, s: 0.9 });
  // lámpara de pie en la esquina derecha
  lamparaPie(B, 1.55, BACK + 0.3, { h: 1.5 });
  // balda sobre la tele, rótulo de marca, reloj y platos
  B.box(1.0, 0.04, 0.2, 0x8a5430, tx - 0.1, 1.48, BACK + 0.12, { r: 0.015, rough: 0.5 });
  libros(B, 0.5, 1.52, BACK + 0.14, 7, { seed: 5, alto: 0.24 }); botijo(B, 1.0, 1.52, BACK + 0.14); florero(B, 1.2, 1.52, BACK + 0.14, { color: 0x2f7f8f, s: 0.8 });
  placa(B, 0.66, 0.3, 0.95, 2.28, BACK + 0.04);
  reloj(B, 0.42, 2.0, BACK + 0.05, 0.12);
  platoDeco(B, 0.62, 1.2, BACK + 0.05, 0.09, 0x2f7f8f, 0xe8b64a); platoDeco(B, 0.86, 1.14, BACK + 0.05, 0.07, 0xc24e3a, 0x2f7f8f); platoDeco(B, 1.1, 1.2, BACK + 0.05, 0.085, 0xe8b64a, 0x2f7f8f);
  // paredes laterales: marcos y guitarra
  cuadro(B, 0.5, 0.62, -1.64, 1.75, -1.2, { ry: Math.PI / 2, arte: "paisaje", marco: 0x8a5430, metal: 0 });
  cuadro(B, 0.34, 0.34, -1.64, 1.5, -0.55, { ry: Math.PI / 2, arte: "abstracto", marco: 0xe8c36a });
  cuadro(B, 0.5, 0.62, 1.64, 1.75, -1.2, { ry: -Math.PI / 2, arte: "retrato", marco: 0x8a5430, metal: 0 });
  cuadro(B, 0.34, 0.34, 1.64, 1.5, -0.55, { ry: -Math.PI / 2, arte: "mapa", marco: 0xe8c36a });
  guitarra(B, 1.5, -0.1, -0.5, -0.12);
  // alfombra, mesa baja y primer término
  B.alfombra(2.0, 1.3, 0, -1.2, texAlfombra("#2f7f8f", "#c24e3a", "#e8b64a", "#f3e8cc"));
  B.cyl(0.3, 0.04, 0x8a5430, -0.95, 0.38, -1.2, { rough: 0.4, seg: 48, ao: false }); B.cyl(0.035, 0.38, 0x6f4222, -0.95, 0.025, -1.2, { ao: false }); B.cyl(0.18, 0.04, 0x6f4222, -0.95, 0.025, -1.2, { rt: 0.04, ao: false });
  taza(B, -0.88, 0.42, -1.15, 0xf4f1e8); libros(B, -1.1, 0.42, -1.27, 3, { seed: 2, alto: 0.04, fondo: 0.2 }); florero(B, -0.98, 0.42, -1.3, { color: 0xe8b64a, s: 0.7 });
  colgante(B, 0.0, 1.85, -1.7, { color: 0xfff0c0, r: 0.3 });
  B.cyl(0.26, 0.34, 0xe8b64a, -1.35, 0, -0.25, { rt: 0.3, seg: 36, rough: 0.9, tela: true });
  B.cyl(0.15, 0.04, 0xf3e8cc, -1.35, 0.34, -0.25, { rt: 0.15, ao: false, tela: true });
  if (!noche) B.charco(-0.35, -0.2, 1.7, 2.6, "255,235,170", 0.14); else { B.charco(0.0, -1.4, 2.2, 2.2, "255,190,100", 0.3); B.charco(1.4, BACK + 0.8, 1.2, 1.2, "255,200,120", 0.3); }
}



// ---------- piezas de primer término ----------
function zapatillas(B, x, z, c = 0xd9534f, ry = 0, y = 0) {
  const g = B.grupo(x, y, z, ry);
  [-0.075, 0.075].forEach((dx) => { B.box(0.1, 0.05, 0.26, c, dx, 0, 0, { parent: g, r: 0.022, seg: 4, tela: true, ao: false }); B.box(0.1, 0.07, 0.11, tono(c, 0.85), dx, 0.04, -0.07, { parent: g, r: 0.03, seg: 4, tela: true, ao: false }); B.box(0.1, 0.012, 0.27, 0xf3e8cc, dx, -0.004, 0, { parent: g, r: 0.005, ao: false, cast: false }); });
  if (!y) B.sombra(x, z, 0.42, 0.42, 0.3);
}
function cesta(B, x, z, c = 0xc99a5b, ropa = 0x4f9db5) {
  B.lathe([[0, 0], [0.2, 0], [0.24, 0.42], [0.255, 0.44], [0.255, 0.4], [0.22, 0.4]], c, x, 0, z, { rough: 0.9, ao: true });
  B.cyl(0.235, 0.02, 0xa87c43, x, 0.4, z, { rt: 0.24, ao: false });
  B.box(0.26, 0.1, 0.2, ropa, x - 0.02, 0.42, z, { rot: [0, 0.4, 0.15], r: 0.04, tela: true, ao: false }); B.box(0.16, 0.08, 0.2, 0xf0e6d0, x + 0.07, 0.46, z + 0.02, { rot: [0.2, -0.3, 0], r: 0.04, tela: true, ao: false });
}
function felpudo(B, x, z, w = 0.8, d = 0.5, c = 0xd9534f, c2 = 0xf3e8cc, o = {}) {
  const t = ctex(256, 160, (g, cw, ch) => { g.fillStyle = tmp(c); g.fillRect(0, 0, cw, ch); g.strokeStyle = tmp(c2); g.lineWidth = 12; g.strokeRect(14, 14, cw - 28, ch - 28); g.fillStyle = tmp(c2); for (let i = 0; i < 7; i++) g.fillRect(40 + i * 28, ch / 2 - 6, 14, 12); ruidoMini(g, cw, ch); }, { clamp: true });
  B.box(w, 0.025, d, 0xffffff, x, 0, z, { map: t, r: 0.01, rough: 1, ao: false, cast: false, rot: o.rot });
  B.sombra(x, z, w + 0.1, d + 0.1, 0.18);
}
function ruidoMini(g, w, h) { const r = rng(2); for (let i = 0; i < 900; i++) { g.fillStyle = r() > 0.5 ? "rgba(255,255,255,0.12)" : "rgba(0,0,0,0.12)"; g.fillRect(r() * w, r() * h, 2, 2); } }
function taburete(B, x, z, h = 0.45, c = 0x8a5430) { B.cyl(0.17, 0.04, c, x, h - 0.04, z, { rt: 0.17, rough: 0.5, ao: false }); [-1, 1].forEach((sx) => [-1, 1].forEach((sz) => B.cyl(0.016, h - 0.04, tono(c, 0.8), x + sx * 0.1, 0, z + sz * 0.1, { rt: 0.012, ao: false, rot: [sz * 0.05, 0, -sx * 0.05] }))); B.sombra(x, z, 0.5, 0.5, 0.3); }
function silla(B, x, z, ry, c = 0xd9694a) { const g = B.grupo(x, 0, z, ry); B.box(0.4, 0.05, 0.4, c, 0, 0.42, 0, { parent: g, r: 0.02, ao: false }); B.box(0.4, 0.5, 0.04, c, 0, 0.47, -0.18, { parent: g, r: 0.02, ao: false }); [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(([a, b]) => B.cyl(0.018, 0.42, 0x6f4222, a * 0.17, 0, b * 0.17, { parent: g, ao: false })); B.sombra(x, z, 0.6, 0.6, 0.28); }
// Vapor de la olla / espuma: esferas translúcidas.
function bruma(B, x, y, z, n, rgb = 0xffffff, op = 0.55, r0 = 0.04) { for (let i = 0; i < n; i++) B.sph(r0 + i * 0.012, rgb, x + Math.sin(i * 1.7) * 0.03, y + i * 0.08, z + Math.cos(i * 1.3) * 0.02, { op: op - i * 0.07, ao: false, cast: false, rough: 1 }); }
function ristra(B, x, y, z, n = 9) { B.cyl(0.006, n * 0.058 + 0.05, 0xb59a6a, x, y - n * 0.058, z, { ao: false, cast: false }); for (let i = 0; i < n; i++) { const rr = 0.04 - Math.abs(i - n / 2) * 0.0012; B.sph(rr, i % 3 ? 0xf6efe0 : 0xe8d9c0, x + (i % 2 ? 0.025 : -0.025), y - i * 0.058, z + (i % 2 ? 0.01 : -0.01), { sy: 0.85, ao: false, rough: 0.8 }); } }
function toalla(B, x, y, z, c, w = 0.34, h = 0.5) { B.box(w, h, 0.05, c, x, y, z, { r: 0.02, seg: 4, tela: true, ao: false }); B.box(w, 0.035, 0.052, tono(c, 1.25), x, y + 0.08, z, { r: 0.01, ao: false, cast: false }); }
// Cartelito de la nevera / tablón: papel con notas de colores
function notas(B, x, y, z, cols, ry = 0, w = 0.07) { cols.forEach((c, i) => { B.box(w, w * 1.1, 0.004, c, x + (i % 3) * (w + 0.015), y - Math.floor(i / 3) * (w * 1.25), z, { r: 0.001, ao: false, cast: false, rot: [0, ry, (i % 2 ? 0.08 : -0.06)] }); }); }
function imán(B, x, y, z, c) { B.sph(0.016, c, x, y, z, { sz: 0.5, ao: false, cast: false }); }

// ============================== COCINA ==============================
function cocina3d(B) {
  const noche = B.noche, W0 = win(-0.85, 1.15, 0.85, 0.85);
  habitacion(B, { hw: 1.55, wall: 0xffffff, wallTex: texPapel("#f8e5a8", "#f1d68a", "liso", 5), wallS: 0.5, floorTex: texBaldosa("#f3e8cc", "#e0906b", 9, true), floorW: 0.6, floorH: 0.6, floorRough: 0.4, win: W0, cielo: texCielo(noche ? "noche" : "dia"), zocalo: 0xffffff });
  luces(B, { win: W0, puntos: [[0.15, 1.75, -0.9, 9], [0.1, 1.75, BACK + 0.5, 6]], sombras: 2, sunX: -0.12 });
  // frente de azulejos (bajo la ventana y a su derecha)
  const az = (w, h) => { const t = texAzulejo("#79c3cc", "#e8f3f3", 4, "#e8b64a"); t.repeat.set(w / 0.6, h / 0.6); return t; };
  B.box(1.15, 0.24, 0.02, 0xffffff, -0.98, 0.92, BACK + 0.011, { map: az(1.15, 0.24), r: 0.002, cast: false, ao: false, rough: 0.25 });
  B.box(1.25, 0.62, 0.02, 0xffffff, 0.2, 0.92, BACK + 0.011, { map: az(1.25, 0.62), r: 0.002, cast: false, ao: false, rough: 0.25 });
  // muebles bajos con puertas y tirador
  const cab = 0x2f8f9a;
  B.box(2.3, 0.1, 0.6, 0x3a2a24, -0.4, 0, BACK + 0.32, { r: 0.01, ao: false });
  B.box(2.3, 0.78, 0.6, cab, -0.4, 0.1, BACK + 0.32, { r: 0.015, rough: 0.45 });
  for (let i = 0; i < 4; i++) { B.box(0.54, 0.7, 0.02, tono(cab, 1.12), -1.28 + i * 0.58, 0.13, BACK + 0.625, { r: 0.012, cast: false, ao: false, rough: 0.4 }); B.box(0.46, 0.62, 0.012, tono(cab, 0.95), -1.28 + i * 0.58, 0.17, BACK + 0.64, { r: 0.008, cast: false, ao: false, rough: 0.4 }); B.cyl(0.011, 0.14, 0xe8e2d4, -1.1 + i * 0.58, 0.62, BACK + 0.66, { metal: 0.8, rough: 0.25, ao: false, rot: [0, 0, 0] }); }
  B.box(2.34, 0.045, 0.66, 0xd9a56a, -0.4, 0.88, BACK + 0.33, { r: 0.012, rough: 0.4 });
  // fregadero con grifo (bajo la ventana)
  B.box(0.58, 0.015, 0.4, 0xc4ccd6, -0.85, 0.925, BACK + 0.36, { r: 0.006, metal: 0.8, rough: 0.25, ao: false }); B.box(0.5, 0.012, 0.32, 0x7f8a99, -0.85, 0.934, BACK + 0.36, { r: 0.004, metal: 0.8, rough: 0.4, ao: false, cast: false });
  B.cyl(0.018, 0.3, 0xdfe5ec, -0.85, 0.92, BACK + 0.13, { metal: 0.9, rough: 0.2, ao: false }); B.box(0.02, 0.02, 0.17, 0xdfe5ec, -0.85, 1.2, BACK + 0.2, { r: 0.008, metal: 0.9, rough: 0.2, ao: false }); B.sph(0.02, 0xd9534f, -0.9, 0.95, BACK + 0.16, { ao: false }); B.sph(0.02, 0x4f9db5, -0.8, 0.95, BACK + 0.16, { ao: false });
  // placa de cocina con olla humeante y sartén
  B.box(0.64, 0.014, 0.5, 0x1a1d26, 0.1, 0.925, BACK + 0.35, { r: 0.006, rough: 0.12, metal: 0.3, ao: false });
  [[-0.14, -0.11], [0.14, -0.11], [-0.14, 0.11], [0.14, 0.11]].forEach(([dx, dz]) => { B.cyl(0.07, 0.006, 0x3a3f4c, 0.1 + dx, 0.935, BACK + 0.35 + dz, { ao: false, cast: false, rough: 0.3 }); B.cyl(0.035, 0.007, 0x14171f, 0.1 + dx, 0.935, BACK + 0.35 + dz, { ao: false, cast: false }); });
  B.cyl(0.13, 0.17, 0xc24e3a, -0.04, 0.94, BACK + 0.26, { rough: 0.3, metal: 0.2 }); B.cyl(0.14, 0.025, 0xa83f2e, -0.04, 1.1, BACK + 0.26, { rt: 0.145, rough: 0.3, ao: false }); B.sph(0.025, 0x222222, -0.04, 1.14, BACK + 0.26, { ao: false });
  B.box(0.07, 0.03, 0.04, 0x222222, 0.1, 1.0, BACK + 0.26, { ao: false });
  bruma(B, -0.04, 1.18, BACK + 0.26, 4);
  B.cyl(0.11, 0.04, 0x2a2d36, 0.22, 0.94, BACK + 0.48, { rt: 0.12, metal: 0.4, rough: 0.35 }); B.box(0.2, 0.025, 0.04, 0x2a2d36, 0.38, 0.97, BACK + 0.48, { r: 0.01, ao: false });
  // campana extractora e iluminación
  B.box(0.7, 0.1, 0.5, 0xc9d1dc, 0.1, 1.56, BACK + 0.28, { r: 0.02, metal: 0.7, rough: 0.3 }); B.box(0.24, 0.62, 0.22, 0xb7c0cd, 0.1, 1.66, BACK + 0.2, { r: 0.02, metal: 0.7, rough: 0.3 });
  // armario alto de pared, jarras de especias y reloj
  B.box(0.38, 0.8, 0.34, cab, 0.62, 1.55, BACK + 0.19, { r: 0.015, rough: 0.45 }); B.box(0.34, 0.74, 0.012, tono(cab, 1.12), 0.62, 1.58, BACK + 0.365, { r: 0.01, cast: false, ao: false }); B.cyl(0.011, 0.14, 0xe8e2d4, 0.52, 1.7, BACK + 0.38, { metal: 0.8, rough: 0.25, ao: false });
  reloj(B, -1.42, 2.2, BACK + 0.05, 0.12);
  ristra(B, -1.43, 1.95, BACK + 0.06, 9);
  // jamón ibérico en su jamonero, frutero y cacerolas colgadas
  jamon(B, -1.28, 0.925, BACK + 0.36, 0.2);
  frutero(B, 0.6, 0.925, BACK + 0.45, 0.8);
  // nevera redonda con nota de marca e imanes
  const fx = 1.13, fc = 0xf6efe0;
  B.box(0.74, 1.88, 0.66, fc, fx, 0, BACK + 0.36, { r: 0.07, seg: 5, rough: 0.28, metal: 0.1 });
  B.box(0.7, 0.012, 0.02, 0x9aa3ad, fx, 1.32, BACK + 0.695, { r: 0.004, cast: false, ao: false });
  B.box(0.03, 0.4, 0.04, 0xdfe5ec, fx - 0.28, 1.4, BACK + 0.715, { r: 0.014, metal: 0.9, rough: 0.2, ao: false }); B.box(0.03, 0.62, 0.04, 0xdfe5ec, fx - 0.28, 0.5, BACK + 0.715, { r: 0.014, metal: 0.9, rough: 0.2, ao: false });
  placa(B, 0.42, 0.18, fx + 0.04, 1.78, BACK + 0.695, { marco: 0xe8c36a });
  notas(B, fx - 0.15, 1.2, BACK + 0.698, [0xf6e05a, 0xf08ab0, 0x7fd0e8, 0xffffff, 0xa6e07a], 0);
  [[fx + 0.2, 1.05, 0xd9534f], [fx - 0.2, 0.78, 0x4f9db5], [fx + 0.1, 0.9, 0xe8b64a]].forEach(([x, y, c]) => imán(B, x, y, BACK + 0.7, c));
  B.box(0.72, 0.5, 0.4, cab, fx, 1.95, BACK + 0.22, { r: 0.015, rough: 0.45 }); B.box(0.66, 0.44, 0.012, tono(cab, 1.12), fx, 1.98, BACK + 0.42, { r: 0.008, cast: false, ao: false }); B.cyl(0.011, 0.12, 0xe8e2d4, fx - 0.3, 2.1, BACK + 0.44, { metal: 0.8, rough: 0.25, ao: false });
  planta(B, fx + 0.1, 2.45, BACK + 0.22, { tipo: "colgante", s: 0.45 });
  // lámpara colgante de globo
  colgante(B, -0.05, 2.1, -0.9, { tipo: "globo", color: 0xfdf6e0, r: 0.2 });
  // paredes laterales: platos y cuadro
  platoDeco(B, -1.54, 1.7, -0.7, 0.14, 0x2f7f8f, 0xe8b64a, Math.PI / 2); platoDeco(B, -1.54, 1.45, -1.15, 0.11, 0xc24e3a, 0x2f7f8f, Math.PI / 2); platoDeco(B, -1.54, 1.78, -1.4, 0.1, 0xe8b64a, 0xc24e3a, Math.PI / 2);
  cuadro(B, 0.5, 0.4, 1.54, 1.6, -0.9, { ry: -Math.PI / 2, arte: "flores", marco: 0x8a5430, metal: 0 });
  // primer término: felpudo, taburete, cubo de basura, cesta de fruta
  felpudo(B, -0.55, -0.45, 0.9, 0.5, 0xd9534f);
  taburete(B, 1.05, -0.55, 0.46, 0x8a5430);
  B.lathe([[0, 0], [0.13, 0], [0.15, 0.4], [0.16, 0.42], [0.16, 0.4]], 0x8f98a6, -1.28, 0, -0.75, { rough: 0.35, metal: 0.5 }); B.cyl(0.165, 0.025, 0x6d7685, -1.28, 0.4, -0.75, { rt: 0.16, metal: 0.5, rough: 0.35, ao: false });
  if (!noche) B.charco(-0.7, -0.6, 1.3, 2.6, "255,235,170", 0.12); else B.charco(0.15, -0.9, 2.0, 2.0, "255,190,100", 0.28);
}

// ============================== DORMITORIO ==============================
function dormitorio3d(B) {
  const noche = B.noche, W0 = win(0.0, 1.0, 0.85, 1.15);
  habitacion(B, { hw: 1.6, wall: 0xffffff, wallTex: texPapel("#cbe3f4", "#a9cfe9", "flor", 4), wallS: 0.5, floorTex: texTarima("#d8ae7c", 8), win: W0, cielo: texCielo(noche ? "noche" : "dia"), zocalo: 0xffffff, dado: { h: 0.7, color: 0xffffff } });
  luces(B, { win: W0, puntos: [[0.18, 0.95, BACK + 0.4, 6], [-0.1, 1.85, -0.8, 7]], sombras: 2, sunX: 0.2 });
  cortinas(B, 0.0, 1.45, 0.45, 2.32, 0xe5b94d, BACK + 0.16, 0.22);
  // armario de dos puertas con espejo
  const wx = -1.02, wc = 0xb98a56;
  B.box(1.1, 2.15, 0.58, wc, wx, 0.06, BACK + 0.32, { r: 0.02, rough: 0.5 }); B.box(1.18, 0.1, 0.62, tono(wc, 0.85), wx, 2.2, BACK + 0.33, { r: 0.02, rough: 0.5 });
  for (const sx of [-1, 1]) B.cyl(0.03, 0.06, 0x4a2f1c, wx + sx * 0.5, 0, BACK + 0.55, { rt: 0.022, ao: false });
  B.box(0.52, 1.95, 0.02, tono(wc, 1.1), wx - 0.27, 0.12, BACK + 0.615, { r: 0.012, cast: false, ao: false, rough: 0.45 }); B.box(0.44, 1.8, 0.012, tono(wc, 0.95), wx - 0.27, 0.19, BACK + 0.63, { r: 0.008, cast: false, ao: false });
  B.box(0.52, 1.95, 0.02, tono(wc, 1.1), wx + 0.27, 0.12, BACK + 0.615, { r: 0.012, cast: false, ao: false, rough: 0.45 });
  const esp = ctex(64, 256, (g, w, h) => { const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, "#d6ecf7"); gr.addColorStop(0.5, "#a9d0e6"); gr.addColorStop(1, "#cde7f3"); g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(255,255,255,0.7)"; g.save(); g.translate(18, 0); g.rotate(0.35); g.fillRect(0, -40, 10, 400); g.fillRect(24, -40, 4, 400); g.restore(); }, { clamp: true });
  B.plano(0.4, 1.7, esp, wx + 0.27, 1.0, BACK + 0.628, { lit: true, rough: 0.1 });
  B.cyl(0.012, 0.22, 0xe8c36a, wx - 0.05, 0.95, BACK + 0.64, { metal: 0.8, rough: 0.25, ao: false }); B.cyl(0.012, 0.22, 0xe8c36a, wx + 0.05, 0.95, BACK + 0.64, { metal: 0.8, rough: 0.25, ao: false });
  B.sph(0.035, 0xd9534f, wx - 0.4, 2.3, BACK + 0.4, { sy: 0.7, ao: false }); B.box(0.5, 0.18, 0.3, 0xe8b64a, wx + 0.1, 2.3, BACK + 0.38, { r: 0.03, tela: true, ao: false });
  // cama de 90 al lado derecho: cabecero, colchón, edredón a rayas, almohadas y osito
  const bx = 0.98;
  B.box(1.12, 0.3, 2.05, 0x8a5430, bx, 0.05, BACK + 1.1, { r: 0.03, rough: 0.5 });
  B.box(1.2, 0.95, 0.09, 0x6f4222, bx, 0.1, BACK + 0.07, { r: 0.04, seg: 5, rough: 0.5 }); B.box(1.28, 0.06, 0.1, 0x5a3418, bx, 1.05, BACK + 0.07, { r: 0.025, rough: 0.5 });
  B.box(1.06, 0.2, 1.96, 0xfbf3e4, bx, 0.35, BACK + 1.1, { r: 0.06, seg: 5, tela: true, rough: 0.9 });
  const edr = ctex(256, 256, (g, w, h) => { g.fillStyle = "#e8905b"; g.fillRect(0, 0, w, h); g.fillStyle = "#f6dfc2"; for (let i = 0; i < 8; i += 2) g.fillRect(0, i * 32, w, 32); g.fillStyle = "rgba(255,255,255,0.4)"; for (let i = 0; i < 8; i++) g.fillRect(0, i * 32 + 4, w, 3); }, { rx: 1, ry: 2 });
  B.box(1.12, 0.1, 1.3, 0xffffff, bx, 0.52, BACK + 1.52, { map: edr, r: 0.04, seg: 5, tela: true, rough: 0.95 });
  B.box(1.14, 0.16, 0.2, 0xe8905b, bx, 0.5, BACK + 2.1, { r: 0.07, seg: 5, tela: true, ao: false });
  B.box(0.46, 0.14, 0.34, 0xffffff, bx - 0.24, 0.55, BACK + 0.38, { r: 0.06, seg: 6, tela: true, rot: [-0.1, 0.08, 0], ao: false }); B.box(0.46, 0.14, 0.34, 0xfde7ee, bx + 0.24, 0.55, BACK + 0.38, { r: 0.06, seg: 6, tela: true, rot: [-0.1, -0.06, 0], ao: false });
  // osito de peluche
  const og = B.grupo(bx + 0.38, 0.55, BACK + 0.85, -0.3), oc = 0xb98056;
  B.sph(0.1, oc, 0, 0.1, 0, { parent: og, sy: 1.05, ao: false, rough: 0.95 }); B.sph(0.075, oc, 0, 0.25, 0, { parent: og, ao: false, rough: 0.95 }); B.sph(0.035, 0xe8c9a4, 0, 0.24, 0.06, { parent: og, ao: false, sz: 0.7 });
  [-1, 1].forEach((s) => { B.sph(0.03, oc, s * 0.065, 0.31, 0, { parent: og, ao: false }); B.sph(0.035, oc, s * 0.11, 0.12, 0.02, { parent: og, ao: false }); B.sph(0.035, oc, s * 0.06, 0.0, 0.07, { parent: og, ao: false }); B.sph(0.009, 0x222222, s * 0.03, 0.27, 0.065, { parent: og, ao: false, cast: false }); });
  B.sph(0.014, 0x222222, 0, 0.245, 0.075, { parent: og, ao: false, cast: false }); B.sph(0.02, 0xd9534f, 0, 0.17, 0.085, { parent: og, ao: false, sx: 2, sy: 0.7, sz: 0.6 });
  // mesilla con lámpara, despertador y vaso
  const mx = 0.2;
  B.box(0.44, 0.52, 0.4, 0x9a6a3e, mx, 0.06, BACK + 0.26, { r: 0.02, rough: 0.5 }); B.box(0.38, 0.2, 0.012, tono(0x9a6a3e, 1.1), mx, 0.3, BACK + 0.465, { r: 0.008, cast: false, ao: false }); B.sph(0.016, 0xe8c36a, mx, 0.4, BACK + 0.475, { metal: 0.8, rough: 0.3, ao: false });
  B.box(0.38, 0.2, 0.012, tono(0x9a6a3e, 1.1), mx, 0.08, BACK + 0.465, { r: 0.008, cast: false, ao: false }); B.sph(0.016, 0xe8c36a, mx, 0.18, BACK + 0.475, { metal: 0.8, rough: 0.3, ao: false });
  [-1, 1].forEach((sx) => B.cyl(0.02, 0.06, 0x4a2f1c, mx + sx * 0.17, 0, BACK + 0.14, { rt: 0.014, ao: false }));
  lamparaMesa(B, mx - 0.06, 0.58, BACK + 0.26, { base: 0xd9534f, pantalla: 0xfff0c0, s: 1.1 });
  B.cyl(0.04, 0.05, 0xe8b64a, mx + 0.13, 0.58, BACK + 0.3, { rt: 0.05, ao: false, rough: 0.3 }); B.cyl(0.032, 0.002, 0xffffff, mx + 0.13, 0.634, BACK + 0.3, { ao: false, cast: false });
  libros(B, mx + 0.1, 0.58, BACK + 0.18, 3, { seed: 7, alto: 0.04, fondo: 0.14 });
  // guirnalda de luces sobre el cabecero y marcos
  for (let i = 0; i <= 14; i++) { const t = i / 14, x = 0.35 + t * 1.2, y = 2.18 - Math.sin(t * Math.PI) * 0.1 - (t > 0.5 ? 0 : 0) ; const c = [0xffd27a, 0xff8f8f, 0x9fe0ff, 0xb6f09a][i % 4]; B.sph(0.016, c, x, y, BACK + 0.04, { em: noche ? c : 0x000000, emi: noche ? 2.2 : 0.0, ao: false, cast: false }); if (noche) B.halo(x, y, BACK + 0.06, 0.17, ["255,210,120", "255,140,140", "150,220,255", "180,240,150"][i % 4], 0.8); }
  cuadro(B, 0.5, 0.36, 0.98, 1.78, BACK + 0.04, { arte: "barco", marco: 0xfff8ea, metal: 0 });
  placa(B, 0.5, 0.24, 1.35, 1.38, BACK + 0.04);
  cuadro(B, 0.28, 0.36, -0.55, 2.0, BACK + 0.035, { arte: "flores", marco: 0xe8c36a });
  // repisa con peluches y planta sobre la mesilla
  planta(B, -0.42, 0.0, BACK + 0.15, { tipo: "ficus", s: 0.55, maceta: 0xe8b64a });
  // paredes laterales
  cuadro(B, 0.46, 0.6, -1.59, 1.7, -0.9, { ry: Math.PI / 2, arte: "paisaje", marco: 0xfff8ea, metal: 0 });
  cuadro(B, 0.36, 0.46, 1.59, 1.6, -0.9, { ry: -Math.PI / 2, arte: "abstracto", marco: 0xe8c36a });
  // alfombra redonda, zapatillas y cesta
  const rr = ctex(512, 512, (g, w, h) => { g.fillStyle = "#e58fa6"; g.fillRect(0, 0, w, h); [["#f7c7d3", 0.78], ["#e58fa6", 0.62], ["#fff0ee", 0.46], ["#c9708a", 0.3], ["#f7c7d3", 0.14]].forEach(([c, r]) => { g.fillStyle = c; g.beginPath(); g.arc(w / 2, h / 2, (w / 2) * r, 0, 7); g.fill(); }); ruidoMini(g, w, h); }, { clamp: true });
  B.cyl(0.85, 0.03, 0xffffff, -0.1, 0.0, -0.95, { map: rr, seg: 56, rough: 1, ao: false, cast: false, rt: 0.85 });
  B.sombra(-0.1, -0.95, 1.9, 1.9, 0.12);
  colgante(B, -0.1, 1.9, -0.8, { color: 0xfff0c0, r: 0.28 });
  zapatillas(B, 0.45, -0.45, 0x4f9db5, -0.3); cesta(B, -1.28, -0.75, 0xc99a5b, 0xe8b64a);
  if (!noche) B.charco(0.0, -0.4, 1.3, 2.6, "255,235,170", 0.12); else { B.charco(0.2, BACK + 0.6, 1.2, 1.2, "255,190,100", 0.35); B.charco(-0.1, -0.8, 2.0, 2.0, "255,190,100", 0.22); }
}



// ============================== BAÑO ==============================
function bano3d(B) {
  const noche = B.noche, W0 = win(-0.65, 1.45, 0.6, 0.55);
  habitacion(B, { hw: 1.25, wall: 0xffffff, wallTex: texAzulejo("#f6fafb", "#b0d3da", 4, null), wallS: 0.6, wallRough: 0.25, floorTex: texBaldosa("#dbe9ed", "#b9d3da", 7, true), floorW: 0.6, floorH: 0.6, floorRough: 0.35, win: W0, cielo: texCielo(noche ? "noche" : "dia"), zocalo: 0x7cc3d0, ceil: 0xf2f8fa, ceilMold: 0xffffff });
  luces(B, { win: W0, puntos: [[0.0, 2.0, -0.9, 8], [0.4, 1.6, BACK + 0.4, 6]], sombras: 2, sunX: -0.15 });
  // friso de azulejos decorativos
  const fr = texAzulejo("#2a9db5", "#d8eef2", 6, "#f0c14a"); fr.repeat.set(2.5 / 0.6, 0.12 / 0.6);
  B.box(2.5, 0.12, 0.014, 0xffffff, 0, 1.1, BACK + 0.008, { map: fr, r: 0.002, cast: false, ao: false, rough: 0.2 });
  // bañera llena de espuma con grifo, ducha y patito
  const bx = -0.62;
  B.box(1.2, 0.58, 0.8, 0xfafdfe, bx, 0.04, BACK + 0.44, { r: 0.11, seg: 6, rough: 0.12, metal: 0.05 });
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) B.cyl(0.04, 0.07, 0xe8c36a, bx + sx * 0.5, 0, BACK + 0.44 + sz * 0.3, { rt: 0.03, metal: 0.9, rough: 0.25, ao: false });
  B.box(1.0, 0.012, 0.62, 0x8fdcee, bx, 0.595, BACK + 0.44, { r: 0.005, op: 0.9, rough: 0.05, ao: false, cast: false, em: 0x2a8ca0, emi: 0.15 });
  for (const [dx, dz, rr] of [[-0.3, 0.0, 0.09], [-0.15, 0.1, 0.07], [0.0, -0.05, 0.1], [0.15, 0.08, 0.08], [0.3, -0.04, 0.09], [0.38, 0.1, 0.06], [-0.4, -0.1, 0.06], [-0.05, 0.12, 0.06], [0.2, -0.12, 0.07], [-0.22, -0.14, 0.07]]) B.sph(rr, 0xffffff, bx + dx, 0.62 + rr * 0.45, BACK + 0.44 + dz, { rough: 0.3, ao: false, sy: 0.8 });
  // patito de goma
  const dg = B.grupo(bx + 0.12, 0.7, BACK + 0.5, 0.4);
  B.sph(0.07, 0xffd33d, 0, 0.04, 0, { parent: dg, sx: 1.25, rough: 0.35, ao: false }); B.sph(0.045, 0xffd33d, 0.07, 0.11, 0, { parent: dg, rough: 0.35, ao: false }); B.box(0.045, 0.02, 0.035, 0xf08a2a, 0.115, 0.1, 0, { parent: dg, r: 0.008, ao: false }); B.sph(0.008, 0x222222, 0.095, 0.13, 0.03, { parent: dg, ao: false, cast: false }); B.sph(0.008, 0x222222, 0.095, 0.13, -0.03, { parent: dg, ao: false, cast: false });
  // grifería y ducha
  B.cyl(0.018, 0.14, 0xdfe5ec, bx + 0.0, 0.6, BACK + 0.07, { metal: 0.9, rough: 0.2, ao: false }); B.box(0.02, 0.02, 0.16, 0xdfe5ec, bx, 0.72, BACK + 0.15, { r: 0.008, metal: 0.9, rough: 0.2, ao: false });
  [-0.12, 0.12].forEach((dx) => B.sph(0.022, 0x4f9db5, bx + dx, 0.66, BACK + 0.07, { metal: 0.6, rough: 0.3, ao: false }));
  B.cyl(0.014, 0.9, 0xdfe5ec, bx - 0.5, 0.75, BACK + 0.06, { metal: 0.9, rough: 0.2, ao: false }); B.box(0.014, 0.014, 0.18, 0xdfe5ec, bx - 0.5, 1.64, BACK + 0.14, { r: 0.006, metal: 0.9, rough: 0.2, ao: false }); B.cyl(0.07, 0.03, 0xdfe5ec, bx - 0.5, 1.58, BACK + 0.24, { rt: 0.03, metal: 0.9, rough: 0.2, ao: false });
  // cortina de ducha recogida
  // lavabo con pie, grifo y espejo con aplique
  const lx = 0.4;
  B.lathe([[0, 0], [0.06, 0], [0.06, 0.7], [0.0, 0.72]], 0xfafdfe, lx, 0, BACK + 0.2, { rough: 0.15, ao: true });
  B.box(0.52, 0.12, 0.4, 0xfafdfe, lx, 0.74, BACK + 0.24, { r: 0.05, seg: 5, rough: 0.12 }); B.box(0.4, 0.012, 0.28, 0xd6e8ee, lx, 0.855, BACK + 0.25, { r: 0.004, ao: false, cast: false, rough: 0.1 });
  B.cyl(0.014, 0.12, 0xdfe5ec, lx, 0.85, BACK + 0.1, { metal: 0.9, rough: 0.2, ao: false }); B.box(0.014, 0.014, 0.1, 0xdfe5ec, lx, 0.96, BACK + 0.14, { r: 0.006, metal: 0.9, rough: 0.2, ao: false });
  const espejo = ctex(64, 128, (g, w, h) => { const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, "#dff2f8"); gr.addColorStop(1, "#a9d3e2"); g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(255,255,255,0.75)"; g.save(); g.translate(14, 0); g.rotate(0.35); g.fillRect(0, -30, 9, 220); g.fillRect(22, -30, 3, 220); g.restore(); }, { clamp: true });
  B.box(0.62, 0.82, 0.03, 0xe8c36a, lx, 1.12, BACK + 0.02, { r: 0.02, metal: 0.4, rough: 0.35 }); B.plano(0.52, 0.72, espejo, lx, 1.53, BACK + 0.0375, { lit: true, rough: 0.08 });
  for (const sx of [-1, 1]) { B.cyl(0.035, 0.05, 0xfff1c8, lx + sx * 0.38, 1.4, BACK + 0.08, { em: noche ? 0xffe2a0 : 0x000000, emi: 1.1, ao: false, cast: false, rough: 0.4 }); if (noche) B.halo(lx + sx * 0.38, 1.42, BACK + 0.12, 0.45, "255,225,160", 0.8); }
  B.cyl(0.035, 0.1, 0xb9e5f0, lx + 0.18, 0.855, BACK + 0.3, { rt: 0.04, op: 0.8, rough: 0.1, ao: false }); B.cyl(0.006, 0.12, 0xd9534f, lx + 0.17, 0.9, BACK + 0.3, { rot: [0, 0, 0.2], ao: false, cast: false }); B.cyl(0.006, 0.12, 0x4f9db5, lx + 0.19, 0.9, BACK + 0.3, { rot: [0, 0, -0.1], ao: false, cast: false });
  B.cyl(0.03, 0.1, 0xe8905b, lx - 0.15, 0.855, BACK + 0.3, { rt: 0.025, rough: 0.3, ao: false }); B.cyl(0.012, 0.03, 0xe8905b, lx - 0.15, 0.95, BACK + 0.3, { ao: false });
  // inodoro con cisterna y tapa
  const ix = 0.98;
  B.box(0.42, 0.42, 0.2, 0xfafdfe, ix, 0.4, BACK + 0.14, { r: 0.05, seg: 5, rough: 0.12 }); B.box(0.46, 0.03, 0.24, 0xe8f2f5, ix, 0.82, BACK + 0.14, { r: 0.012, ao: false, rough: 0.12 }); B.cyl(0.03, 0.02, 0xdfe5ec, ix, 0.84, BACK + 0.14, { metal: 0.9, ao: false });
  B.lathe([[0, 0], [0.12, 0], [0.19, 0.2], [0.2, 0.4], [0.0, 0.4]], 0xfafdfe, ix, 0, BACK + 0.4, { rough: 0.12 }); B.cyl(0.19, 0.04, 0xe8f2f5, ix, 0.4, BACK + 0.4, { rt: 0.2, ao: false, rough: 0.12 }); B.cyl(0.14, 0.012, 0x7fcde0, ix, 0.44, BACK + 0.4, { rt: 0.14, ao: false, cast: false, op: 0.85 });
  // botiquín con rótulo, rollo de papel y toalla colgada
  B.box(0.46, 0.56, 0.12, 0xffffff, ix, 1.25, BACK + 0.06, { r: 0.03, rough: 0.3 }); B.box(0.4, 0.5, 0.012, 0xd6ecf3, ix, 1.28, BACK + 0.126, { r: 0.01, ao: false, cast: false, rough: 0.1 });
  placa(B, 0.5, 0.24, ix, 2.2, BACK + 0.04);
  B.cyl(0.05, 0.1, 0xffffff, 1.17, 0.5, BACK + 0.07, { rot: [0, 0, Math.PI / 2], ao: false }).position.set(1.1, 0.62, BACK + 0.08);
  toalla(B, 0.72, 0.96, BACK + 0.04, 0xf0a8c0, 0.3, 0.52); B.cyl(0.018, 0.36, 0xdfe5ec, 0.72, 1.5, BACK + 0.05, { rot: [0, 0, Math.PI / 2], metal: 0.9, ao: false, cast: false });
  // ventana: macetita y colgante
  planta(B, -0.55, 1.5, BACK + 0.12, { tipo: "cactus", s: 0.32 });
  colgante(B, 0.0, 1.95, -0.9, { tipo: "globo", color: 0xfff6d8, r: 0.18 });
  // primer término: alfombrilla, báscula, cesta de ropa y taburete con toallas
  B.box(0.8, 0.025, 0.48, 0x2a9db5, -0.2, 0, -0.5, { r: 0.012, tela: true, ao: false, cast: false, rough: 1 }); B.box(0.7, 0.026, 0.04, 0xf2f7f8, -0.2, 0, -0.5, { r: 0.004, ao: false, cast: false });
  B.sombra(-0.2, -0.5, 0.9, 0.58, 0.18);
  B.box(0.32, 0.045, 0.3, 0xf6f9fa, 0.58, 0, -0.5, { r: 0.02, rough: 0.2, rot: [0, 0.4, 0] }); B.box(0.16, 0.012, 0.07, 0x2a2f45, 0.58, 0.045, -0.5, { r: 0.004, ao: false, cast: false, rot: [0, 0.4, 0] });
  cesta(B, 0.98, -0.9, 0xc99a5b, 0xd9534f);
  B.box(0.3, 0.3, 0.3, 0x8a5430, -1.0, 0, -0.65, { r: 0.02, rough: 0.5 }); toalla(B, -1.0, 0.3, -0.65, 0x2a9db5, 0.34, 0.07); toalla(B, -1.0, 0.36, -0.65, 0xf0e6d0, 0.32, 0.07);
  if (!noche) B.charco(-0.65, -0.9, 1.0, 2.0, "255,240,190", 0.12); else B.charco(0.0, -0.9, 1.8, 1.8, "255,200,120", 0.22);
}

// ============================== PASILLO ==============================
function pasillo3d(B) {
  const noche = B.noche, fondo = -3.3, W0 = win(0, 2.08, 0.8, 0.3);
  habitacion(B, { hw: 1.0, back: fondo, wall: 0xffffff, wallTex: texPapel("#f6d9bd", "#eec3a0", "rombo", 6), wallS: 0.5, floorTex: texHidraulica("#e6d3ac", "#9fc0b6", "#d9a980", "#dfc47e", 11), floorW: 0.3, floorH: 0.3, floorRough: 0.4, win: { ...W0, mull: "no" }, cielo: texCielo(noche ? "noche" : "dia"), zocalo: 0xfff8ec, dado: { h: 0.95, color: 0x4f8a6a } });
  luces(B, { win: W0, back: fondo, puntos: [[0, 2.2, -0.5, 8], [0, 2.2, -2.3, 8]], sombras: 2, sunX: 0.0, sunI: 2.4, moonI: 0.9 });
  // puerta de entrada al fondo con mirilla, número y pomo; ventanuco superior en la pared
  puerta(B, 0, fondo + 0.07, 0, { w: 0.95, h: 2.0, color: 0x7d4a2a, marco: 0xfff8ec, pomo: 0xe8c36a });
  B.cyl(0.02, 0.02, 0xc8ced6, 0, 1.55, fondo + 0.15, { rot: [Math.PI / 2, 0, 0], metal: 0.9, rough: 0.2, ao: false });
  B.box(0.14, 0.07, 0.01, 0xe8c36a, 0.0, 1.7, fondo + 0.14, { r: 0.004, metal: 0.7, rough: 0.3, ao: false, cast: false });
  felpudo(B, 0, fondo + 0.5, 0.8, 0.45, 0x2f7f8f, 0xf3e8cc);
  // alfombra de pasillo (camino) a lo largo
  B.alfombra(0.72, 5.6, 0, -1.0, texCamino());
  // izquierda: consola con espejo, lámpara, jarrón y cuenco, y marcos de galería
  const zc = -1.6, lx = -0.82;
  B.box(0.34, 0.05, 1.05, 0x8a5430, lx, 0.78, zc, { r: 0.015, rough: 0.5 });
  [[-0.4, -0.45], [0.4, -0.45], [-0.4, 0.45], [0.4, 0.45]].forEach(([dx, dz]) => B.cyl(0.022, 0.78, 0x6f4222, lx + dx * 0.35, 0, zc + dz, { rt: 0.016, ao: false }));
  B.box(0.3, 0.08, 0.94, 0x7a4a28, lx, 0.67, zc, { r: 0.012, rough: 0.5, ao: false });
  B.box(0.035, 0.9, 0.62, 0xe8c36a, -0.982, 1.2, zc, { r: 0.015, metal: 0.4, rough: 0.35 }); B.box(0.01, 0.8, 0.52, 0xcce6f0, -0.962, 1.25, zc, { r: 0.004, rough: 0.05, ao: false, cast: false });
  B.lathe([[0, 0], [0.07, 0], [0.09, 0.1], [0.05, 0.24], [0.04, 0.3], [0.06, 0.32]], 0x2f7f8f, lx, 0.8, zc - 0.28, { rough: 0.2, ao: false }); florero(B, lx, 0.8, zc - 0.28, { color: 0x2f7f8f, s: 0.01 });
  for (let i = 0; i < 4; i++) B.sph(0.035, [0xf06a6a, 0xf5c04a, 0xffffff, 0xf08ab0][i], lx + Math.sin(i * 2) * 0.04, 1.14 + i * 0.05, zc - 0.28 + Math.cos(i * 2) * 0.04, { ao: false, rough: 0.5 });
  B.lathe([[0, 0], [0.1, 0.0], [0.13, 0.05], [0.12, 0.06]], 0xd9534f, lx, 0.805, zc + 0.25, { rough: 0.3, ao: false }); B.sph(0.02, 0xe8b64a, lx + 0.02, 0.87, zc + 0.25, { ao: false }); B.sph(0.02, 0xe8b64a, lx - 0.03, 0.87, zc + 0.27, { ao: false });
  lamparaMesa(B, lx, 0.8, zc + 0.02, { base: 0xe8b64a, pantalla: 0xfff0c0, s: 0.8 });
  const gal = [[-0.62, 1.6, 0.34, 0.44, "retrato", 0xe8c36a], [-0.25, 1.62, 0.3, 0.3, "flores", 0xfff8ea], [0.12, 1.65, 0.42, 0.32, "paisaje", 0x8a5430], [-0.45, 1.98, 0.3, 0.34, "abstracto", 0xe8c36a], [-0.05, 1.99, 0.36, 0.26, "barco", 0xfff8ea]];
  gal.forEach(([dz, y, w, h, arte, marco], i) => cuadro(B, w, h, -0.995, y + 0.45 * (i > 2 ? 1 : 0) - (i > 2 ? 0.06 : 0), -0.55 + dz * 1.4 - 1.5 + 1.5 * 0, { ry: Math.PI / 2, arte, marco, metal: 0.2, seed: i + 2 }));
  // derecha: puerta de habitación, percha con abrigo, y cuadro de marca
  puerta(B, 0.985, -1.25, -Math.PI / 2, { w: 0.82, h: 2.05, color: 0xc9a06a, marco: 0xfff8ec });
  B.box(0.04, 0.1, 0.9, 0x6f4222, 0.975, 1.6, -2.6, { r: 0.015, rough: 0.5 }); [0, 1, 2].forEach((i) => B.sph(0.025, 0xe8c36a, 0.93, 1.62, -2.9 + i * 0.3, { metal: 0.8, rough: 0.3, ao: false }));
  B.box(0.16, 0.85, 0.42, 0x3f6f8f, 0.88, 0.74, -2.6, { r: 0.05, seg: 4, tela: true, ao: false }); B.sph(0.09, 0x3f6f8f, 0.88, 1.58, -2.6, { ao: false });
  B.box(0.1, 0.95, 0.46, 0xd9534f, 0.89, 0.62, -2.9, { r: 0.04, seg: 4, tela: true, ao: false });
  B.box(0.14, 0.12, 0.34, 0xe8b64a, 0.9, 1.69, -2.3, { r: 0.04, seg: 4, tela: true, ao: false, rot: [0, 0, 0.2] });
  placa(B, 0.55, 0.26, 0.985, 2.05, -2.0, { ry: -Math.PI / 2 });
  // plafones con halo
  [-0.4, -2.3].forEach((z) => { B.cyl(0.2, 0.07, 0xfdf6e0, 0, ALTO - 0.07, z, { em: noche ? 0xffe2a0 : 0xfff6dc, emi: noche ? 1.2 : 0.55, cast: false, ao: false, rough: 0.5 }); if (noche) B.halo(0, ALTO - 0.2, z, 0.8, "255,210,140", 0.4); });
  // primer término: zapatero, zapatillas, paragüero, planta
  zapatillas(B, -0.45, -0.7, 0xd9534f, 0.2); zapatillas(B, 0.45, -1.1, 0x3f6f8f, -0.3);
  B.box(0.3, 0.2, 0.5, 0x8a5430, 0.78, 0, -0.35, { r: 0.02, rough: 0.5 }); B.box(0.26, 0.02, 0.46, 0x6f4222, 0.78, 0.2, -0.35, { r: 0.005, ao: false, cast: false }); [0, 1].forEach((i) => zapatillas(B, 0.78, -0.45 + i * 0.2, i ? 0xe8b64a : 0x2f7f8f, 1.57 + 0.3 * i, 0.22));
  B.lathe([[0, 0], [0.1, 0], [0.12, 0.5], [0.13, 0.52], [0.0, 0.52]], 0x4a90a4, -0.82, 0, -3.0, { rough: 0.35 }); B.cyl(0.012, 0.75, 0x222222, -0.84, 0.3, -3.0, { rot: [0, 0, 0.1], ao: false }); B.sph(0.04, 0x222222, -0.88, 1.04, -3.0, { ao: false });
  planta(B, -0.8, 0, -2.75, { tipo: "ficus", s: 0.9 });
  if (!noche) B.charco(0, -2.2, 1.0, 2.6, "255,240,200", 0.14); else { B.charco(0, -0.4, 1.6, 1.6, "255,190,100", 0.25); B.charco(0, -2.3, 1.6, 1.6, "255,190,100", 0.25); }
}

// ============================== PORTAL (comunidad de vecinos) ==============================
function portal3d(B) {
  const noche = B.noche, fondo = -3.0, hw = 1.5;
  const W0 = { x: 0, y0: 0.03, w: 1.3, h: 2.2, cy: 0.03 + 1.1, mull: "no", sinAlfeizar: true, marco: 0.07, ext: 1.2 };
  const baldosa = texHidraulica("#e8d6b0", "#a6c4ae", "#d8a984", "#dfc47e", 13);
  habitacion(B, { hw, back: fondo, wall: 0xffffff, wallTex: texPapel("#f4e4c4", "#ecd2a6", "liso", 9), wallS: 0.5, floorTex: baldosa, floorW: 0.4, floorH: 0.4, floorRough: 0.4, win: W0, cielo: texCalle(noche ? "noche" : "dia"), zocalo: 0xfff8ec, dado: { h: 1.2, color: 0xd9a05b }, frame: 0x3a4a3f });
  luces(B, { win: W0, back: fondo, puntos: [[0, 2.15, -0.6, 8], [0, 2.15, -2.2, 8]], sombras: 2, sunX: 0.0, sunI: 2.6, moonI: 0.9 });
  // puerta de cristal: dos hojas con barras, manillas y cristal con reflejos
  const mc = 0x3a4a3f;
  for (const sx of [-1, 1]) { B.box(0.05, 2.2, 0.07, mc, sx * 0.0, 0.03, fondo + 0.06, { r: 0.012, rough: 0.4, metal: 0.4, ao: false }); }
  B.box(1.3, 0.12, 0.07, mc, 0, 0.03, fondo + 0.06, { r: 0.012, rough: 0.4, metal: 0.4, ao: false }); B.box(1.3, 0.1, 0.07, mc, 0, 2.13, fondo + 0.06, { r: 0.012, rough: 0.4, metal: 0.4, ao: false }); B.box(1.3, 0.06, 0.07, mc, 0, 1.05, fondo + 0.06, { r: 0.012, rough: 0.4, metal: 0.4, ao: false });
  for (const sx of [-1, 1]) { B.cyl(0.015, 0.7, 0xdfe5ec, sx * 0.1, 0.9, fondo + 0.14, { metal: 0.95, rough: 0.2, ao: false }); }
  const cr = ctex(64, 256, (g, w, h) => { g.fillStyle = "rgba(255,255,255,0)"; g.fillRect(0, 0, w, h); const gr = g.createLinearGradient(0, 0, w, 0); gr.addColorStop(0, "rgba(255,255,255,0)"); gr.addColorStop(0.5, "rgba(255,255,255,1)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); }, { clamp: true });
  for (const [dx, wd, op] of [[-0.3, 0.16, 0.14], [-0.1, 0.05, 0.1], [0.38, 0.1, 0.1]]) B.plano(wd, 2.2 * 1.3, cr, dx, 1.13, fondo + 0.05, { add: true, op, rot: [0, 0, 0.3] });
  // contrapuerta: felpudo grande y escalón
  felpudo(B, 0, fondo + 0.55, 1.0, 0.55, 0x2f7f8f, 0xe8b64a);
  B.box(1.5, 0.03, 0.2, 0xb9a98a, 0, 0, fondo + 0.15, { r: 0.01, ao: false, rough: 0.6 });
  // buzones a la izquierda: 4 x 4 con ranura, número y llavín
  const bz = B.grupo(-1.06, 0, fondo + 0.0);
  B.box(0.84, 0.94, 0.14, 0x3b4147, 0, 0.96, 0.07, { parent: bz, r: 0.01, metal: 0.6, rough: 0.35, ao: false });
  const col = [0xe8b64a, 0xd9694a, 0x4f9db5, 0x6dbb7a];
  for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) { const x = -0.315 + i * 0.21, y = 0.99 + j * 0.22; B.box(0.19, 0.2, 0.02, col[(i + j) % 4], x, y, 0.15, { parent: bz, r: 0.008, metal: 0.55, rough: 0.35, ao: false, cast: false }); B.box(0.12, 0.012, 0.012, 0x14171f, x, y + 0.13, 0.165, { parent: bz, ao: false, cast: false }); B.box(0.07, 0.035, 0.004, 0xfffaf0, x, y + 0.045, 0.165, { parent: bz, ao: false, cast: false }); B.sph(0.008, 0xdfe5ec, x + 0.06, y + 0.025, 0.168, { parent: bz, ao: false, cast: false }); }
  // tablón de anuncios con avisos, y rótulo de marca
  B.box(0.84, 0.44, 0.03, 0x8a5430, -1.06, 1.98, fondo + 0.02, { r: 0.012, rough: 0.5 }); B.box(0.78, 0.38, 0.012, 0xc99a5b, -1.06, 2.01, fondo + 0.04, { r: 0.004, ao: false, cast: false, rough: 1 });
  notas(B, -1.38, 2.35, fondo + 0.05, [0xfffaf0, 0xf6e05a, 0xffffff, 0x9fe0ff, 0xf5a3c0, 0xfffaf0, 0xb6f09a], 0, 0.15);
  placa(B, 0.56, 0.24, 0.0, 1.72, fondo + 0.115);
  // escalera a la derecha: peldaños que suben hacia el fondo con barandilla de hierro y pasamanos de madera
  const sx = 1.15, nS = 10, run = 0.23, rise = 0.15;
  for (let i = 0; i < nS; i++) {
    const z = -0.5 - i * run, h = (i + 1) * rise;
    B.box(0.72, h, run, 0xd9a58a, sx + 0.03, 0, z, { r: 0.012, rough: 0.35, ao: false });
    B.box(0.74, 0.025, run + 0.03, 0xf2e2c8, sx + 0.03, h - 0.012, z + 0.012, { r: 0.008, rough: 0.35, ao: false, cast: false });
  }
  B.sombra(sx, -1.9, 0.9, 3.4, 0.22);
  const rx = 0.75; // barandilla del lado de la sala
  for (let i = 0; i < nS; i++) { const z = -0.5 - i * run - run / 2, y = (i + 1) * rise; B.cyl(0.012, 0.85, 0x2a2f38, rx, y, z, { metal: 0.7, rough: 0.35, ao: false }); }
  const larg = Math.hypot(nS * run, nS * rise), ang = Math.atan2(nS * rise, nS * run);
  const pas = B.box(0.07, 0.06, larg, 0x6f3f1f, rx, 0, -0.5 - nS * run / 2, { r: 0.025, rough: 0.4, ao: false }); pas.position.y = nS * rise / 2 + 0.88; pas.rotation.x = ang;
  const bs = B.box(0.025, 0.04, larg, 0x2a2f38, rx, 0, -0.5 - nS * run / 2, { r: 0.01, metal: 0.7, rough: 0.35, ao: false }); bs.position.y = nS * rise / 2 + 0.3; bs.rotation.x = ang;
  B.sph(0.05, 0x6f3f1f, rx, 0.95, -0.4, { ao: false, rough: 0.4 });
  // atrezo: ficus, cochecito de bebé, carrito de la compra, extintor, bicicleta de pared (rueda), paragüero y felpudo
  planta(B, -1.25, 0, -1.5, { tipo: "ficus", s: 1.1, maceta: 0xd9694a });
  planta(B, 0.65, 0, fondo + 0.3, { tipo: "monstera", s: 0.8, maceta: 0x2f7f8f });
  // carrito de la compra
  const ca = B.grupo(-0.85, 0, -2.2, 0.35);
  B.box(0.36, 0.5, 0.26, 0x4f9db5, 0, 0.18, 0, { parent: ca, r: 0.04, seg: 4, tela: true, ao: false }); B.cyl(0.015, 0.4, 0x2a2f38, 0.14, 0.64, -0.1, { parent: ca, rot: [0.3, 0, 0], ao: false }); B.cyl(0.015, 0.4, 0x2a2f38, -0.14, 0.64, -0.1, { parent: ca, rot: [0.3, 0, 0], ao: false }); B.cyl(0.012, 0.32, 0x2a2f38, 0, 1.0, -0.2, { parent: ca, rot: [0, 0, Math.PI / 2], ao: false });
  for (const w of [-1, 1]) { const ru = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.03, 12, 24), B.mat(0x2a2f38, { rough: 0.6 })); ru.position.set(w * 0.17, 0.1, 0.02); ru.rotation.y = Math.PI / 2; ru.castShadow = true; ca.add(ru); }
  B.sombra(-0.85, -2.2, 0.7, 0.7, 0.22);
  // extintor
  B.lathe([[0, 0], [0.05, 0], [0.06, 0.05], [0.06, 0.38], [0.03, 0.42], [0.0, 0.42]], 0xd33a2e, 1.4, 0.55, fondo + 0.06, { rough: 0.35, ao: false }); B.cyl(0.015, 0.06, 0x222222, 1.4, 0.97, fondo + 0.06, { ao: false });
  // primer término (bordes): paragüero y cartas en el suelo
  B.lathe([[0, 0], [0.12, 0], [0.14, 0.55], [0.15, 0.58], [0.0, 0.58]], 0x2a8ca0, -1.3, 0, -0.7, { rough: 0.35 }); B.cyl(0.012, 0.75, 0x222222, -1.32, 0.3, -0.7, { rot: [0, 0, 0.1], ao: false }); B.cyl(0.012, 0.7, 0xd9534f, -1.27, 0.32, -0.72, { rot: [0, 0, -0.12], ao: false });
  B.box(0.18, 0.004, 0.12, 0xfffaf0, 0.5, 0.0, -0.35, { ao: false, cast: false, rot: [0, 0.4, 0] }); B.box(0.18, 0.004, 0.12, 0xf6e05a, 0.55, 0.004, -0.3, { ao: false, cast: false, rot: [0, -0.2, 0] });
  // plafones y apliques
  [-0.6, -2.2].forEach((z) => { B.cyl(0.22, 0.08, 0xfdf6e0, 0, ALTO - 0.08, z, { em: noche ? 0xffe2a0 : 0xfff6dc, emi: noche ? 1.2 : 0.55, cast: false, ao: false, rough: 0.5 }); if (noche) B.halo(0, ALTO - 0.2, z, 0.8, "255,210,140", 0.4); });
  if (!noche) B.charco(0, -1.6, 1.6, 3.0, "255,240,200", 0.1); else B.charco(0, -1.4, 2.4, 3.4, "255,190,100", 0.18);
}

export const ESTANCIAS = { salon3d, cocina3d, dormitorio3d, bano3d, pasillo3d, portal3d };
