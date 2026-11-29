// Voz por escena. Uso: node voz.mjs spec.json voces_dir
// ElevenLabs si hay ELEVENLABS_API_KEY (voiceId del spec; tope de caracteres ELEVEN_TOPE, por defecto sin tope); si no, edge-tts (aviso en consola).
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import { execFileSync } from 'node:child_process';
const [,, specFile, dir] = process.argv; fs.mkdirSync(dir, { recursive: true });
const spec = JSON.parse(fs.readFileSync(specFile, 'utf8'));
const key = process.env.ELEVENLABS_API_KEY, tope = +(process.env.ELEVEN_TOPE || 1e9); let gastado = 0, usoEleven = 0;
for (const [i, sc] of spec.scenes.entries()) {
  const v = sc.voice; if (!v?.text) continue;
  const out = path.join(dir, `escena_${i}.mp3`); if (fs.existsSync(out)) continue;
  const cache = path.join(dir, `eleven_${v.voiceId}_${crypto.createHash('sha1').update(v.text).digest('hex').slice(0,16)}.mp3`);
  if (fs.existsSync(cache)) { fs.copyFileSync(cache, out); continue; }
  if (key && v.provider === 'elevenlabs' && gastado + v.text.length <= tope) {
    const r = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${v.voiceId}?output_format=mp3_44100_128`, { method: 'POST', headers: { 'xi-api-key': key, 'content-type': 'application/json' }, body: JSON.stringify({ text: v.text, model_id: 'eleven_multilingual_v2' }) });
    if (!r.ok) throw new Error('ElevenLabs ' + r.status + ' ' + (await r.text()).slice(0, 200));
    fs.writeFileSync(cache, Buffer.from(await r.arrayBuffer())); fs.copyFileSync(cache, out); gastado += v.text.length; usoEleven++; continue;
  }
  console.log('AVISO edge-tts en escena', i); execFileSync('python3', ['-m', 'edge_tts', '--voice', 'es-ES-AlvaroNeural', '--text', v.text, '--write-media', out]);
}
console.log(JSON.stringify({ eleven_escenas: usoEleven, eleven_caracteres: gastado }));
