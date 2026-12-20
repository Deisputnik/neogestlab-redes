// Laboratorio de Vídeo · paso 2: spec.json -> MP4 (HyperFrames en Actions, el motor de render/build.mjs sin modificarlo).
// Uso: node laboratorio/render_lab.mjs <job> <spec.json> <payload.json>
// Entradas extra del spec: fondos de imagen o vídeo (se normalizan a 1080x1920/30 fps con zoom suave), música del repo con ducking, paleta, tamaño de texto.
// Salidas en la release «laboratorio» (nunca en git ni en cola/): <job>.mp4, <job>.jpg, <job>.spec.json y <job>.estado.json.
import fs from 'node:fs'; import path from 'node:path'; import { execFileSync as ex, spawnSync } from 'node:child_process';
const [,, job, specFile, payloadFile] = process.argv;
const REPO = process.env.GITHUB_REPOSITORY || 'Deisputnik/neogestlab-redes';
const here = path.dirname(new URL(import.meta.url).pathname), raiz = path.join(here, '..');
const payload = JSON.parse(fs.readFileSync(payloadFile, 'utf8')), preset = payload.preset || {}, definitivo = !!payload.definitivo;
const spec = JSON.parse(fs.readFileSync(specFile, 'utf8'));
const W = `/tmp/lab_${job}`; fs.rmSync(W, { recursive: true, force: true }); for (const d of ['voces', 'fondos', 'src']) fs.mkdirSync(`${W}/${d}`, { recursive: true });
const dur = (f) => parseFloat(ex('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString());
const avisos = JSON.parse(fs.existsSync(specFile + '.avisos.json') ? fs.readFileSync(specFile + '.avisos.json', 'utf8') : '[]');
const estado = { ok: false, job, definitivo, creado: new Date().toISOString(), avisos };
const subir = (f) => ex('gh', ['release', 'upload', 'laboratorio', f, '--clobber', '-R', REPO], { stdio: 'inherit' });
const guardarEstado = () => { const f = `${W}/${job}.estado.json`; fs.writeFileSync(f, JSON.stringify(estado, null, 2)); subir(f); };
try { ex('gh', ['release', 'view', 'laboratorio', '-R', REPO], { stdio: 'ignore' }); }
catch { ex('gh', ['release', 'create', 'laboratorio', '-R', REPO, '-t', 'laboratorio', '-n', 'Laboratorio de Vídeo: vídeos de prueba (se borran a los 30 días). No forman parte del flujo de publicación.']); }

try {
  // 1) voces
  const rv = spawnSync('node', [`${here}/voz_lab.mjs`, specFile, `${W}/voces`], { encoding: 'utf8', env: { ...process.env, LAB_DEFINITIVO: definitivo ? '1' : '0', LAB_RITMO: preset.ritmo || 'normal', MAX_ELEVEN_CHARS: String(Math.min(8000, Math.max(500, +preset.tope_eleven || 2500))) } });
  if (rv.stdout) console.log(rv.stdout);
  if (rv.status !== 0) throw new Error((/ESPERA_VOZ: ([^\n]*)/.exec(rv.stderr || '') || [, (rv.stderr || 'fallo de voz').slice(-300)])[1]);
  const vz = JSON.parse(rv.stdout.trim().split('\n').pop()); estado.voz = vz;

  // 2) fondos normalizados a 1080x1920 (imagen con zoom suave, vídeo en bucle) con la duración que tendrá cada escena
  const work = JSON.parse(JSON.stringify(spec));
  for (const [i, sc] of work.scenes.entries()) {
    const mp3 = `${W}/voces/escena_${i}.mp3`, hasVoz = fs.existsSync(mp3), voz = hasVoz ? dur(mp3) + (sc.voice?.offset ?? 0.08) + (sc.voice?.tail ?? 0.1) : 0;
    const ult = Math.max(0, ...(sc.texts || []).map((x) => x.start || 0)) + 1.2;
    const d = Math.max(hasVoz && !sc.hold ? voz + (sc.pad ?? 0.3) : Math.max(sc.duration || 2, voz), ult);
    const bg = sc.background || {};
    if ((bg.type === 'image' || bg.type === 'video') && /^https:\/\//.test(bg.url || '')) {
      const src = `${W}/src/f${i}`; const r = await fetch(bg.url); if (!r.ok) throw new Error(`No se pudo descargar el fondo de la escena ${i + 1} (${r.status})`);
      const buf = Buffer.from(await r.arrayBuffer()); if (buf.length > 60e6) throw new Error(`El fondo de la escena ${i + 1} pesa demasiado (máx. 60 MB)`); fs.writeFileSync(src, buf);
      const out = `${W}/fondos/lab_${i}.mp4`, D = (d + 1).toFixed(2);
      const vf = bg.type === 'image'
        ? ['-loop', '1', '-framerate', '30', '-i', src, '-t', D, '-vf', "scale=1296:2304:force_original_aspect_ratio=increase,crop=1296:2304,zoompan=z='min(zoom+0.0007,1.2)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,format=yuv420p"]
        : ['-stream_loop', '-1', '-ss', String(bg.trimStart || 0), '-i', src, '-t', D, '-vf', 'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p'];
      ex('ffmpeg', ['-y', '-loglevel', 'error', ...vf, '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', out]);
      sc.background = { type: 'video', url: `https://lab.local/lab_${i}.mp4`, trimStart: 0, dim: bg.dim ?? 0.35 };
    } else sc.background = { type: 'gradient' };
  }
  fs.writeFileSync(`${W}/work.json`, JSON.stringify(work));

  // 3) composición HyperFrames con el build.mjs del repo + ajustes visuales de la plantilla (tamaño, acento, paleta)
  ex('node', [`${raiz}/render/build.mjs`, `${W}/work.json`, `${W}/voces`, `${W}/out`], { stdio: 'inherit' });
  const hi = `${W}/out/index.html`; let html = fs.readFileSync(hi, 'utf8');
  const k = { peq: 0.85, normal: 1, grande: 1.2 }[preset.texto_tamano] ?? 1;
  html = html.replace(/\.hook\{font-size:(\d+)px/, (_, n) => `.hook{font-size:${Math.round(n * k)}px`).replace(/\.subtitle\{font-size:(\d+)px/, (_, n) => `.subtitle{font-size:${Math.round(n * k)}px`);
  if (/^#[0-9a-fA-F]{6}$/.test(preset.acento || '')) html = html.replace('.tx b{color:#8DC63F}', `.tx b{color:${preset.acento}}`);
  const PAL = { azul: null, oscuro: 'linear-gradient(160deg,#0B1020,#071226 70%,#1A2A4A)', turquesa: 'linear-gradient(160deg,#0E7C86,#12B8C8 60%,#8DC63F)', lima: 'linear-gradient(160deg,#13305A,#2D6A4F 65%,#8DC63F)' };
  if (PAL[preset.paleta]) html = html.replace(/\.grad\{background:[^}]*\}/, `.grad{background:${PAL[preset.paleta]}}`);
  fs.writeFileSync(hi, html);

  // 4) render
  const mp4 = `${W}/${job}.mp4`, crudo = `${W}/crudo.mp4`;
  ex('npx', ['--yes', 'hyperframes@0.9.106', 'render', '-o', crudo], { cwd: `${W}/out`, stdio: 'inherit' });

  // 5) música del repo con ducking bajo la voz + masterizado a -14 LUFS
  const pista = preset.musica?.pista, mus = pista && path.join(raiz, 'musica', path.basename(pista)), D = dur(crudo);
  if (mus && fs.existsSync(mus)) {
    const vol = Math.min(0.6, Math.max(0.03, +(preset.musica.volumen ?? 0.18)));
    const conVoz = ex('ffprobe', ['-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=codec_type', '-of', 'csv=p=0', crudo]).toString().trim() !== '';
    const fade = `volume=${conVoz ? vol : Math.max(vol, 0.5)},afade=t=out:st=${Math.max(0, D - 1.5).toFixed(2)}:d=1.5`;
    const fc = conVoz
      ? `[0:a]asplit=2[v1][v2];[1:a]${fade}[m];[m][v2]sidechaincompress=threshold=0.04:ratio=8:attack=20:release=300[mc];[v1][mc]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]`
      : `[1:a]${fade},loudnorm=I=-14:TP=-1.5[a]`;
    ex('ffmpeg', ['-y', '-loglevel', 'error', '-i', crudo, '-stream_loop', '-1', '-i', mus, '-filter_complex', fc,
      '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', D.toFixed(2), mp4]);
    const pj = JSON.parse(fs.readFileSync(`${raiz}/musica/pistas.json`, 'utf8')).find((p) => p.archivo.toLowerCase() === path.basename(pista).toLowerCase());
    estado.musica = pista; estado.atribucion = pj?.atribucion || null;
  } else fs.copyFileSync(crudo, mp4);
  ex('ffmpeg', ['-y', '-loglevel', 'error', '-ss', '0.6', '-i', mp4, '-frames:v', '1', '-q:v', '4', '-vf', 'scale=360:-2', `${W}/${job}.jpg`]);

  Object.assign(estado, { ok: true, duracion: +dur(mp4).toFixed(2), escenas: spec.scenes.length, titulo: spec._origen?.titulo || '', post: spec._origen?.post || {}, mp4: `${job}.mp4` });
  fs.writeFileSync(`${W}/${job}.spec.json`, JSON.stringify(spec, null, 2));
  for (const f of [`${job}.mp4`, `${job}.jpg`, `${job}.spec.json`]) subir(`${W}/${f}`);
  guardarEstado(); console.log('OK', job, estado.duracion + 's');
} catch (e) {
  estado.error = String(e.message || e).slice(0, 400); console.error('FALLO', estado.error);
  try { fs.writeFileSync(`${W}/${job}.spec.json`, JSON.stringify(spec, null, 2)); subir(`${W}/${job}.spec.json`); guardarEstado(); } catch (e2) { console.error('No se pudo subir el estado', String(e2).slice(0, 200)); }
  process.exit(1);
}
