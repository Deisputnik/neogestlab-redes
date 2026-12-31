// PLANOS AUTOMÁTICOS del dibujo pulido (orden del dueño 31/12/2026: «ajustar los planos a calidad»). Lógica pura, sin canvas.
// Reglas: quien habla, en plano medio o primer plano; general solo para situar (arranque, corto); primer plano en el remate,
// en los gritos/sustos y en la reacción justo en el golpe; plano de dos cuando hay dos en escena; se cambia de plano cuando
// cambia quien habla o la emoción. Un "plano" escrito en el guion (scene.plano) manda.
// También dice QUIÉN está presente, para que los personajes actúen según quién tengan delante.

const FUERTES = new Set(["grita", "enfado", "sorpresa", "miedo", "asco", "llora", "rie"]);

/** Encuadres: zoom de los personajes y dónde queda (fracción del alto) la coronilla. */
export const ENCUADRES = {
  general: { z: 1, cima: null, subs: 0.925 },
  dos: { z: 1.4, cima: 0.285, subs: 0.91 },
  medio: { z: 1.62, cima: 0.235, subs: 0.918 },
  primerplano: { z: 2.3, cima: 0.225, subs: 0.918 },
};
export const CIMA_PERSONAJE = 0.87;   // altura de la coronilla sobre los pies, en alturas de personaje (ch)

const habla = (s) => (s?.voice?.speaker === "telefono" ? null : s?.voice?.speaker || null);
const finVoz = (s) => (s.voice ? (s.voice.offset ?? 0.25) + (s.voice.duration || 0) : 0);

/** Personajes que «están delante» en la escena i: los suyos y los de las escenas vecinas de la misma estancia. */
export function presentes(spec, i) {
  const sc = spec.scenes || [], set = sc[i]?.background?.set, out = new Set();
  for (let j = Math.max(0, i - 3); j <= Math.min(sc.length - 1, i + 3); j++) {
    if (sc[j]?.background?.set !== set) continue;
    for (const c of sc[j].characters || []) out.add(c.who);
  }
  return out;
}

function base(spec, i) {
  const s = spec.scenes[i], n = (s.characters || []).length;
  if (s.plano && ENCUADRES[s.plano]) return s.plano;
  if (n >= 3) return "general";
  if (n === 2) return "dos";
  if (s.respuesta_a) return "medio";
  if ((s.characters || [])[0]?.telefono) return FUERTES.has(s.emo) ? "primerplano" : "medio";
  if (s.golpe === "remate" || FUERTES.has(s.emo)) return "primerplano";
  // sin emoción fuerte: se alterna con el plano anterior del mismo personaje
  for (let j = i - 1; j >= 0; j--) {
    const a = spec.scenes[j];
    if (a.respuesta_a || !(a.characters || []).length) continue;
    if (habla(a) === habla(s)) return base(spec, j) === "medio" ? "primerplano" : "medio";
    break;
  }
  return "medio";
}

/** Plano de la escena i en el instante lt: {plano, foco: quién se encuadra (null = el grupo)}. */
export function planoEn(spec, i, lt) {
  const s = spec.scenes[i], chars = s.characters || [], quien = habla(s);
  let plano = base(spec, i), foco = chars.length === 1 ? chars[0].who : null;
  const primera = i === 0 && !s.plano;
  if (primera && lt < 1.15) return { plano: "general", foco: null };
  // reacción en primer plano justo en el golpe: al acabar la frase se corta a quien escucha
  if (!s.plano && chars.length === 2 && (s.risa === true || s.golpe === "remate") && quien && lt > finVoz(s) + 0.05) {
    const otro = chars.find((c) => c.who !== quien);
    if (otro) return { plano: "primerplano", foco: otro.who };
  }
  // contestan por teléfono: primero la escucha en plano medio y en el golpe, su cara
  if (!s.plano && s.respuesta_a && chars.length === 1 && lt > s.duration * 0.52) plano = "primerplano";
  return { plano, foco };
}
