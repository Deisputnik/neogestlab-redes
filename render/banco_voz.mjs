// Banco de voz (09/12/2026, idea del dueño): gasta el SOBRANTE de créditos de ElevenLabs que se perdería en locuciones reutilizables
// (equipo/banco_voz/textos.json) para montarlas luego en vídeo. Solo gasta lo que devuelve eleven_gasto.disponible('banco')
// (últimos días del ciclo, tras reservar parrilla y otros proyectos); nunca pago por uso. Guarda mp3 en $BANCO_OUT (el workflow los sube a la
// release «banco-voz») y apunta cada locución en equipo/banco_voz/manifest.json. Uso: node render/banco_voz.mjs [--seco]
import fs from 'node:fs';
import { disponible, sumar } from './eleven_gasto.mjs';

const seco = process.argv.includes('--seco');
const clave = process.env.ELEVENLABS_API_KEY || '';
const OUT = process.env.BANCO_OUT || 'banco_voz_out';
const TXT = 'equipo/banco_voz/textos.json', MAN = 'equipo/banco_voz/manifest.json';
const { textos } = JSON.parse(fs.readFileSync(TXT, 'utf8'));
const man = JSON.parse(fs.readFileSync(MAN, 'utf8'));
const hechos = new Set(man.generados.map((g) => g.id));

function voiceId(v) {   // «promos» = Martin Osborne (voz de las promos); si no, un voiceId directo
  return v === 'promos' ? (process.env.BANCO_VOZ_PROMOS || 'D7dkYvH17OKLgp4SLulf') : v;
}

let d = await disponible('banco', clave);
console.log(JSON.stringify(d));
let libre = d.disponible;
const pendientes = textos.filter((t) => !hechos.has(t.id));
if (!libre || !pendientes.length) { console.log('Nada que hacer (sin sobrante o sin textos nuevos).'); process.exit(0); }
fs.mkdirSync(OUT, { recursive: true });
let gastado = 0;
for (const t of pendientes) {
  const n = t.texto.length;
  if (n > libre - gastado) continue;
  const id = voiceId(t.voz);
  if (!id) { console.log(`Sin voiceId para ${t.id}, se salta.`); continue; }
  if (seco) { console.log(`[seco] ${t.id}: ${n} caracteres`); gastado += n; continue; }
  const r = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${id}?output_format=mp3_44100_128`, { method: 'POST', headers: { 'xi-api-key': clave, 'content-type': 'application/json' }, body: JSON.stringify({ text: t.texto, model_id: 'eleven_multilingual_v2' }) });
  if (!r.ok) { console.log(`Fallo ${r.status} en ${t.id}; se para (sin reintentos que cobren dos veces).`); break; }
  fs.writeFileSync(`${OUT}/${t.id}.mp3`, Buffer.from(await r.arrayBuffer()));
  gastado += n;
  man.generados.push({ id: t.id, voz: t.voz, caracteres: n, fecha: new Date().toISOString().slice(0, 10), texto: t.texto });
}
if (!seco && gastado) { sumar('banco', gastado); fs.writeFileSync(MAN, JSON.stringify(man, null, 1) + '\n'); }
console.log(`Banco de voz: ${gastado} caracteres ${seco ? '(simulado)' : 'gastados'}.`);
