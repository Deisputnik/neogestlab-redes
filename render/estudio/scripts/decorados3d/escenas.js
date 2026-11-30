// Escenas 3D (se ejecuta en el navegador; lo carga scripts/decorados3d.mjs). Estancias de una casa de barrio española,
// materiales planos (Lambert) con contorno oscuro #161824 en las aristas, luz cálida con sombras suaves.
// Convenciones: x a la derecha, y arriba, z hacia la cámara. Los muebles se colocan con la Y de su BASE.
import * as THREE from "three";
import { LineSegments2 } from "three/addons/lines/LineSegments2.js";
import { LineSegmentsGeometry } from "three/addons/lines/LineSegmentsGeometry.js";
import { LineMaterial } from "three/addons/lines/LineMaterial.js";

const W = 1080, H = 1920;          // lienzo vertical 9:16 del motor (FORMATS["9:16"]); la geometría y la cámara usan estas unidades
const K = 1.5;                     // factor de resolución: los PNG salen a 1620x2880 para que el zoom de cámara del motor (hasta ~1,8x) no pixele
const INK = 0x161824;
const BACK = -2.3, CAM_Z = 2.3, ALTO = 2.5, OJOS = 1.5;

let renderer;
try {
  renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setSize(W * K, H * K, false);
  renderer.setPixelRatio(1);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  document.body.appendChild(renderer.domElement);
  window.__listo = true;
} catch (e) { window.__error = String(e); }

// ---------- utilidades ----------
function ctex(w, h, dibuja, rx = 1, ry = 1) {
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  dibuja(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 8;
  return t;
}
const texTarima = (c1, c2, rx, ry) => ctex(256, 256, (g, w, h) => {
  for (let i = 0; i < 4; i++) { g.fillStyle = i % 2 ? c1 : c2; g.fillRect(0, i * h / 4, w, h / 4); g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(0, i * h / 4, w, 3); g.fillRect(((i * 97) % 200) + 30, i * h / 4, 3, h / 4); }
}, rx, ry);
const texDamero = (c1, c2, rx, ry) => ctex(128, 128, (g, w, h) => {
  g.fillStyle = c1; g.fillRect(0, 0, w, h); g.fillStyle = c2; g.fillRect(0, 0, w / 2, h / 2); g.fillRect(w / 2, h / 2, w / 2, h / 2);
  g.strokeStyle = "rgba(0,0,0,0.18)"; g.lineWidth = 3; g.strokeRect(0, 0, w, h);
}, rx, ry);
const texAzulejo = (c1, linea, rx, ry) => ctex(128, 128, (g, w, h) => {
  g.fillStyle = c1; g.fillRect(0, 0, w, h); g.strokeStyle = linea; g.lineWidth = 5; g.strokeRect(0, 0, w, h);
  g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(10, 10, 34, 12);
}, rx, ry);

function mkLinea() {
  return new LineMaterial({ color: INK, linewidth: 3.4 * K, resolution: new THREE.Vector2(W * K, H * K) });
}

// Constructor de piezas: cada pieza proyecta/recibe sombra y lleva contorno oscuro.
function creaB(scene, linea) {
  const mat = (color, o = {}) => new THREE.MeshLambertMaterial({ color, map: o.map || null, emissive: o.em ?? 0x000000, emissiveIntensity: o.emi ?? 1, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 });
  const fin = (me, g, o) => {
    me.castShadow = o.cast !== false; me.receiveShadow = o.recv !== false;
    if (o.rot) me.rotation.set(...o.rot);
    if (!o.nl) {
      if (o.hull) { // esferas: contorno por casco invertido
        const h = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide }));
        h.scale.setScalar(o.hull); me.add(h);
      } else me.add(new LineSegments2(new LineSegmentsGeometry().fromEdgesGeometry(new THREE.EdgesGeometry(g, o.ang ?? 35)), linea));
    }
    (o.parent || scene).add(me);
    return me;
  };
  const B = {
    mat, scene,
    box(w, h, d, c, x, y, z, o = {}) { const g = new THREE.BoxGeometry(w, h, d); const me = new THREE.Mesh(g, mat(c, o)); me.position.set(x, y + h / 2, z); return fin(me, g, o); },
    cyl(r, h, c, x, y, z, o = {}) { const g = new THREE.CylinderGeometry(o.rt ?? r, r, h, o.seg ?? 28); const me = new THREE.Mesh(g, mat(c, o)); me.position.set(x, y + h / 2, z); return fin(me, g, { ang: 50, ...o }); },
    sph(r, c, x, y, z, o = {}) { const g = new THREE.SphereGeometry(r, 28, 18); const me = new THREE.Mesh(g, mat(c, o)); me.position.set(x, y, z); me.scale.set(o.sx ?? 1, o.sy ?? 1, o.sz ?? 1); return fin(me, g, { hull: 1.07, ...o }); },
    plano(w, h, mapa, x, y, z, o = {}) {
      const me = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: mapa, toneMapped: false }));
      me.position.set(x, y, z); if (o.rot) me.rotation.set(...o.rot); (o.parent || scene).add(me); return me;
    },
  };
  return B;
}

// Habitación: suelo, techo, tres paredes (la cuarta es la cámara), zócalo y ventana en la pared del fondo.
function habitacion(B, o) {
  const { hw, back = BACK, front = CAM_Z + 0.3 } = o;
  const prof = front - back, zc = (front + back) / 2;
  const tF = o.floorTex;
  B.box(2 * hw, 0.1, prof, 0xffffff, 0, -0.1, zc, { map: tF });
  B.box(2 * hw, 0.1, prof, o.ceil || 0xf6efe0, 0, ALTO, zc, { cast: false, em: o.ceil || 0xf6efe0, emi: o.noche ? 0.12 : 0.55 });
  // pared del fondo con hueco de ventana (extrusión con agujero: sin costuras en el contorno)
  const sh = new THREE.Shape(); sh.moveTo(-hw, 0); sh.lineTo(hw, 0); sh.lineTo(hw, ALTO); sh.lineTo(-hw, ALTO); sh.closePath();
  const v = o.win;
  if (v) { const p = new THREE.Path(); p.moveTo(v.x - v.w / 2, v.y0); p.lineTo(v.x - v.w / 2, v.y0 + v.h); p.lineTo(v.x + v.w / 2, v.y0 + v.h); p.lineTo(v.x + v.w / 2, v.y0); p.closePath(); sh.holes.push(p); }
  const g = new THREE.ExtrudeGeometry(sh, { depth: 0.1, bevelEnabled: false });
  const tp = o.wallTexBack || null; if (tp) { tp.repeat.set(1 / 0.15, 1 / 0.15); }
  const pared = new THREE.Mesh(g, B.mat(o.wall, { map: tp })); pared.position.set(0, 0, back - 0.1); pared.receiveShadow = true;
  pared.add(new LineSegments2(new LineSegmentsGeometry().fromEdgesGeometry(new THREE.EdgesGeometry(g, 35)), o.linea)); B.scene.add(pared);
  // paredes laterales
  for (const s of [-1, 1]) {
    const tl = o.wallTexSide ? o.wallTexSide() : null; if (tl) tl.repeat.set(prof / 0.15, ALTO / 0.15);
    B.box(0.1, ALTO, prof, o.wallSide || o.wall, s * (hw + 0.05), 0, zc, { map: tl, cast: false });
    B.box(0.03, 0.1, prof, o.zocalo || 0xffffff, s * (hw - 0.015), 0, zc, { cast: false, nl: true });
  }
  B.box(2 * hw, 0.1, 0.03, o.zocalo || 0xffffff, 0, 0, back + 0.015, { cast: false, nl: true });
  if (v) {
    const f = 0.06, c = o.frame || 0xffffff;
    B.box(v.w + 2 * f, f, 0.1, c, v.x, v.y0 - f, back + 0.04, {});
    B.box(v.w + 2 * f, f, 0.08, c, v.x, v.y0 + v.h, back + 0.03, {});
    B.box(f, v.h, 0.08, c, v.x - v.w / 2 - f / 2, v.y0, back + 0.03, {});
    B.box(f, v.h, 0.08, c, v.x + v.w / 2 + f / 2, v.y0, back + 0.03, {});
    if (!v.sinCruz) { B.box(v.w, 0.035, 0.05, c, v.x, v.y0 + v.h / 2, back + 0.0, {}); B.box(0.035, v.h, 0.05, c, v.x, v.y0, back + 0.0, {}); }
    B.plano(v.w + 0.5, v.h + 0.5, o.cielo, v.x, v.y0 + v.h / 2, back - 0.22);
  }
}

// Cielo de la ventana: día (degradado, nubes, azoteas del barrio) o noche (luna y ventanas encendidas).
function cieloTex(modo) {
  return ctex(512, 512, (g, w, h) => {
    const dia = modo === "dia";
    const gr = g.createLinearGradient(0, 0, 0, h);
    if (dia) { gr.addColorStop(0, "#7cc3f2"); gr.addColorStop(1, "#e9f6ff"); } else { gr.addColorStop(0, "#101a3c"); gr.addColorStop(1, "#33447e"); }
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    if (dia) {
      g.fillStyle = "#ffffff"; for (const [x, y, r] of [[120, 120, 40], [170, 110, 50], [230, 125, 38], [380, 220, 36], [430, 210, 44]]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
      g.fillStyle = "#fff2a8"; g.beginPath(); g.arc(430, 70, 36, 0, 7); g.fill();
    } else {
      g.fillStyle = "#f4f1d6"; g.beginPath(); g.arc(400, 90, 34, 0, 7); g.fill(); g.fillStyle = "#33447e"; g.beginPath(); g.arc(414, 80, 30, 0, 7); g.fill();
      g.fillStyle = "#ffffff"; for (let i = 0; i < 18; i++) g.fillRect((i * 83) % 500, (i * 47) % 200, 3, 3);
    }
    // bloques de pisos al fondo
    const col = dia ? ["#c9a58a", "#b98f73", "#d8bfa4"] : ["#1c2347", "#232b55", "#161c3b"];
    for (let i = 0; i < 6; i++) {
      const bx = i * 90 - 10, bh = 150 + ((i * 53) % 90); g.fillStyle = col[i % 3]; g.fillRect(bx, h - bh, 86, bh);
      for (let y = h - bh + 14; y < h - 10; y += 30) for (let x = bx + 10; x < bx + 76; x += 26) { g.fillStyle = dia ? "#5d7ea3" : ((i * 7 + x + y) % 3 ? "#ffd27a" : "#2b3568"); g.fillRect(x, y, 14, 18); }
    }
  });
}

// Rótulo de marca (único por estancia): texto «NEOGEST LAB» sin logo antiguo.
function placa(B, w, h, x, y, z, o = {}) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = o.ry || 0; B.scene.add(g);
  B.box(w, h, 0.03, o.marco || 0x2a2f45, 0, -h / 2, 0, { parent: g, cast: false });
  const t = ctex(512, Math.round(512 * h / w), (c, cw, ch) => {
    c.fillStyle = o.fondo || "#10162b"; c.fillRect(0, 0, cw, ch);
    c.fillStyle = o.texto || "#69e6ff"; c.textAlign = "center"; c.textBaseline = "middle";
    c.font = `800 ${Math.round(cw * 0.115)}px Montserrat, "Arial Black", Arial, sans-serif`; c.fillText("NEOGEST LAB", cw / 2, ch * 0.5);
  });
  B.plano(w * 0.9, h * 0.8, t, 0, 0, 0.018, { parent: g });
  return g;
}

function cortinas(B, xc, ancho, y0, y1, color, z, abierta = 0.3) {
  const w = ancho * abierta;
  B.box(w, y1 - y0, 0.12, color, xc - ancho / 2 + w / 2, y0, z, {});
  B.box(w, y1 - y0, 0.12, color, xc + ancho / 2 - w / 2, y0, z, {});
  B.cyl(0.025, ancho + 0.3, 0x3a3f50, xc, y1 + 0.02, z + 0.02, { rot: [0, 0, Math.PI / 2], nl: true });
}

function lampara(B, x, z, color = 0xfff0c0, modo, y = 2.0) {
  B.cyl(0.012, ALTO - y - 0.2, 0x222222, x, y + 0.2, z, { nl: true, cast: false });
  B.cyl(0.3, 0.24, color, x, y, z, { rt: 0.1, em: modo === "noche" ? 0xffd88a : 0x000000, emi: 0.9, ang: 60, cast: false });
}


// ---------- primer término y luz suave (30/11/2026) ----------
// Mancha de luz sobre el suelo (plano con degradado radial): luz de ventana de día, charcos cálidos bajo las lámparas de noche.
const texCharco = (rgb) => ctex(128, 128, (g, w, h) => {
  const r = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
  r.addColorStop(0, `rgba(${rgb},1)`); r.addColorStop(1, `rgba(${rgb},0)`); g.fillStyle = r; g.fillRect(0, 0, w, h);
});
function charco(B, x, z, w, d, rgb, op, rot = 0) {
  const me = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ map: texCharco(rgb), transparent: true, opacity: op, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending }));
  me.rotation.set(-Math.PI / 2, 0, rot); me.position.set(x, 0.012, z); B.scene.add(me); return me;
}
// Sombra de contacto suave bajo un mueble o objeto del primer término (disco oscuro con degradado).
function sombra(B, x, z, w, d, op = 0.35) {
  const t = ctex(128, 128, (g, cw, ch) => { const r = g.createRadialGradient(cw / 2, ch / 2, 0, cw / 2, ch / 2, cw / 2); r.addColorStop(0, "rgba(20,16,30,1)"); r.addColorStop(0.6, "rgba(20,16,30,0.6)"); r.addColorStop(1, "rgba(20,16,30,0)"); g.fillStyle = r; g.fillRect(0, 0, cw, ch); });
  const me = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ map: t, transparent: true, opacity: op, depthWrite: false, toneMapped: false }));
  me.rotation.x = -Math.PI / 2; me.position.set(x, 0.011, z); B.scene.add(me); return me;
}
// Zapatillas (par de cuñas con contorno).
function zapatillas(B, x, z, c = 0xd9534f, ry = 0) {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; B.scene.add(g);
  [-0.07, 0.07].forEach((dx) => { B.box(0.1, 0.05, 0.26, c, dx, 0, 0, { parent: g }); B.box(0.1, 0.07, 0.1, c, dx, 0.05, -0.07, { parent: g }); });
  sombra(B, x, z, 0.4, 0.4, 0.3);
}
// Cesta de ropa (cilindro de mimbre con una camiseta asomando).
function cesta(B, x, z, c = 0xc99a5b, ropa = 0x4f9db5) {
  B.cyl(0.2, 0.42, c, x, 0, z, { rt: 0.24, seg: 24 }); B.cyl(0.19, 0.02, 0xa87c43, x, 0.4, z, { rt: 0.23, nl: true });
  B.box(0.26, 0.1, 0.2, ropa, x - 0.02, 0.42, z, { rot: [0, 0.4, 0.15] }); B.box(0.16, 0.08, 0.2, 0xf0e6d0, x + 0.07, 0.46, z + 0.02, { rot: [0.2, -0.3, 0] });
  sombra(B, x, z, 0.7, 0.7, 0.35);
}

// ---------- luces ----------
function luces(scene, modo, o = {}) {
  const dia = modo === "dia";
  scene.add(new THREE.HemisphereLight(dia ? 0xfff3dc : 0x6877b8, dia ? 0xd8b48a : 0x2c2640, dia ? 1.55 : 0.55));
  const d = new THREE.DirectionalLight(dia ? 0xffdfae : 0xffc07a, dia ? 2.3 : 0.5);
  d.position.set(dia ? -2.8 : 0.6, dia ? 3.4 : 2.4, dia ? 4.2 : 2.6); d.target.position.set(0.3, 0.6, -2.4);
  d.castShadow = true; d.shadow.mapSize.set(2048, 2048); d.shadow.bias = -0.0004; d.shadow.normalBias = 0.02; d.shadow.radius = 5;
  Object.assign(d.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 0.5, far: 14 });
  scene.add(d, d.target);
  if (!dia) for (const p of o.puntos || []) { const l = new THREE.PointLight(0xffb866, 3.2, 4.2, 1.8); l.position.set(...p); scene.add(l); }
}

// ---------- estancias ----------
const E = {};

E.salon3d = (B, modo, linea) => {
  const noche = modo === "noche";
  habitacion(B, { noche, hw: 1.65, wall: 0xf0dfba, floorTex: texTarima("#c28d5c", "#b47f50", 3.3 / 0.9, 4.8 / 0.9), win: { x: -0.55, y0: 0.95, w: 0.95, h: 1.15 }, cielo: cieloTex(modo), linea, zocalo: 0xfffaf0 });
  cortinas(B, -0.55, 1.35, 0.35, 2.28, 0xc7673f, BACK + 0.14, 0.2);
  // sofá
  B.box(1.6, 0.42, 0.85, 0xa8483f, -0.6, 0, BACK + 0.55);
  B.box(1.6, 0.55, 0.2, 0x923a33, -0.6, 0.42, BACK + 0.2);
  B.box(0.2, 0.3, 0.85, 0x923a33, -1.3, 0.42, BACK + 0.55); B.box(0.2, 0.3, 0.85, 0x923a33, 0.1, 0.42, BACK + 0.55);
  B.box(0.5, 0.12, 0.45, 0xe8b64a, -0.95, 0.42, BACK + 0.5, { rot: [0, 0.2, 0] }); B.box(0.45, 0.12, 0.4, 0x4f9db5, -0.35, 0.42, BACK + 0.5, { rot: [0, -0.15, 0] });
  // mueble de la tele + tele + estante + rótulo
  B.box(1.2, 0.5, 0.4, 0x6b4a34, 0.85, 0, BACK + 0.25);
  B.box(0.95, 0.56, 0.06, 0x1a1f2e, 0.85, 0.55, BACK + 0.22, { em: noche ? 0x3a5a9a : 0x000000, emi: 0.7 });
  B.box(1.1, 0.04, 0.22, 0x8a5a3a, 0.85, 1.5, BACK + 0.13);
  const libros = [0xd9534f, 0x4a90a4, 0xe8b64a, 0x5a8f4f, 0x8e5ea2];
  libros.forEach((c, i) => B.box(0.06, 0.26 + (i % 2) * 0.05, 0.16, c, 0.45 + i * 0.075, 1.54, BACK + 0.14));
  B.cyl(0.08, 0.22, 0x69b3c9, 1.1, 1.54, BACK + 0.14, { rt: 0.05 });
  placa(B, 0.62, 0.3, 0.85, 2.2, BACK + 0.02);
  // reloj
  B.cyl(0.15, 0.04, 0xffffff, 0.33, 2.1, BACK + 0.05, { rot: [Math.PI / 2, 0, 0] });
  B.box(0.015, 0.1, 0.01, INK, 0.33, 2.1, BACK + 0.08, { nl: true }); B.box(0.08, 0.015, 0.01, INK, 0.36, 2.1, BACK + 0.08, { nl: true });
  // lámpara de pie, planta, estantería lateral, mesa baja y alfombra
  B.cyl(0.15, 0.03, 0x2b2f38, 1.4, 0, BACK + 0.2); B.cyl(0.015, 1.5, 0x2b2f38, 1.4, 0.03, BACK + 0.2, { nl: true });
  B.cyl(0.2, 0.3, 0xf3e2b0, 1.4, 1.5, BACK + 0.2, { rt: 0.13, em: noche ? 0xffd88a : 0x000000, emi: 0.9, ang: 60 });
  B.cyl(0.13, 0.32, 0xc96f4a, -1.5, 0, BACK + 0.3, { rt: 0.17 });
  [[0, 0.62, 0.0, 0.2], [-0.12, 0.8, 0.05, 0.16], [0.1, 0.85, -0.04, 0.17], [0, 1.0, 0.0, 0.15]].forEach(([dx, y, dz, r]) => B.sph(r, 0x3f9d5a, -1.5 + dx, y, BACK + 0.3 + dz));
  B.box(0.34, 1.9, 0.9, 0x8a5a3a, 1.48, 0, -1.45);
  [0.45, 0.95, 1.45].forEach((y) => B.box(0.04, 0.04, 0.84, 0x6d4529, 1.29, y, -1.45, { nl: true }));
  [[0.5, 0xd9534f], [1.0, 0x4a90a4], [1.5, 0xe8b64a]].forEach(([y, c]) => { for (let i = 0; i < 5; i++) B.box(0.18, 0.3, 0.07, i % 2 ? c : 0xf0e6d0, 1.36, y, -1.74 + i * 0.13, { nl: true }); });
  B.cyl(0.38, 0.04, 0x8a5a3a, -0.95, 0.38, -0.7); B.cyl(0.03, 0.38, 0x6d4529, -0.95, 0, -0.7, { nl: true }); B.cyl(0.2, 0.04, 0x6d4529, -0.95, 0, -0.7, { nl: true });
  B.cyl(0.07, 0.09, 0xf0e6d0, -0.95, 0.42, -0.7, { rt: 0.06 });
  B.box(2.0, 0.02, 1.35, 0x3b7a96, 0, 0, -1.0, { cast: false });
  // primer término: puf, zapatillas, mando, luz de ventana (día) o charco de lámpara (noche)
  B.cyl(0.26, 0.34, 0xe8b64a, -1.35, 0, -0.25, { rt: 0.3, seg: 24 }); sombra(B, -1.35, -0.25, 0.8, 0.8, 0.35);
  zapatillas(B, 0.7, -0.35, 0xd9534f, 0.5); B.box(0.12, 0.025, 0.05, 0x1a1f2e, -0.9, 0.42, -0.62, { rot: [0, 0.3, 0] });
  sombra(B, -0.95, -0.7, 0.9, 0.9, 0.3); sombra(B, -0.6, BACK + 0.55, 1.9, 1.2, 0.3);
  if (!noche) charco(B, -0.55, -0.9, 1.5, 2.6, "255,235,170", 0.32); else { charco(B, 0.0, -1.5, 2.2, 2.2, "255,190,100", 0.4); charco(B, 1.4, BACK + 0.6, 1.0, 1.0, "255,200,120", 0.3); }
  lampara(B, 0.0, -1.7, 0xfff0c0, modo);
  luces(B.scene, modo, { puntos: [[0.0, 1.8, -1.7], [1.4, 1.7, BACK + 0.5]] });
};

E.cocina3d = (B, modo, linea) => {
  const noche = modo === "noche";
  habitacion(B, { noche, hw: 1.55, wall: 0xf6e9c8, floorTex: texDamero("#f3e8cc", "#c4573a", 3.1 / 0.6, 4.8 / 0.6), win: { x: -0.85, y0: 1.15, w: 0.85, h: 0.85 }, cielo: cieloTex(modo), linea, zocalo: 0xffffff });
  // frente de azulejos
  B.box(2.4, 0.6, 0.02, 0xffffff, -0.35, 0.95, BACK + 0.01, { map: texAzulejo("#9fd0d4", "#6aa4aa", 2.4 / 0.15, 0.6 / 0.15), cast: false });
  // muebles bajos con puertas
  B.box(2.3, 0.88, 0.6, 0x3f6f8f, -0.4, 0, BACK + 0.32);
  for (let i = 0; i < 4; i++) { B.box(0.54, 0.66, 0.02, 0x4a7d9f, -1.28 + i * 0.58, 0.1, BACK + 0.63, { cast: false }); B.cyl(0.015, 0.12, 0xdddddd, -1.1 + i * 0.58, 0.55, BACK + 0.66, { nl: true, cast: false }); }
  B.box(2.34, 0.04, 0.64, 0xdcd5c4, -0.4, 0.88, BACK + 0.34);
  // fregadero + grifo
  B.box(0.55, 0.03, 0.4, 0x9aa3ad, -0.85, 0.92, BACK + 0.35, { nl: true });
  B.cyl(0.02, 0.28, 0xc8ced6, -0.85, 0.92, BACK + 0.12, { nl: true }); B.box(0.02, 0.02, 0.15, 0xc8ced6, -0.85, 1.19, BACK + 0.18, { nl: true });
  // placa + olla + hervidor
  [[-0.1, 0.1], [0.1, 0.1], [-0.1, -0.1], [0.1, -0.1]].forEach(([dx, dz]) => B.cyl(0.075, 0.012, 0x23262e, 0.05 + dx * 0.9, 0.92, BACK + 0.35 + dz * 1.1, { nl: true }));
  B.cyl(0.13, 0.16, 0xaeb6c2, 0.0, 0.93, BACK + 0.28); B.cyl(0.14, 0.03, 0x8b94a2, 0.0, 1.09, BACK + 0.28, { nl: true }); B.box(0.12, 0.025, 0.03, INK, 0.2, 1.0, BACK + 0.28, { nl: true });
  B.cyl(0.09, 0.2, 0xd9534f, -0.35, 0.92, BACK + 0.4, { rt: 0.07 }); B.cyl(0.015, 0.1, INK, -0.35, 1.12, BACK + 0.4, { nl: true });
  // campana extractora + armario + reloj
  B.box(0.75, 0.12, 0.5, 0xb9c0cb, 0.05, 1.6, BACK + 0.28); B.box(0.22, 0.78, 0.22, 0xa7afbb, 0.05, 1.72, BACK + 0.2);
  B.box(0.8, 0.5, 0.36, 0x4a7d9f, 0.0, 2.0 + 0.0, BACK + 0.2, { nl: false }).position.y = 2.25;
  B.cyl(0.16, 0.04, 0xffffff, -0.85, 2.18, BACK + 0.05, { rot: [Math.PI / 2, 0, 0] }); B.box(0.015, 0.1, 0.01, INK, -0.85, 2.18, BACK + 0.08, { nl: true });
  // nevera con nota de marca
  B.box(0.72, 1.88, 0.66, 0xf1f1f3, 1.12, 0, BACK + 0.36);
  B.box(0.7, 0.025, 0.02, 0x9aa3ad, 1.12, 1.28, BACK + 0.7, { cast: false }); B.box(0.03, 0.4, 0.04, 0x9aa3ad, 0.85, 1.4, BACK + 0.71, { nl: true }); B.box(0.03, 0.6, 0.04, 0x9aa3ad, 0.85, 0.55, BACK + 0.71, { nl: true });
  placa(B, 0.4, 0.18, 1.12, 1.78, BACK + 0.725, { marco: 0xe8c36a });
  B.box(0.72, 0.5, 0.4, 0x4a7d9f, 1.12, 1.95, BACK + 0.22).position.y = 2.2;
  // frutero y colgante
  B.cyl(0.14, 0.07, 0xd9a05b, -0.55, 0.92, BACK + 0.42, { rt: 0.16 }); [0xd9534f, 0xe8a838, 0x6dbb4a].forEach((c, i) => B.sph(0.06, c, -0.6 + i * 0.07, 1.02 + (i % 2) * 0.03, BACK + 0.42));
  B.cyl(0.012, 0.5, 0x222222, 0.15, 2.0, -0.9, { nl: true, cast: false }); B.sph(0.22, 0xfdf6e0, 0.15, 1.9, -0.9, { em: noche ? 0xffd88a : 0x000000, emi: 0.9, cast: false });
  // primer término: felpudo, taburete, cubo de basura y luz de ventana / colgante
  B.box(0.9, 0.02, 0.5, 0xd9534f, -0.5, 0, -0.55, { cast: false }); B.box(0.8, 0.021, 0.04, 0xf3e8cc, -0.5, 0, -0.55, { cast: false, nl: true });
  B.cyl(0.17, 0.04, 0x8a5a3a, 1.0, 0.45, -0.5, { rt: 0.17 }); [-1, 1].forEach((sx) => [-1, 1].forEach((sz) => B.cyl(0.015, 0.45, 0x6d4529, 1.0 + sx * 0.1, 0, -0.5 + sz * 0.1, { nl: true })));
  sombra(B, 1.0, -0.5, 0.6, 0.6, 0.35); B.cyl(0.13, 0.4, 0x8f98a6, -1.25, 0, -0.7, { rt: 0.15, seg: 20 }); sombra(B, -1.25, -0.7, 0.5, 0.5, 0.35);
  if (!noche) charco(B, -0.85, -0.8, 1.2, 2.4, "255,235,170", 0.3); else charco(B, 0.15, -0.9, 2.0, 2.0, "255,190,100", 0.4);
  luces(B.scene, modo, { puntos: [[0.15, 1.8, -0.9], [-0.9, 1.7, BACK + 0.5]] });
};

E.dormitorio3d = (B, modo, linea) => {
  const noche = modo === "noche";
  habitacion(B, { noche, hw: 1.6, wall: 0xd9e3ef, floorTex: texTarima("#cfa476", "#c29868", 3.2 / 0.9, 4.8 / 0.9), win: { x: 0.0, y0: 1.0, w: 0.85, h: 1.15 }, cielo: cieloTex(modo), linea, zocalo: 0xffffff });
  cortinas(B, 0.0, 1.4, 0.5, 2.3, 0xe5b94d, BACK + 0.14, 0.2);
  // armario
  B.box(1.0, 2.15, 0.56, 0xa07a52, -1.05, 0, BACK + 0.3);
  B.box(0.02, 2.0, 0.02, 0x6d4f31, -1.05, 0.08, BACK + 0.6, { nl: true, cast: false }); B.cyl(0.015, 0.2, 0xe8e0d0, -1.12, 0.95, BACK + 0.62, { nl: true }); B.cyl(0.015, 0.2, 0xe8e0d0, -0.98, 0.95, BACK + 0.62, { nl: true });
  // cama de 90 al lado derecho
  B.box(1.1, 0.34, 2.0, 0x7a5436, 0.95, 0, BACK + 1.1);
  B.box(1.04, 0.2, 1.94, 0xf0eadf, 0.95, 0.34, BACK + 1.1);
  B.box(1.08, 0.1, 1.2, 0x4f9db5, 0.95, 0.54, BACK + 1.55);
  B.box(1.2, 0.95, 0.08, 0x6b4a2f, 0.95, 0.2, BACK + 0.1);
  B.box(0.46, 0.12, 0.34, 0xffffff, 0.75, 0.54, BACK + 0.35, { rot: [0, 0.08, 0] }); B.box(0.46, 0.12, 0.34, 0xffffff, 1.15, 0.54, BACK + 0.35, { rot: [0, -0.06, 0] });
  B.sph(0.1, 0x9a6a45, 1.22, 0.7, BACK + 0.8); B.sph(0.07, 0x9a6a45, 1.22, 0.82, BACK + 0.8);
  // mesilla + lámpara
  B.box(0.42, 0.52, 0.38, 0x8a6240, 0.18, 0, BACK + 0.25); B.box(0.34, 0.02, 0.02, 0x5a3f27, 0.18, 0.28, BACK + 0.45, { nl: true, cast: false });
  B.cyl(0.03, 0.14, 0x2b2f38, 0.18, 0.52, BACK + 0.25, { nl: true });
  B.cyl(0.14, 0.2, 0xf6e6b0, 0.18, 0.64, BACK + 0.25, { rt: 0.08, em: noche ? 0xffd88a : 0x000000, emi: 0.9, ang: 60 });
  // cuadro de marca sobre la cama, alfombra y bombilla colgante
  placa(B, 0.6, 0.3, 1.0, 1.8, BACK + 0.02);
  B.cyl(0.9, 0.02, 0xd98fa0, -0.1, 0, -0.9, { cast: false, seg: 48, nl: true });
  lampara(B, -0.1, -0.8, 0xfff0c0, modo, 2.0);
  // primer término: zapatillas junto a la cama, cesta de ropa, luz de ventana / charco de la lámpara
  zapatillas(B, 0.2, -0.45, 0x4f9db5, -0.3); cesta(B, -1.25, -0.75, 0xc99a5b, 0xe8b64a);
  sombra(B, 0.95, BACK + 1.1, 1.4, 2.3, 0.3);
  if (!noche) charco(B, 0.0, -0.8, 1.3, 2.6, "255,235,170", 0.32); else { charco(B, 0.18, BACK + 0.5, 1.2, 1.2, "255,190,100", 0.45); charco(B, -0.1, -0.8, 2.0, 2.0, "255,190,100", 0.3); }
  luces(B.scene, modo, { puntos: [[0.18, 1.0, BACK + 0.4], [-0.1, 1.8, -0.8]] });
};

E.bano3d = (B, modo, linea) => {
  const noche = modo === "noche";
  habitacion(B, { noche, hw: 1.25, wall: 0xffffff, wallTexBack: texAzulejo("#f2f7f8", "#aac9d0"), wallTexSide: () => texAzulejo("#f2f7f8", "#aac9d0"), floorTex: texDamero("#cfd9de", "#9db3be", 2.5 / 0.4, 4.8 / 0.4), win: { x: -0.65, y0: 1.5, w: 0.6, h: 0.5, sinCruz: false }, cielo: cieloTex(modo), linea, zocalo: 0x9fc1cb, ceil: 0xf0f6f8 });
  // banda decorativa de azulejos
  B.box(2.5, 0.12, 0.012, 0x69b9c9, 0, 1.1, BACK + 0.007, { cast: false, nl: true });
  // bañera + grifo + ducha + patito
  B.box(1.15, 0.58, 0.78, 0xf6f9fa, -0.65, 0, BACK + 0.42);
  B.box(0.97, 0.02, 0.6, 0xcfe4ea, -0.65, 0.58, BACK + 0.42, { cast: false });
  B.cyl(0.02, 0.12, 0xc8ced6, -0.65, 0.62, BACK + 0.08, { nl: true }); B.cyl(0.02, 0.5, 0xc8ced6, -1.0, 0.85, BACK + 0.06, { nl: true });
  B.cyl(0.1, 0.03, 0xc8ced6, -1.0, 1.35, BACK + 0.12, { rt: 0.04, nl: true });
  B.sph(0.07, 0xffd33d, -0.4, 0.7, BACK + 0.4, { sx: 1.2 }); B.sph(0.045, 0xffd33d, -0.34, 0.78, BACK + 0.4); B.box(0.04, 0.02, 0.03, 0xf08a2a, -0.3, 0.78, BACK + 0.4, { nl: true });
  // lavabo con pie + espejo + vasito
  B.cyl(0.07, 0.62, 0xf2f6f7, 0.38, 0, BACK + 0.2); B.box(0.5, 0.12, 0.38, 0xf6f9fa, 0.38, 0.8, BACK + 0.24);
  B.cyl(0.015, 0.14, 0xc8ced6, 0.38, 0.92, BACK + 0.1, { nl: true });
  B.box(0.52, 0.72, 0.03, 0xaed7e6, 0.38, 1.25, BACK + 0.03, { cast: false }); B.box(0.58, 0.04, 0.04, 0xf2f6f7, 0.38, 1.97, BACK + 0.03, { cast: false });
  B.cyl(0.035, 0.09, 0xfff2b0, 0.55, 0.92, BACK + 0.24, { rt: 0.04 });
  // inodoro a la derecha
  B.box(0.42, 0.42, 0.2, 0xf6f9fa, 0.98, 0.4, BACK + 0.14); B.cyl(0.17, 0.4, 0xf6f9fa, 0.98, 0, BACK + 0.38, { rt: 0.2 }); B.cyl(0.19, 0.04, 0xe6eef0, 0.98, 0.4, BACK + 0.38);
  // cuadro de marca, bombilla
  placa(B, 0.5, 0.24, 0.98, 1.85, BACK + 0.02);
  B.cyl(0.012, 0.3, 0x222222, 0.0, 2.2, -0.9, { nl: true, cast: false }); B.sph(0.12, 0xfff6d8, 0.0, 2.15, -0.9, { em: noche ? 0xffe2a0 : 0x000000, emi: 1, cast: false });
  // primer término: alfombrilla, báscula, cesta de ropa y taburete con toallas
  B.box(0.8, 0.02, 0.48, 0x69b9c9, -0.2, 0, -0.5, { cast: false }); B.box(0.7, 0.021, 0.04, 0xf2f7f8, -0.2, 0, -0.5, { cast: false, nl: true });
  B.box(0.3, 0.04, 0.3, 0xf6f9fa, 0.55, 0, -0.45, { rot: [0, 0.4, 0] }); B.box(0.16, 0.012, 0.08, 0x2a2f45, 0.55, 0.04, -0.45, { rot: [0, 0.4, 0], nl: true });
  cesta(B, 0.95, -0.9, 0xc99a5b, 0xd9534f); B.box(0.3, 0.3, 0.3, 0x8a5a3a, -1.0, 0, -0.65); B.box(0.34, 0.06, 0.24, 0x4f9db5, -1.0, 0.3, -0.65); B.box(0.34, 0.06, 0.24, 0xf0e6d0, -1.0, 0.36, -0.65, { rot: [0, 0.1, 0] });
  sombra(B, -1.0, -0.65, 0.6, 0.6, 0.35);
  if (!noche) charco(B, -0.65, -0.9, 1.0, 2.0, "255,240,190", 0.28); else charco(B, 0.0, -0.9, 1.8, 1.8, "255,200,120", 0.4);
  luces(B.scene, modo, { puntos: [[0.0, 2.0, -0.9], [0.4, 1.6, BACK + 0.6]] });
};

E.pasillo3d = (B, modo, linea) => {
  const noche = modo === "noche";
  const fondo = -3.3;
  habitacion(B, { noche, hw: 1.0, back: fondo, wall: 0xedd3b8, floorTex: texDamero("#d6c3a8", "#a78a6b", 2.0 / 0.4, 5.9 / 0.4), win: { x: 0.0, y0: 2.1, w: 0.8, h: 0.3, sinCruz: true }, cielo: cieloTex(modo), linea, zocalo: 0xfffaf0 });
  // puerta de entrada al fondo
  B.box(1.0, 2.08, 0.05, 0x6b4a2f, 0, 0, fondo + 0.04);
  B.box(0.78, 0.9, 0.02, 0x7d5a3b, 0, 1.0, fondo + 0.07, { nl: false, cast: false }); B.box(0.78, 0.7, 0.02, 0x7d5a3b, 0, 0.12, fondo + 0.07, { cast: false });
  B.sph(0.04, 0xe8c36a, 0.38, 1.0, fondo + 0.1, { hull: 1.1 }); B.cyl(0.025, 0.02, 0xc8ced6, 0, 1.55, fondo + 0.07, { rot: [Math.PI / 2, 0, 0], nl: true });
  // alfombra y felpudo
  B.box(0.7, 0.02, 4.4, 0xa33b3b, 0, 0, -1.2, { cast: false });
  // izquierda: consola con espejo, jarrón y cuenco
  const zc = -1.9;
  B.box(0.32, 0.05, 1.0, 0x8a5a3a, -0.82, 0.78, zc);
  [[-0.35, -0.4], [0.35, -0.4], [-0.35, 0.4], [0.35, 0.4]].forEach(([dx, dz]) => B.box(0.04, 0.78, 0.04, 0x6d4529, -0.82 + dx * 0.4, 0, zc + dz * 1.0, { nl: true }));
  B.box(0.03, 0.85, 0.65, 0xe8c36a, -0.985, 1.2, zc, { cast: false }); B.box(0.015, 0.75, 0.55, 0xb9dcea, -0.97, 1.25, zc, { cast: false, nl: true });
  B.cyl(0.07, 0.22, 0x4a90a4, -0.82, 0.83, zc - 0.28, { rt: 0.04 }); B.sph(0.07, 0x69b3c9, -0.82, 1.09, zc - 0.28, { sy: 0.9 });
  B.cyl(0.09, 0.05, 0xd9534f, -0.82, 0.83, zc + 0.25, { rt: 0.12 });
  // derecha: puerta de habitación, percha con abrigo y cuadro de marca
  B.box(0.06, 2.05, 0.82, 0xc8b08a, 0.97, 0, -1.2, { cast: false }); B.sph(0.035, 0xe8c36a, 0.92, 1.0, -0.85, { hull: 1.1 });
  B.box(0.04, 0.1, 0.9, 0x6d4529, 0.97, 1.6, -2.55); [0, 1, 2].forEach((i) => B.sph(0.025, 0xe8c36a, 0.93, 1.62, -2.85 + i * 0.3, { hull: 1.1 }));
  B.box(0.16, 0.8, 0.45, 0x3f6f8f, 0.88, 0.75, -2.55); B.sph(0.09, 0x3f6f8f, 0.88, 1.58, -2.55);
  B.box(0.1, 0.95, 0.5, 0xd9534f, 0.89, 0.62, -2.9);
  placa(B, 0.55, 0.26, 0.985, 1.95, -2.2, { ry: -Math.PI / 2 });
  // plafones
  [-0.4, -2.3].forEach((z) => B.cyl(0.2, 0.06, 0xfdf6e0, 0, ALTO - 0.06, z, { em: noche ? 0xffe2a0 : 0xfff6dc, emi: 0.9, cast: false }));
  // primer término: zapatillas y zapatero junto a la puerta, paragüero, charco de los plafones (noche) o luz del fondo (día)
  zapatillas(B, -0.45, -0.9, 0xd9534f, 0.2); zapatillas(B, 0.45, -1.3, 0x3f6f8f, -0.3);
  B.box(0.34, 0.3, 0.55, 0x8a5a3a, 0.75, 0, -0.45); B.box(0.3, 0.02, 0.5, 0x6d4529, 0.75, 0.15, -0.45, { nl: true }); sombra(B, 0.75, -0.45, 0.7, 0.9, 0.3);
  B.cyl(0.1, 0.5, 0x4a90a4, -0.82, 0, -3.0, { rt: 0.12 }); B.cyl(0.012, 0.7, 0x222222, -0.84, 0.3, -3.0, { rot: [0, 0, 0.1], nl: true });
  if (!noche) charco(B, 0, -2.2, 1.2, 3.0, "255,240,200", 0.28); else { charco(B, 0, -0.4, 1.6, 1.6, "255,190,100", 0.4); charco(B, 0, -2.3, 1.6, 1.6, "255,190,100", 0.4); }
  luces(B.scene, modo, { puntos: [[0, 2.2, -0.4], [0, 2.2, -2.3]] });
};

// Renderiza una estancia y devuelve el PNG como data URL.
window.renderEstancia = (id, modo) => {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(modo === "dia" ? 0xf2e6cc : 0x141a30);
  const linea = mkLinea();
  const B = creaB(scene, linea);
  // la pared del fondo necesita el material de línea
  E[id](B, modo, linea);
  // cámara a la altura de los ojos con el horizonte al 24 % de la altura (lente desplazada): arriba pared y techo, abajo suelo
  const f = 1300, hz = 0.24, Hf = 2 * (1 - hz) * H, y0 = (1 - 2 * hz) * H;
  const cam = new THREE.PerspectiveCamera((2 * Math.atan(Hf / 2 / f) * 180) / Math.PI, W / Hf, 0.1, 40);
  cam.setViewOffset(W, Hf, 0, y0, W, H);
  cam.position.set(0, OJOS, CAM_Z); cam.lookAt(0, OJOS, -10);
  renderer.render(scene, cam);
  const url = renderer.domElement.toDataURL("image/png");
  scene.traverse((o) => { o.geometry?.dispose?.(); });
  return url;
};
