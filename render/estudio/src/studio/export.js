// Exportación a MP4 (H.264 + AAC) en el navegador con Mediabunny (WebCodecs).
import { Renderer } from "./engine";
import { mixProject } from "./audio";

// Mediabunny y el codificador AAC salen de npm (versiones fijadas en package.json), no de esm.sh: así el render no depende de un CDN.
import * as MB from "mediabunny";
import { registerAacEncoder } from "@mediabunny/aac-encoder";

export async function exportMp4(spec, { onProgress, onStatus, quality = "alta", signal } = {}) {
  if (typeof VideoEncoder === "undefined") throw new Error("Este navegador no permite exportar vídeo. Usa Google Chrome o Edge actualizados.");
  if (!(await MB.canEncodeAudio("aac"))) {
    onStatus?.("Activando codificador AAC…");
    registerAacEncoder();
  }
  const fps = spec.fps || 30;
  const canvas = document.createElement("canvas");
  const r = new Renderer(canvas, spec);
  onStatus?.("Cargando imágenes y vídeos…");
  await r.prepare();
  const audio = await mixProject(spec, { onStatus });

  const output = new MB.Output({ format: new MB.Mp4OutputFormat({ fastStart: "in-memory" }), target: new MB.BufferTarget() });
  const bitrate = quality === "maxima" ? 16_000_000 : quality === "media" ? MB.QUALITY_MEDIUM : MB.QUALITY_HIGH;
  const video = new MB.CanvasSource(canvas, { codec: "avc", bitrate, keyFrameInterval: 2 });
  output.addVideoTrack(video, { frameRate: fps });
  const aud = new MB.AudioBufferSource({ codec: "aac", bitrate: 192_000 });
  output.addAudioTrack(aud);
  await output.start();
  await aud.add(audio);
  aud.close();

  const frames = Math.ceil(r.total * fps);
  onStatus?.("Renderizando fotogramas…");
  for (let i = 0; i < frames; i++) {
    if (signal?.aborted) { await output.cancel(); throw new Error("Exportación cancelada"); }
    const t = i / fps;
    await r.syncVideos(t, { exact: true });
    r.draw(t);
    await video.add(t, 1 / fps);
    if (i % 5 === 0) onProgress?.(i / frames);
  }
  video.close();
  onStatus?.("Cerrando archivo…");
  await output.finalize();
  onProgress?.(1);
  return new Blob([output.target.buffer], { type: "video/mp4" });
}
