// Renderiza en GitHub Actions los episodios de El Jambo de cola/ que traen eps.json y aún no tienen vídeo (sin video_externo).
// Receta: herramientas/estudio/gen_episodios.py (eps.json -> spec) + render/estudio/scripts/render.mjs (Chrome sin pantalla + Mediabunny,
// con máster -14 LUFS) + subida del mp4 a la release «render» + post.json -> video_externo (el ciclo lo descarga, remasteriza y publica).
// Uso: node render/orquestar_episodios.mjs [carpeta de cola/]    (sin argumento: todas las pendientes, hasta MAX_PIEZAS)
// Entorno: ELEVENLABS_API_KEY (voz de Neo, Johnny), MAX_PIEZAS (por pasada, 4), TIEMPO_MAX_MIN (no se empieza otra pieza pasado este tiempo, 28),
//   CASA_VECTORIAL (opcional), GITHUB_REPOSITORY, GH_TOKEN, CHROME_PATH. Presupuesto de Neo: prioridad 1 sobre el saldo del ciclo de ElevenLabs (render/eleven_gasto.mjs,
//   ciclo equipo/control/eleven_ciclo.json, contador eleven_gasto.json) y nunca por encima del saldo real.
// REGLA DEL DUEÑO (29/11/2026): las voces NO cambian de motor. Neo = ElevenLabs Johnny; Rosa, Felipe, Sindy, Jambo y Conchaquetón = voces Gemini
// (cola/<id>/voces/<NNN>_voces.json + los <NNN>_<i>.mp3 de voces_para_cola.py). edge-tts NO es respaldo: si falta cuota de ElevenLabs o de Gemini,
// el episodio ESPERA (post.json -> _espera_voz + _espera_voz_desde), no cuenta como intento fallido y la pasada sigue con el siguiente.
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync, execFileSync as ex } from 'node:child_process';
import { disponible } from './eleven_gasto.mjs';

const REPO = process.env.GITHUB_REPOSITORY || 'Deisputnik/neogestlab-redes';
const MAX = +(process.env.MAX_PIEZAS || 4);
const TIEMPO_MAX = +(process.env.TIEMPO_MAX_MIN || 28) * 60e3;
const MAX_INTENTOS = 3;
const KEY = process.env.ELEVENLABS_API_KEY || '';
// NEO_PREGENERADO=1 (job `render` en paralelo de render_episodios.yml, 29/11/2026): las frases de Neo ya las pagó el job `voces`; aquí NO se paga ni se toca
// el contador (render.mjs en modo ELEVEN_SOLO_CACHE) y no se mira el presupuesto (ya se comprobó al pre-generar).
const PREGEN = process.env.NEO_PREGENERADO === '1';
// 04/12/2026 (reparto de ElevenLabs como voz principal): «eleven» = todo el reparto con ElevenLabs (herramientas/reparto_eleven.py). Lo fija voces_para_cola.py en
// post.json (`_reparto_voz`); en el job de render en paralelo llega por REPARTO_VOZ (artefacto «listos»/<id>/reparto.txt), porque post.json de main aún no lo trae.
let REPARTO = 'gemini';
const RAIZ = process.cwd();
const solo = process.argv[2];
const t0 = Date.now();
const leer = (p) => JSON.parse(fs.readFileSync(p, 'utf8'));
const guardar = (p, d) => fs.writeFileSync(p, JSON.stringify(d, null, 2) + '\n');

// Orden por hora de salida (`cuando`): los que salen antes, primero. Los que esperan voz siguen siendo pendientes (se reevalúan cada pasada).
const pendientes = fs.readdirSync('cola').filter((n) => {
  if (solo && n !== solo) return false;
  if (!fs.existsSync(`cola/${n}/eps.json`) || !fs.existsSync(`cola/${n}/post.json`)) return false;
  const p = leer(`cola/${n}/post.json`);
  return !p.video_externo && (solo || (p._intentos_render || 0) < MAX_INTENTOS);
}).sort((a, b) => String(leer(`cola/${a}/post.json`).cuando || '9').localeCompare(String(leer(`cola/${b}/post.json`).cuando || '9')) || a.localeCompare(b));
console.log('episodios pendientes de render:', pendientes.join(', ') || 'ninguno');
if (!pendientes.length) process.exit(0);

try { ex('gh', ['release', 'view', 'render', '-R', REPO], { stdio: 'ignore' }); }
catch { try { ex('gh', ['release', 'create', 'render', '-R', REPO, '-t', 'render', '-n', 'Vídeos renderizados en Actions (se borran al publicar)']); } catch { /* otro job la creó a la vez */ } }

// Ejecuta un comando y devuelve {code, out}; la salida también va al log.
function correr(cmd, args, env = {}) {
  const r = spawnSync(cmd, args, { encoding: 'utf8', env: { ...process.env, ...env }, maxBuffer: 1 << 28 });
  process.stdout.write((r.stdout || '').slice(-4000)); process.stderr.write((r.stderr || '').slice(-4000));
  return { code: r.status ?? 1, out: `${r.stdout || ''}\n${r.stderr || ''}` };
}
const dur = (f) => parseFloat(ex('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString());
const tieneAudio = (f) => ex('ffprobe', ['-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=codec_type', '-of', 'csv=p=0', f]).toString().includes('audio');

// Genera el spec y renderiza <spec> -> <mp4>. Devuelve {ok, vozNeo, motivo}. «final» = ElevenLabs para Neo.
function renderizar(id, w, specNombre, mp4, usarEleven, prefab) {
  const n = id.slice(0, 3);
  const env = { NEO_VOZ: 'elevenlabs', ELEVEN_TIPO: 'episodios', ...(REPARTO === 'eleven' ? { REPARTO_VOZ: 'eleven' } : {}), ...(PREGEN ? { ELEVEN_SOLO_CACHE: '1' } : {}), ...(prefab ? { VOCES_PREFAB: prefab } : {}) };
  const out = `${w}/out`;
  if (!fs.existsSync(`${out}/${specNombre}.json`)) {
    fs.rmSync(out, { recursive: true, force: true }); fs.mkdirSync(out, { recursive: true });
    if (fs.existsSync(`cola/${id}/voces`)) for (const f of fs.readdirSync(`cola/${id}/voces`)) fs.copyFileSync(`cola/${id}/voces/${f}`, `${out}/${f}`);
    if (fs.existsSync(`cola/${id}/telefono`)) for (const f of fs.readdirSync(`cola/${id}/telefono`)) fs.copyFileSync(`cola/${id}/telefono/${f}`, `${out}/${f}`);   // 30/12/2026: voz del otro lado del teléfono
    const g = correr('python3', ['herramientas/estudio/gen_episodios.py', `cola/${id}/eps.json`, out], env);
    if (g.code) return { ok: false, motivo: 'gen_episodios.py falló: ' + g.out.trim().split('\n').slice(-3).join(' | ').slice(0, 300) };
  }
  const args = ['render/estudio/scripts/render.mjs', `${out}/${specNombre}.json`, mp4];
  if (usarEleven) args.push('--final');
  const r = correr('node', args, { ...(PREGEN ? { ELEVEN_SOLO_CACHE: '1' } : {}), ELEVEN_CACHE: process.env.ELEVEN_CACHE || '/tmp/neogest-render/eleven-cache' });
  if (r.code === 3 || r.code === 4 || r.code === 6) return { ok: false, eleven: true, motivo: /ELEVEN_MOTIVO=(.*)/.exec(r.out)?.[1]?.trim() || (r.code === 3 ? 'presupuesto de ElevenLabs agotado' : r.code === 6 ? 'sin ELEVENLABS_API_KEY' : 'ElevenLabs devolvió error') };
  if (r.code || !fs.existsSync(mp4)) return { ok: false, motivo: `render.mjs salió con código ${r.code}: ` + r.out.trim().split('\n').slice(-3).join(' | ').slice(0, 300) };
  return { ok: true };
}

// borra las voces Gemini guardadas del episodio en la release «voces» (caché de voces_para_cola.py)
const limpiarVoces = (id) => { try { for (const a of JSON.parse(ex('gh', ['release', 'view', 'voces', '-R', REPO, '--json', 'assets']).toString()).assets) if (a.name.startsWith(`voces_${id}_`)) ex('gh', ['release', 'delete-asset', 'voces', a.name, '-y', '-R', REPO], { stdio: 'ignore' }); } catch { /* sin release de voces: nada que limpiar */ } };
const esperaVoz = (id, motivo) => {   // marca la espera sin tocar _intentos_render; solo reescribe post.json si cambia el motivo (evita commits en bucle)
  const pj = `cola/${id}/post.json`, p = leer(pj);
  if (p._espera_voz === motivo || (/^gemini/.test(p._espera_voz || '') && /^gemini/.test(motivo))) return;   // se conserva el motivo concreto que dejó voces_para_cola.py
  p._espera_voz = motivo.slice(0, 300); p._espera_voz_desde = new Date().toISOString(); guardar(pj, p);
  console.log(`ESPERA voz ${id}: ${motivo}`);
};
let hechos = 0, fallos = 0, esperas = 0, sinNeo = '';   // sinNeo: motivo global (clave/saldo) una vez detectado, para no arrancar Chrome en balde
for (const id of pendientes) {
  if (hechos + fallos >= MAX) break;
  if (Date.now() - t0 > TIEMPO_MAX) { console.log('Tiempo de pasada agotado: el resto queda para la siguiente.'); break; }
  const pj = `cola/${id}/post.json`; const post = leer(pj);
  const n = id.slice(0, 3);
  const w = `/tmp/e_${id}`; fs.rmSync(w, { recursive: true, force: true }); fs.mkdirSync(w, { recursive: true });
  const mp4 = `${w}/${id}.mp4`;
  try {
    // 1) Neo (ElevenLabs Johnny): clave, tope del mes y saldo real
    if (!sinNeo) {
      if (!KEY) sinNeo = 'sin ELEVENLABS_API_KEY';
      else if (!PREGEN) { const d = await disponible('episodios', KEY); if (d.disponible < 150) sinNeo = `presupuesto de ElevenLabs agotado (episodios: quedan ${d.restante} de ${d.tope} en el ciclo del ${d.ciclo}, fuente ${d.fuente})`; }
    }
    if (sinNeo) { esperaVoz(id, `neo sin cuota de ElevenLabs: ${sinNeo}`); esperas++; continue; }
    REPARTO = process.env.REPARTO_VOZ === 'eleven' || (!process.env.REPARTO_VOZ && post._reparto_voz === 'eleven' && !fs.existsSync(`cola/${id}/voces/${n}_voces.json`)) ? 'eleven' : 'gemini';
    // 2) voces del reparto (Gemini): sin ellas el episodio espera, nunca edge-tts. Con el reparto de ElevenLabs no hay voces de Gemini: todo va por la caché/pago de ElevenLabs.
    if (REPARTO === 'gemini' && !fs.existsSync(`cola/${id}/voces/${n}_voces.json`)) { esperaVoz(id, 'gemini sin voces del reparto (sin cuota o sin clave; se reintenta en la siguiente pasada)'); esperas++; continue; }
    // las voces deben cubrir TODAS las réplicas que no son de Neo (si no, gen_episodios.py caería a edge-tts): si faltan, se borran y se regeneran
    const vj = REPARTO === 'eleven' ? {} : leer(`cola/${id}/voces/${n}_voces.json`);
    const eps0 = leer(`cola/${id}/eps.json`); const ep0 = Array.isArray(eps0) ? eps0[0] : eps0;
    // invitados (herramientas/invitados.py): con su voz en invitado.json no necesitan entrada aquí; sin ella, la frase la dice otro y sí la necesita
    let inv = {}; try { inv = leer(`cola/${id}/voces/invitado.json`).replicas || {}; } catch { /* sin invitados */ }
    // 30/12/2026: la frase de la novia no la dice otro: sin su voz el capítulo espera
    if ((ep0.escenas || []).some((e, i) => e.h === 'novia' && e.v && !inv[`${n}_${i}`])) { esperaVoz(id, 'gemini sin la voz de la novia (se reintenta en la siguiente pasada)'); esperas++; continue; }
    const faltan = REPARTO === 'eleven' ? [] : (ep0.escenas || []).map((e, i) => [e, i]).filter(([e, i]) => e.h && e.h !== 'neo' && e.v && !inv[`${n}_${i}`] && !vj[`${n}_${i}`]).map(([, i]) => i);
    if (faltan.length) { fs.rmSync(`cola/${id}/voces`, { recursive: true, force: true }); limpiarVoces(id); esperaVoz(id, `voces Gemini incompletas (faltan las réplicas ${faltan.join(',')}); se regeneran`); esperas++; continue; }
    const prefabF = REPARTO === 'eleven' ? '' : `${w}/out/${n}_voces.json`;
    const r = renderizar(id, w, n, mp4, true, prefabF);
    if (!r.ok && r.eleven) { sinNeo = r.motivo; esperaVoz(id, `neo sin cuota de ElevenLabs: ${r.motivo}`); esperas++; continue; }
    if (!r.ok) throw new Error(r.motivo);
    if (!tieneAudio(mp4)) throw new Error('el mp4 no tiene pista de audio');
    const d = dur(mp4);
    // versión corta para TikTok (biblia §11.4): si falla no tumba el episodio
    let corto = '';
    if (fs.existsSync(`${w}/out/${n}_corto.json`)) {
      const mc = `${w}/${id}_corto.mp4`;
      const rc = renderizar(id, w, `${n}_corto`, mc, true, prefabF);
      if (rc.ok && tieneAudio(mc)) { ex('gh', ['release', 'upload', 'render', mc, '--clobber', '-R', REPO]); corto = `https://github.com/${REPO}/releases/download/render/${id}_corto.mp4`; }
      else console.log('AVISO versión corta no generada:', rc.motivo || 'sin audio');
    }
    ex('gh', ['release', 'upload', 'render', mp4, '--clobber', '-R', REPO]);
    const p = leer(pj);
    p.video_externo = `https://github.com/${REPO}/releases/download/render/${id}.mp4`;
    p.renderizado = false; p.motor = 'estudio-actions';
    p._duracion_s = Math.round(d * 10) / 10;
    if (corto) p.tiktok = { ...(p.tiktok || {}), video_corto: corto };
    // A/B de retención: la variante que de verdad lleva este vídeo (la escribe render.mjs); un re-render fuera de la prueba la borra
    let ab = {}; try { ab = leer(`${mp4}.qc.json`); } catch { /* sin qc: fuera de la prueba */ }
    if (ab.ab_pausa) { p.ab_pausa = ab.ab_pausa; p.ab_hueco_s = ab.ab_hueco_s; } else { delete p.ab_pausa; delete p.ab_hueco_s; }
    p.motor_voz = REPARTO === 'eleven' ? 'voz_eleven' : 'voz_disenada'; p.voz_neo = 'elevenlabs';
    if (REPARTO === 'eleven') { p._reparto_voz = 'eleven'; delete p._voz_nota; }
    delete p._voz_nota; delete p._espera_voz; delete p._espera_voz_desde; delete p._espera_voz_pasadas; delete p._espera_voz_primera;
    delete p._error_render; delete p._intentos_render;
    guardar(pj, p);
    limpiarVoces(id);
    for (const f of ['calidad.json', 'control_audio.json']) fs.rmSync(`cola/${id}/${f}`, { force: true });   // son del vídeo anterior
    console.log(`OK ${id} · ${d.toFixed(1)} s`); hechos++;
  } catch (e) {
    fallos++; const p = leer(pj);
    p._intentos_render = (p._intentos_render || 0) + 1;
    p._error_render = String(e.message || e).slice(0, 300);
    guardar(pj, p);
    console.error('FALLO', id, p._error_render);
  } finally { fs.rmSync(w, { recursive: true, force: true }); }
}
console.log(JSON.stringify({ hechos, fallos, esperas }));
process.exit(0);
