// Renderiza en GitHub Actions los episodios de El Jambo de cola/ que traen eps.json y aún no tienen vídeo (sin video_externo).
// Receta: herramientas/estudio/gen_episodios.py (eps.json -> spec) + render/estudio/scripts/render.mjs (Chrome sin pantalla + Mediabunny,
// con máster -14 LUFS) + subida del mp4 a la release «render» + post.json -> video_externo (el ciclo lo descarga, remasteriza y publica).
// Uso: node render/orquestar_episodios.mjs [carpeta de cola/]    (sin argumento: todas las pendientes, hasta MAX_PIEZAS)
// Entorno: ELEVENLABS_API_KEY (voz de Neo, Johnny; sin clave o sin saldo, edge-tts anotado en post.json), ELEVEN_PRESUPUESTO (tope de
//   caracteres del mes), MAX_PIEZAS (por pasada, 4), TIEMPO_MAX_MIN (no se empieza otra pieza pasado este tiempo, 28), CASA_VECTORIAL (opcional),
//   GITHUB_REPOSITORY, GH_TOKEN, CHROME_PATH.
// Voces del resto del reparto: si existe cola/<id>/voces/<NNN>_voces.json (+ los <NNN>_<i>.mp3 de voces_gemini.py empaquetar) se usan
// (motor_voz «voz_disenada»); si no, edge-tts (respaldo gratis, anotado con _voz_nota).
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync, execFileSync as ex } from 'node:child_process';

const REPO = process.env.GITHUB_REPOSITORY || 'Deisputnik/neogestlab-redes';
const MAX = +(process.env.MAX_PIEZAS || 4);
const TIEMPO_MAX = +(process.env.TIEMPO_MAX_MIN || 28) * 60e3;
const MAX_INTENTOS = 3;
const KEY = process.env.ELEVENLABS_API_KEY || '';
const RAIZ = process.cwd();
const solo = process.argv[2];
const t0 = Date.now();
const leer = (p) => JSON.parse(fs.readFileSync(p, 'utf8'));
const guardar = (p, d) => fs.writeFileSync(p, JSON.stringify(d, null, 2) + '\n');

const pendientes = fs.readdirSync('cola').filter((n) => {
  if (solo && n !== solo) return false;
  if (!fs.existsSync(`cola/${n}/eps.json`) || !fs.existsSync(`cola/${n}/post.json`)) return false;
  const p = leer(`cola/${n}/post.json`);
  return !p.video_externo && (solo || (p._intentos_render || 0) < MAX_INTENTOS);
}).sort().slice(0, MAX);
console.log('episodios pendientes de render:', pendientes.join(', ') || 'ninguno');
if (!pendientes.length) process.exit(0);

try { ex('gh', ['release', 'view', 'render', '-R', REPO], { stdio: 'ignore' }); }
catch { ex('gh', ['release', 'create', 'render', '-R', REPO, '-t', 'render', '-n', 'Vídeos renderizados en Actions (se borran al publicar)']); }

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
  const env = { NEO_VOZ: usarEleven ? 'elevenlabs' : 'edge', ...(prefab ? { VOCES_PREFAB: prefab } : {}) };
  const out = `${w}/out`;
  if (!fs.existsSync(`${out}/${specNombre}.json`)) {
    fs.rmSync(out, { recursive: true, force: true }); fs.mkdirSync(out, { recursive: true });
    if (fs.existsSync(`cola/${id}/voces`)) for (const f of fs.readdirSync(`cola/${id}/voces`)) fs.copyFileSync(`cola/${id}/voces/${f}`, `${out}/${f}`);
    const g = correr('python3', ['herramientas/estudio/gen_episodios.py', `cola/${id}/eps.json`, out], env);
    if (g.code) return { ok: false, motivo: 'gen_episodios.py falló: ' + g.out.trim().split('\n').slice(-3).join(' | ').slice(0, 300) };
  }
  const args = ['render/estudio/scripts/render.mjs', `${out}/${specNombre}.json`, mp4];
  if (usarEleven) args.push('--final');
  const r = correr('node', args, { ELEVEN_CACHE: process.env.ELEVEN_CACHE || '/tmp/neogest-render/eleven-cache' });
  if (r.code === 3 || r.code === 4) return { ok: false, eleven: true, motivo: r.code === 3 ? 'presupuesto de ElevenLabs agotado' : 'ElevenLabs devolvió error' };
  if (r.code || !fs.existsSync(mp4)) return { ok: false, motivo: `render.mjs salió con código ${r.code}: ` + r.out.trim().split('\n').slice(-3).join(' | ').slice(0, 300) };
  return { ok: true };
}

let hechos = 0, fallos = 0;
for (const id of pendientes) {
  if (Date.now() - t0 > TIEMPO_MAX) { console.log('Tiempo de pasada agotado: el resto queda para la siguiente.'); break; }
  const pj = `cola/${id}/post.json`; const post = leer(pj);
  const n = id.slice(0, 3);
  const w = `/tmp/e_${id}`; fs.rmSync(w, { recursive: true, force: true }); fs.mkdirSync(w, { recursive: true });
  const mp4 = `${w}/${id}.mp4`;
  try {
    const prefabF = fs.existsSync(`cola/${id}/voces/${n}_voces.json`) ? `${w}/out/${n}_voces.json` : '';
    let usarEleven = !!KEY, notaVoz = '';
    let r = renderizar(id, w, n, mp4, usarEleven, prefabF);
    if (!r.ok && r.eleven) {   // sin saldo o error de ElevenLabs: nunca se deja de producir, Neo con edge-tts y anotado
      notaVoz = `Neo con edge-tts de respaldo: ${r.motivo}`; usarEleven = false;
      fs.rmSync(`${w}/out`, { recursive: true, force: true });
      r = renderizar(id, w, n, mp4, false, prefabF);
    }
    if (!r.ok) throw new Error(r.motivo);
    if (!tieneAudio(mp4)) throw new Error('el mp4 no tiene pista de audio');
    const d = dur(mp4);
    // versión corta para TikTok (biblia §11.4): si falla no tumba el episodio
    let corto = '';
    if (fs.existsSync(`${w}/out/${n}_corto.json`)) {
      const mc = `${w}/${id}_corto.mp4`;
      const rc = renderizar(id, w, `${n}_corto`, mc, usarEleven, prefabF);
      if (rc.ok && tieneAudio(mc)) { ex('gh', ['release', 'upload', 'render', mc, '--clobber', '-R', REPO]); corto = `https://github.com/${REPO}/releases/download/render/${id}_corto.mp4`; }
      else console.log('AVISO versión corta no generada:', rc.motivo || 'sin audio');
    }
    ex('gh', ['release', 'upload', 'render', mp4, '--clobber', '-R', REPO]);
    const p = leer(pj);
    p.video_externo = `https://github.com/${REPO}/releases/download/render/${id}.mp4`;
    p.renderizado = false; p.motor = 'estudio-actions';
    p._duracion_s = Math.round(d * 10) / 10;
    if (corto) p.tiktok = { ...(p.tiktok || {}), video_corto: corto };
    const hayPrefab = !!prefabF;
    p.motor_voz = hayPrefab ? 'voz_disenada' : 'edge';
    if (hayPrefab && !notaVoz) delete p._voz_nota;
    else p._voz_nota = [hayPrefab ? '' : 'Resto del reparto con edge-tts (sin voces Gemini en cola/<id>/voces/)', notaVoz].filter(Boolean).join('; ');
    p.voz_neo = usarEleven ? 'elevenlabs' : 'edge';
    delete p._error_render; delete p._intentos_render;
    guardar(pj, p);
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
console.log(JSON.stringify({ hechos, fallos }));
process.exit(0);
