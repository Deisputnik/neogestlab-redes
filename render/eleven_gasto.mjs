// Contador mensual de caracteres de ElevenLabs por tipo (episodios = Neo/Johnny, promos = Martin Osborne) y saldo real.
// Reparto (dueño, 29/11/2026): tope 30.000 caracteres/mes = episodios 23.000 + promos/datos 6.500 + reserva 500.
// Fichero: equipo/control/eleven_gasto.json {"mes":"AAAA-MM","episodios":N,"promos":N}; lo actualizan render.mjs y voz.mjs y lo commitea el workflow.
// CLI: node render/eleven_gasto.mjs puede <episodios|promos> [minimo]  -> JSON; código 0 si hay clave y quedan >= minimo caracteres (def. 300).
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';

export const TOPES = { episodios: 23000, promos: 6500 };
export const RESERVA = 500;
export const FICHERO = process.env.ELEVEN_GASTO_FILE || fileURLToPath(new URL('../equipo/control/eleven_gasto.json', import.meta.url));
const mesActual = () => new Date().toISOString().slice(0, 7);

export function tope(tipo) {
  const e = Number(process.env[`ELEVEN_TOPE_${tipo.toUpperCase()}`] || (tipo === 'promos' ? process.env.ELEVEN_TOPE : '') || 0);
  return e > 0 ? e : TOPES[tipo];
}
export function leer() {
  let d = {};
  try { d = JSON.parse(fs.readFileSync(FICHERO, 'utf8')); } catch { /* sin fichero: mes vacío */ }
  return d.mes === mesActual() ? { mes: d.mes, episodios: d.episodios || 0, promos: d.promos || 0 } : { mes: mesActual(), episodios: 0, promos: 0 };
}
export function sumar(tipo, n) {
  const d = leer(); d[tipo] += n;
  fs.mkdirSync(FICHERO.replace(/[^/]*$/, ''), { recursive: true });
  fs.writeFileSync(FICHERO, JSON.stringify(d, null, 1) + '\n');
  return d;
}
// Saldo real del plan (null si la clave no tiene permiso user_read o falla la red).
export async function saldo(clave) {
  if (!clave) return null;
  try {
    const r = await fetch('https://api.elevenlabs.io/v1/user/subscription', { headers: { 'xi-api-key': clave } });
    const s = await r.json();
    if (s?.character_limit) return { usados: s.character_count, limite: s.character_limit };
  } catch { /* sin saldo conocido */ }
  return null;
}
// Caracteres disponibles ahora para un tipo: mínimo entre lo que queda del tope del tipo y (límite real − reserva − usados).
export async function disponible(tipo, clave) {
  const gastado = leer()[tipo], t = tope(tipo), s = await saldo(clave);
  const porTipo = t - gastado, real = s ? s.limite - RESERVA - s.usados : Infinity;
  return { disponible: Math.max(0, Math.min(porTipo, real)), tipo, gastado, tope: t, saldo: s };
}

if (process.argv[1] === fileURLToPath(import.meta.url) && process.argv[2] === 'puede') {
  const clave = process.env.ELEVENLABS_API_KEY || '', min = Number(process.argv[4] || 300);
  const d = clave ? await disponible(process.argv[3] || 'episodios', clave) : { disponible: 0, motivo: 'sin ELEVENLABS_API_KEY' };
  console.log(JSON.stringify(d)); process.exit(d.disponible >= min ? 0 : 1);
}
