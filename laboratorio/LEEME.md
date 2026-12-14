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
