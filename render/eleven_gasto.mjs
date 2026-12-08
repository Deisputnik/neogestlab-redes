// Presupuesto de ElevenLabs por CICLO DE FACTURACIÓN (no por mes natural) y saldo real.
// CAMBIO DE PLAN (04/12/2026, noche): el dueño sube a 121.000 créditos al mes desde la renovación del 14/12/2026 («pasamos todo a Eleven durante un mes»).
// Hasta entonces sigue el ciclo del 14/11 de 39.756 créditos (17.458 gastados a las 19:00 del 04/12), que se gastan ENTEROS antes del 14. El total y la partida son
// POR CICLO (equipo/control/eleven_ciclo.json -> ciclos). La fuente de verdad es la API (suscripción); sin API y sin partida del ciclo el saldo es DESCONOCIDO y no se
// gasta nada. Freno duro: nunca se pasa del saldo del plan (character_limit − character_count); jamás créditos adicionales de pago por uso ni compra de saldo:
// al llegar a 0 las piezas ESPERAN y el dueño renueva por su cuenta.
// Orden del dueño (04/12/2026, noche): «Créditos utilizados 17.458 / 39.756. Se renueva el 14 de diciembre. Vamos a gastarlos hasta el día 14, no tiene que
// quedar un solo crédito». Regla que NO cambia: nunca se compra saldo ni se sube de plan.
// Fuente de verdad del saldo: la API de ElevenLabs (GET /v1/user/subscription: character_count / character_limit / next_character_count_reset_unix) cuando la
// clave tiene permiso user_read. Respaldo (sin API): equipo/control/eleven_ciclo.json (dia_renovacion, total_plan, partida = lo gastado en la cuenta a una fecha)
// + lo que cuenta el repo desde entonces en equipo/control/eleven_gasto.json {"ciclo":"AAAA-MM-DD","episodios":N,"promos":N,"respaldo":N,"audicion":N}.
// Sin reserva al final del ciclo y sin topes fijos por tipo. Prioridad: 1 episodios (Neo, Johnny) · 2 promos y demos (Martin) · 3 respaldo de personajes y audiciones.
// La prioridad se hace con reservas que se encogen hasta cero al acercarse la renovación: las promos solo gastan lo que sobra tras reservar lo que Neo
// necesitará hasta el día de renovación, y el respaldo lo que sobra tras reservar Neo y promos. Nunca se pasa del saldo real del ciclo.
// CLI: node render/eleven_gasto.mjs puede <episodios|promos|respaldo|audicion> [minimo]  -> JSON; código 0 si hay clave y quedan >= minimo caracteres (def. 300).
//      node render/eleven_gasto.mjs estado   -> JSON con ciclo, saldo (API o estimado) y días que faltan.
//      node render/eleven_gasto.mjs sumar <tipo> <n>   -> apunta n caracteres gastados fuera de los scripts de render (audición).
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';

export const TIPOS = ['episodios', 'promos', 'respaldo', 'audicion', 'banco'];
const RAIZ = (f) => fileURLToPath(new URL('../equipo/control/' + f, import.meta.url));
export const FICHERO = process.env.ELEVEN_GASTO_FILE || RAIZ('eleven_gasto.json');
export const FICHERO_CICLO = process.env.ELEVEN_CICLO_FILE || RAIZ('eleven_ciclo.json');
const POR_DEFECTO = { dia_renovacion: 14, total_plan: 39756, reparto: { episodios_por_dia: 900, promos_por_dia: 300 }, partida: null };
const DIA = 86400000;

// Configuración del ciclo en el que cae `ahora`: valores globales + lo que diga ciclos["AAAA-MM-DD"] (total_plan, partida, reparto).
export function config(ahora = new Date()) {
  let c = {};
  try { c = JSON.parse(fs.readFileSync(FICHERO_CICLO, 'utf8')); } catch { /* sin fichero: valores por defecto */ }
  const dia = c.dia_renovacion || POR_DEFECTO.dia_renovacion, e = (c.ciclos || {})[inicioCiclo(ahora, dia)] || {};
  return { ...POR_DEFECTO, ...c, ...e, dia_renovacion: dia, reparto: { ...POR_DEFECTO.reparto, ...(c.reparto || {}), ...(e.reparto || {}) }, partida: e.partida ?? (c.ciclos ? null : c.partida ?? null) };
}
// Inicio (AAAA-MM-DD, UTC) del ciclo en el que cae `ahora`: el último día de renovación ya pasado.
export function inicioCiclo(ahora = new Date(), dia = 14) {
  let a = ahora.getUTCFullYear(), m = ahora.getUTCMonth();
  if (ahora.getUTCDate() < dia) { m -= 1; if (m < 0) { m = 11; a -= 1; } }
  return new Date(Date.UTC(a, m, dia)).toISOString().slice(0, 10);
}
export function finCiclo(inicio) { const d = new Date(inicio + 'T00:00:00Z'); return new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth() + 1, d.getUTCDate())); }
export function diasRestantes(ahora = new Date(), reinicioMs = null) {
  const fin = reinicioMs || finCiclo(inicioCiclo(ahora)).getTime();
  return Math.max(0, (fin - ahora.getTime()) / DIA);
}
// Reserva (caracteres) que un tipo debe dejar a los de mayor prioridad hasta la renovación.
export function reserva(tipo, dias, rep = POR_DEFECTO.reparto) {
  const neo = rep.episodios_por_dia * dias, promos = rep.promos_por_dia * dias;
  if (tipo === 'promos') return Math.round(neo);
  if (tipo === 'respaldo' || tipo === 'audicion') return Math.round(neo + promos);
  if (tipo === 'banco') return Math.round(neo + promos + (Number(rep.reserva_otros_proyectos) || 0));   // 09/12/2026: banco de voz = lo último; deja la parrilla y la reserva para otros proyectos (p. ej. vídeo del Secretario)
  return 0;
}
export function tope(tipo) {   // tope manual opcional (ELEVEN_TOPE_<TIPO>), p. ej. para pruebas; sin él no hay tope fijo
  const e = Number(process.env[`ELEVEN_TOPE_${tipo.toUpperCase()}`] || 0);
  return e > 0 ? e : null;
}
export function leer(ahora = new Date()) {
  const ciclo = inicioCiclo(ahora);
  let d = {};
  try { d = JSON.parse(fs.readFileSync(FICHERO, 'utf8')); } catch { /* sin fichero: ciclo vacío */ }
  const base = { ciclo, episodios: 0, promos: 0, respaldo: 0, audicion: 0, banco: 0 };
  return d.ciclo === ciclo ? { ...base, ...Object.fromEntries(TIPOS.map((t) => [t, d[t] || 0])) } : base;
}
export function sumar(tipo, n) {
  if (!TIPOS.includes(tipo)) throw new Error('tipo de gasto desconocido: ' + tipo);
  const d = leer(); d[tipo] += n;
  fs.mkdirSync(FICHERO.replace(/[^/]*$/, ''), { recursive: true });
  fs.writeFileSync(FICHERO, JSON.stringify(d, null, 1) + '\n');
  return d;
}
// Gasto estimado en la cuenta SIN API: lo gastado a la fecha de partida (si es de este ciclo) + lo contado por el repo desde entonces.
// null = desconocido (sin partida de este ciclo no se puede estimar y NO se gasta).
export function estimado(ahora = new Date()) {
  const c = config(ahora), g = leer(ahora), p = c.partida;
  if (!p || p.ciclo !== g.ciclo) return null;
  return (Number(p.gastado_en_cuenta) || 0) + TIPOS.reduce((n, t) => n + g[t], 0);
}
// Saldo real del plan (null si la clave no tiene permiso user_read o falla la red). `ultimoError` dice por qué.
export let ultimoError = null;
export async function saldo(clave) {
  ultimoError = null;
  if (!clave) { ultimoError = 'sin clave'; return null; }
  try {
    const r = await fetch('https://api.elevenlabs.io/v1/user/subscription', { headers: { 'xi-api-key': clave } });
    const s = await r.json();
    if (s?.character_limit) return { usados: s.character_count, limite: s.character_limit, reinicio_ms: s.next_character_count_reset_unix ? s.next_character_count_reset_unix * 1000 : null };
    ultimoError = `HTTP ${r.status} ${JSON.stringify(s).slice(0, 160)}`;
  } catch (e) { ultimoError = String(e).slice(0, 160); }
  return null;
}
// Caracteres disponibles ahora para un tipo: saldo real del ciclo (o estimado) menos la reserva de los tipos de mayor prioridad (se encoge a 0 al llegar la renovación).
export async function disponible(tipo, clave, ahora = new Date()) {
  const gastado = leer(ahora)[tipo], s = await saldo(clave), c = config(ahora);
  const est = s ? null : estimado(ahora), usados = s ? s.usados : est, limite = s ? s.limite : c.total_plan;
  if (usados === null) return { disponible: 0, tipo, gastado, tope: limite, restante: 0, reserva: 0, dias_restantes: null, ciclo: leer(ahora).ciclo, fuente: 'desconocido', saldo: null };
  const dias = diasRestantes(ahora, s?.reinicio_ms), restante = Math.max(0, limite - usados), res = Math.min(reserva(tipo, dias, c.reparto), Math.round(restante * (tipo === 'promos' ? (c.fraccion_max_reserva_neo ?? 0.6) : 1)));   // 08/12/2026: con cuentas de plazo largo (darbishf, ~1 mes) la reserva diaria de Neo superaba todo el saldo y las promos no salían nunca; Neo nunca se queda con más del 60 % del saldo frente a las promos
  let disp = Math.max(0, restante - res);
  if (tipo === 'banco' && dias > (c.banco_dias_max ?? 3)) disp = 0;   // 09/12/2026: el banco solo gasta lo que de verdad se perdería: en los últimos días antes de la renovación/caducidad
  const t = tope(tipo); if (t) disp = Math.min(disp, Math.max(0, t - gastado));
  return { disponible: disp, tipo, gastado, tope: limite, restante, reserva: res, dias_restantes: Math.round(dias * 100) / 100, ciclo: leer(ahora).ciclo, fuente: s ? 'api' : 'estimado', saldo: s ? { usados: s.usados, limite: s.limite } : null };
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const clave = process.env.ELEVENLABS_API_KEY || '', [, , cmd, a, b] = process.argv;
  if (cmd === 'puede') {
    const min = Number(b || 300);
    const d = clave ? await disponible(a || 'episodios', clave) : { disponible: 0, motivo: 'sin ELEVENLABS_API_KEY' };
    console.log(JSON.stringify(d)); process.exit(d.disponible >= min ? 0 : 1);
  } else if (cmd === 'estado') {
    const d = await disponible('episodios', clave);
    console.log(JSON.stringify({ ...d, config: config(), gastado_repo: leer(), error_api: ultimoError }, null, 1));
  } else if (cmd === 'sumar') {
    console.log(JSON.stringify(sumar(a, Number(b))));
  }
}
