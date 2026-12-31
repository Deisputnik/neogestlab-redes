// scripts/masterizar.mjs (lines 1-44 of 44)
// Máster del estudio (Mejora 16/11/2026): −14 LUFS, pico real ≤ −1 dB y mp4 < 19 MB (tope de upload_app_asset: 20 MB).
// Uso: node scripts/masterizar.mjs entrada.mp4 salida.mp4   |   import { masterizar } desde render.mjs
// Fix 18/11/2026: quitado el "aresample=48000" sobrante al final de la cadena -af (el -ar 48000 del
// comando ya fija la frecuencia de salida; ese filtro repetido hacía fallar el máster en este sandbox
// y afectó a 7 de 9 piezas de un lote reciente, que hubo que arreglar a mano).
import { execSync } from "node:child_process";
import { statSync, renameSync, unlinkSync } from "node:fs";

export function ffmpegBin() {
  for (const c of ["ffmpeg", "/tmp/ffmpeg"]) {
    try { execSync(`${c} -version`, { stdio: "ignore" }); return c; } catch { /* siguiente */ }
  }
  // el sandbox no trae ffmpeg ni apt: binario estático de imageio-ffmpeg
  execSync(`pip install -q imageio-ffmpeg >/dev/null 2>&1; cp "$(python3 -c 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())')" /tmp/ffmpeg && chmod +x /tmp/ffmpeg`);
  return "/tmp/ffmpeg";
}

function medir(ff, f) {
  const o = execSync(`${ff} -hide_banner -i ${f} -af ebur128=peak=true -f null - 2>&1 || true`).toString();
  const i = o.match(/I:\s+(-?[\d.]+) LUFS/g)?.pop()?.match(/-?[\d.]+/)[0];
  const p = o.match(/Peak:\s+(-?[\d.]+) dBFS/g)?.pop()?.match(/-?[\d.]+/)[0];
  return { lufs: +i, pico: +p };
}

export function masterizar(entrada, salida, maxMB = 19) {
  const ff = ffmpegBin();
  const d = execSync(`${ff} -hide_banner -i ${entrada} 2>&1 | grep -o 'Duration: [0-9:.]*' | head -1 || true`).toString().trim().split(" ")[1];
  const dur = d ? d.split(":").reduce((a, v) => a * 60 + +v, 0) : 30;
  // bitrate de vídeo que deja el fichero bajo maxMB (menos 160 kb/s de audio y 3 % de contenedor)
  let kbps = Math.min(6000, Math.floor((maxMB * 8192 * 0.97) / dur - 160));
  let m;
  for (let intento = 0; intento < 3; intento++) {
    // loudnorm a −14 LUFS con techo −1,5 dBTP + limitador −1,5 dBFS (margen sobre el −1 dB exigido).
    // 30/11/2026: 542 salió con pico +0,4 dBFS (el AAC sobrepasa el limitador) y los reintentos repetían la MISMA cadena. Cada intento baja el techo (−1,5 / −2,5 / −3,5) y sube el bitrate de audio.
    const techo = [-1.5, -2.5, -3.5][intento], lim = (10 ** (techo / 20)).toFixed(3);
    execSync(`${ff} -v error -y -i ${entrada} -c:v libx264 -preset veryfast -b:v ${kbps}k -maxrate ${kbps}k -bufsize ${kbps * 2}k -pix_fmt yuv420p -r 30 ` +
      `-af "loudnorm=I=-14:TP=${techo}:LRA=11,alimiter=limit=${lim}:attack=2:release=40:level=disabled" -c:a aac -b:a ${192}k -ar 48000 -movflags +faststart ${salida}.tmp.mp4`);
    renameSync(`${salida}.tmp.mp4`, salida);
    m = { ...medir(ff, salida), MB: +(statSync(salida).size / 1048576).toFixed(2) };
    if (m.MB <= maxMB + 0.5 && m.pico <= -1.2) break;
    if (m.MB > maxMB) kbps = Math.floor(kbps * 0.8);
  }
  // 31/12/2026: con voces más expresivas (susurros y gritos) una sola pasada de loudnorm puede quedarse fuera (687: −15,1 LUFS y Calidad lo rechazó).
  // Se corrige la ganancia del audio ya masterizado (sin tocar el vídeo) hasta quedar a menos de 0,7 LU de −14.
  // La ganancia se aplica siempre sobre el mismo primer máster (no se encadenan recodificaciones). El limitador solo baja si el pico se pasa,
  // y la ganancia compensa lo que el limitador resta (705: bajando solo el techo el volumen caía a −15,6 LUFS).
  if (Math.abs(m.lufs + 14) > 0.7 || m.pico > -1.2) {
    execSync(`cp ${salida} ${salida}.base.mp4`);
    let ganancia = -14 - m.lufs, lim = 0.75;
    for (let i = 0; i < 4; i++) {
      execSync(`${ff} -v error -y -i ${salida}.base.mp4 -c:v copy -af "volume=${ganancia.toFixed(2)}dB,alimiter=limit=${lim.toFixed(3)}:attack=2:release=40:level=disabled" -c:a aac -b:a 192k -ar 48000 -movflags +faststart ${salida}.tmp.mp4`);
      renameSync(`${salida}.tmp.mp4`, salida);
      m = { ...medir(ff, salida), MB: m.MB };
      if (Math.abs(m.lufs + 14) <= 0.7 && m.pico <= -1.2) break;
      if (m.pico > -1.2) lim -= 0.08;
      ganancia += -14 - m.lufs;
    }
    unlinkSync(`${salida}.base.mp4`);
  }
  return m;
}

if (process.argv[1]?.endsWith("masterizar.mjs")) {
  const [, , i, o] = process.argv;
  console.log(JSON.stringify(masterizar(i, o)));
}
