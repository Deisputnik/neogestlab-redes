# Flujo de Rosendo (sin PC y sin Claude para producir y publicar)

1. Guion: `rosendo/guiones/<slug>.json` (ES) y `<slug>_en.json` (EN), con fuente comprobada.
2. Agenda: una entrada por vídeo en `rosendo/agenda.json` con `estado: "pendiente"`.
3. `.github/workflows/rosendo.yml` (diario y al cambiar la agenda): voz → montaje → subida programada lunes, miércoles y viernes a las 19:00 (España).
4. Solo sube si el permiso es del canal indicado en `agenda.json`. Sin secreto, ese idioma se salta.

## Secretos (repo → Settings → Secrets and variables → Actions)
Ya existen: `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `GEMINI_API_KEY*`.
Faltan (solo el dueño los crea y pega; nunca en un chat ni en un fichero):
- `YOUTUBE_REFRESH_TOKEN_ROSENDO_ES` (canal @filosofiaenloshuesos)
- `YOUTUBE_REFRESH_TOKEN_ROSENDO_EN` (canal en inglés)

Cómo sacar cada uno: <https://developers.google.com/oauthplayground> → rueda de ajustes → «Use your own OAuth credentials» (el mismo cliente del canal NeogestLab) → alcance `https://www.googleapis.com/auth/youtube` → autorizar eligiendo EL CANAL de Rosendo que toque → «Exchange authorization code for tokens» → copiar el Refresh token al secreto.

## Ritmo de la voz y cómo rehacer un vídeo (21/12/2026)

- Orden del dueño: sin huecos entre frases y con entusiasmo. `voces/episodio.py` lo aplica a todo episodio nuevo (estilo enérgico, silencios recortados a 0,22 s y control de que la voz dice el guion). No volver a usar pausas largas.
- Para sustituir un vídeo programado que aún no ha salido: en `agenda.json` poner `"estado": "rehacer"` y borrar sus ficheros en `voces/episodios/`. Sube la versión nueva y deja la anterior privada y sin programar (no la borra).
