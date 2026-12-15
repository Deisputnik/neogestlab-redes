# Laboratorio de Vídeo (14/12/2026)

App privada de Base44 «Laboratorio de Vídeo» + este motor. **Aislado del flujo de publicación**: nada de aquí toca `cola/`, `plan.json`, la parrilla, Calidad ni `equipo/`.

- `guion.py`: prompt / guion / cambio en texto -> `spec.json` (el mismo formato que `render/build.mjs`). Usa Gemini (claves del repo, gratis); sin claves reparte por frases.
- `voz_lab.mjs`: borrador = edge-tts (gratis). Definitivo = ElevenLabs, con tope por vídeo (2.500 caracteres) y dentro del saldo que el repo deja a promos; si no se puede, ESPERA (no baja de motor en silencio).
- `render_lab.mjs`: fondos de imagen/vídeo normalizados, `render/build.mjs` + HyperFrames, música de `musica/` con ducking, masterizado a -14 LUFS. Sube a la release `laboratorio` (se limpia a los 30 días).
- Workflow: `.github/workflows/laboratorio_render.yml` (solo `workflow_dispatch`, sin cron, grupo de concurrencia propio).
- Estado de cada vídeo: `<job>.estado.json` en la release (`ok`, `error`, `duracion`, `post`, `atribucion`...).
- Sin cambios en `render/`, `herramientas/` ni en otros workflows.

## Personajes y dibujo (14/12/2026)
- Pantalla **Personajes** de la app: rol, comportamiento y coletillas por personaje (se suman a la ficha original; «Volver al original» las borra), pausar/reanudar (Jambo y Neo no se pausan) y personajes nuevos (aspecto y tipo de voz). Todo viaja en `personajes` del payload; el flujo de producción no lo ve.
- Personajes nuevos: solo en borradores (voces gratis edge-tts). En definitivo se bloquea hasta tener voz de ElevenLabs.
- `gen_borrador.py` inyecta voz gratis para el padre y los nuevos sin tocar `gen_episodios.py`; `inyectar_extra.py` pasa `personajes_extra`/`calidad_dibujo` al motor.
- **Dibujo mejorado**: interruptor en ajustes del formato (`preset.calidad = "mejorada"`). Solo añade luz cálida/sombra fría al personaje; el diseño y el movimiento no cambian.

## Actualización 15/12/2026
- Botones de publicación por red (Instagram, TikTok, YouTube Shorts, Facebook): `laboratorio_publicar.yml` + `publicar_redes.py` (preparar textos / publicar). La publicación directa no pasa por los topes diarios del flujo.
- Editor de aspecto completo de personajes nuevos (ojos, párpados caídos, ojos rojos, parche, barba, manchas, sombreros, gafas, pendientes, lazo, auriculares, mascarilla, cuello, ropa, orejas, cabeza, altura). Verificado con render `labasp00004`.
- Roles «en prueba»: los ajustes de un personaje de la serie valen para todos los capítulos nuevos hasta «Dejar cambios» o «Revertir».
- Series propias: `episodio.py` ya acepta `serie` (tipo «propia») en el payload; falta la pantalla de series en la app (entidad LabSerie, proyectos y personajes por serie).
- En modo `spec` el aspecto/voz de personajes nuevos se refresca desde el payload.

### Series propias y mini-biblia (15/12/2026)
- Pantalla **Series** de la app: cada serie (temática, tono, directrices, cierre fijo, hashtags) tiene sus propios vídeos, personajes y fórmulas; el selector de arriba cambia la serie activa. «El Jambo que sabe» es la de siempre y no se toca.
- El payload lleva `serie` (`tipo: "propia"`) y `personajes`: el guion lo escribe Gemini solo con el reparto de esa serie; el cierre fijo se rueda como escena `remate` con su reparto (la escena `cierre` es la de Felipe + Neo de El Jambo).
- `estado.json` lleva `serie` y los hashtags de la serie; `publicar_redes.py` los usa en lugar de los de El Jambo.
- **Mini-biblia**: botón «Biblia» en Series (copiar o descargar .md) con lo vigente: temática, reglas, reparto, cambios en prueba y directrices comunes. Para llevarla a la biblia general se sube a los documentos del proyecto.
