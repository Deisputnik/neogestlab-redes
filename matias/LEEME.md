# Matías, tu experto en IA (proyecto propio, aparte de Neogest Lab y de Rosendo)

**REGLA DEL SEGUNDO UNO:** el gancho y la primera frase hablan de tú al espectador.

- Canal: YouTube «Matías, tu experto en IA» (@MatiasTuExpertoIA), cuenta ajreparcion.
- Temas: detectar estafas con IA, protegerse, qué no hacer, usar bien la IA. Noticias solo con fuente oficial (INCIBE / Guardia Civil).
- Un solo personaje: el dibujo de `personaje/` (no se generan dibujos nuevos con ElevenLabs).
- ElevenLabs, solo voces.
- Flujo (como el resto): `genera_guiones.py` / `guiones/*.json` → `voz.py` → `monta.py` → `publica.py` (revisión y programación, código de Rosendo) desde `matias.yml`, lanzado por el Reloj.
- Nuevo vídeo: añadir el guion en `guiones/` y su entrada `pendiente` en `agenda.json`.
- Prueba sin subir: ejecutar `matias.yml` con `probar=<slug>`.
- Falta para publicar: secreto `YOUTUBE_REFRESH_TOKEN_MATIAS` (lo crea el dueño).

## Cambio del 02/01/2027 (manda sobre lo anterior)
- Dibujo: el de Felipe retocado (gafas verde azulado, sudadera azul con escudo, vaqueros) en `render/estudio` (personaje `matias`). El dibujo 2D anterior queda rechazado.
- Voz: la gratuita de Felipe (Gemini, `voice_8cpbu1bdppu8`, `GEMINI_API_KEY`). No se usa ElevenLabs.
- Montaje: motor del Jambo (`matias/monta.py` -> `render/estudio/scripts/render.mjs`). Prueba: workflow matias.yml con `probar=<slug>`.
- Publicación PARADA hasta el visto bueno del dueño (agenda en «parado», sin línea en el Reloj).

## Estado 02/01/2027 (tarde de trabajo)
- Aprobados y renderizados 5 vídeos (01 voz, 02 número nuevo, 03 videollamada, 04 palabra secreta, 05 segunda mano). Anteriores 03 y 05 en `reserva/`.
- Cada guion define su aviso inicial en `llamada` (titulo, quien, botones).
- Publicación: agenda en `parado` a propósito. Falta autorización del canal (secreto `YOUTUBE_REFRESH_TOKEN_MATIAS`, o canal conectado en vidIQ). Si se programan por fuera, poner `programado` con `video_id` para que `publica.py` no los resuba.
- 02/01/2027: los 5 Shorts programados a mano en Studio (4, 5 y 6 de enero), marcados «IA: sí» y «no es para niños»; IDs en `agenda.json`. Canal con foto, banner, descripción, país, palabras clave y ajustes de subida. Falta: verificación por teléfono (dueño), Instagram y TikTok.
- Toda publicación va marcada como creada con IA.

## Publicado el 02/01/2027 (vídeos nuevos)
- TikTok @matiasytuia: 01 publicado; 02-05 programados a mano (3 y 4/01). Etiqueta de IA puesta. Permiso de guardado para programar: concedido por el dueño.
- Instagram @matiasytuia: 01 y 02 publicados con etiqueta de IA y primer comentario; 03-05, uno al día (3, 4 y 5/01) desde Chrome.
- YouTube: siguen programados los 5 anteriores (4-6/01). Cambiarlos por los nuevos necesita el Chrome con la cuenta ajreparcion o `YOUTUBE_REFRESH_TOKEN_MATIAS`.
- Facebook: pendiente (mismo Chrome, o Buffer con `BUFFER_API_KEY_MATIAS`).

## Biblioteca de movimientos (orden del dueño, 02/01/2027)
- Google Flow se usa SOLO para crear movimientos nuevos, una vez. Los capítulos se montan en GitHub con `monta_clips.py` (ffmpeg), sin Flow y sin ElevenLabs.
- Plantillas en `personaje/movimientos/` (720×1280, 8 s, Veo 3.1 Lite, imagen inicial `personaje/matias.png`): base, sorpresa, stop, explica, senala.
- La música es «Sneaky Snitch», Kevin MacLeod (incompetech.com), CC BY 4.0: el crédito va en la descripción.
- Pendiente del visto bueno: decorado de estudio, y cambiar `publica.py` a `monta_clips.py`.
