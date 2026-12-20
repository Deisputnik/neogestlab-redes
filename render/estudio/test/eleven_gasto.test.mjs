// node --test render/estudio/test  · contador de ElevenLabs por ciclo de facturación (render/eleven_gasto.mjs). Sin red: fetch simulado.
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "eleven-"));
process.env.ELEVEN_GASTO_FILE = path.join(tmp, "gasto.json");
process.env.ELEVEN_CICLO_FILE = path.join(tmp, "ciclo.json");
const G = await import("../../eleven_gasto.mjs");
const ciclo = (o) => fs.writeFileSync(process.env.ELEVEN_CICLO_FILE, JSON.stringify(o));
const d = (s) => new Date(s);
const REAL = { dia_renovacion: 14, total_plan: 39756, partida: { ciclo: "2026-11-14", gastado_en_cuenta: 17458 }, reparto: { episodios_por_dia: 900, promos_por_dia: 300 } };

test("inicioCiclo: del 14 al 14, también al cruzar de año", () => {
  assert.equal(G.inicioCiclo(d("2026-12-04T19:00:00Z"), 14), "2026-11-14");
  assert.equal(G.inicioCiclo(d("2026-12-14T00:00:00Z"), 14), "2026-12-14");
  assert.equal(G.inicioCiclo(d("2026-12-13T23:59:00Z"), 14), "2026-11-14");
  assert.equal(G.inicioCiclo(d("2027-01-05T10:00:00Z"), 14), "2026-12-14");
  assert.equal(G.inicioCiclo(d("2026-12-20T10:00:00Z"), 14), "2026-12-14");
});

test("finCiclo y diasRestantes", () => {
  assert.equal(G.finCiclo("2026-12-14").toISOString().slice(0, 10), "2027-01-14");
  assert.equal(G.finCiclo("2026-11-14").toISOString().slice(0, 10), "2026-12-14");
  assert.equal(Math.round(G.diasRestantes(d("2026-12-04T00:00:00Z"))), 10);
  assert.equal(G.diasRestantes(d("2026-12-14T00:00:00Z")) > 30, true);
  assert.equal(G.diasRestantes(d("2026-12-13T00:00:00Z"), d("2026-12-13T00:00:00Z").getTime()), 0);
});

test("reserva: prioridad 1 episodios sin reserva, 2 promos reservan a Neo, 3 respaldo reserva Neo y promos; se encoge a 0", () => {
  const rep = { episodios_por_dia: 900, promos_por_dia: 300 };
  assert.equal(G.reserva("episodios", 9, rep), 0);
  assert.equal(G.reserva("promos", 9, rep), 8100);
  assert.equal(G.reserva("respaldo", 9, rep), 10800);
  assert.equal(G.reserva("audicion", 9, rep), 10800);
  assert.equal(G.reserva("respaldo", 0, rep), 0);
});

test("leer: contador vacío si cambia de ciclo; sumar acumula por tipo; tipo desconocido falla", () => {
  ciclo(REAL);
  fs.writeFileSync(process.env.ELEVEN_GASTO_FILE, JSON.stringify({ mes: "2026-12", episodios: 2048, promos: 1618 }));
  assert.deepEqual(G.leer(d("2026-12-05T10:00:00Z")), { ciclo: "2026-11-14", episodios: 0, promos: 0, respaldo: 0, audicion: 0, banco: 0 });   // formato antiguo (mes natural): no cuenta
  fs.writeFileSync(process.env.ELEVEN_GASTO_FILE, JSON.stringify({ ciclo: G.inicioCiclo(), episodios: 100 }));
  G.sumar("episodios", 40); G.sumar("audicion", 7);
  const l = G.leer();
  assert.equal(l.episodios, 140); assert.equal(l.audicion, 7); assert.equal(l.promos, 0);
  assert.equal(JSON.parse(fs.readFileSync(process.env.ELEVEN_GASTO_FILE, "utf8")).ciclo, G.inicioCiclo());
  assert.throws(() => G.sumar("otro", 5));
});

test("estimado: partida de este ciclo + lo contado por el repo; la partida de otro ciclo no vale", () => {
  const hoy = new Date(), c = G.inicioCiclo(hoy);
  ciclo({ ...REAL, partida: { ciclo: c, gastado_en_cuenta: 17458 } });   // 19/12/2026: la partida sigue al ciclo actual (antes fijaba 2026-11-14 y el test caducó al renovarse el ciclo)
  fs.writeFileSync(process.env.ELEVEN_GASTO_FILE, JSON.stringify({ ciclo: c, episodios: 100, promos: 50, audicion: 1000 }));
  assert.equal(G.estimado(hoy), 17458 + 1150);
  ciclo({ ...REAL, partida: { ciclo: "1999-01-14", gastado_en_cuenta: 99999 } });
  assert.equal(G.estimado(hoy), null);
  ciclo({ ...REAL, partida: null });
  assert.equal(G.estimado(hoy), null);   // plan nuevo sin partida: saldo desconocido
});

const POR_CICLO = { dia_renovacion: 14, reparto: { episodios_por_dia: 900, promos_por_dia: 300 }, ciclos: {
  "2026-11-14": { total_plan: 39756, partida: { ciclo: "2026-11-14", gastado_en_cuenta: 17458 } },
  "2026-12-14": { total_plan: 121000, partida: null, reparto: { episodios_por_dia: 4200 } } } };

test("config por ciclo: 39.756 con partida hasta el 14/12 y 121.000 sin partida desde entonces", () => {
  ciclo(POR_CICLO);
  const a = G.config(d("2026-12-05T10:00:00Z")), n = G.config(d("2026-12-14T10:00:00Z"));
  assert.equal(a.total_plan, 39756); assert.equal(a.partida.gastado_en_cuenta, 17458); assert.equal(a.reparto.episodios_por_dia, 900);
  assert.equal(n.total_plan, 121000); assert.equal(n.partida, null); assert.equal(n.reparto.episodios_por_dia, 4200); assert.equal(n.reparto.promos_por_dia, 300);
});

test("sin API: el ciclo actual se estima con su partida y el ciclo nuevo (sin partida) es desconocido y no se gasta", async () => {
  ciclo(POR_CICLO);
  fs.writeFileSync(process.env.ELEVEN_GASTO_FILE, JSON.stringify({ ciclo: "2026-11-14", episodios: 0 }));
  const antes = globalThis.fetch;
  globalThis.fetch = async () => { throw new Error("sin red"); };
  try {
    const a = await G.disponible("episodios", "clave", d("2026-12-05T10:00:00Z"));
    assert.equal(a.fuente, "estimado"); assert.equal(a.disponible, 22298);
    const n = await G.disponible("episodios", "clave", d("2026-12-15T10:00:00Z"));
    assert.equal(n.disponible, 0); assert.equal(n.fuente, "desconocido");
  } finally { globalThis.fetch = antes; }
});

test("plan de 121.000: manda el saldo de la API y nunca se pasa del plan (sin créditos de pago por uso)", async () => {
  ciclo(POR_CICLO);
  const antes = globalThis.fetch;
  globalThis.fetch = async () => ({ status: 200, json: async () => ({ character_count: 120500, character_limit: 121000, allowed_to_extend_character_limit: true, next_character_count_reset_unix: Math.floor(Date.parse("2027-01-04T00:00:00Z") / 1000) }) });
  try {
    const x = await G.disponible("episodios", "clave", d("2026-12-20T00:00:00Z"));
    assert.equal(x.fuente, "api"); assert.equal(x.disponible, 500);   // el freno es el saldo del plan; allowed_to_extend_character_limit se ignora
  } finally { globalThis.fetch = antes; }
});

test("disponible sin API (estimado): saldo del ciclo menos reserva, sin reserva final de 500", async () => {
  ciclo(REAL);
  fs.writeFileSync(process.env.ELEVEN_GASTO_FILE, JSON.stringify({ ciclo: "2026-11-14", episodios: 0 }));
  const antes = globalThis.fetch;
  globalThis.fetch = async () => { throw new Error("sin red"); };
  try {
    const ahora = d("2026-12-04T18:00:00Z");   // 19:00 de Madrid: dentro del ciclo del 14/11
    const ep = await G.disponible("episodios", "clave", ahora);
    assert.equal(ep.fuente, "estimado");
    assert.equal(ep.restante, 39756 - 17458);
    assert.equal(ep.disponible, 22298);
    const pr = await G.disponible("promos", "clave", ahora);
    assert.equal(pr.disponible, 22298 - Math.round(900 * G.diasRestantes(ahora)));
    const rs = await G.disponible("respaldo", "clave", ahora);
    assert.ok(rs.disponible < pr.disponible && rs.disponible > 0);
    // última hora del ciclo: todo el saldo es gastable por cualquier tipo
    const fin = d("2026-12-13T23:59:59Z");
    assert.equal((await G.disponible("respaldo", "clave", fin)).disponible > 22298 - 5, true);
  } finally { globalThis.fetch = antes; }
});

test("disponible con API: manda el saldo real, se pasa al ciclo de la API y nunca se supera", async () => {
  ciclo(REAL);
  fs.writeFileSync(process.env.ELEVEN_GASTO_FILE, JSON.stringify({ ciclo: "2026-11-14" }));
  const antes = globalThis.fetch;
  const reinicio = Math.floor(d("2026-12-14T00:00:00Z").getTime() / 1000);
  globalThis.fetch = async () => ({ status: 200, json: async () => ({ character_count: 39000, character_limit: 39756, next_character_count_reset_unix: reinicio }) });
  try {
    const x = await G.disponible("episodios", "clave", d("2026-12-13T12:00:00Z"));
    assert.equal(x.fuente, "api");
    assert.equal(x.restante, 756);
    assert.equal(x.disponible, 756);
    assert.deepEqual(x.saldo, { usados: 39000, limite: 39756 });
    globalThis.fetch = async () => ({ status: 200, json: async () => ({ character_count: 39756, character_limit: 39756 }) });
    assert.equal((await G.disponible("promos", "clave", d("2026-12-13T12:00:00Z"))).disponible, 0);
    process.env.ELEVEN_TOPE_PROMOS = "100";
    globalThis.fetch = async () => ({ status: 200, json: async () => ({ character_count: 0, character_limit: 39756, next_character_count_reset_unix: reinicio }) });
    assert.equal((await G.disponible("promos", "clave", d("2026-12-13T23:00:00Z"))).disponible, 100);   // el tope manual opcional sigue funcionando
  } finally { globalThis.fetch = antes; delete process.env.ELEVEN_TOPE_PROMOS; }
});

test("saldo: sin permiso user_read devuelve null y explica el motivo", async () => {
  const antes = globalThis.fetch;
  globalThis.fetch = async () => ({ status: 401, json: async () => ({ detail: { status: "missing_permissions" } }) });
  try {
    assert.equal(await G.saldo("clave"), null);
    assert.match(G.ultimoError, /401/);
    assert.equal(await G.saldo(""), null);
  } finally { globalThis.fetch = antes; }
});

test("banco: reserva = parrilla + otros proyectos y solo gasta en los últimos días", () => {
  const rep = { episodios_por_dia: 1400, promos_por_dia: 300, reserva_otros_proyectos: 3000 };
  assert.equal(G.reserva("banco", 2, rep), (1400 + 300) * 2 + 3000);
  assert.equal(G.reserva("banco", 0, rep), 3000);
});
