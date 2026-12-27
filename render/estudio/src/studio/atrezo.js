// Atrezo de capítulo (scene.atrezo = {tipo, abre}; sale del campo «atrezo» del guion vía eps.json y gen_episodios.py).
// Se pinta en coordenadas de pantalla, POR DELANTE de los personajes y solo en la franja de sus piernas (0,59-0,87 del alto):
// nunca llega a las caras ni a la caja de subtítulos. Sin el campo no se pinta nada. Coordenadas pensadas para 1080×1920.
const LINEA = "#2b2430", PIEL = "#d9a178", PIEL_S = "#bd8660", PELO = "#3a2a20";
const clamp = (v) => Math.max(0, Math.min(1, v));

function trazo(ctx, relleno, grosor = 7) {
  if (relleno) { ctx.fillStyle = relleno; ctx.fill(); }
  ctx.lineWidth = grosor; ctx.strokeStyle = LINEA; ctx.stroke();
}
function ovalo(ctx, x, y, rx, ry, relleno, grosor, giro = 0) {
  ctx.beginPath(); ctx.ellipse(x, y, rx, ry, giro, 0, Math.PI * 2); trazo(ctx, relleno, grosor);
}
function pelos(ctx, puntos, largo = 17) {
  ctx.strokeStyle = PELO; ctx.lineWidth = 3.5;
  puntos.forEach(([x, y, a]) => { ctx.beginPath(); ctx.moveTo(x, y); ctx.quadraticCurveTo(x + Math.cos(a) * largo * 0.6 + 4, y + Math.sin(a) * largo * 0.6, x + Math.cos(a) * largo, y + Math.sin(a) * largo); ctx.stroke(); });
}

function cabeza(ctx, t) {
  const r = Math.sin(t * 2.4);
  ctx.save();
  ctx.translate(288, 1226 + r * 4); ctx.rotate(-0.22);
  ovalo(ctx, -104, 6, 22, 30, PIEL);                                   // oreja
  ovalo(ctx, 0, 0, 108, 112, PIEL);
  ctx.beginPath();                                                      // pelo revuelto
  ctx.moveTo(-108, -12);
  [[-132, -70], [-84, -74], [-92, -132], [-38, -112], [-10, -156], [20, -112], [70, -140], [66, -94], [118, -90], [102, -34]].forEach((p) => ctx.lineTo(...p));
  ctx.quadraticCurveTo(20, -100, -108, -12); ctx.closePath(); trazo(ctx, PELO);
  ctx.beginPath(); ctx.moveTo(-88, 28); ctx.quadraticCurveTo(0, 140, 92, 26); ctx.quadraticCurveTo(0, 70, -88, 28); ctx.fillStyle = "rgba(70,50,40,.3)"; ctx.fill(); // barba de tres días
  ctx.lineCap = "round"; ctx.strokeStyle = LINEA; ctx.lineWidth = 8;
  [-40, 40].forEach((x) => { ctx.beginPath(); ctx.arc(x, -30, 24, 0.15 * Math.PI, 0.85 * Math.PI); ctx.stroke(); });   // ojos cerrados
  ctx.beginPath(); ctx.moveTo(-68, -56); ctx.lineTo(-20, -52); ctx.moveTo(20, -52); ctx.lineTo(68, -56); ctx.stroke();
  ovalo(ctx, 4, 4, 30, 24, PIEL_S, 6);                                 // nariz
  ovalo(ctx, 2, 55, 25, 17 + r * 7, "#5b2430", 6);                     // boca abierta roncando
  ctx.beginPath(); ctx.moveTo(24, 60); ctx.quadraticCurveTo(40, 82, 30, 94); ctx.quadraticCurveTo(18, 88, 20, 66); ctx.fillStyle = "#aee3f5"; ctx.fill(); // baba
  ctx.restore();
  const b = 24 + 14 * (0.5 + 0.5 * r);                                  // pompa del moco
  ctx.beginPath(); ctx.arc(320 + b * 0.8, 1232 + r * 4, b, 0, Math.PI * 2); ctx.fillStyle = "rgba(190,232,250,.75)"; ctx.fill(); ctx.lineWidth = 4; ctx.strokeStyle = "#5d93ab"; ctx.stroke();
  ctx.beginPath(); ctx.arc(320 + b * 0.55, 1232 + r * 4 - b * 0.35, b * 0.22, 0, Math.PI * 2); ctx.fillStyle = "#fff"; ctx.fill();
}

function barriga(ctx, t) {
  const h = 92 + Math.sin(t * 2.4) * 10;
  ctx.beginPath(); ctx.moveTo(392, 1390); ctx.bezierCurveTo(425, 1350 - h * 1.35, 690, 1350 - h * 1.5, 760, 1390); ctx.closePath(); trazo(ctx, "#f1ede2");   // camiseta de tirantes
  ctx.save(); ctx.clip();
  ctx.strokeStyle = "#d8d2c2"; ctx.lineWidth = 5;
  for (let x = 380; x < 760; x += 34) { ctx.beginPath(); ctx.moveTo(x, 1200); ctx.lineTo(x, 1400); ctx.stroke(); }
  ctx.restore();
}

function pie(ctx, t) {
  ctx.save();
  ctx.translate(800, 1350); ctx.rotate(Math.sin(t * 1.7) * 0.025);
  ctx.lineJoin = "round";
  ctx.beginPath(); ctx.moveTo(-70, 40); ctx.quadraticCurveTo(0, -60, 62, -128); ctx.lineTo(138, -92); ctx.quadraticCurveTo(100, -10, 56, 50); ctx.closePath(); trazo(ctx, PIEL);   // pierna
  pelos(ctx, [[-44, 8, -2.4], [-22, -24, -2.5], [2, -52, -2.6], [28, -84, -2.7], [46, -106, -2.9], [118, -60, -0.3], [100, -28, 0], [80, 0, 0.2], [20, -30, -1.8], [45, -55, -1.5], [8, 0, -2], [60, -24, -1.2]], 24);
  // planta del pie, de cara a cámara
  ctx.beginPath(); ctx.moveTo(62, -118); ctx.bezierCurveTo(30, -190, 58, -268, 122, -266); ctx.bezierCurveTo(196, -262, 210, -190, 170, -140); ctx.bezierCurveTo(150, -112, 146, -92, 136, -86); ctx.quadraticCurveTo(100, -80, 62, -118); ctx.closePath(); trazo(ctx, PIEL);
  ovalo(ctx, 118, -132, 34, 26, "#cf8f6c", 0.01); ovalo(ctx, 122, -214, 48, 30, "#cf8f6c", 0.01);
  [[64, -268, 33], [112, -286, 23], [148, -278, 21], [178, -258, 19], [197, -230, 17]].forEach(([x, y, rr]) => ovalo(ctx, x, y, rr * 0.9, rr, PIEL, 6));
  pelos(ctx, [[50, -298, -1.9], [62, -301, -1.6], [74, -298, -1.2], [112, -308, -1.6], [150, -298, -1.3], [42, -200, 3.2], [44, -170, 3.0], [202, -190, 0.1]], 22);
  ctx.restore();
}

function banera(ctx) {
  ctx.lineJoin = "round";
  [[170, 1], [910, -1]].forEach(([x, d]) => {                           // patas
    ctx.beginPath(); ctx.moveTo(x - 38 * d, 1570); ctx.quadraticCurveTo(x - 60 * d, 1640, x - 34 * d, 1662); ctx.lineTo(x + 12 * d, 1662); ctx.quadraticCurveTo(x + 4 * d, 1620, x + 52 * d, 1590); ctx.closePath(); trazo(ctx, "#d9ac4a");
  });
  ctx.beginPath(); ctx.moveTo(70, 1366); ctx.lineTo(1010, 1366); ctx.bezierCurveTo(1005, 1530, 950, 1618, 830, 1622); ctx.lineTo(250, 1622); ctx.bezierCurveTo(130, 1618, 75, 1530, 70, 1366); ctx.closePath(); trazo(ctx, "#f7f5ef", 9);
  ctx.beginPath(); ctx.moveTo(108, 1420); ctx.bezierCurveTo(130, 1540, 190, 1590, 280, 1592); ctx.lineTo(800, 1592); ctx.bezierCurveTo(900, 1588, 950, 1530, 968, 1440); ctx.bezierCurveTo(890, 1545, 800, 1560, 700, 1560); ctx.lineTo(330, 1560); ctx.bezierCurveTo(220, 1556, 140, 1500, 108, 1420); ctx.fillStyle = "#d8dde3"; ctx.fill();   // sombra plana
  ctx.beginPath(); ctx.roundRect(40, 1340, 1000, 52, 26); trazo(ctx, "#ffffff", 9);   // borde
}

function mano(ctx) {   // un brazo colgando por fuera del borde
  ctx.lineCap = "round";
  const brazo = () => { ctx.beginPath(); ctx.moveTo(420, 1352); ctx.quadraticCurveTo(505, 1360, 500, 1455); };
  brazo(); ctx.strokeStyle = LINEA; ctx.lineWidth = 66; ctx.stroke();
  brazo(); ctx.strokeStyle = PIEL; ctx.lineWidth = 52; ctx.stroke();
  [[470, 1484, 0.35], [492, 1496, 0.1], [515, 1494, -0.1], [536, 1480, -0.4]].forEach(([x, y, a]) => ovalo(ctx, x, y, 13, 30, PIEL, 5, a));
  ovalo(ctx, 501, 1462, 38, 30, PIEL, 0.01);
  pelos(ctx, [[462, 1338, -1.9], [488, 1350, -1.2], [515, 1378, -0.5], [526, 1405, -0.2], [524, 1428, 0.1]], 20);
}

// Cortina: `a` = 0 cerrada (tapa al durmiente, el pie asoma) … 1 recogida a la izquierda.
function cortina(ctx, a, t) {
  const x0 = 34, ancho = 746 - (746 - 112) * a, y0 = 1122, y1 = 1470;
  const n = 6, paso = ancho / n, onda = (1 - a) * 5 + (a > 0 && a < 1 ? 16 : 0);
  ctx.lineJoin = "round";
  ctx.beginPath(); ctx.moveTo(x0, y0);
  for (let i = 0; i < n; i++) ctx.quadraticCurveTo(x0 + paso * (i + 0.5), y0 + 24, x0 + paso * (i + 1), y0);
  ctx.lineTo(x0 + ancho + (a > 0 && a < 1 ? 46 : 0), y1);
  for (let i = n - 1; i >= 0; i--) ctx.quadraticCurveTo(x0 + paso * (i + 0.5), y1 + 30 + Math.sin(t * 9 + i) * onda, x0 + paso * i, y1);
  ctx.closePath(); trazo(ctx, "#ef7f6d");
  ctx.save(); ctx.clip();
  for (let i = 0; i < n; i++) { ctx.fillStyle = "rgba(120,30,40,.22)"; ctx.fillRect(x0 + paso * i + paso * 0.62, y0, paso * 0.38, 400); }
  ctx.fillStyle = "#fbe3b8";                                             // patitos/lunares
  for (let i = 0; i < n; i++) for (let j = 0; j < 4; j++) { ctx.beginPath(); ctx.arc(x0 + paso * (i + 0.3), 1180 + j * 84 + (i % 2) * 40, Math.min(14, paso * 0.18), 0, Math.PI * 2); ctx.fill(); }
  ctx.restore();
  for (let i = 0; i <= n; i++) ovalo(ctx, x0 + paso * i, y0 - 6, 9, 15, "#dfe5ea", 4);
}
function barra(ctx, x1) {
  ctx.lineCap = "round";
  [["#2b2430", 24], ["#cfd6dd", 13]].forEach(([c, w]) => { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(14, 1102); ctx.lineTo(x1, 1102); ctx.stroke(); });
  ovalo(ctx, x1, 1102, 15, 15, "#cfd6dd", 5);
}

function zzz(ctx, t) {
  ctx.textAlign = "center"; ctx.lineJoin = "round";
  for (let i = 0; i < 3; i++) {
    const p = (t * 0.55 + i / 3 + 0.3) % 1;
    ctx.save();
    ctx.globalAlpha = clamp(Math.min(p / 0.12, (1 - p) / 0.2));
    ctx.translate(405 + p * 110 + Math.sin(p * 7) * 16, 1160 - p * 180); ctx.rotate(0.15);
    ctx.font = `900 ${Math.round(56 + p * 56)}px Montserrat, sans-serif`;
    ctx.lineWidth = 14; ctx.strokeStyle = LINEA; ctx.strokeText("Z", 0, 0); ctx.fillStyle = "#ffffff"; ctx.fillText("Z", 0, 0);
    ctx.restore();
  }
}

function tioBanera(ctx, at, lt, t) {
  const q = at.abre ? clamp((lt - 0.3) / 0.28) : 1;
  const a = 1 - (1 - q) ** 3;                                            // tirón: arranca fuerte y frena
  ovalo(ctx, 540, 1658, 500, 26, "rgba(0,0,0,.28)", 0.01);
  if (at.abre) barra(ctx, 800);
  else { barra(ctx, 190); cortina(ctx, 1, 0); }
  if (at.abre && a > 0.85) cortina(ctx, a, t);                           // ya recogida: queda detrás de la cabeza
  barriga(ctx, t); cabeza(ctx, t);
  if (at.abre && a <= 0.85) cortina(ctx, a, t);
  banera(ctx); mano(ctx); pie(ctx, t);
  if (at.abre && q > 0 && lt < 0.85) {                                   // rayas de movimiento del tirón
    ctx.strokeStyle = "#ffffff"; ctx.lineWidth = 11; ctx.lineCap = "round"; ctx.globalAlpha = clamp((0.85 - lt) / 0.25);
    const x = 34 + 746 - 634 * a + 70;
    [[1170, 150], [1240, 230], [1310, 170]].forEach(([y, l]) => { ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + l, y); ctx.stroke(); });
    ctx.globalAlpha = 1;
  }
  zzz(ctx, t);
}

const ATREZOS = { tio_banera: tioBanera };

export function drawAtrezo(ctx, scene, lt, W, H, t) {
  const at = scene.atrezo, pintar = at && ATREZOS[at.tipo];
  if (!pintar || H <= W) return;
  ctx.save();
  ctx.scale(W / 1080, H / 1920);
  pintar(ctx, at, lt, t);
  ctx.restore();
}
