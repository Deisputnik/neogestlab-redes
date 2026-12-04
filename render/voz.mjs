// Voz por escena. Uso: node voz.mjs spec.json voces_dir
// ElevenLabs (voiceId del spec; promos y datos = Martin Osborne). Presupuesto (04/12/2026): lo que queda del CICLO de facturación menos lo que Neo necesitará hasta la
// renovación (render/eleven_gasto.mjs; sin tope fijo de promos) y nunca por encima del saldo real. Regla del dueño: la voz NO cambia de motor. Sin clave, sin saldo o con error de ElevenLabs la pieza ESPERA:
// se sale con «ESPERA_VOZ: <motivo>» y orquestar.mjs la marca con _espera_voz (sin edge-tts). Las frases ya pagadas se reutilizan por hash (voz+texto).
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import { execFileSync } from 'node:child_process';
import { disponible, sumar } from './eleven_gasto.mjs';
const [,, specFile, dir] = process.argv; fs.mkdirSync(dir, { recursive: true });
const spec = JSON.parse(fs.readFileSync(specFile, 'utf8'));
const key = process.env.ELEVENLABS_API_KEY; let gastado = 0, usoEleven = 0;
const CACHE = process.env.ELEVEN_CACHE || '/tmp/neogest-render/eleven-cache-piezas'; fs.mkdirSync(CACHE, { recursive: true });
const espera = (m) => { console.error('ESPERA_VOZ: ' + m); process.exit(7); };
const hash = (v) => crypto.createHash('sha1').update(v.voiceId + '\n' + v.text).digest('hex').slice(0, 16);
// 1) todo lo que no esté ya en caché y requiera ElevenLabs cabe en el presupuesto, o la pieza espera ANTES de gastar nada
const nuevos = spec.scenes.map((s) => s.voice).filter((v) => v?.text && v.provider === 'elevenlabs' && !fs.existsSync(path.join(dir, `eleven_${v.voiceId}_${hash(v)}.mp3`)) && !fs.existsSync(path.join(CACHE, `eleven_${v.voiceId}_${hash(v)}.mp3`)));
const chars = nuevos.reduce((n, v) => n + v.text.length, 0);
// 04/12/2026: re-render solo de imagen (post.json -> _rerender_isotipo): si falta alguna frase en la caché NO se gasta ElevenLabs; la pieza espera hasta que alguien quite la marca.
if (nuevos.length && process.env.ELEVEN_SOLO_CACHE === '1') espera(`re-render solo de imagen: faltan ${chars} caracteres en la caché de ElevenLabs y no se gastan (quitar _rerender_isotipo del post.json para permitirlo)`);
if (nuevos.length) {
  if (!key) espera('sin ELEVENLABS_API_KEY');
  const d = await disponible('promos', key);
  if (chars > d.disponible) espera(`presupuesto de ElevenLabs agotado (promos: faltan ${chars}, quedan ${d.disponible}; saldo del ciclo ${d.restante} de ${d.tope}, reserva para Neo ${d.reserva}, fuente ${d.fuente})`);
}
for (const [i, sc] of spec.scenes.entries()) {
  const v = sc.voice; if (!v?.text) continue;
  const out = path.join(dir, `escena_${i}.mp3`); if (fs.existsSync(out)) continue;
  if (v.provider !== 'elevenlabs') { console.log('AVISO escena', i, 'sin ElevenLabs en el spec (provider', v.provider + '): edge-tts, solo para voces que el spec no asigna a Martin/Johnny'); execFileSync('python3', ['-m', 'edge_tts', '--voice', 'es-ES-AlvaroNeural', '--text', v.text, '--write-media', out]); continue; }
  const cache = path.join(CACHE, `eleven_${v.voiceId}_${hash(v)}.mp3`);
  const local = path.join(dir, `eleven_${v.voiceId}_${hash(v)}.mp3`);
  if (fs.existsSync(local)) { fs.copyFileSync(local, out); continue; }
  if (fs.existsSync(cache)) { fs.copyFileSync(cache, out); continue; }
  const r = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${v.voiceId}?output_format=mp3_44100_128`, { method: 'POST', headers: { 'xi-api-key': key, 'content-type': 'application/json' }, body: JSON.stringify({ text: v.text, model_id: 'eleven_multilingual_v2' }) });
  if (!r.ok) { const t = (await r.text()).slice(0, 200); if ([401, 402, 403, 429].includes(r.status)) espera(`ElevenLabs ${r.status}: ${t}`); throw new Error('ElevenLabs ' + r.status + ' ' + t); }
  fs.writeFileSync(cache, Buffer.from(await r.arrayBuffer())); fs.copyFileSync(cache, out); gastado += v.text.length; usoEleven++; sumar('promos', v.text.length);
}
console.log(JSON.stringify({ eleven_escenas: usoEleven, eleven_caracteres: gastado }));
