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
