// Escenas 3D (se ejecuta en el navegador; lo carga scripts/decorados3d.mjs). Estancias de una casa de barrio española en
// estilo dibujo animado 3D (tipo Pixar): materiales PBR suaves, luz cálida con sombras suaves, oclusión ambiental falsa,
// texturas procedurales y mucho atrezo. Las estancias están en habitaciones.js y la biblioteca de piezas en lib.js.
// Convenciones: x a la derecha, y arriba, z hacia la cámara. Los muebles se colocan con la Y de su BASE.
import * as THREE from "three";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { W, H, K, CAM_Z, OJOS, Constructor } from "./lib.js";
import { ESTANCIAS } from "./habitaciones.js";

let renderer;
try {
  renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setSize(W * K, H * K, false);
  renderer.setPixelRatio(1);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = THREE.NeutralToneMapping;
  document.body.appendChild(renderer.domElement);
  window.__listo = true;
} catch (e) { window.__error = String(e); }

let entorno = null;
function envMap() {
  if (entorno) return entorno;
  const pm = new THREE.PMREMGenerator(renderer);
  entorno = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  return entorno;
}

// Postproceso en 2D: desenfoque de profundidad ligero (techo arriba y primer término abajo), brillo en las luces,
// viñeta y un toque de saturación. El centro (donde van los personajes) queda nítido.
function postproceso(src, noche) {
  const w = src.width, h = src.height, mk = () => { const c = document.createElement("canvas"); c.width = w; c.height = h; return [c, c.getContext("2d")]; };
  const [out, g] = mk();
  g.drawImage(src, 0, 0);
  // desenfoque en techo y primer término
  const [bl, bg] = mk(); bg.filter = `blur(${(2.6 * K / 1.5).toFixed(1)}px)`; bg.drawImage(src, 0, 0); bg.filter = "none";
  bg.globalCompositeOperation = "destination-in";
  const m = bg.createLinearGradient(0, 0, 0, h); m.addColorStop(0, "rgba(0,0,0,1)"); m.addColorStop(0.05, "rgba(0,0,0,0.7)"); m.addColorStop(0.11, "rgba(0,0,0,0)"); m.addColorStop(0.86, "rgba(0,0,0,0)"); m.addColorStop(0.97, "rgba(0,0,0,0.85)"); m.addColorStop(1, "rgba(0,0,0,1)");
  bg.fillStyle = m; bg.fillRect(0, 0, w, h);
  g.drawImage(bl, 0, 0);
  // resplandor de las zonas muy claras
  const [bo, og] = mk(); og.filter = `brightness(${noche ? 0.7 : 0.62}) contrast(3) blur(${22}px)`; og.drawImage(out, 0, 0); og.filter = "none";
  g.globalCompositeOperation = "screen"; g.globalAlpha = noche ? 0.6 : 0.32; g.drawImage(bo, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = "source-over";
  // viñeta
  const v = g.createRadialGradient(w / 2, h * 0.55, h * 0.22, w / 2, h * 0.55, h * 0.78); v.addColorStop(0, "rgba(40,14,24,0)"); v.addColorStop(1, noche ? "rgba(8,6,28,0.58)" : "rgba(60,24,18,0.3)");
  g.fillStyle = v; g.fillRect(0, 0, w, h);
  // gradación: un punto más de saturación y contraste
  const [fin, fg] = mk(); fg.filter = noche ? "saturate(1.08) contrast(1.04)" : "saturate(1.14) contrast(1.05) brightness(1.01)"; fg.drawImage(out, 0, 0); fg.filter = "none";
  return fin;
}

// Renderiza una estancia y devuelve el PNG como data URL.
window.renderEstancia = (id, modo) => {
  const noche = modo === "noche";
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(noche ? 0x141a30 : 0xf2e6cc);
  scene.environment = envMap(); scene.environmentIntensity = noche ? 0.14 : 0.38;
  renderer.toneMappingExposure = noche ? 0.95 : 1.0;
  const B = new Constructor(scene, noche, renderer);
  ESTANCIAS[id](B, modo);
  // cámara a la altura de los ojos con el horizonte al 24 % de la altura (lente desplazada): arriba pared y techo, abajo suelo
  const f = 1300, hz = 0.24, Hf = 2 * (1 - hz) * H, y0 = (1 - 2 * hz) * H;
  const cam = new THREE.PerspectiveCamera((2 * Math.atan(Hf / 2 / f) * 180) / Math.PI, W / Hf, 0.1, 40);
  cam.setViewOffset(W, Hf, 0, y0, W, H);
  cam.position.set(0, OJOS, CAM_Z); cam.lookAt(0, OJOS, -10);
  renderer.render(scene, cam);
  const url = postproceso(renderer.domElement, noche).toDataURL("image/png");
  scene.traverse((o) => { o.geometry?.dispose?.(); const m = o.material; if (m) (Array.isArray(m) ? m : [m]).forEach((mm) => { mm.map?.dispose?.(); mm.dispose?.(); }); });
  return url;
};
export { ESTANCIAS };
