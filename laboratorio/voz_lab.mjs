// Laboratorio de Vídeo · voz por escena. Uso: node laboratorio/voz_lab.mjs spec.json voces_dir
// Borrador (por defecto): edge-tts, gratis. Definitivo (LAB_DEFINITIVO=1 y voz «elevenlabs» en el spec): ElevenLabs con tope de caracteres
// por vídeo (MAX_ELEVEN_CHARS, 2500 por defecto) y nunca por encima de lo que el repo deja disponible para promos (render/eleven_gasto.mjs, solo lectura).
// Si se pide definitivo y no se puede, sale con «ESPERA_VOZ: motivo» (código 7): NO se baja en silencio a edge-tts.
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import { execFileSync } from 'node:child_process';
process.env.ELEVEN_GASTO_FILE ||= '/tmp/lab_eleven_gasto.json';   // el laboratorio no escribe en el libro de gasto del repo
const { disponible } = await import('../render/eleven_gasto.mjs');
const [,, specFile, dir] = process.argv; fs.mkdirSync(dir, { recursive: true });
const spec = JSON.parse(fs.readFileSync(specFile, 'utf8'));
const key = process.env.ELEVENLABS_API_KEY, definitivo = process.env.LAB_DEFINITIVO === '1', MAX = +(process.env.MAX_ELEVEN_CHARS || 2500);
const ritmo = process.env.LAB_RITMO || 'normal', rate = { rapido: '+12%', normal: '+0%', calmado: '-8%' }[ritmo] || '+0%';
const CACHE = process.env.ELEVEN_CACHE || '/tmp/neogest-render/eleven-cache-lab'; fs.mkdirSync(CACHE, { recursive: true });
const espera = (m) => { console.error('ESPERA_VOZ: ' + m); process.exit(7); };
const hash = (v) => crypto.createHash('sha1').update(v.voiceId + '\n' + v.text).digest('hex').slice(0, 16);
const eleven = spec.scenes.filter((s) => s.voice?.text && s.voice.provider === 'elevenlabs');
let gastado = 0, usoEleven = 0, usoEdge = 0;
if (eleven.length && !definitivo) console.log('AVISO: voz ElevenLabs elegida pero el render es borrador: se usa edge-tts (gratis) para no gastar caracteres');
if (eleven.length && definitivo) {
  const nuevos = eleven.map((s) => s.voice).filter((v) => !fs.existsSync(path.join(CACHE, `eleven_${v.voiceId}_${hash(v)}.mp3`)));
  const chars = nuevos.reduce((n, v) => n + v.text.length, 0);
  if (chars > MAX) espera(`el guion necesita ${chars} caracteres nuevos y el tope por vídeo es ${MAX}`);
  if (nuevos.length) {
    if (!key) espera('sin clave de ElevenLabs en el repo');
    let d; try { d = await disponible('promos', key); } catch (e) { espera('no se pudo leer el saldo de ElevenLabs: ' + String(e).slice(0, 120)); }
    if (chars > d.disponible) espera(`saldo de ElevenLabs insuficiente: faltan ${chars}, quedan ${d.disponible} disponibles para promos`);
  }
}
for (const [i, sc] of spec.scenes.entries()) {
  const v = sc.voice; if (!v?.text) continue;
  const out = path.join(dir, `escena_${i}.mp3`); if (fs.existsSync(out)) continue;
  if (v.provider === 'elevenlabs' && definitivo) {
    const cache = path.join(CACHE, `eleven_${v.voiceId}_${hash(v)}.mp3`);
    if (!fs.existsSync(cache)) {
      const r = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${v.voiceId}?output_format=mp3_44100_128`, { method: 'POST', headers: { 'xi-api-key': key, 'content-type': 'application/json' }, body: JSON.stringify({ text: v.text, model_id: 'eleven_multilingual_v2' }) });
      if (!r.ok) { const t = (await r.text()).slice(0, 200); if ([401, 402, 403, 429].includes(r.status)) espera(`ElevenLabs ${r.status}: ${t}`); throw new Error('ElevenLabs ' + r.status + ' ' + t); }
      fs.writeFileSync(cache, Buffer.from(await r.arrayBuffer())); gastado += v.text.length; usoEleven++;
    }
    fs.copyFileSync(cache, out);
  } else {
    const edge = v.provider === 'elevenlabs' ? 'es-ES-AlvaroNeural' : (v.voiceId || 'es-ES-AlvaroNeural');
    execFileSync('python3', ['-m', 'edge_tts', '--voice', edge, `--rate=${rate}`, '--text', v.text, '--write-media', out], { stdio: ['ignore', 'ignore', 'inherit'] }); usoEdge++;
  }
}
console.log(JSON.stringify({ eleven_escenas: usoEleven, eleven_caracteres: gastado, edge_escenas: usoEdge, definitivo }));
