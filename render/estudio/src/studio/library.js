// Biblioteca de audio real (Pixabay Content License: uso gratuito en vídeos y redes, sin atribución obligatoria).
const B = "https://media.base44.com/files/public/6af862101565c330cf06389f/";

export const MUSIC = {
  corporativo: ["0f8504ece_musica-corporativo-1.mp3", "52df029b1_musica-corporativo-2.mp3", "8b1cc5a2e_musica-corporativo-3.mp3", "f809ed883_musica-corporativo-4.mp3"],
  energetico: ["bc1e1c4ab_musica-energetico-1.mp3", "d26da0bae_musica-energetico-2.mp3", "b17095465_musica-energetico-3.mp3", "64c13d0f2_musica-energetico-4.mp3"],
  comedia: ["3e34d7957_musica-comedia-1.mp3", "8dfa643d2_musica-comedia-2.mp3", "7ceec2146_musica-comedia-3.mp3", "887b8e76b_musica-comedia-4.mp3"],
  lofi: ["57b0bc1ca_musica-lofi-1.mp3", "e4b1d2b20_musica-lofi-2.mp3", "c65911ebf_musica-lofi-3.mp3"],
  emotivo: ["b249783e4_musica-emotivo-1.mp3", "1d797f82b_musica-emotivo-2.mp3", "603f92eed_musica-emotivo-3.mp3"],
  tension: ["046e7c7ce_musica-tension-1.mp3", "f20137479_musica-tension-2.mp3"],
  tech: ["38134415e_musica-tech-1.mp3", "126a389f9_musica-tech-2.mp3", "8e0143105_musica-tech-3.mp3"],
};
export const MUSIC_LABELS = { corporativo: "Corporativo", energetico: "Energético", comedia: "Comedia", lofi: "Lo-fi", emotivo: "Emotivo", tension: "Suspense", tech: "Tecnología" };

export const SFX = {
  whoosh: [B + "0c76a0d77_sfx-whoosh-1.mp3", B + "ddb473aed_sfx-whoosh-2.mp3"],
  click: [B + "75ab67f5e_sfx-click-1.mp3", B + "89082e73c_sfx-click-2.mp3"],
  notificacion: [B + "0577a46a3_sfx-notificacion-1.mp3", B + "3b0640ae1_sfx-notificacion-2.mp3"],
  impacto: [B + "74fe40251_sfx-impacto-1.mp3", B + "9886efb73_sfx-impacto-2.mp3"],
  riser: [B + "e2b8f61bb_sfx-riser-1.mp3", B + "2384846b9_sfx-riser-2.mp3"],
  pop: [B + "43a46b5f9_sfx-pop-1.mp3", B + "87e6bfaf7_sfx-pop-2.mp3"],
  risas: [B + "6e335c57f_sfx-risas-1.mp3"],
  dinero: [B + "dfd59f8f1_sfx-dinero-1.mp3"],
  error: [B + "827421755_sfx-error-1.mp3"],
  tecleo: [B + "0d165d23d_sfx-tecleo-1.mp3"],
};
export const SFX_LABELS = { whoosh: "Whoosh", click: "Clic", notificacion: "Notificación", impacto: "Impacto", riser: "Subida de tensión", pop: "Pop", risas: "Risas", dinero: "Caja registradora", error: "Error", tecleo: "Tecleo" };

// "corporativo:2" → URL ; "corporativo" → primera pista
export function musicUrl(ref) {
  if (!ref) return null;
  const [style, n] = String(ref).split(":");
  const list = MUSIC[style];
  if (!list) return null;
  return B + list[Math.max(0, Math.min(list.length - 1, (Number(n) || 1) - 1))];
}
export const MUSIC_OPTIONS = Object.entries(MUSIC).flatMap(([k, l]) => l.map((_, i) => [`${k}:${i + 1}`, `${MUSIC_LABELS[k]} ${i + 1}`]));
