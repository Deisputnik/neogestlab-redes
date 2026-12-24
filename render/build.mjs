// spec de Neogest Studio -> composición HyperFrames (1080x1920). Uso: node build.mjs spec.json voces_dir salida_dir
// voces_dir contiene escena_<i>.mp3 (una frase por escena). Duración de cada escena = max(spec, audio + cola).
import fs from 'node:fs'; import path from 'node:path'; import { execFileSync } from 'node:child_process';
import { PALETTE as C, RADIO as R, PISTA } from './estudio/src/studio/brand.js';   // norma «oscuro pero propio»
const [,, specFile, vocesDir, outDir] = process.argv;
const spec = JSON.parse(fs.readFileSync(specFile, 'utf8'));
fs.mkdirSync(path.join(outDir, 'media'), { recursive: true });
const W = 1080, H = 1920, esc = s => String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
const dur = f => parseFloat(execFileSync('ffprobe',['-v','error','-show_entries','format=duration','-of','csv=p=0',f]).toString());
const fmt = t => esc(t).replace(/\*(.+?)\*/g,'<b>$1</b>');
// 04/12/2026 (Calidad, bloqueo 11): TODA pieza lleva el isotipo 2026 («N» de circuitos) del kit: insignia arriba a la derecha todo el vídeo y, en la
// tarjeta de cierre (última escena), isotipo + «Todo un mundo de apps, hecho para ti.». Asset oficial de herramientas/recursos (el mismo que usa hacer_reel.py); nunca el NL antiguo.
const ISO = path.join(path.dirname(new URL(import.meta.url).pathname), '..', 'herramientas', 'recursos', 'nl2026-isotipo-negativo.png');
if (!fs.existsSync(ISO)) throw new Error('Falta el isotipo 2026: ' + ISO);
fs.copyFileSync(ISO, path.join(outDir, 'media', 'isotipo.png'));
// Fondo liso con pistas y nodos (la «N» de circuitos como estructura): [borde del que salen, ancho, alto en pantalla].
const PISTAS = [['left', 240, 170], ['right', 230, 330], ['left', 370, 1650], ['right', 390, 1770]].map(([l, w, y]) => `<i style="${l}:0;top:${y}px;width:${w}px"><b style="${l === 'left' ? 'right' : 'left'}:-9px"></b></i>`).join('');
let t = 0, tCierre = 0, html = '', js = '', n = 0;
spec.scenes.forEach((sc, i) => {
  tCierre = t;
  const mp3 = path.join(vocesDir, `escena_${i}.mp3`);
  const hasVoz = fs.existsSync(mp3);
  // 10/12/2026: con voz, la escena dura lo que dura la frase + offset + cola + `pad` (0,30 s por defecto): la duración del spec era una ESTIMACIÓN y, cuando la voz real salía más corta,
  // dejaba huecos sin voz de 2-2,5 s en los cambios de bloque (Calidad A1: máximo 1,5 s; 806-813 rechazadas varias veces). `hold: true` conserva la duración del spec como mínimo.
  const voz = hasVoz ? dur(mp3) + (sc.voice?.offset ?? 0.08) + (sc.voice?.tail ?? 0.1) : 0;
  const ultTexto = Math.max(0, ...(sc.texts || []).map((x) => x.start || 0)) + 1.2;   // el último rótulo se ve al menos 1,2 s
  const d = Math.max(hasVoz && !sc.hold ? voz + (sc.pad ?? 0.3) : Math.max(sc.duration || 2, voz), ultTexto);
  const bg = sc.background || {};
  const id = `s${i}`;
  let inner = '';
  if (bg.type === 'video' && bg.url) {
    const f = `media/bg_${Buffer.from(bg.url).toString('base64url').slice(-24)}.mp4`;
    if (!fs.existsSync(path.join(outDir, f))) {
      const local = path.join(vocesDir, '..', 'fondos', path.basename(bg.url));
      if (fs.existsSync(local)) fs.copyFileSync(local, path.join(outDir, f));
    }
    inner += `<video id="${id}fondo" class="clip bgv" data-start="${t}" data-duration="${d}" data-track-index="${n++}" data-media-start="${bg.trimStart||0}" src="${f}" muted playsinline></video>`;
    inner += `<div class="clip dim" data-start="${t}" data-duration="${d}" data-track-index="${n++}" style="opacity:${bg.dim ?? 0.3}"></div>`;
  } else {
    inner += `<div class="clip grad" data-start="${t}" data-duration="${d}" data-track-index="${n++}">${PISTAS}</div>`;
  }
  (sc.texts || []).forEach((tx, k) => {
    const y = Math.round((tx.y ?? 0.4) * H), tid = `${id}t${k}`, st = t + (tx.start || 0);
    inner += `<div id="${tid}" class="clip tx ${tx.style||'subtitle'}" data-start="${st}" data-duration="${Math.max(0.5, d - (tx.start||0))}" data-track-index="${n++}" style="top:${y}px">${fmt(tx.text)}</div>`;
    // 04/12/2026 (orden del dueño: retención en el segundo cero): el texto que arranca en t=0 ya está en pantalla en el fotograma 0, sin fundido de entrada.
    if (st > 0) js += `tl.fromTo("#${tid}",{opacity:0,y:30,x:0,xPercent:-50},{opacity:1,y:0,x:0,xPercent:-50,duration:0.25,ease:"power3.out"},${st});`;
  });
  (sc.overlays || []).forEach((ov, k) => {
    const oid = `${id}o${k}`;
    inner += `<div id="${oid}" class="clip ov" data-start="${t+(ov.start||0)}" data-duration="${Math.max(0.5,d-(ov.start||0))}" data-track-index="${n++}" style="left:${Math.round((ov.x??.5)*W)}px;top:${Math.round((ov.y??.3)*H)}px;font-size:${Math.round((ov.size||.12)*W)}px">${ov.type==='check'?'✅':esc(ov.text||'')}</div>`;
    js += `tl.fromTo("#${oid}",{scale:0},{scale:1,duration:0.3,ease:"back.out(2)"},${t+(ov.start||0)});`;
  });
  if (hasVoz) {
    fs.copyFileSync(mp3, path.join(outDir, 'media', `v${i}.mp3`));
    inner += `<audio id="voz${i}" class="clip" data-start="${t+(sc.voice?.offset??0.08)}" data-duration="${dur(mp3)}" data-track-index="${n++}" src="media/v${i}.mp3"></audio>`;
  }
  html += inner; t += d;
});
if (spec.brand?.watermark !== false) html += `<div class="clip wm" data-start="0" data-duration="${tCierre}" data-track-index="${n++}">By Neogest Lab</div>`;
html += `<img class="clip iso" src="media/isotipo.png" alt="" data-start="0" data-duration="${t}" data-track-index="${n++}">`;
// cierre solo (última escena sin rótulos ni vídeo detrás): al centro, no abajo con media pantalla vacía
const ult = spec.scenes.at(-1) || {}, cierreSolo = !(ult.texts || []).length && !(ult.overlays || []).length && ult.background?.type !== 'video';
html += `<div class="clip cierre${cierreSolo ? ' solo' : ''}" data-start="${tCierre}" data-duration="${t - tCierre}" data-track-index="${n++}"><img src="media/isotipo.png" alt=""><span>Todo un mundo de apps, hecho para ti.</span></div>`;
const css = `*{margin:0;padding:0;box-sizing:border-box}html,body{width:${W}px;height:${H}px;overflow:hidden;background:#071226}
#root{position:relative;width:${W}px;height:${H}px;font-family:Montserrat,Arial,sans-serif}
.clip{position:absolute}.bgv,.grad,.dim{left:0;top:0;width:100%;height:100%}.bgv{object-fit:cover}.dim{background:#000}
.grad{background:${C.fondo}}.grad i{position:absolute;height:${PISTA}px;background:${C.azul}}.grad b{position:absolute;top:-8px;width:19px;height:19px;border-radius:50%;background:${C.azul}}
.tx{left:50%;transform:translateX(-50%);width:max-content;max-width:980px;text-align:center;color:#fff;font-weight:800;background:${C.azul};border:${PISTA}px solid ${C.azulClaro};border-radius:${R}px;padding:14px 30px}
.tx::before{content:'';position:absolute;left:-11px;top:-11px;width:19px;height:19px;border-radius:50%;background:${C.azulClaro}}
.tx b{color:${C.rosa}}.hook{font-size:84px;line-height:1.1;font-weight:900}.subtitle{font-size:50px}.badge{font-size:34px}
.iso{right:40px;top:80px;width:120px;height:107px}.cierre{left:0;width:100%;top:1440px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;text-align:center;color:#fff;font-size:46px;font-weight:800}.cierre img{width:220px;height:196px}.cierre.solo{top:760px}
.cierre span{background:${C.azul};border-radius:${R}px;padding:14px 30px;white-space:nowrap}
.ov{transform:translate(-50%,-50%)}.wm{right:30px;bottom:40px;color:#fff;font-size:28px;font-weight:700;background:${C.azul};border-radius:${R}px;padding:8px 18px}`;
fs.writeFileSync(path.join(outDir,'index.html'),`<!doctype html><html><head><meta charset="UTF-8"><meta name="viewport" content="width=${W}, height=${H}"><script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>${css}</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="${t}" data-width="${W}" data-height="${H}">${html}</div><script>const tl=gsap.timeline({paused:true});${js}window.__timelines["main"]=tl;tl.seek(0);</script></body></html>`);
fs.writeFileSync(path.join(outDir,'package.json'),JSON.stringify({name:'pieza',private:true,type:'module'}));
console.log('duración', t.toFixed(2));
