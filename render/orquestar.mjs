// Renderiza en GitHub Actions las piezas de cola/ que traen spec.json y aún no tienen vídeo (ni video_externo ni renderizado).
// Voz: ElevenLabs si hay ELEVENLABS_API_KEY (ELEVEN_TOPE = tope de caracteres de esta pasada); si no, edge-tts anotado en post.json.
// Resultado: mp4 a la release 'render' (pública) y post.json -> video_externo (el ciclo lo descarga, masteriza y Calidad lo revisa).
import fs from 'node:fs'; import path from 'node:path'; import { execFileSync as ex } from 'node:child_process';
const REPO = process.env.GITHUB_REPOSITORY || 'Deisputnik/neogestlab-redes', MAX = +(process.env.MAX_PIEZAS || 3);
const here = path.dirname(new URL(import.meta.url).pathname), solo = process.argv[2];
const pend = fs.readdirSync('cola').filter(n => (!solo || n === solo) && fs.existsSync(`cola/${n}/spec.json`)).filter(n => {
  const p = JSON.parse(fs.readFileSync(`cola/${n}/post.json`, 'utf8')); return !p.video_externo && !p.renderizado; }).slice(0, MAX);
console.log('pendientes:', pend.join(', ') || 'ninguna');
try { ex('gh', ['release', 'view', 'render', '-R', REPO], { stdio: 'ignore' }); } catch { ex('gh', ['release', 'create', 'render', '-R', REPO, '-t', 'render', '-n', 'Vídeos renderizados en Actions (se borran al publicar)']); }
let fallos = 0;
for (const n of pend) try {
  const w = `/tmp/r_${n}`; fs.rmSync(w, { recursive: true, force: true }); fs.mkdirSync(`${w}/voces`, { recursive: true }); fs.mkdirSync(`${w}/fondos`);
  const spec = JSON.parse(fs.readFileSync(`cola/${n}/spec.json`, 'utf8'));
  for (const u of new Set(spec.scenes.map(s => s.background?.url).filter(Boolean))) ex('curl', ['-sfL', '--retry', '3', '-o', `${w}/fondos/${path.basename(u)}`, u]);
  const o = ex('node', [`${here}/voz.mjs`, `cola/${n}/spec.json`, `${w}/voces`], { encoding: 'utf8', env: process.env }); console.log(o);
  ex('node', [`${here}/build.mjs`, `cola/${n}/spec.json`, `${w}/voces`, `${w}/out`], { stdio: 'inherit' });
  const mp4 = `${w}/${n}.mp4`;
  ex('npx', ['--yes', 'hyperframes@0.9.106', 'render', '-o', mp4], { cwd: `${w}/out`, stdio: 'inherit' });
  ex('ffprobe', ['-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=codec_type', '-of', 'csv=p=0', mp4]);
  ex('gh', ['release', 'upload', 'render', mp4, '--clobber', '-R', REPO]);
  const pj = `cola/${n}/post.json`, p = JSON.parse(fs.readFileSync(pj, 'utf8'));
  p.video_externo = `https://github.com/${REPO}/releases/download/render/${n}.mp4`; p.motor = 'hyperframes-actions';
  const r = JSON.parse(o.trim().split('\n').pop()); p.voz_render = r.eleven_escenas ? `elevenlabs ${r.eleven_caracteres} caracteres` : 'edge-tts (sin clave de ElevenLabs en esta pasada)';
  fs.writeFileSync(pj, JSON.stringify(p, null, 2) + '\n'); console.log('OK', n);
} catch (e) { fallos++; console.error('FALLO', n, String(e).slice(0, 300)); }
process.exit(0);
