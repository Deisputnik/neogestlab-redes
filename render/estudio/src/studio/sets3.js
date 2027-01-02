// DECORADOS DE LÍNEA, a juego con el dibujo pulido (orden del dueño 31/12/2026: «los escenarios hay que dibujar de más calidad»).
// Misma lógica que los personajes: contorno grueso, líneas interiores finas, sombra plana y UNA luz (la ventana, a la izquierda).
// Solo se usan con el dibujo pulido/animado. Volver a las fotos: equipo/control/dibujo.json → "decorados": "foto".
// Se dibuja en un lienzo de diseño 1080×1920 (ampliado ×2 para que los primeros planos sigan nítidos) y se guarda en caché.
const INK = "#2a2036";
const TAU = Math.PI * 2;
const SOMBRA = "rgba(58,28,82,0.2)";
const ESCALA = 2;

const SALAS = { salon: "salon", salon2: "salon", salon3d: "salon", salonreal: "salon", cocina: "cocina", cocina2: "cocina", cocina3d: "cocina", cocinareal: "cocina", dormitorio: "dormitorio", dormitorio3d: "dormitorio", dormitorioreal: "dormitorio", bano3d: "bano", banoreal: "bano", pasillo3d: "pasillo", pasilloreal: "pasillo", portal: "portal", portal3d: "portal", portalreal: "portal", calle: "calle", callereal: "calle", terraza: "terraza", bar: "bar", cyber: "cyber" };
export const tieneDecoradoLinea = (set) => !!SALAS[set];

function P(d) { const p = new Path2D(); d(p); return p; }
const rr = (x, y, w, h, r = 8) => P((p) => p.roundRect(x, y, w, h, r));
const poli = (pts) => P((p) => { pts.forEach(([x, y], i) => i ? p.lineTo(x, y) : p.moveTo(x, y)); p.closePath(); });
const ov = (x, y, rx, ry, rot = 0) => P((p) => p.ellipse(x, y, rx, ry, rot, 0, TAU));
function pieza(g, path, fill, lw = 5) {
  g.fillStyle = fill; g.fill(path);
  if (lw) { g.lineWidth = lw; g.strokeStyle = INK; g.lineJoin = "round"; g.lineCap = "round"; g.stroke(path); }
}
/** Sombra arrojada plana (hacia la derecha y abajo: la luz viene de la ventana). */
function arrojada(g, path, dx = 16, dy = 12) { g.save(); g.translate(dx, dy); g.fillStyle = SOMBRA; g.fill(path); g.restore(); }
function linea(g, pts, color = INK, lw = 2.5) {
  g.strokeStyle = color; g.lineWidth = lw; g.lineCap = "round"; g.lineJoin = "round"; g.beginPath(); g.moveTo(pts[0], pts[1]);
  if (pts.length === 8) g.bezierCurveTo(pts[2], pts[3], pts[4], pts[5], pts[6], pts[7]);
  else if (pts.length === 6) g.quadraticCurveTo(pts[2], pts[3], pts[4], pts[5]);
  else for (let i = 2; i < pts.length; i += 2) g.lineTo(pts[i], pts[i + 1]);
  g.stroke();
}
function rect(g, x, y, w, h, fill) { g.fillStyle = fill; g.fillRect(x, y, w, h); }
function hoja(g, x, y, ang, largo, ancho, color) {
  g.save(); g.translate(x, y); g.rotate(ang);
  pieza(g, P((p) => { p.moveTo(0, 0); p.bezierCurveTo(ancho, -largo * 0.3, ancho * 0.7, -largo * 0.8, 0, -largo); p.bezierCurveTo(-ancho * 0.7, -largo * 0.8, -ancho, -largo * 0.3, 0, 0); }), color, 3.5);
  linea(g, [0, -6, 2, -largo * 0.5, 0, -largo * 0.86], "rgba(20,50,30,0.55)", 2.5);
  g.restore();
}
function marco(g, x, y, w, h, madera, dentro) {
  const f = rr(x, y, w, h, 6); arrojada(g, f, 12, 12); pieza(g, f, madera, 5);
  g.save(); const i = rr(x + 14, y + 14, w - 28, h - 28, 3); g.fillStyle = "#f3ead6"; g.fill(i); g.clip(i); dentro(x + 14, y + 14, w - 28, h - 28); g.restore();
  g.lineWidth = 2.5; g.strokeStyle = INK; g.stroke(rr(x + 14, y + 14, w - 28, h - 28, 3));
}

const SUELO = 1390;
let sinMarca = false; // personajes ajenos a la empresa (p. ej. Matías)
/** La marca de la casa, discreta, en un objeto de la estancia. */
function marca(g, x, y, w, h) {
  if (sinMarca) return;
  pieza(g, rr(x - w / 2, y - h / 2, w, h, 6), "#15324f", 3);
  g.textAlign = "center"; g.font = `800 ${Math.round(w / 5.6)}px Montserrat, sans-serif`;
  g.fillStyle = "#5fe0d2"; g.fillText("NEOGEST", x, y - 1); g.fillStyle = "#fff"; g.fillText("LAB", x, y + w / 5.4);
}
function pared(g) {
  rect(g, -20, -20, 1120, SUELO + 20, "#c9b49a");
  for (let x = 10; x < 1080; x += 74) { rect(g, x, 110, 30, SUELO - 110, "rgba(255,246,228,0.17)"); linea(g, [x + 46, 110, x + 46, SUELO], "rgba(110,75,55,0.14)", 3); }
  for (let y = 190; y < SUELO - 60; y += 118) for (let x = 56; x < 1080; x += 74) pieza(g, ov(x, y + ((x / 74) % 2) * 59, 4, 7), "rgba(130,80,70,0.2)", 0);
  // mancha de humedad y un desconchón: casa vivida
  g.fillStyle = "rgba(120,100,60,0.12)"; g.fill(P((p) => { p.moveTo(820, 100); p.bezierCurveTo(850, 190, 930, 170, 960, 230); p.bezierCurveTo(1010, 250, 1060, 200, 1100, 240); p.lineTo(1100, 100); p.closePath(); }));
  pieza(g, poli([[372, 330], [398, 318], [412, 344], [394, 366], [370, 352]]), "#b09a82", 2);
  // moldura del techo y rodapié
  rect(g, -20, -20, 1120, 92, "#e9ddc8"); pieza(g, rr(-20, 68, 1120, 34, 4), "#f3ebdb", 4); linea(g, [-20, 86, 1100, 86], "rgba(90,60,50,0.4)", 2);
  pieza(g, rr(-20, SUELO - 40, 1120, 46, 3), "#8a6450", 5); linea(g, [-20, SUELO - 24, 1100, SUELO - 24], "rgba(255,230,200,0.5)", 3);
}
function suelo(g) {
  rect(g, -20, SUELO, 1120, 560, "#a9795a");
  const fx = 540, fy = 700;   // punto de fuga a la altura de los ojos
  const filas = [SUELO, 1432, 1486, 1554, 1640, 1748, 1880, 2040];
  for (let i = -9; i <= 9; i++) linea(g, [fx + i * 92, SUELO, fx + i * 92 * ((1960 - fy) / (SUELO - fy)), 1960], "rgba(62,32,28,0.45)", 3);
  filas.forEach((y, i) => { if (i) linea(g, [-20, y, 1100, y], "rgba(62,32,28,0.3)", 2.5); });
  for (let i = 0; i < 260; i++) { const x = (i * 137) % 1080, y = SUELO + 14 + ((i * 71) % 520); pieza(g, ov(x, y, 3 + (i % 3), 2), i % 2 ? "rgba(255,225,190,0.22)" : "rgba(70,35,30,0.2)", 0); }
  g.fillStyle = "rgba(50,20,60,0.22)"; g.fillRect(-20, SUELO, 1120, 26);
}
function ventana(g, noche) {
  const x = 44, y = 430, w = 290, h = 600;
  const hueco = rr(x, y, w, h, 6); arrojada(g, hueco, 14, 14); pieza(g, hueco, "#f4ecdd", 6);
  g.save(); g.beginPath(); g.rect(x + 22, y + 22, w - 44, h - 44); g.clip();
  const cielo = g.createLinearGradient(0, y, 0, y + h);
  cielo.addColorStop(0, noche ? "#141c46" : "#8fc7e8"); cielo.addColorStop(1, noche ? "#39366a" : "#f3e2c4");
  rect(g, x, y, w, h, cielo);
  if (noche) { pieza(g, ov(x + 210, y + 100, 30, 30), "#f4ecc4", 0); for (let i = 0; i < 18; i++) pieza(g, ov(x + 30 + (i * 67) % 230, y + 40 + (i * 43) % 220, 2.4, 2.4), "#fff", 0); }
  else [[90, 110, 46], [130, 98, 36], [235, 180, 30]].forEach(([a, b, r]) => pieza(g, ov(x + a, y + b, r, r * 0.6), "rgba(255,255,255,0.85)", 0));
  // bloque de enfrente con tendedero y antena
  pieza(g, poli([[x, y + 300], [x + 150, y + 300], [x + 150, y + h], [x, y + h]]), noche ? "#3b3050" : "#c98d6a", 3);
  pieza(g, poli([[x + 150, y + 250], [x + w, y + 250], [x + w, y + h], [x + 150, y + h]]), noche ? "#2f2a4a" : "#b9a58c", 3);
  for (let f = 0; f < 3; f++) for (let c = 0; c < 4; c++) pieza(g, rr(x + 34 + c * 66, y + 330 + f * 90, 34, 48, 2), noche && (f + c) % 3 === 0 ? "#ffd873" : "#5a6f8c", 3);
  linea(g, [x + 20, y + 398, x + 150, y + 418, x + 280, y + 394], "#4a3a44", 2.5);
  [["#d9485a", 62, 405, 30, 40], ["#f2ede0", 112, 413, 40, 56], ["#4f86c6", 180, 412, 28, 34]].forEach(([c, a, b, an, al]) => pieza(g, poli([[x + a, y + b], [x + a + an, y + b + 2], [x + a + an - 3, y + b + al], [x + a + 3, y + b + al - 4]]), c, 2.5));
  linea(g, [x + 236, y + 250, x + 236, y + 178], INK, 3); [190, 205, 220].forEach((b) => linea(g, [x + 214, y + b, x + 258, y + b - 6], INK, 2.5));
  g.restore();
  g.lineWidth = 4; g.strokeStyle = INK; g.strokeRect(x + 22, y + 22, w - 44, h - 44);
  pieza(g, rr(x + w / 2 - 9, y + 22, 18, h - 44, 2), "#f4ecdd", 3.5); pieza(g, rr(x + 22, y + 210, w - 44, 16, 2), "#f4ecdd", 3.5);
  pieza(g, rr(x + w / 2 - 22, y + 330, 10, 34, 4), "#b9a26a", 2.5);
  [[x + 40, y + 190, x + 100, y + 60], [x + 60, y + 196, x + 92, y + 130]].forEach((q) => linea(g, q, "rgba(255,255,255,0.65)", 7));
  pieza(g, rr(x - 18, y + h - 6, w + 36, 30, 4), "#efe5d3", 5);
  // cortinas y barra
  linea(g, [0, y - 34, 396, y - 34], "#6c4a36", 13); [4, 392].forEach((a) => pieza(g, ov(a, y - 34, 13, 13), "#6c4a36", 4));
  [[-6, 82, 1], [300, 84, -1]].forEach(([cx, an, s]) => {
    const c = P((p) => { p.moveTo(cx, y - 30); p.lineTo(cx + an, y - 30); p.bezierCurveTo(cx + an + 8 * s, y + 200, cx + an / 2 + 30 * s, y + 340, cx + an / 2 + 16 * s, y + 420); p.bezierCurveTo(cx + an / 2 + 40 * s, y + 500, cx + an / 2 + 40, y + 640, cx + an + 4, y + h + 70); p.lineTo(cx - 6, y + h + 70); p.bezierCurveTo(cx + 2, y + 500, cx - 6, y + 200, cx, y - 30); });
    arrojada(g, c, 10, 10); pieza(g, c, "#6f8f86", 5);
    [0.25, 0.5, 0.75].forEach((k) => linea(g, [cx + an * k, y - 20, cx + an * k + 6 * s, y + 220, cx + an / 2 + 16 * s + (k - 0.5) * 20, y + 415], "rgba(25,55,55,0.45)", 3));
    pieza(g, rr(cx + an / 2 - 26 + 16 * s, y + 404, 52, 24, 10), "#d9a441", 4);
  });
}
function radiador(g) {
  const base = rr(92, 1100, 236, 236, 10); arrojada(g, base, 14, 10);
  for (let i = 0; i < 8; i++) pieza(g, rr(96 + i * 29, 1100, 24, 236, 12), "#e7e1d3", 4);
  linea(g, [92, 1130, 328, 1130], INK, 3); linea(g, [92, 1308, 328, 1308], INK, 3); linea(g, [112, 1336, 112, SUELO], INK, 7); linea(g, [308, 1336, 308, SUELO], INK, 7);
}
function cuadros(g) {
  // paisaje grande sobre el sofá
  marco(g, 424, 520, 262, 190, "#8a5a36", (x, y, w, h) => {
    rect(g, x, y, w, h, "#bfe0ee"); pieza(g, ov(x + 188, y + 40, 22, 22), "#f4c24e", 2.5);
    pieza(g, poli([[x, y + 112], [x + 62, y + 46], [x + 118, y + 104], [x + 166, y + 70], [x + w, y + 120], [x + w, y + h], [x, y + h]]), "#8aa06a", 3);
    pieza(g, P((p) => { p.moveTo(x, y + 124); p.quadraticCurveTo(x + 100, y + 100, x + w, y + 136); p.lineTo(x + w, y + h); p.lineTo(x, y + h); p.closePath(); }), "#6b8a56", 3);
    linea(g, [x + 130, y + h, x + 90, y + 138, x + 150, y + 122], "#e7d9b0", 10);
  });
  // foto de familia ovalada y plato de recuerdo
  const o = ov(756, 560, 58, 76); arrojada(g, o, 10, 10); pieza(g, o, "#b8914a", 5); pieza(g, ov(756, 560, 44, 62), "#e8dcc2", 3);
  [[742, 548, 17, "#6a4a36"], [774, 562, 14, "#2e2430"]].forEach(([a, b, r, pelo]) => { pieza(g, P((p) => p.ellipse(a, b + 40, r * 1.5, r * 1.7, 0, Math.PI, TAU)), "#7a5f8c", 2.5); pieza(g, ov(a, b, r, r * 1.15), "#e2b08c", 2.5); pieza(g, P((p) => p.ellipse(a, b - 6, r + 1, r * 0.9, 0, Math.PI, TAU)), pelo, 2.5); });
  const pl = ov(385, 620, 34, 34); arrojada(g, pl, 8, 8); pieza(g, pl, "#f2ead8", 4); pieza(g, ov(385, 620, 24, 24), "#4f7fb0", 2.5); linea(g, [368, 626, 380, 610, 392, 628, 402, 614], "#f2ead8", 3);
  // reloj de pared
  const r = ov(556, 390, 62, 62); arrojada(g, r, 10, 12); pieza(g, r, "#6c4030", 5); pieza(g, ov(556, 390, 47, 47), "#f7f0de", 3);
  for (let i = 0; i < 12; i++) { const a = i / 12 * TAU; linea(g, [556 + Math.cos(a) * 36, 390 + Math.sin(a) * 36, 556 + Math.cos(a) * 43, 390 + Math.sin(a) * 43], INK, 3); }
  linea(g, [556, 390, 556, 360], INK, 5); linea(g, [556, 390, 578, 402], INK, 4); pieza(g, ov(556, 390, 5, 5), "#c0392b", 2);
}
function estante(g) {
  const b = rr(826, 700, 270, 20, 4); arrojada(g, b, 8, 16);
  // libros, figurita y bote
  [[842, 30, 92, "#8c3f3f"], [874, 24, 80, "#3f5f7a"], [900, 34, 100, "#b08a3a"]].forEach(([x, w, h, c]) => { pieza(g, rr(x, 700 - h, w, h, 3), c, 3.5); linea(g, [x + 6, 712 - h, x + w - 6, 712 - h], "rgba(255,240,210,0.7)", 3); });
  pieza(g, P((p) => { p.moveTo(972, 700); p.bezierCurveTo(950, 660, 966, 640, 976, 636); p.bezierCurveTo(960, 620, 972, 598, 988, 600); p.bezierCurveTo(1006, 602, 1010, 624, 996, 636); p.bezierCurveTo(1016, 650, 1016, 676, 1002, 700); p.closePath(); }), "#e9e2d2", 3.5);
  pieza(g, rr(1030, 640, 40, 60, 8), "#7aa39a", 3.5); pieza(g, rr(1028, 630, 44, 14, 4), "#5d7f78", 3);
  pieza(g, b, "#8a5a36", 5);
  // calendario de la empresa, discreto
  const c = rr(886, 770, 122, 172, 5); arrojada(g, c, 9, 10); pieza(g, c, "#f8f4ea", 4);
  rect(g, 888, 772, 118, 48, "#15324f");
  if (!sinMarca) { g.fillStyle = "#5fe0d2"; g.font = "800 19px Montserrat, sans-serif"; g.textAlign = "center"; g.fillText("NEOGEST", 947, 794); g.fillStyle = "#ffffff"; g.font = "700 15px Montserrat, sans-serif"; g.fillText("LAB", 947, 812); }
  for (let f = 0; f < 4; f++) for (let k = 0; k < 5; k++) rect(g, 900 + k * 21, 836 + f * 24, 12, 11, f === 2 && k === 3 ? "#c0392b" : "#b9b2a4");
  pieza(g, ov(947, 764, 6, 6), "#8a8f9a", 3);
}
function sofa(g) {
  const tela = "#94534d", luz = "#a9645a", osc = "#7b423f";
  g.fillStyle = "rgba(45,18,55,0.28)"; g.fill(ov(590, 1478, 390, 34));
  [[262, 1440], [862, 1440]].forEach(([x, y]) => pieza(g, poli([[x, y], [x + 30, y], [x + 22, y + 46], [x + 8, y + 46]]), "#4a2c22", 4));
  const resp = P((p) => { p.moveTo(276, 1300); p.lineTo(266, 1086); p.bezierCurveTo(268, 1030, 330, 1022, 420, 1030); p.bezierCurveTo(500, 1038, 540, 1046, 578, 1062); p.bezierCurveTo(620, 1038, 700, 1024, 800, 1030); p.bezierCurveTo(866, 1032, 900, 1050, 898, 1096); p.lineTo(888, 1300); p.closePath(); });
  arrojada(g, resp, 20, 10); pieza(g, resp, tela, 6); linea(g, [578, 1062, 572, 1160, 578, 1262], "rgba(45,15,25,0.6)", 4);
  linea(g, [300, 1070, 360, 1046, 520, 1062], "rgba(255,220,200,0.35)", 6);
  [[420, 1150], [720, 1150], [420, 1210], [720, 1210]].forEach(([x, y]) => { pieza(g, ov(x, y, 7, 7), osc, 3); linea(g, [x - 22, y - 8, x - 9, y - 2], "rgba(45,15,25,0.45)", 3); linea(g, [x + 22, y - 8, x + 9, y - 2], "rgba(45,15,25,0.45)", 3); });
  // tapete de ganchillo en el respaldo
  const tap = P((p) => { p.moveTo(350, 1031); p.lineTo(520, 1040); p.lineTo(512, 1100); for (let i = 0; i < 5; i++) p.quadraticCurveTo(496 - i * 32, 1126 + i * -2, 480 - i * 32, 1098 - i * 2); p.closePath(); });
  pieza(g, tap, "#efe6d0", 3); for (let i = 0; i < 12; i++) pieza(g, ov(370 + (i % 6) * 26, 1052 + Math.floor(i / 6) * 24, 5, 5), "#c9b894", 1.5);
  // asiento y faldón
  pieza(g, rr(262, 1262, 640, 92, 24), luz, 6); linea(g, [578, 1266, 578, 1350], "rgba(45,15,25,0.65)", 4); linea(g, [290, 1282, 560, 1280], "rgba(255,225,205,0.4)", 6);
  pieza(g, rr(270, 1346, 624, 106, 14), tela, 6); linea(g, [284, 1424, 880, 1424], "rgba(45,15,25,0.45)", 3); g.fillStyle = SOMBRA; g.fillRect(274, 1350, 616, 20);
  // brazos
  [[212, 1], [868, -1]].forEach(([x]) => { const b = rr(x, 1176, 100, 276, 44); pieza(g, b, tela, 6); pieza(g, rr(x - 8, 1168, 116, 66, 32), luz, 5); g.fillStyle = SOMBRA; g.fillRect(x + 66, 1240, 30, 200); });
  pieza(g, poli([[760, 1356], [804, 1358], [800, 1404], [764, 1400]]), "#6f7f86", 3); [[768, 1360], [792, 1394]].forEach(([x, y]) => linea(g, [x - 5, y, x + 5, y + 4], "#d9d2c0", 2.5));
  // cojines
  const coj = (x, y, rot, c1, c2) => { g.save(); g.translate(x, y); g.rotate(rot); const q = P((p) => { p.moveTo(-68, -60); p.quadraticCurveTo(0, -44, 68, -60); p.quadraticCurveTo(54, 0, 68, 60); p.quadraticCurveTo(0, 46, -68, 60); p.quadraticCurveTo(-52, 0, -68, -60); }); arrojada(g, q, 12, 8); pieza(g, q, c1, 5); g.save(); g.clip(q); for (let i = -60; i <= 60; i += 30) linea(g, [i - 20, -70, i + 20, 70], c2, 9); g.restore(); g.lineWidth = 5; g.strokeStyle = INK; g.stroke(q); g.restore(); };
  coj(356, 1214, -0.14, "#d9a441", "rgba(255,240,200,0.5)"); coj(806, 1218, 0.16, "#5f8a86", "rgba(220,245,235,0.4)");
}
function lampara(g, noche) {
  linea(g, [996, 1010, 996, 1440], "#4a3a3a", 14); pieza(g, ov(996, 1452, 56, 17), "#3c2f30", 5);
  const p = poli([[936, 1014], [968, 920], [1030, 920], [1066, 1014]]); arrojada(g, p, 12, 8); pieza(g, p, noche ? "#ffe3a0" : "#e8d3a4", 6);
  linea(g, [944, 996, 1058, 996], "#a9793f", 6); [968, 998, 1028].forEach((x) => linea(g, [x, 930, x + (x - 998) * 0.3, 990], "rgba(90,60,30,0.4)", 2.5));
}
function planta(g) {
  g.fillStyle = "rgba(45,18,55,0.25)"; g.fill(ov(122, 1540, 118, 22));
  [[-1.15, 190, 34], [-0.65, 270, 46], [-0.2, 320, 50], [0.25, 290, 46], [0.75, 240, 40], [1.2, 160, 30]].forEach(([a, l, w], i) => hoja(g, 118 + a * 22, 1420, a, l, w, i % 2 ? "#4f7d52" : "#628f5c"));
  const t = poli([[52, 1392], [188, 1392], [166, 1540], [74, 1540]]); pieza(g, t, "#b96a45", 6); pieza(g, rr(42, 1378, 156, 30, 6), "#cb7a52", 5); g.fillStyle = SOMBRA; g.fill(poli([[140, 1410], [182, 1410], [164, 1536], [132, 1536]]));
  linea(g, [70, 1446, 170, 1446], "#e7d3b0", 8);
}
function detalles(g) {
  pieza(g, rr(350, 920, 34, 46, 5), "#f4efe2", 3.5); pieza(g, rr(361, 930, 12, 26, 2), "#c9c2b0", 2.5);   // interruptor
  pieza(g, rr(928, 1262, 46, 46, 6), "#f4efe2", 3.5); [941, 961].forEach((x) => pieza(g, ov(x, 1285, 4.5, 4.5), INK, 0));
  linea(g, [951, 1300, 962, 1380, 996, 1420], "#2a2036", 5);
}
function alfombra(g) {
  const a = ov(540, 1668, 500, 128); g.fillStyle = "rgba(45,18,55,0.22)"; g.fill(ov(552, 1682, 505, 130)); pieza(g, a, "#4f6079", 6);
  g.lineWidth = 16; g.strokeStyle = "#d8b47a"; g.stroke(ov(540, 1668, 450, 108)); g.lineWidth = 5; g.strokeStyle = "#8c3f3f"; g.stroke(ov(540, 1668, 400, 90));
  for (let i = 0; i < 26; i++) { const an = i / 26 * TAU; const x = 540 + Math.cos(an) * 325, y = 1668 + Math.sin(an) * 66; pieza(g, poli([[x, y - 9], [x + 13, y], [x, y + 9], [x - 13, y]]), "#d8b47a", 0); }
}

function salon(g, noche) {
  pared(g); suelo(g); ventana(g, noche); radiador(g); cuadros(g); estante(g); detalles(g); alfombra(g); sofa(g); lampara(g, noche); planta(g);
  // luz de la ventana sobre pared y suelo
  if (!noche) { g.fillStyle = "rgba(255,236,190,0.13)"; g.fill(poli([[334, 450], [700, 1390], [860, 1920], [250, 1920], [334, 1030]])); }
  else {
    g.fillStyle = "rgba(20,16,70,0.36)"; g.fillRect(-20, -20, 1120, 1960);
    const l = g.createRadialGradient(996, 990, 30, 996, 990, 640); l.addColorStop(0, "rgba(255,200,110,0.55)"); l.addColorStop(1, "rgba(255,200,110,0)"); g.fillStyle = l; g.fillRect(0, 0, 1080, 1920);
  }
}

// ---------- resto de estancias de la casa (mismas piezas, misma luz) ----------
function paredDe(g, color, raya = true, moldura = true) {
  rect(g, -20, -20, 1120, SUELO + 20, color);
  if (raya) for (let x = 10; x < 1080; x += 74) rect(g, x, 110, 30, SUELO - 110, "rgba(255,246,228,0.13)");
  if (moldura) { rect(g, -20, -20, 1120, 92, "#e9ddc8"); pieza(g, rr(-20, 68, 1120, 34, 4), "#f3ebdb", 4); }
  pieza(g, rr(-20, SUELO - 40, 1120, 46, 3), "#8a6450", 5);
}
function azulejos(g, y0, color, junta, lado = 90) {
  rect(g, -20, y0, 1120, SUELO - y0, color);
  for (let x = 0; x <= 1080; x += lado) linea(g, [x, y0, x, SUELO], junta, 3);
  for (let y = y0; y <= SUELO; y += lado) linea(g, [-20, y, 1100, y], junta, 3);
  for (let i = 0; i < 14; i++) linea(g, [(i * 271) % 1000 + 14, y0 + ((i * 3) % 5) * lado + 16, (i * 271) % 1000 + 40, y0 + ((i * 3) % 5) * lado + 16], "rgba(255,255,255,0.6)", 5);
  pieza(g, rr(-20, y0 - 18, 1120, 22, 3), "#5f7f8c", 4);
}
function damero(g, c1, c2) {
  rect(g, -20, SUELO, 1120, 560, c1);
  const fx = 540, fy = 700, ys = [SUELO, 1430, 1478, 1540, 1620, 1725, 1860, 2040];
  const X = (i, y) => fx + i * 96 * ((y - fy) / (SUELO - fy));
  for (let f = 0; f < ys.length - 1; f++) for (let i = -9; i < 9; i++) if ((i + f) & 1) { g.fillStyle = c2; g.fill(poli([[X(i, ys[f]), ys[f]], [X(i + 1, ys[f]), ys[f]], [X(i + 1, ys[f + 1]), ys[f + 1]], [X(i, ys[f + 1]), ys[f + 1]]])); }
  ys.forEach((y) => linea(g, [-20, y, 1100, y], "rgba(40,25,40,0.3)", 2));
  g.fillStyle = "rgba(50,20,60,0.22)"; g.fillRect(-20, SUELO, 1120, 26);
}
function puerta(g, x, y, w, color) {
  const marco_ = rr(x - 18, y - 18, w + 36, SUELO - y + 20, 4); arrojada(g, marco_, 12, 8); pieza(g, marco_, "#efe5d3", 5);
  pieza(g, rr(x, y, w, SUELO - y, 3), color, 5);
  [[y + 40, 250], [y + 330, 160], [y + 530, SUELO - y - 560]].forEach(([py, h]) => { if (h > 20) [x + 24, x + w / 2 + 8].forEach((px) => { pieza(g, rr(px, py, w / 2 - 32, h, 6), "rgba(255,235,210,0.12)", 3); }); });
  pieza(g, ov(x + w - 30, y + (SUELO - y) * 0.55, 13, 13), "#d9b24a", 4);
}
function armarios(g, y, h, n, x0, ancho, color) {
  for (let i = 0; i < n; i++) { const x = x0 + i * ancho; const p = rr(x, y, ancho, h, 4); arrojada(g, p, 10, 14); pieza(g, p, color, 5); pieza(g, rr(x + 16, y + 16, ancho - 32, h - 32, 4), "rgba(255,255,255,0.1)", 2.5); pieza(g, rr(x + (i % 2 ? 22 : ancho - 36), y + h / 2 - 22, 13, 44, 6), "#c9ccd2", 3); }
}
function cocina(g, noche) {
  paredDe(g, "#d7c3a0"); azulejos(g, 780, "#e9e4d6", "rgba(90,110,120,0.35)"); damero(g, "#e5ddcc", "#7d8f94"); ventana(g, noche);
  armarios(g, 360, 300, 3, 390, 150, "#7fa39a");
  // campana y fogones
  pieza(g, poli([[862, 560], [1010, 560], [1070, 700], [806, 700]]), "#c4c9cf", 5); pieza(g, rr(900, 200, 70, 362, 4), "#b4bac1", 4);
  armarios(g, 1130, 262, 4, 380, 178, "#7fa39a"); pieza(g, rr(360, 1100, 740, 36, 6), "#8a5a36", 5);
  pieza(g, rr(852, 1062, 170, 40, 8), "#2e2c36", 4); const olla = rr(880, 978, 116, 92, 14); pieza(g, olla, "#b9483f", 5); linea(g, [876, 996, 1000, 996], INK, 4); pieza(g, ov(938, 968, 18, 11), "#2e2c36", 3);
  linea(g, [920, 940, 905, 905, 930, 880, 916, 848], "rgba(255,255,255,0.7)", 7);
  // fregadero, grifo, botes, fruta
  linea(g, [470, 1100, 470, 1030, 520, 1022, 524, 1058], "#8b929b", 14); [[596, "#d9a441"], [650, "#f2ead8"], [704, "#8c3f3f"]].forEach(([x, c], i) => { pieza(g, rr(x, 1040 - i * 8, 44, 60 + i * 8, 8), c, 4); pieza(g, rr(x - 2, 1030 - i * 8, 48, 14, 4), "#6c4a36", 3); });
  [[776, 1074, "#e0852f"], [808, 1074, "#c0392b"], [792, 1052, "#e8c547"]].forEach(([x, y, c]) => pieza(g, ov(x, y, 22, 22), c, 3.5)); pieza(g, P((p) => { p.moveTo(744, 1074); p.quadraticCurveTo(792, 1124, 842, 1074); p.closePath(); }), "#4f7fb0", 4);
  // nevera con imán de la empresa
  const nv = rr(30, 1040, 290, 440, 18); g.fillStyle = "rgba(45,18,55,0.25)"; g.fill(ov(190, 1484, 190, 22)); pieza(g, nv, "#eef0ee", 6); linea(g, [30, 1180, 320, 1180], INK, 5); pieza(g, rr(282, 1080, 14, 74, 6), "#aeb4bc", 3); pieza(g, rr(282, 1210, 14, 130, 6), "#aeb4bc", 3);
  pieza(g, rr(64, 1220, 86, 54, 6), "#15324f", 3); g.fillStyle = "#5fe0d2"; g.font = "800 15px Montserrat, sans-serif"; g.textAlign = "center"; g.fillText("NEOGEST", 107, 1246); g.fillStyle = "#fff"; g.fillText("LAB", 107, 1264);
  pieza(g, poli([[170, 1240], [234, 1234], [242, 1316], [178, 1322]]), "#ffe27a", 3); [1260, 1278, 1296].forEach((y) => linea(g, [186, y, 226, y - 3], "rgba(60,40,30,0.6)", 3));
  cuadroReloj(g, 250, 290);
}
function cuadroReloj(g, x, y) {
  const r = ov(x, y, 56, 56); arrojada(g, r, 10, 12); pieza(g, r, "#8c3f3f", 5); pieza(g, ov(x, y, 42, 42), "#f7f0de", 3); linea(g, [x, y, x, y - 28], INK, 5); linea(g, [x, y, x + 20, y + 10], INK, 4);
}
function dormitorio(g, noche) {
  paredDe(g, "#b9b3c9"); suelo(g); ventana(g, noche); alfombra(g);
  // armario
  const a = rr(806, 440, 300, 1000, 8); arrojada(g, a, 14, 10); pieza(g, a, "#9a6c48", 6); linea(g, [956, 470, 956, 1420], INK, 4); [934, 970].forEach((x) => pieza(g, rr(x, 880, 9, 70, 4), "#d9b24a", 3)); [[826, 476], [976, 476]].forEach(([x, y]) => pieza(g, rr(x, y, 112, 900, 6), "rgba(255,230,200,0.08)", 3));
  pieza(g, poli([[956, 1180], [978, 1176], [990, 1330], [960, 1322]]), "#4f86c6", 3);
  // cama
  g.fillStyle = "rgba(45,18,55,0.25)"; g.fill(ov(560, 1490, 330, 30));
  const cab = P((p) => { p.moveTo(340, 1300); p.lineTo(340, 1010); p.quadraticCurveTo(560, 900, 780, 1010); p.lineTo(780, 1300); p.closePath(); }); arrojada(g, cab, 16, 10); pieza(g, cab, "#7a5236", 6);
  [430, 560, 690].forEach((x) => linea(g, [x, 1000, x, 1160], "rgba(255,230,200,0.25)", 6));
  [[372, -0.05], [584, 0.05]].forEach(([x, rot]) => { g.save(); g.translate(x + 82, 1146); g.rotate(rot); pieza(g, rr(-86, -46, 172, 92, 34), "#f3efe4", 5); g.restore(); });
  const col = P((p) => { p.moveTo(312, 1190); p.quadraticCurveTo(560, 1160, 808, 1190); p.lineTo(830, 1460); p.quadraticCurveTo(560, 1482, 290, 1460); p.closePath(); }); pieza(g, col, "#c0655a", 6);
  g.save(); g.clip(col); for (let x = 280; x < 860; x += 76) linea(g, [x, 1160, x + 20, 1500], "rgba(255,226,190,0.4)", 14); for (let y = 1240; y < 1480; y += 80) linea(g, [280, y, 850, y + 10], "rgba(90,30,50,0.35)", 8); g.restore(); g.lineWidth = 6; g.strokeStyle = INK; g.stroke(col);
  pieza(g, P((p) => { p.moveTo(312, 1190); p.quadraticCurveTo(560, 1166, 808, 1190); p.lineTo(810, 1236); p.quadraticCurveTo(560, 1214, 312, 1238); p.closePath(); }), "#f3efe4", 5);
  // póster y marco
  marco(g, 420, 520, 180, 240, "#2e2c36", (x, y, w, h) => { rect(g, x, y, w, h, "#e8734f"); pieza(g, ov(x + w / 2, y + h * 0.34, 38, 38), "#f4c24e", 3); pieza(g, poli([[x, y + h], [x + w * 0.35, y + h * 0.5], [x + w * 0.62, y + h * 0.72], [x + w, y + h * 0.56], [x + w, y + h]]), "#4a3a5c", 3); });
  marco(g, 646, 600, 120, 120, "#b8914a", (x, y, w, h) => { rect(g, x, y, w, h, "#e8dcc2"); pieza(g, ov(x + w / 2, y + h * 0.4, 18, 20), "#e2b08c", 2.5); pieza(g, P((p) => p.ellipse(x + w / 2, y + h, 30, 34, 0, Math.PI, TAU)), "#7a5f8c", 2.5); });
  // banderín en la puerta del armario
  marca(g, 882, 700, 110, 74); pieza(g, ov(882, 668, 6, 6), "#c0392b", 2.5);
  planta(g);
}
function bano(g, noche) {
  paredDe(g, "#bcd2d0", false); azulejos(g, 640, "#dceae6", "rgba(60,100,110,0.3)", 100); damero(g, "#eef0ea", "#8fb0b0"); ventana(g, noche);
  // espejo, lavabo, toalla
  const e = ov(560, 640, 110, 150); arrojada(g, e, 12, 12); pieza(g, e, "#c9a45a", 6); pieza(g, ov(560, 640, 88, 128), "#cfe8f2", 4); linea(g, [506, 610, 560, 540], "rgba(255,255,255,0.8)", 12); linea(g, [520, 660, 590, 570], "rgba(255,255,255,0.6)", 6);
  pieza(g, rr(538, 1080, 44, 340, 10), "#f2f3f1", 5); const lv = P((p) => { p.moveTo(440, 1000); p.lineTo(680, 1000); p.quadraticCurveTo(668, 1096, 560, 1096); p.quadraticCurveTo(452, 1096, 440, 1000); }); arrojada(g, lv, 10, 12); pieza(g, lv, "#f7f8f6", 6); linea(g, [560, 996, 560, 950, 596, 946, 598, 972], "#8b929b", 12);
  pieza(g, rr(466, 944, 30, 54, 8), "#4f9a8a", 4); pieza(g, rr(630, 960, 30, 40, 6), "#d9a441", 4); [636, 650].forEach((x, i) => linea(g, [x, 962, x + (i ? 8 : -6), 914], i ? "#c0392b" : "#3f5f7a", 7));
  linea(g, [762, 820, 878, 820], "#8b929b", 12); const t = poli([[776, 824], [866, 824], [872, 1080], [772, 1076]]); arrojada(g, t, 8, 8); pieza(g, t, "#e8854f", 5); [1020, 1040].forEach((y) => linea(g, [776, y, 868, y + 2], "#f6d9b8", 8));
  marca(g, 821, 915, 76, 52); // bordado de la toalla
  // bañera con cortina
  linea(g, [846, 400, 1100, 400], "#8b929b", 10); const c = P((p) => { p.moveTo(906, 404); p.lineTo(1100, 404); p.lineTo(1100, 1200); p.quadraticCurveTo(1010, 1230, 930, 1196); p.bezierCurveTo(950, 900, 886, 700, 906, 404); }); pieza(g, c, "#7f9fc0", 5); [960, 1010, 1060].forEach((x) => linea(g, [x, 420, x - 8, 800, x + 6, 1200], "rgba(30,50,90,0.35)", 6));
  const b = P((p) => { p.moveTo(790, 1190); p.lineTo(1100, 1190); p.lineTo(1100, 1440); p.lineTo(860, 1440); p.quadraticCurveTo(790, 1400, 790, 1190); }); arrojada(g, b, 14, 10); pieza(g, b, "#f4f5f3", 6); pieza(g, rr(772, 1170, 340, 36, 16), "#fdfefc", 5);
  // váter y papel
  pieza(g, rr(60, 1100, 190, 150, 14), "#f2f3f1", 6); pieza(g, P((p) => { p.moveTo(56, 1270); p.lineTo(270, 1270); p.quadraticCurveTo(250, 1380, 190, 1392); p.lineTo(200, 1460); p.lineTo(108, 1460); p.lineTo(116, 1388); p.quadraticCurveTo(62, 1360, 56, 1270); }), "#f7f8f6", 6); pieza(g, rr(48, 1244, 232, 34, 16), "#fdfefc", 5);
  pieza(g, ov(330, 1150, 34, 40), "#fbf7ee", 4); pieza(g, poli([[302, 1150], [358, 1150], [358, 1228], [302, 1218]]), "#fbf7ee", 3.5);
}
function pasillo(g, noche) {
  paredDe(g, "#cfa98a"); suelo(g); puerta(g, 410, 420, 300, "#7a5236"); pieza(g, ov(560, 640, 9, 9), "#d9b24a", 3);
  pieza(g, rr(520, 1420, 90, 16, 4), "#5a4030", 0); const f = rr(380, 1400, 360, 70, 8); pieza(g, f, "#8a7a4a", 5); g.fillStyle = "#3a2e1c"; g.font = "800 30px Montserrat, sans-serif"; g.textAlign = "center"; g.fillText("BIENVENIDOS", 560, 1446);
  // perchero con abrigos
  pieza(g, rr(42, 640, 300, 34, 8), "#6c4030", 5); [80, 160, 250].forEach((x) => pieza(g, ov(x, 684, 10, 10), "#d9b24a", 3));
  [[80, "#4f6b55", 520], [170, "#8c3f3f", 440], [262, "#3f5f7a", 570]].forEach(([x, c, h]) => { const p = P((q) => { q.moveTo(x, 686); q.quadraticCurveTo(x - 62, 730, x - 56, 686 + h); q.lineTo(x + 56, 686 + h); q.quadraticCurveTo(x + 62, 730, x, 686); }); arrojada(g, p, 10, 8); pieza(g, p, c, 5); linea(g, [x, 700, x + 4, 686 + h], "rgba(20,10,30,0.4)", 3); });
  // consola, espejo y llaves
  const es = ov(890, 700, 90, 130); arrojada(g, es, 10, 12); pieza(g, es, "#6c4030", 6); pieza(g, ov(890, 700, 68, 108), "#cfe8f2", 4); linea(g, [848, 670, 896, 614], "rgba(255,255,255,0.8)", 10);
  [[790, 1000], [990, 1000]].forEach(([x, y]) => linea(g, [x, y, x, 1420], "#5a3a28", 18)); pieza(g, rr(756, 964, 270, 44, 8), "#8a5a36", 5); pieza(g, rr(776, 1008, 230, 70, 4), "#7a4c30", 4); pieza(g, ov(891, 1042, 9, 9), "#d9b24a", 3);
  pieza(g, P((p) => { p.moveTo(810, 930); p.quadraticCurveTo(850, 978, 896, 930); p.closePath(); }), "#4f7fb0", 4); linea(g, [830, 930, 846, 908, 862, 930], "#d9b24a", 6); pieza(g, rr(940, 880, 40, 82, 10), "#7aa39a", 4); [[952, 830, -0.3], [968, 820, 0.35]].forEach(([x, y, a]) => hoja(g, x, y + 62, a, 76, 20, "#628f5c"));
  marca(g, 262, 560, 120, 80); // placa sobre el perchero
  detalles(g); if (noche) oscurecer(g);
}
function portal(g, noche) {
  paredDe(g, "#c8c2b4", false); azulejos(g, 900, "#8fa79a", "rgba(30,60,50,0.35)", 96); damero(g, "#cfc8ba", "#93897c");
  // puerta de cristal
  puerta(g, 40, 430, 300, "#4a4f5c"); const v = rr(78, 480, 224, 640, 6); pieza(g, v, noche ? "#232a55" : "#a9d2e8", 5); linea(g, [190, 480, 190, 1120], INK, 8); linea(g, [110, 700, 170, 560], "rgba(255,255,255,0.7)", 12);
  // buzones
  for (let f = 0; f < 3; f++) for (let c = 0; c < 3; c++) { const x = 420 + c * 104, y = 640 + f * 96; const b = rr(x, y, 96, 86, 6); arrojada(g, b, 8, 10); pieza(g, b, "#b9a26a", 4); pieza(g, rr(x + 20, y + 18, 56, 8, 3), INK, 0); pieza(g, rr(x + 28, y + 44, 40, 24, 3), "#f4efe2", 2.5); }
  pieza(g, poli([[430, 640], [498, 612], [508, 640]]), "#f4efe2", 3);
  // tablón con folleto de la empresa
  pieza(g, rr(450, 340, 250, 200, 8), "#a9764a", 6); pieza(g, rr(470, 362, 96, 130, 3), "#f7f2e6", 3); [390, 414, 438].forEach((y) => linea(g, [482, y, 552, y], "rgba(60,40,30,0.55)", 4));
  pieza(g, rr(584, 372, 96, 130, 3), "#15324f", 3); g.fillStyle = "#5fe0d2"; g.font = "800 16px Montserrat, sans-serif"; g.textAlign = "center"; g.fillText("NEOGEST", 632, 426); g.fillStyle = "#fff"; g.fillText("LAB", 632, 446);
  [[518, 368], [632, 378]].forEach(([x, y]) => pieza(g, ov(x, y, 7, 7), "#c0392b", 2.5));
  // escalera y barandilla
  for (let i = 0; i < 7; i++) { const x = 750 + i * 48, y = SUELO - 66 * (i + 1); pieza(g, rr(x, y, 1110 - x, 66, 2), i % 2 ? "#b7aea0" : "#c6bdae", 4); pieza(g, rr(x - 8, y - 8, 1118 - x, 16, 3), "#ddd5c6", 3); }
  for (let i = 0; i < 6; i++) linea(g, [776 + i * 62, SUELO - 66 - i * 85, 776 + i * 62, SUELO - 250 - i * 85], "#3a3440", 9); linea(g, [750, SUELO - 236, 1100, SUELO - 716], "#6c4030", 20);
  planta(g); if (noche) oscurecer(g);
}
function calle(g, noche) {
  const cielo = g.createLinearGradient(0, 0, 0, 800); cielo.addColorStop(0, noche ? "#121943" : "#8cc6ea"); cielo.addColorStop(1, noche ? "#3a3568" : "#f2e3c6"); rect(g, -20, -20, 1120, 900, cielo);
  [[180, 160, 90], [250, 140, 70], [820, 250, 80]].forEach(([x, y, r]) => pieza(g, ov(x, y, r, r * 0.45), noche ? "rgba(120,120,170,0.3)" : "rgba(255,255,255,0.85)", 0));
  // bloques de pisos
  [[-20, 300, 420, "#c98d6a"], [400, 420, 300, "#d9c39a"], [700, 260, 420, "#a9b0a4"]].forEach(([x, y, w, c], k) => { pieza(g, rr(x, y, w, SUELO - y, 3), c, 5); pieza(g, rr(x - 6, y - 16, w + 12, 30, 3), "#8a5a46", 4);
    for (let f = 0; y + 70 + f * 190 < 1040; f++) for (let i = 0; i * 130 + 46 < w - 70; i++) { const px = x + 46 + i * 130, py = y + 70 + f * 190; pieza(g, rr(px, py, 74, 104, 3), noche && (f + i + k) % 3 === 0 ? "#ffd873" : "#5a6f8c", 4); linea(g, [px + 37, py, px + 37, py + 104], INK, 3); pieza(g, rr(px - 8, py + 104, 90, 12, 2), "#efe5d3", 3); if ((f + i) % 3 === 1) pieza(g, poli([[px + 6, py + 116], [px + 34, py + 118], [px + 32, py + 168], [px + 8, py + 164]]), ["#d9485a", "#4f86c6", "#f2ede0"][(i + k) % 3], 3); } });
  // bajo comercial, persiana pintada y toldo
  pieza(g, rr(400, 1090, 300, 300, 3), "#5a5f6a", 5); for (let y = 1120; y < 1380; y += 30) linea(g, [404, y, 696, y], "rgba(20,10,30,0.4)", 3); linea(g, [440, 1300, 500, 1180, 540, 1290, 640, 1160], "#d9a441", 10);
  for (let i = 0; i < 6; i++) pieza(g, poli([[388 + i * 54, 1050], [442 + i * 54, 1050], [446 + i * 54, 1110], [384 + i * 54, 1110]]), i % 2 ? "#f2ede0" : "#c0392b", 4);
  puerta(g, 80, 1060, 190, "#6c4030");
  // acera, bordillo, calzada, farola y contenedor
  rect(g, -20, SUELO, 1120, 340, "#b9b2a8"); for (let i = -8; i <= 8; i++) linea(g, [540 + i * 120, SUELO, 540 + i * 180, 1730], "rgba(60,45,50,0.35)", 3); [1450, 1540, 1650].forEach((y) => linea(g, [-20, y, 1100, y], "rgba(60,45,50,0.3)", 3));
  pieza(g, rr(-20, 1730, 1120, 34, 2), "#dcd6ca", 4); rect(g, -20, 1764, 1120, 180, "#56545e"); for (let x = 30; x < 1080; x += 190) pieza(g, rr(x, 1840, 100, 16, 3), "#e8e4d8", 0);
  linea(g, [1000, 1470, 1000, 520, 940, 480], "#3a3a46", 18); pieza(g, poli([[900, 470], [960, 462], [950, 500], [912, 506]]), noche ? "#ffe9a8" : "#d9d6cc", 4);
  const c = poli([[-10, 1270], [190, 1270], [172, 1470], [8, 1470]]); arrojada(g, c, 14, 10); pieza(g, c, "#3f7a5a", 6); pieza(g, rr(-18, 1246, 218, 34, 8), "#35684c", 5); [34, 146].forEach((x) => pieza(g, ov(x, 1482, 18, 18), "#2a2630", 4));
  marca(g, 850, 860, 130, 84); // rótulo en la fachada
  if (noche) oscurecer(g);
}
function terraza(g, noche) {
  const cielo = g.createLinearGradient(0, 0, 0, 1000); cielo.addColorStop(0, noche ? "#121943" : "#8cc6ea"); cielo.addColorStop(1, noche ? "#3a3568" : "#f2e3c6"); rect(g, -20, -20, 1120, SUELO + 20, cielo);
  if (noche) { pieza(g, ov(880, 300, 44, 44), "#f4ecc4", 4); for (let i = 0; i < 26; i++) pieza(g, ov((i * 211) % 1080, 150 + (i * 97) % 520, 2.6, 2.6), "#fff", 0); }
  else { pieza(g, ov(880, 300, 54, 54), "#f8d46a", 4); [[190, 330, 92], [262, 306, 70], [700, 460, 74]].forEach(([x, y, r]) => pieza(g, ov(x, y, r, r * 0.45), "rgba(255,255,255,0.9)", 0)); }
  // azoteas de enfrente con ventanas, depósito y antenas
  [[-20, 800, 300, "#c98d6a"], [280, 880, 250, "#d9c39a"], [530, 760, 260, "#a9b0a4"], [790, 850, 310, "#c4a58a"]].forEach(([x, y, w, c], k) => { pieza(g, rr(x, y, w, SUELO - y, 3), noche ? "#3b3456" : c, 5); pieza(g, rr(x - 6, y - 14, w + 12, 26, 3), "#8a5a46", 4);
    for (let f = 0; y + 56 + f * 150 < 1150; f++) for (let i = 0; i * 92 + 40 < w - 60; i++) pieza(g, rr(x + 36 + i * 92, y + 52 + f * 150, 46, 68, 2), noche && (f + i + k) % 3 === 0 ? "#ffd873" : "#5a6f8c", 3.5); });
  pieza(g, rr(620, 670, 90, 90, 10), "#7d8fa3", 4); linea(g, [632, 760, 632, 790], INK, 5); linea(g, [698, 760, 698, 790], INK, 5);
  [[140, 800, 130], [930, 850, 150]].forEach(([x, y, h]) => { linea(g, [x, y, x, y - h], INK, 4); [0, 26, 52].forEach((d) => linea(g, [x - 34, y - h + d, x + 34, y - h + d - 8], INK, 3.5)); });
  // suelo de terrazo y barandilla
  damero(g, "#c9bca8", "#b6a892");
  for (let x = 6; x < 1080; x += 46) linea(g, [x, 1130, x, SUELO - 24], "#2b2f38", 9);
  pieza(g, rr(-20, 1112, 1120, 24, 8), "#3a3f4c", 4); pieza(g, rr(-20, SUELO - 30, 1120, 36, 4), "#d8d0be", 5);
  [[170, "#c96f4a", "#3f9d5a"], [505, "#b5483f", "#d8497a"], [770, "#c9a24a", "#3f9d5a"]].forEach(([x, m, f]) => { for (let i = 0; i < 7; i++) pieza(g, ov(x - 36 + i * 12, 1096 - ((i * 7) % 18), 15, 15), f, 3); pieza(g, rr(x - 46, 1104, 92, 54, 6), m, 4.5); });
  // toldo a rayas y tendedero
  for (let i = 0; i < 12; i++) { const x = -20 + i * 94; pieza(g, P((p) => { p.moveTo(x, -20); p.lineTo(x + 94, -20); p.lineTo(x + 94, 150); p.arc(x + 47, 150, 47, 0, Math.PI); p.closePath(); }), i % 2 ? "#f4efe0" : "#3e8e6a", 4); }
  linea(g, [30, 410, 330, 470, 640, 400], INK, 3);
  [[110, 432, "#c0504a", 74, 104], [230, 449, "#f2efe9", 96, 132], [360, 447, "#3982cf", 66, 92], [470, 428, "#e8c84a", 70, 80]].forEach(([x, y, c, w, h]) => { pieza(g, poli([[x, y], [x + w, y + 6], [x + w - 8, y + h], [x + 8, y + h - 8]]), c, 4); [x + 12, x + w - 16].forEach((a) => pieza(g, rr(a, y - 10, 8, 24, 2), "#8a5a36", 2)); });
  // pared de la derecha con la bolsa de la empresa
  const pa = rr(930, 380, 190, SUELO - 370, 3); arrojada(g, pa, -18, 14); pieza(g, pa, "#d8c6a3", 5);
  pieza(g, ov(1002, 640, 9, 9), "#555", 3); linea(g, [960, 712, 1002, 628, 1044, 712], "#8a7a5a", 7); pieza(g, rr(946, 706, 112, 126, 6), "#efe3c4", 4.5); marca(g, 1002, 766, 90, 62);
  planta(g); if (noche) oscurecer(g);
}
function bar(g, noche) {
  paredDe(g, "#8a4634"); azulejos(g, 930, "#2f6a5a", "rgba(10,30,25,0.4)", 88);
  damero(g, "#c8b79a", "#6e4a3c");
  // estantes con botellas
  [520, 700].forEach((y, f) => { for (let i = 0; i < 9; i++) { const x = 388 + i * 66, c = ["#2f7d5c", "#8b2e2e", "#c79a2b", "#4a6fa5"][(i + f) % 4], h = 96 + ((i * 3 + f) % 3) * 16; pieza(g, P((p) => { p.moveTo(x, y); p.lineTo(x, y - h * 0.6); p.quadraticCurveTo(x, y - h * 0.72, x + 12, y - h * 0.76); p.lineTo(x + 12, y - h); p.lineTo(x + 28, y - h); p.lineTo(x + 28, y - h * 0.76); p.quadraticCurveTo(x + 40, y - h * 0.72, x + 40, y - h * 0.6); p.lineTo(x + 40, y); p.closePath(); }), c, 4); pieza(g, rr(x + 6, y - h * 0.46, 28, 26, 3), "#f4efe2", 2.5); linea(g, [x + 8, y - h * 0.58, x + 8, y - 8], "rgba(255,255,255,0.45)", 4); }
    const b = rr(366, y, 640, 20, 4); arrojada(g, b, 8, 14); pieza(g, b, "#5a3020", 5); });
  // pizarra de la casa
  const pz = rr(60, 420, 250, 330, 8); arrojada(g, pz, 12, 12); pieza(g, pz, "#a9764a", 6); pieza(g, rr(80, 440, 210, 290, 4), "#26332f", 4);
  g.fillStyle = "#f4efe2"; g.font = "800 34px Montserrat, sans-serif"; g.textAlign = "center"; g.fillText("TAPAS", 185, 492); [540, 586, 632].forEach((y) => { linea(g, [104, y, 214, y - 3], "rgba(244,239,226,0.8)", 5); linea(g, [240, y - 2, 268, y - 3], "rgba(244,239,226,0.8)", 5); });
  marca(g, 185, 690, 120, 70);
  // lámparas
  [200, 560, 900].forEach((x) => { linea(g, [x, -20, x, 210], INK, 5); if (noche || x === 560) { const l = g.createRadialGradient(x, 300, 10, x, 300, 300); l.addColorStop(0, "rgba(255,210,120,0.3)"); l.addColorStop(1, "rgba(255,210,120,0)"); g.fillStyle = l; g.fillRect(x - 300, 210, 600, 600); } pieza(g, poli([[x - 66, 290], [x + 66, 290], [x + 30, 206], [x - 30, 206]]), "#e7b04a", 5); pieza(g, ov(x, 298, 20, 14), "#fff0c0", 3); });
  // barra al fondo, grifo y vasos
  const barra = rr(-20, 1120, 800, SUELO - 1120, 4); arrojada(g, barra, 14, 8); pieza(g, barra, "#6b3a22", 6); for (let x = 30; x < 740; x += 150) pieza(g, rr(x, 1160, 110, 196, 8), "rgba(255,220,180,0.1)", 3);
  pieza(g, rr(-30, 1090, 830, 44, 10), "#8a5a36", 6); linea(g, [0, 1100, 780, 1100], "rgba(255,230,200,0.5)", 4); linea(g, [-20, 1340, 770, 1340], "#d9b24a", 10);
  linea(g, [470, 1090, 470, 980, 520, 972, 522, 1010], "#b9bec6", 18); pieza(g, rr(452, 958, 36, 30, 6), "#2e2c36", 4);
  [[560, "#f4c24e"], [640, "#f4c24e"], [92, "#8c3f3f"]].forEach(([x, c]) => { pieza(g, poli([[x, 1010], [x + 46, 1010], [x + 40, 1092], [x + 6, 1092]]), c, 4); pieza(g, rr(x - 3, 1000, 52, 18, 9), "#fbf7ee", 3); });
  // taburetes a la derecha
  [850, 990].forEach((x) => { linea(g, [x - 34, 1470, x - 14, 1270], "#3a2a24", 13); linea(g, [x + 34, 1470, x + 14, 1270], "#3a2a24", 13); linea(g, [x - 26, 1400, x + 26, 1400], "#d9b24a", 7); pieza(g, ov(x, 1262, 58, 22), "#a9433a", 5); });
  if (noche) { g.fillStyle = "rgba(20,16,70,0.18)"; g.fillRect(-20, -20, 1120, 1960); }
}
function oscurecer(g) { g.fillStyle = "rgba(20,16,70,0.32)"; g.fillRect(-20, -20, 1120, 1960); }
/** Sala de ciberseguridad (02/01/2027): el estudio de un experto, con profundidad y luces. Sin marca de ninguna empresa. */
function cyber(g) {
  const degr = (x0, y0, x1, y1, ...c) => { const d = g.createLinearGradient(x0, y0, x1, y1); c.forEach((k, i) => d.addColorStop(i / (c.length - 1), k)); return d; };
  const halo = (x, y, r, c) => { const d = g.createRadialGradient(x, y, 0, x, y, r); d.addColorStop(0, `rgba(${c})`); d.addColorStop(1, `rgba(${c.slice(0, c.lastIndexOf(","))},0)`); g.fillStyle = d; g.fillRect(x - r, y - r, 2 * r, 2 * r); };
  const luz = (color, b, f) => { g.save(); g.shadowColor = color; g.shadowBlur = b; f(); g.restore(); };
  rect(g, -20, -20, 1120, SUELO + 20, degr(0, 0, 0, SUELO, "#14264a", "#2a5283", "#3d7796"));
  // paneles acústicos y listones de luz
  for (let x = 0; x < 1080; x += 180) pieza(g, rr(x + 8, 90, 164, 1010, 12), degr(x, 0, x + 180, 0, "rgba(255,255,255,0.05)", "rgba(0,0,0,0.14)"), 2);
  luz("#5fe0d2", 34, () => { linea(g, [20, 120, 20, 1060], "#8ffcf4", 7); });
  luz("#ff7ac8", 34, () => { linea(g, [1060, 120, 1060, 1060], "#ff9bd6", 7); });
  halo(40, 600, 420, "95,224,210,0.16"); halo(1040, 600, 420, "255,122,200,0.15");
  // ventana con la ciudad de noche
  const v = rr(70, 170, 300, 430, 10); arrojada(g, v, 12, 14); pieza(g, v, "#3a4664", 8);
  g.save(); const vi = rr(86, 186, 268, 398, 4); g.fillStyle = degr(0, 186, 0, 584, "#0a1240", "#5b3d78", "#d9787a"); g.fill(vi); g.clip(vi);
  for (let i = 0; i < 30; i++) pieza(g, ov(90 + (i * 97) % 260, 192 + (i * 41) % 170, 2, 2), "#fff", 0);
  pieza(g, ov(300, 250, 30, 30), "#fdf0c4", 0); halo(300, 250, 90, "253,240,196,0.35");
  [[86, 420, 60], [150, 360, 54], [208, 450, 62], [274, 390, 80]].forEach(([x, y, w], k) => { rect(g, x, y, w, 584 - y, "#141a38"); for (let f = y + 16; f < 570; f += 26) for (let c = x + 9; c < x + w - 10; c += 18) if ((c + f + k * 7) % 5 < 2) rect(g, c, f, 8, 11, "#ffd873"); });
  g.restore(); linea(g, [220, 186, 220, 584], "#3a4664", 9); linea(g, [86, 384, 354, 384], "#3a4664", 9); pieza(g, rr(56, 596, 328, 22, 8), "#55637f", 4);
  // pantalla grande con el mapa de amenazas y el escudo (a la derecha, para que la cabeza no lo tape)
  const pantalla = (x, y, w, h, dibujo) => {
    halo(x + w / 2, y + h / 2, w * 0.75, "95,224,210,0.13");
    const m = rr(x, y, w, h, 18); arrojada(g, m, 14, 16); pieza(g, m, "#10141f", 7);
    g.save(); const i = rr(x + 12, y + 12, w - 24, h - 24, 8); g.fillStyle = degr(x, y, x + w, y + h, "#0d2c46", "#071828"); g.fill(i); g.clip(i); dibujo(x + 12, y + 12, w - 24, h - 24);
    g.fillStyle = "rgba(255,255,255,0.06)"; g.fill(poli([[x, y], [x + w * 0.45, y], [x + w * 0.15, y + h], [x, y + h]])); g.restore();
  };
  pantalla(420, 200, 590, 420, (x, y, w, h) => {
    for (let i = 0; i < 260; i++) { const px = x + ((i * 97) % w), py = y + 30 + ((i * 53) % (h - 60)); if (Math.sin(px / 70) + Math.cos(py / 48) > 0.2) pieza(g, ov(px, py, 3, 3), "#2a86a0", 0); }
    const cx = x + w * 0.68, cy = y + h / 2;
    [[50, 70], [90, 330], [530, 60], [520, 350]].forEach(([a, b]) => { linea(g, [x + a, y + b, (x + a + cx) / 2, y + b - 40, cx, cy], "rgba(255,120,110,0.8)", 3); halo(x + a, y + b, 34, "255,107,94,0.6"); pieza(g, ov(x + a, y + b, 8, 8), "#ff8a7e", 2); });
    luz("#7ffff6", 44, () => pieza(g, P((p) => { p.moveTo(cx, cy - 112); p.quadraticCurveTo(cx + 56, cy - 78, cx + 98, cy - 80); p.bezierCurveTo(cx + 98, cy + 28, cx + 56, cy + 84, cx, cy + 118); p.bezierCurveTo(cx - 56, cy + 84, cx - 98, cy + 28, cx - 98, cy - 80); p.quadraticCurveTo(cx - 56, cy - 78, cx, cy - 112); p.closePath(); }), degr(cx - 90, cy - 100, cx + 90, cy + 110, "#37c3c4", "#146472"), 6));
    linea(g, [cx - 42, cy - 2, cx - 10, cy + 32, cx + 48, cy - 34], "#eaffff", 17);
  });
  // monitores laterales
  const codigo = (x, y, w) => { for (let i = 0; i < 10; i++) { const s0 = x + 18 + (i % 3) * 18; linea(g, [s0, y + 22 + i * 21, s0 + 44 + ((i * 37) % 90), y + 22 + i * 21], ["#5fe0d2", "#8fb8ff", "#f4c24e"][i % 3], 6); linea(g, [s0 + 62 + ((i * 37) % 90), y + 22 + i * 21, Math.min(x + w - 16, s0 + 110 + ((i * 67) % 90)), y + 22 + i * 21], "rgba(220,240,255,0.35)", 6); } };
  const grafica = (x, y, w, h) => { const ps = [0.25, 0.4, 0.32, 0.58, 0.5, 0.82, 0.92].flatMap((k, i) => [x + 14 + i * ((w - 28) / 6), y + h - 18 - k * (h - 46)]); g.fillStyle = "rgba(255,107,94,0.25)"; g.beginPath(); g.moveTo(x + 14, y + h - 14); for (let i = 0; i < ps.length; i += 2) g.lineTo(ps[i], ps[i + 1]); g.lineTo(x + w - 14, y + h - 14); g.fill(); linea(g, ps, "#ff6b5e", 7); };
  pantalla(40, 790, 300, 250, codigo); pantalla(740, 740, 300, 240, grafica);
  // estantería con libros, candado y planta
  const balda = (x, y, w) => { const b = rr(x, y, w, 20, 6); arrojada(g, b, 8, 14); pieza(g, b, "#8a5a3c", 5); };
  balda(60, 720, 300);
  [["#d9485a", 26, 82], ["#f4c24e", 22, 70], ["#4f86c6", 30, 90], ["#3fae8a", 22, 76], ["#f2ede0", 26, 66]].reduce((x, [c, w, h]) => { pieza(g, rr(x, 720 - h, w, h, 4), c, 4); linea(g, [x + 5, 720 - h + 14, x + w - 5, 720 - h + 14], "rgba(20,10,30,0.4)", 3); return x + w + 3; }, 76);
  linea(g, [262, 672, 262, 650, 294, 650, 294, 672], "#cfd6e2", 9); pieza(g, rr(250, 668, 56, 50, 10), "#f4c24e", 5); pieza(g, ov(278, 688, 7, 7), INK, 0); linea(g, [278, 690, 278, 704], INK, 5);
  balda(730, 680, 290);
  pieza(g, rr(752, 646, 56, 34, 6), "#c96f4a", 4); for (let i = 0; i < 7; i++) pieza(g, ov(756 + i * 9, 636 - ((i * 13) % 28), 13, 17), i % 2 ? "#3f9d5a" : "#58b96f", 3);
  pieza(g, rr(846, 628, 70, 52, 8), "#2f3a52", 4); [0, 1, 2].forEach((i) => pieza(g, ov(862 + i * 19, 666, 4, 4), "#5fe0d2", 0)); linea(g, [858, 628, 848, 600], "#cfd6e2", 5); linea(g, [904, 628, 914, 600], "#cfd6e2", 5);
  pieza(g, rr(942, 622, 40, 58, 8), "#eef2f8", 4); linea(g, [982, 636, 998, 642, 998, 660, 982, 666], "#eef2f8", 6);
  // suelo de madera en perspectiva con alfombra y reflejos
  rect(g, -20, SUELO, 1120, 560, degr(0, SUELO, 0, 1920, "#2a2036", "#17101f"));
  for (let i = -10; i <= 10; i++) linea(g, [540 + i * 90, SUELO, 540 + i * 210, 1930], "rgba(255,200,160,0.13)", 3);
  [1470, 1590, 1760].forEach((y) => linea(g, [-20, y, 1100, y], "rgba(255,200,160,0.09)", 3));
  pieza(g, ov(540, 1560, 420, 92), "#1c5560", 5); pieza(g, ov(540, 1560, 340, 70), "rgba(255,255,255,0.05)", 3);
  halo(120, 1470, 300, "95,224,210,0.2"); halo(960, 1470, 300, "255,122,200,0.18");
  pieza(g, rr(-20, SUELO - 16, 1120, 30, 4), "#3a4664", 5);
  // foco del techo y viñeta
  linea(g, [540, -20, 540, 60], INK, 7); pieza(g, poli([[490, 56], [590, 56], [624, 112], [456, 112]]), "#3a4664", 5); halo(540, 130, 260, "255,226,170,0.28"); halo(540, 900, 560, "255,226,170,0.2");
  const vin = g.createRadialGradient(540, 900, 520, 540, 900, 1250); vin.addColorStop(0, "rgba(5,6,24,0)"); vin.addColorStop(1, "rgba(5,6,24,0.3)"); g.fillStyle = vin; g.fillRect(-20, -20, 1120, 1960);
}
const PINTAR = { salon, cocina, dormitorio, bano, pasillo, portal, calle, terraza, bar, cyber };
function oscuridad(g, noche, pintar) {   // estancias con ventana: la noche baja la luz de toda la habitación
  pintar(g, noche); if (noche && [cocina, dormitorio, bano].includes(pintar)) oscurecer(g);
}

const cache = new Map();
export function dibujarDecoradoLinea(ctx, set, W, H, noche, ocultaMarca = false) {
  sinMarca = ocultaMarca;
  const sala = SALAS[set];
  if (!sala) return false;
  const k = `${sala}_${noche ? 1 : 0}_${ocultaMarca ? 1 : 0}`;
  let cv = cache.get(k);
  if (!cv) {
    cv = document.createElement("canvas"); cv.width = 1080 * ESCALA; cv.height = 1920 * ESCALA;
    const g = cv.getContext("2d"); g.scale(ESCALA, ESCALA); oscuridad(g, noche, PINTAR[sala]); cache.set(k, cv);
  }
  const e = Math.max(W / 1080, H / 1920), w = 1080 * e, h = 1920 * e;
  ctx.drawImage(cv, (W - w) / 2, (H - h) / 2, w, h);
  return true;
}
