// node --test render/estudio/test  (lógica pura: sin Chrome ni Rhubarb)
import test from "node:test";
import assert from "node:assert/strict";
import { normalizaCues, visemaEn, formaBoca, formaDeApertura, parpadeo, hash01, brazo, poseDe, rodilla, extremidad, FORMAS, VISEMAS, risaSilenciada, geometriaPiernas, POSES } from "../src/studio/animacion.js";
import { rutaAudio } from "../scripts/visemas.mjs";

const rh = { mouthCues: [{ start: 0, end: 0.2, value: "X" }, { start: 0.2, end: 0.5, value: "D" }, { start: 0.5, end: 0.7, value: "A" }, { start: 0.7, end: 1.0, value: "Z" }] };

test("normalizaCues: formato Rhubarb, letras raras a X, orden y descarte de basura", () => {
  const c = normalizaCues(rh);
  assert.deepEqual(c[1], [0.2, 0.5, "D"]);
  assert.equal(c[3][2], "X");
  assert.deepEqual(normalizaCues(null), []);
  assert.deepEqual(normalizaCues({ mouthCues: [{ start: "a", end: 1, value: "A" }, { start: 2, end: 1, value: "A" }] }), []);
  assert.deepEqual(normalizaCues([[1, 2, "b"], [0, 1, "A"]]).map((x) => x[2]), ["A", "B"]);
});
test("visemaEn: búsqueda por tiempo, fuera de audio = X", () => {
  const c = normalizaCues(rh);
  assert.equal(visemaEn(c, 0.3), "D");
  assert.equal(visemaEn(c, 0.5), "A");
  assert.equal(visemaEn(c, -1), "X");
  assert.equal(visemaEn(c, 5), "X");
  assert.equal(visemaEn([], 0.3), "X");
});
test("formaBoca: mezcla con el visema anterior durante la rampa y llega a la forma final", () => {
  const c = normalizaCues(rh);
  const mid = formaBoca(c, 0.225, 0.05); // 50 % entre X (open 0) y D (open 1)
  assert.ok(Math.abs(mid.open - 0.5) < 1e-9);
  assert.equal(formaBoca(c, 0.4).open, FORMAS.D.open);
  assert.equal(formaBoca(c, 0.55).press, 1); // A = labios apretados
});
test("las 9 formas están definidas y A cierra, D abre más que C", () => {
  for (const v of VISEMAS) assert.ok(FORMAS[v], v);
  assert.equal(FORMAS.A.open, 0);
  assert.ok(FORMAS.D.open > FORMAS.C.open && FORMAS.C.open > FORMAS.B.open);
  assert.ok(FORMAS.F.wide < FORMAS.C.wide); // fruncida más estrecha
});
test("formaDeApertura (fallback) reproduce la boca anterior", () => {
  assert.equal(formaDeApertura(0).open, 0);
  assert.ok(Math.abs(formaDeApertura(1).wide * 8.5 - 9) < 1e-9);
  assert.equal(formaDeApertura(5).open, 1);
});
test("parpadeo: determinista, 0..1, parpadea y no es constante", () => {
  let n = 0, maxv = 0;
  for (let t = 0; t < 60; t += 1 / 30) { const a = parpadeo(t, 3); assert.equal(a, parpadeo(t, 3)); assert.ok(a >= 0 && a <= 1); if (a > 0.9) maxv = 1; if (a > 0 && parpadeo(t - 1 / 30, 3) === 0) n++; }
  assert.ok(n >= 12 && n <= 40, `parpadeos en 60 s: ${n}`);
  assert.equal(maxv, 1);
  assert.notEqual(parpadeo(1.234, 1) + parpadeo(7.77, 1) + parpadeo(20.1, 1), parpadeo(1.234, 2) + parpadeo(7.77, 2) + parpadeo(20.1, 2) + 99);
  const sig = (seed) => Array.from({ length: 300 }, (_, i) => parpadeo(i / 10, seed) > 0 ? 1 : 0).join("");
  assert.notEqual(sig(1), sig(2)); // cada personaje parpadea a su aire
});
test("hash01 en [0,1) y estable", () => { for (let i = 0; i < 100; i++) { const v = hash01(i, 7); assert.ok(v >= 0 && v < 1); assert.equal(v, hash01(i, 7)); } });
test("brazo: sin hablar queda en reposo; hablando se mueve y nunca baja del reposo", () => {
  const p = poseDe("neutral");
  const quieto = brazo(p, 1, 3.3, 0, 1);
  assert.equal(quieto.a, p.rest["1"].a); assert.equal(quieto.f, p.rest["1"].f);
  let movido = false;
  for (let t = 0; t < 5; t += 0.05) { const b = brazo(p, 1, t, 1, 0.8); assert.ok(b.a >= p.rest["1"].a - 1e-9 && b.f >= p.rest["1"].f - 1e-9); if (b.a > p.rest["1"].a + 0.1) movido = true; }
  assert.ok(movido);
  assert.equal(poseDe("no-existe"), poseDe("neutral"));
});
test("poses de emoción distintas: enfadado con puños a la cintura, cansado caído, sorprendido con manos arriba", () => {
  const mano = (e, s) => { const r = poseDe(e).rest[String(s)]; return extremidad(s, r.a, r.f, 15, 14); };
  assert.ok(poseDe("cansado").drop > poseDe("neutral").drop);
  assert.ok(mano("sorprendido", 1).hy < mano("neutral", 1).hy); // la mano sube
  assert.ok(mano("enfadado", 1).hy < mano("neutral", 1).hy - 5); // la mano sube hacia la cintura, no cuelga
  assert.ok(Math.abs(mano("enfadado", 1).hx) < Math.abs(mano("enfadado", 1).ex)); // vuelve hacia el cuerpo
});
test("rodilla (IK): pie y cadera respetados, longitudes de hueso conservadas, rodilla hacia fuera", () => {
  const a = 10, k = rodilla(0, -17, 2, -3, a, a, -1);
  assert.ok(Math.abs(Math.hypot(k.kx - 0, k.ky + 17) - a) < 1e-9);
  assert.ok(Math.abs(Math.hypot(k.kx - 2, k.ky + 3) - a) < 1e-9);
  assert.ok(k.kx > 1); // pierna derecha (x>0) con dir -1: rodilla hacia fuera (x>0)
  const lejos = rodilla(0, -40, 0, 0, 10, 10, 1); // fuera de alcance: se estira sin NaN
  assert.ok(Number.isFinite(lejos.kx) && Number.isFinite(lejos.ky));
});
test("rutaAudio: URL local → carpeta de assets; inexistente → null", () => {
  assert.equal(rutaAudio(null, "/x"), null);
  assert.equal(rutaAudio("http://localhost:5173/_render/assets/no-existe.mp3", "/tmp"), null);
});
test("risaSilenciada: sin campo risa suena todo; con campo solo las marcadas true", () => {
  const a = { risa: true }, b = { risa: false }, c = {};
  assert.equal(risaSilenciada({ scenes: [c, c] }, c), false); // episodios antiguos: como antes
  assert.equal(risaSilenciada({ scenes: [a, b, c] }, a), false);
  assert.equal(risaSilenciada({ scenes: [a, b, c] }, b), true);
  assert.equal(risaSilenciada({ scenes: [a, b, c] }, c), true);
});

test("piernas: caderas juntas, pies algo más abiertos, rodillas entre cadera y pie (nada de arco en O ni paréntesis), simétricas", () => {
  for (const human of [true, false]) for (const hipY of [-36, -33, -28, -20]) {
    const [l, r] = geometriaPiernas({ human, hipY });
    assert.equal(l.hx, -r.hx); assert.equal(l.kx, -r.kx); assert.equal(l.fx, -r.fx); // simetría
    const sepC = r.hx - l.hx, sepP = r.fx - l.fx;
    assert.ok(sepC > 8 && sepC < 15, `caderas ${sepC}`);
    assert.ok(sepP >= sepC && sepP <= sepC * 1.5, `pies ${sepP} vs caderas ${sepC}`); // apertura ligera
    for (const g of [l, r]) {
      assert.ok(Math.abs(g.kx) >= Math.abs(g.hx) && Math.abs(g.kx) <= Math.abs(g.fx) + 1.2, `rodilla ${g.kx}`); // sin abrirse más que el pie
      const ang = Math.atan2(Math.abs(g.fx - g.hx), g.hy * -1 + g.fy) * 180 / Math.PI;
      assert.ok(ang < 8, `pierna inclinada ${ang}°`); // casi vertical
      assert.ok(g.shoeRot * g.s > 0 && Math.abs(g.shoeRot) < 0.3); // zapatos hacia fuera
    }
  }
});
test("las posturas de emoción no tocan las piernas: la caída de cadera es pequeña", () => {
  for (const p of Object.values(POSES)) assert.ok(p.drop >= -0.05 && p.drop <= 0.1);
});

// ---- 04/12/2026: risas de público con tomas distintas y reacciones exageradas ----
import { planRisa, TOMAS_RISA, INTENSIDAD_RISA, reaccion, REACCION_NULA } from "../src/studio/animacion.js";

test("planRisa: entra 150-300 ms tras la última palabra y es determinista", () => {
  for (let i = 0; i < 40; i++) {
    const a = planRisa({ semilla: "567#" + i, tipo: "remate", finVoz: 10, durBuf: 3.97 });
    assert.ok(a.at >= 10.15 - 1e-9 && a.at <= 10.3 + 1e-9, `entrada ${a.at}`);
    assert.deepEqual(a, planRisa({ semilla: "567#" + i, tipo: "remate", finVoz: 10, durBuf: 3.97 }));
    assert.equal(a.env[0][1], 0); assert.equal(a.env.at(-1)[1], 0);            // empieza y acaba en silencio (cola fundida)
    for (let k = 1; k < a.env.length; k++) assert.ok(a.env[k][0] >= a.env[k - 1][0]);
  }
});

test("planRisa: nunca la misma toma dos veces seguidas y hay variedad", () => {
  let prev = -1; const vistas = new Set();
  for (let i = 0; i < 60; i++) { const p = planRisa({ semilla: "ep#" + i, finVoz: i * 5, durBuf: 3.97, prev }); assert.notEqual(p.toma, prev); prev = p.toma; vistas.add(p.toma); }
  assert.ok(vistas.size >= 4);
  assert.ok(TOMAS_RISA.every(([f, v]) => f * 3.97 >= 0.2 && f * 3.97 <= 1.3 && v >= 0.88 && v <= 1.12));
});

test("planRisa: remate > giro > golpe en volumen y duración, y siempre por debajo de la voz", () => {
  const m = (tipo) => { let g = 0, d = 0; for (let i = 0; i < 30; i++) { const p = planRisa({ semilla: "x" + i, tipo, finVoz: 3, durBuf: 3.97 }); g += p.g; d += p.fin - p.at; } return [g / 30, d / 30]; };
  const [gr, dr] = m("remate"), [gg, dg] = m("giro"), [go, dgo] = m("golpe"), [gx] = m("gag");
  assert.ok(gr > gg && gg > go && dr > dg && dg > dgo);
  assert.ok(Math.abs(gx - go) < 0.03);                                          // tipo desconocido (gag) = golpe
  assert.ok(Object.values(INTENSIDAD_RISA).every((x) => x.g * 1.1 < 0.7));
});

test("planRisa: la voz siguiente manda (ducking) y la risa no sigue más de 0,45 s bajo ella", () => {
  const p = planRisa({ semilla: "d", tipo: "remate", finVoz: 10, sigVoz: 10.9, durBuf: 3.97 });
  const nivelEn = (t) => { for (let k = 1; k < p.env.length; k++) { const [t0, n0] = p.env[k - 1], [t1, n1] = p.env[k]; if (t >= t0 && t <= t1) return t1 === t0 ? n1 : n0 + (n1 - n0) * (t - t0) / (t1 - t0); } return 0; };
  assert.ok(nivelEn(10.9) <= 0.16);
  assert.ok(p.fin <= 10.9 + 0.45 + 1e-9);
  assert.ok(nivelEn(10.5) > 0.9);                                              // antes de la voz, a pleno nivel
});

test("reaccion: sin campos del guion no cambia nada; grito, susto, sudor y mirada a cámara", () => {
  assert.deepEqual(reaccion({ lt: 1, habla: true }), { ...REACCION_NULA });
  const g = reaccion({ emo: "grita", habla: true, hayHablante: true, lt: 0.25 + 0.105, t: 1 });
  assert.ok(g.sy < 0.95 && g.sx > 1.03 && g.ira > 0);                          // squash de anticipación
  const g2 = reaccion({ emo: "grita", habla: true, hayHablante: true, lt: 0.25 + 0.315, t: 1 });
  assert.ok(g2.sy > 1.03);                                                     // y estirón
  assert.equal(reaccion({ emo: "grita", habla: true, lt: 3, t: 1 }).sy, 1);    // breve: luego vuelve a su sitio
  const o = reaccion({ emo: "grita", habla: false, hayHablante: true, lt: 0.6, t: 1 });
  assert.ok(o.susto > 0 && o.dy < 0 && o.ira === 0);                           // quien escucha da un respingo
  assert.ok(reaccion({ emo: "susurra", habla: true, lt: 1.5 }).gota > 0);
  const c = reaccion({ emo: "chulea", risa: true, habla: true, hayHablante: true, lt: 4, tRisa: 3.5 });
  assert.equal(c.cam, 1);
  assert.equal(reaccion({ emo: "chulea", risa: true, habla: true, lt: 3, tRisa: 3.5 }).cam, 0);
});
