// Audio de Neogest Studio: música original generada, efectos y mezcla final con ducking.
import { timeline, totalDuration, TRANSITION } from "./engine";
import { SFX, musicUrl } from "./library";
import { risaSilenciada, planRisa } from "./animacion.js";

export const SR = 48000;
const bufferCache = new Map();

export async function decodeUrl(url) {
  if (!url) return null;
  if (bufferCache.has(url)) return bufferCache.get(url);
  const p = (async () => {
    const res = await fetch(url);
    if (!res.ok) throw new Error(`No se pudo cargar el audio (${res.status})`);
    const ab = await res.arrayBuffer();
    const ctx = new OfflineAudioContext(2, SR, SR);
    return await ctx.decodeAudioData(ab);
  })();
  bufferCache.set(url, p);
  try { return await p; } catch (e) { bufferCache.delete(url); throw e; }
}
// Envolvente de la voz (60 valores por segundo, 0..1) para mover la boca de los personajes.
const envCache = new Map();
export async function voiceEnvelope(url) {
  if (envCache.has(url)) return envCache.get(url);
  const buf = await decodeUrl(url);
  const d = buf.getChannelData(0);
  const step = Math.floor(buf.sampleRate / 60);
  const n = Math.ceil(d.length / step);
  const out = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    let s = 0;
    const a = i * step, b = Math.min(d.length, a + step);
    for (let j = a; j < b; j++) s += d[j] * d[j];
    out[i] = Math.sqrt(s / Math.max(1, b - a));
  }
  const sorted = Array.from(out).sort((x, y) => x - y);
  const ref = sorted[Math.floor(sorted.length * 0.95)] || 1;
  let prev = 0;
  for (let i = 0; i < n; i++) {
    const v = Math.min(1, Math.max(0, (out[i] / ref - 0.12) / 0.88));
    prev = v > prev ? v : prev * 0.55 + v * 0.45; // ataque rápido, caída suave
    out[i] = prev;
  }
  envCache.set(url, out);
  return out;
}

export async function decodeBlob(blob) {
  const ctx = new OfflineAudioContext(2, SR, SR);
  return await ctx.decodeAudioData(await blob.arrayBuffer());
}

// ---------- música original (sin derechos de terceros) ----------
export const MUSIC_PRESETS = {
  corporativo: { label: "Corporativo moderno", bpm: 108, key: 0, prog: [[0, 4, 7, 11], [7, 11, 14, 17], [9, 12, 16, 19], [5, 9, 12, 16]], drums: "pop", arp: true, pad: 0.5 },
  energetico: { label: "Energético / tech", bpm: 124, key: 2, prog: [[0, 3, 7, 10], [8, 12, 15, 19], [3, 7, 10, 14], [10, 14, 17, 21]], drums: "house", arp: true, pad: 0.4 },
  lofi: { label: "Lo-fi relajado", bpm: 82, key: 5, prog: [[2, 5, 9, 12], [7, 11, 14, 17], [0, 4, 7, 11], [9, 12, 16, 19]], drums: "lofi", arp: false, pad: 0.6 },
  emotivo: { label: "Emotivo / inspirador", bpm: 72, key: 7, prog: [[0, 4, 7, 12], [9, 12, 16, 21], [5, 9, 12, 17], [7, 11, 14, 19]], drums: "soft", arp: true, pad: 0.7 },
  comedia: { label: "Comedia / sketch", bpm: 118, key: 0, prog: [[0, 4, 7, 12], [5, 9, 12, 17], [7, 11, 14, 19], [0, 4, 7, 12]], drums: "bounce", arp: true, pad: 0.25, pluck: true },
  tension: { label: "Suspense", bpm: 90, key: 1, prog: [[0, 3, 7, 10], [1, 5, 8, 12], [0, 3, 7, 10], [-1, 3, 6, 10]], drums: "soft", arp: true, pad: 0.6 },
};

const midi = (n) => 440 * Math.pow(2, (n - 69) / 12);

function noiseBuffer(ctx, secs = 1) {
  const b = ctx.createBuffer(1, Math.floor(ctx.sampleRate * secs), ctx.sampleRate);
  const d = b.getChannelData(0);
  let seed = 12345;
  for (let i = 0; i < d.length; i++) { seed = (seed * 1103515245 + 12345) & 0x7fffffff; d[i] = (seed / 0x7fffffff) * 2 - 1; }
  return b;
}
function impulse(ctx, secs = 2.4, decay = 3) {
  const len = Math.floor(ctx.sampleRate * secs);
  const b = ctx.createBuffer(2, len, ctx.sampleRate);
  for (let c = 0; c < 2; c++) {
    const d = b.getChannelData(c);
    let seed = 999 + c * 77;
    for (let i = 0; i < len; i++) { seed = (seed * 1103515245 + 12345) & 0x7fffffff; d[i] = ((seed / 0x7fffffff) * 2 - 1) * Math.pow(1 - i / len, decay); }
  }
  return b;
}

export async function generateMusic(presetKey, seconds) {
  const P = MUSIC_PRESETS[presetKey] || MUSIC_PRESETS.corporativo;
  const len = Math.ceil((seconds + 2) * SR);
  const ctx = new OfflineAudioContext(2, len, SR);
  const master = ctx.createGain();
  master.gain.value = 0.55;
  const comp = ctx.createDynamicsCompressor();
  comp.threshold.value = -14; comp.ratio.value = 4;
  master.connect(comp).connect(ctx.destination);
  const verb = ctx.createConvolver();
  verb.buffer = impulse(ctx);
  const verbGain = ctx.createGain(); verbGain.gain.value = 0.28;
  verb.connect(verbGain).connect(master);
  const noise = noiseBuffer(ctx, 1);

  const beat = 60 / P.bpm;
  const bar = beat * 4;
  const root = 48 + P.key;
  const bars = Math.ceil(seconds / bar) + 1;

  const env = (g, t, a, peak, d, sus = 0) => {
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(peak, t + a);
    g.gain.exponentialRampToValueAtTime(Math.max(0.0001, sus || 0.0001), t + a + d);
  };

  for (let b = 0; b < bars; b++) {
    const t0 = b * bar;
    const chord = P.prog[b % P.prog.length];
    const intro = b === 0 ? 0.5 : 1;
    // pad
    chord.forEach((iv) => {
      [-7, 7].forEach((det) => {
        const o = ctx.createOscillator();
        o.type = "sawtooth";
        o.frequency.value = midi(root + 12 + iv);
        o.detune.value = det;
        const f = ctx.createBiquadFilter();
        f.type = "lowpass"; f.frequency.value = 1400; f.Q.value = 0.4;
        const g = ctx.createGain();
        g.gain.setValueAtTime(0.0001, t0);
        g.gain.linearRampToValueAtTime(0.022 * P.pad * intro, t0 + bar * 0.25);
        g.gain.linearRampToValueAtTime(0.018 * P.pad * intro, t0 + bar * 0.9);
        g.gain.linearRampToValueAtTime(0.0001, t0 + bar * 1.05);
        o.connect(f).connect(g); g.connect(master); g.connect(verb);
        o.start(t0); o.stop(t0 + bar * 1.1);
      });
    });
    // bajo
    for (let k = 0; k < (P.drums === "house" ? 8 : 4); k++) {
      const st = t0 + k * (P.drums === "house" ? beat / 2 : beat) + (P.drums === "house" ? beat / 2 : 0) * 0;
      const o = ctx.createOscillator();
      o.type = "triangle";
      o.frequency.value = midi(root - 12 + chord[0]);
      const g = ctx.createGain();
      env(g, st, 0.005, 0.22 * intro, beat * 0.8);
      o.connect(g).connect(master);
      o.start(st); o.stop(st + beat);
    }
    // arpegio / pluck
    if (P.arp) {
      const steps = P.bpm > 100 ? 8 : 6;
      for (let k = 0; k < steps; k++) {
        const st = t0 + k * (bar / steps);
        const note = chord[(k * 2 + (k > 3 ? 1 : 0)) % chord.length] + 24 + (k % 4 === 3 ? 12 : 0);
        const o = ctx.createOscillator();
        o.type = P.pluck ? "square" : "triangle";
        o.frequency.value = midi(root + note);
        const f = ctx.createBiquadFilter();
        f.type = "lowpass"; f.frequency.value = P.pluck ? 2600 : 3400;
        const g = ctx.createGain();
        env(g, st, 0.004, (P.pluck ? 0.05 : 0.06) * intro, P.pluck ? 0.12 : 0.35);
        o.connect(f).connect(g); g.connect(master); g.connect(verb);
        o.start(st); o.stop(st + 0.5);
      }
    }
    // batería
    if (b === 0 && P.drums !== "house") continue;
    for (let k = 0; k < 4; k++) {
      const st = t0 + k * beat;
      const kick = P.drums === "house" || k === 0 || (k === 2 && P.drums !== "soft");
      if (kick && P.drums !== "soft") {
        const o = ctx.createOscillator();
        o.frequency.setValueAtTime(140, st);
        o.frequency.exponentialRampToValueAtTime(42, st + 0.12);
        const g = ctx.createGain();
        env(g, st, 0.002, P.drums === "lofi" ? 0.35 : 0.55, 0.28);
        o.connect(g).connect(master);
        o.start(st); o.stop(st + 0.35);
      }
      if ((k === 1 || k === 3) && P.drums !== "soft") {
        const n = ctx.createBufferSource(); n.buffer = noise;
        const f = ctx.createBiquadFilter(); f.type = "bandpass"; f.frequency.value = P.drums === "lofi" ? 1500 : 2200; f.Q.value = 0.8;
        const g = ctx.createGain();
        env(g, st, 0.002, P.drums === "bounce" ? 0.16 : 0.22, 0.18);
        n.connect(f).connect(g); g.connect(master); g.connect(verb);
        n.start(st, Math.random() * 0.5, 0.3);
      }
      // hi-hats
      const hats = P.drums === "soft" ? 1 : 2;
      for (let h = 0; h < hats; h++) {
        const swing = P.drums === "lofi" && h === 1 ? beat * 0.08 : 0;
        const ht = st + h * (beat / hats) + swing;
        const n = ctx.createBufferSource(); n.buffer = noise;
        const f = ctx.createBiquadFilter(); f.type = "highpass"; f.frequency.value = 7500;
        const g = ctx.createGain();
        env(g, ht, 0.001, P.drums === "soft" ? 0.03 : (h === 1 && P.drums === "house" ? 0.09 : 0.05), 0.05);
        n.connect(f).connect(g).connect(master);
        n.start(ht, 0.2, 0.08);
      }
    }
  }
  return await ctx.startRendering();
}

// ---------- efectos ----------
function scheduleWhoosh(ctx, dest, t, noise) {
  const n = ctx.createBufferSource(); n.buffer = noise;
  const f = ctx.createBiquadFilter(); f.type = "bandpass"; f.Q.value = 1.2;
  f.frequency.setValueAtTime(300, t);
  f.frequency.exponentialRampToValueAtTime(4500, t + TRANSITION * 0.9);
  const g = ctx.createGain();
  g.gain.setValueAtTime(0.0001, t);
  g.gain.exponentialRampToValueAtTime(0.35, t + TRANSITION * 0.55);
  g.gain.exponentialRampToValueAtTime(0.0001, t + TRANSITION);
  n.connect(f).connect(g).connect(dest);
  n.start(t, 0, TRANSITION + 0.05);
}
function schedulePop(ctx, dest, t) {
  const o = ctx.createOscillator();
  o.type = "sine";
  o.frequency.setValueAtTime(900, t);
  o.frequency.exponentialRampToValueAtTime(1500, t + 0.06);
  const g = ctx.createGain();
  g.gain.setValueAtTime(0.0001, t);
  g.gain.exponentialRampToValueAtTime(0.18, t + 0.01);
  g.gain.exponentialRampToValueAtTime(0.0001, t + 0.12);
  o.connect(g).connect(dest);
  o.start(t); o.stop(t + 0.15);
}

// ---------- mezcla final ----------
// Nivel eficaz de un tramo de audio contando solo lo que suena (sin los silencios): sirve para colocar la risa por debajo de la voz.
function rmsActivo(buf, a = 0, b = Infinity) {
  const d = buf.getChannelData(0), i0 = Math.max(0, Math.floor(a * buf.sampleRate)), i1 = Math.min(d.length, Math.floor(b * buf.sampleRate));
  let s = 0, n = 0;
  for (let i = i0; i < i1; i += 3) { const x = d[i]; if (x > 0.004 || x < -0.004) { s += x * x; n++; } }
  return n ? Math.sqrt(s / n) : 0;
}
// Calibración medida en el máster (04/12/2026): la cadena de voz (compresor con ganancia de compensación + presencia) sube la voz frente al bus de efectos.
const CAL_RISA = 1;

export async function mixProject(spec, { onStatus } = {}) {
  const tl = timeline(spec);
  const total = totalDuration(spec);
  const len = Math.max(1, Math.ceil(total * SR));
  const ctx = new OfflineAudioContext(2, len, SR);
  const limiter = ctx.createDynamicsCompressor();
  limiter.threshold.value = -3; limiter.knee.value = 0; limiter.ratio.value = 20; limiter.attack.value = 0.002; limiter.release.value = 0.1;
  limiter.connect(ctx.destination);
  const voiceBus = ctx.createGain(); voiceBus.gain.value = 1;
  const vComp = ctx.createDynamicsCompressor();
  vComp.threshold.value = -20; vComp.ratio.value = 3; vComp.attack.value = 0.005; vComp.release.value = 0.15;
  const vEq = ctx.createBiquadFilter(); vEq.type = "highpass"; vEq.frequency.value = 85;
  const vPres = ctx.createBiquadFilter(); vPres.type = "peaking"; vPres.frequency.value = 3200; vPres.gain.value = 2.5; vPres.Q.value = 0.9;
  voiceBus.connect(vEq).connect(vPres).connect(vComp).connect(limiter);
  const sfxBus = ctx.createGain(); sfxBus.gain.value = spec.sfx?.volume ?? 0.6; sfxBus.connect(limiter);

  const voiceSpans = [];
  for (const item of tl) {
    const v = item.scene.voice;
    if (!v?.url) continue;
    onStatus?.(`Cargando voz de la escena ${item.index + 1}…`);
    const buf = await decodeUrl(v.url);
    const src = ctx.createBufferSource();
    src.buffer = buf;
    const g = ctx.createGain(); g.gain.value = v.volume ?? 1;
    src.connect(g).connect(voiceBus);
    const at = item.start + (v.offset ?? 0.25);
    src.start(at);
    voiceSpans.push([at, at + buf.duration, rmsActivo(buf) * (v.volume ?? 1)]);
  }
  // audio propio de los vídeos de fondo (clips de Flow/Veo traen sonido ambiente y efectos)
  for (const item of tl) {
    const bg = item.scene.background;
    if (bg?.type !== "video" || !bg.url || !(bg.audio > 0)) continue;
    try {
      onStatus?.(`Cargando audio del vídeo de la escena ${item.index + 1}…`);
      const buf = await decodeUrl(bg.url);
      const src = ctx.createBufferSource();
      src.buffer = buf;
      const g = ctx.createGain();
      g.gain.setValueAtTime(0.0001, item.start);
      g.gain.linearRampToValueAtTime(bg.audio, item.start + 0.15);
      g.gain.setValueAtTime(bg.audio, Math.max(item.start + 0.15, item.start + item.dur - 0.2));
      g.gain.linearRampToValueAtTime(0.0001, item.start + item.dur);
      src.connect(g).connect(limiter);
      src.start(item.start, bg.trimStart || 0, item.dur);
    } catch { /* vídeo sin pista de audio */ }
  }
  // música
  const m = spec.music || {};
  let musicBuf = null;
  const mUrl = m.url || musicUrl(m.track);
  if (mUrl) { onStatus?.("Cargando música…"); musicBuf = await decodeUrl(mUrl); }
  else if (m.preset && m.preset !== "ninguna") { onStatus?.("Componiendo música original…"); musicBuf = await generateMusic(m.preset, total); }
  if (musicBuf) {
    const src = ctx.createBufferSource();
    src.buffer = musicBuf;
    src.loop = !!mUrl;
    const vol = m.volume ?? 0.22;
    const g = ctx.createGain();
    const duckTo = vol * (m.duck === false ? 1 : (m.duckLevel ?? 0.35));
    // 31/12/2026: en bucle (spec.bucle) la música no entra ni sale fundida: el final empalma con el principio
    g.gain.setValueAtTime(spec.bucle ? vol : 0.0001, 0);
    if (!spec.bucle) g.gain.linearRampToValueAtTime(vol, 0.6);
    for (const [a, b] of voiceSpans) {
      g.gain.setTargetAtTime(duckTo, Math.max(0, a - 0.15), 0.08);
      g.gain.setTargetAtTime(vol, b + 0.05, 0.25);
    }
    if (!spec.bucle) {
      g.gain.setValueAtTime(vol, Math.max(0, total - 1.6));
      g.gain.linearRampToValueAtTime(0.0001, total);
    }
    src.connect(g).connect(limiter);
    src.start(0, m.start || 0);
  }
  // efectos: grabaciones reales de la biblioteca (si fallan, los sintetizados)
  if (spec.sfx?.enabled !== false) {
    onStatus?.("Cargando efectos…");
    const noise = noiseBuffer(ctx, 1);
    const sample = async (type, at, vol = 1, variant = 0) => {
      const list = SFX[type];
      if (!list) return false;
      try {
        const buf = await decodeUrl(list[variant % list.length]);
        const s = ctx.createBufferSource(); s.buffer = buf;
        const g = ctx.createGain(); g.gain.value = vol;
        s.connect(g).connect(sfxBus);
        s.start(Math.max(0, at));
        return true;
      } catch { return false; }
    };
    // 30/11/2026: si algún golpe del guion trae el campo `risa` (scene.risa), las risas solo suenan en los que lo tienen a true.
    // Si ninguna escena trae el campo, se mantiene el comportamiento anterior (episodios ya escritos).
    const sinRisa = (item) => risaSilenciada(spec, item.scene);
    // 04/12/2026 (orden del dueño: «más risas reales y no impostadas»): cada risa es una toma distinta (planRisa, animacion.js), con
    // intensidad según el golpe, entrada 150-300 ms tras la última palabra, cola fundida y agachada bajo la voz siguiente.
    let tomaPrev = -1;
    const risa = async (item, i, atPedido, volPedido = 1) => {
      try {
        const buf = await decodeUrl(SFX.risas[0]);
        const dentro = voiceSpans.filter(([a]) => a >= item.start - 0.01 && a < item.start + item.dur);
        const finVoz = dentro.length ? Math.max(...dentro.map(([, b]) => b)) : atPedido - 0.2;
        const niveles = (dentro.length ? dentro : voiceSpans).map((v) => v[2]).filter((x) => x > 0).sort((x, y) => x - y);
        const vozRms = niveles.length ? niveles[Math.floor(niveles.length / 2)] : 0;
        const sigVoz = Math.min(Infinity, ...voiceSpans.filter(([a]) => a > finVoz + 0.05).map(([a]) => a));
        const tipo = item.scene.golpe || (item.scene.shot === "primerplano" && item.scene.transition === "flash" ? "remate" : "golpe");
        const p = planRisa({ semilla: `${spec.id || spec.title || spec.name || ""}#${i}`, tipo, finVoz, sigVoz, durBuf: buf.duration, prev: tomaPrev, total });
        tomaPrev = p.toma;
        const env = ctx.createGain();
        env.gain.setValueAtTime(0.0001, 0);
        for (const [t, n] of p.env) env.gain.linearRampToValueAtTime(Math.max(0.0001, n), Math.max(0, t));
        const hp = ctx.createBiquadFilter(); hp.type = "highpass"; hp.frequency.value = 140;          // sin retumbe: suena a sala, no a lata
        const lp = ctx.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = tipo === "remate" ? 9000 : 6500; // el público está detrás, no en el micro
        env.connect(hp).connect(lp).connect(sfxBus);
        for (const c of p.capas) {
          const s = ctx.createBufferSource(); s.buffer = buf; s.playbackRate.value = c.rate;
          // volumen: p.db por debajo de la voz medida de la escena (si no hay voz medible, la ganancia fija de respaldo)
          // se mide el arranque de la toma (0,7 s: lo que siempre se oye antes de que la voz siguiente la agache) para que todas las tomas entren igual de fuertes
          const risaRms = rmsActivo(buf, c.offset, c.offset + 0.7 * c.rate);
          const medida = vozRms > 0 && risaRms > 0 ? CAL_RISA * vozRms * Math.pow(10, p.db / 20) / risaRms / (sfxBus.gain.value || 0.6) : p.g;
          const g = ctx.createGain(); g.gain.value = Math.min(0.7, Math.max(0.02, medida)) * (c.g / p.g) * volPedido;
          const pan = ctx.createStereoPanner(); pan.pan.value = c.pan;
          s.connect(g).connect(pan).connect(env);
          s.start(Math.max(0, p.at + c.retraso), c.offset);
          s.stop(p.fin + 0.05);
        }
        return true;
      } catch { return false; }
    };
    for (const [i, item] of tl.entries()) {
      let risaSonada = false;
      if (item.scene.kind === "intro") { await sample("riser", item.start, 0.45, 1); await sample("impacto", item.start + 0.45, 0.55, 0); }
      for (const o of item.scene.overlays || []) {
        const at = item.start + Number(o.start ?? 0.3);
        if (o.sfx !== false) await sample(o.sfx || (o.type === "cross" ? "error" : o.type === "check" ? "notificacion" : o.type === "arrow" || o.type === "circle" ? "whoosh" : "pop"), at, o.type === "arrow" || o.type === "circle" ? 0.3 : 0.6, 1);
      }
      const tr = item.scene.transition || "fade";
      if (i > 0 && tr !== "none") {
        const type = tr === "flash" ? "impacto" : "whoosh";
        const ok = await sample(type, item.start - (type === "whoosh" ? 0.15 : 0), type === "whoosh" ? 0.55 : 0.5, i);
        if (!ok) scheduleWhoosh(ctx, sfxBus, item.start, noise);
      }
      for (const tx of item.scene.texts || []) {
        const at = item.start + Number(tx.start || 0);
        if (tx.sfx === "risas" && (sinRisa(item) || risaSonada)) continue; // una sola risa por escena (texto y scene.sfx a la vez sonaban dobles)
        if (tx.sfx === "risas") risaSonada = true;
        if (tx.sfx === "risas") { if (!(await risa(item, i, at))) await sample("risas", at, 0.5); continue; }
        if (typeof tx.sfx === "string") await sample(tx.sfx, at, 0.8);
        else if ((tx.anim || "pop") === "pop" && tx.sfx !== false) { if (!(await sample("pop", at, 0.5, i))) schedulePop(ctx, sfxBus, at); }
      }
      for (const e of item.scene.sfx || []) if (!(e.type === "risas" && (sinRisa(item) || risaSonada))) { if (e.type === "risas") { risaSonada = true; if (await risa(item, i, item.start + Number(e.at || 0), Math.min(1, (e.volume ?? 0.8) / 0.8))) continue; } await sample(e.type, item.start + Number(e.at || 0), e.volume ?? 0.8, e.variant || 0); }
    }
  }
  onStatus?.("Mezclando…");
  return await ctx.startRendering();
}

export function audioBufferToWav(buf) {
  const ch = buf.numberOfChannels, len = buf.length * ch * 2 + 44;
  const out = new DataView(new ArrayBuffer(len));
  const w = (o, s) => { for (let i = 0; i < s.length; i++) out.setUint8(o + i, s.charCodeAt(i)); };
  w(0, "RIFF"); out.setUint32(4, len - 8, true); w(8, "WAVE"); w(12, "fmt ");
  out.setUint32(16, 16, true); out.setUint16(20, 1, true); out.setUint16(22, ch, true);
  out.setUint32(24, buf.sampleRate, true); out.setUint32(28, buf.sampleRate * ch * 2, true);
  out.setUint16(32, ch * 2, true); out.setUint16(34, 16, true); w(36, "data"); out.setUint32(40, len - 44, true);
  const chans = Array.from({ length: ch }, (_, i) => buf.getChannelData(i));
  let o = 44;
  for (let i = 0; i < buf.length; i++) for (let c = 0; c < ch; c++) { const s = Math.max(-1, Math.min(1, chans[c][i])); out.setInt16(o, s < 0 ? s * 0x8000 : s * 0x7fff, true); o += 2; }
  return new Blob([out], { type: "audio/wav" });
}
