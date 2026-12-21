# 11 · Proyectos separados de Neogest Lab

Versión del 21-12-2026. Cada proyecto tiene sus cuentas, sus reglas y su cola: no se mezclan.

| Proyecto | Qué es | Canal y cuentas | Repo y archivos | Marca Neogest |
|---|---|---|---|---|
| Neogest Lab | Apps, webs y su publicidad (categorías 1 a 10) | @neogestlab | `Deisputnik/neogestlab-redes` | Sí |
| Moneybaby | Canal infantil | @moneybabykids | `Deisputnik/moneybaby` · biblia propia en el proyecto (`claude/moneybaby/`) | No |
| Rosendo | Filosofía aplicada a hoy | https://www.youtube.com/@filosofiaenloshuesos | `rosendo/` en este repo | No (propuesta) |

## Rosendo (orden del dueño 21/12/2026)

- **Canal:** https://www.youtube.com/@filosofiaenloshuesos («Filosofía en los huesos», antes «Dei Sputnik»). Cuenta de Google: en la copia privada del proyecto, no en este repo público.
- **Concepto:** Rosendo, un esqueleto con gafas de intelectual, cuenta una situación de hoy y la responde con la idea de un gran pensador. Vertical, 45-60 s.
- **Imagen:** 3D real y de calidad. Plató y personaje permanentes en `rosendo/3d/`; no se regeneran.
- **Flujo:** usa todo el flujo ya existente (voces Gemini, guionista, Calidad, subida a YouTube y reloj), con cola propia (`rosendo/cola/`) y un permiso de YouTube por canal (`YOUTUBE_REFRESH_TOKEN_ROSENDO_ES` y `_EN`). Nunca publica en las cuentas de Neogest Lab.
- **Contenido:** cada idea lleva autor, obra y pasaje comprobados; sin fuente no sale. Nada de salud mental, medicación, leyes, dinero ni política. Se marca el uso de IA y la descripción dice «Rosendo es un personaje de ficción creado con IA».
- **Pendiente:** canal en inglés; secretos de YouTube de los dos canales. Publicación automática montada: `rosendo/FLUJO.md`.

### Visto bueno y personalidad (21/12/2026)

- Aprobados por el dueño: nombre «Filosofía en los huesos», foto, portada, textos y plató. Comprobado el 21/12/2026: ningún canal de YouTube con ese nombre en la búsqueda y @filosofiaenloshuesos sin ocupar.
- Personalidad y voces: `rosendo/personalidad.md`.
- Voz elegida (21/12/2026): Gemini `Fenrir` (voz 4). 3 Shorts montados en castellano y en inglés, con música original (rosendo/piloto/musica.py). Textos en rosendo/canal/publicacion.md. Canal en castellano montado como @filosofiaenloshuesos y Canal en inglés «Philosophy to the Bone» (@philosophytothebone). Estreno el 21/12/2026. Desde el 22/12/2026, 3 Shorts al día por canal en horas punta (es 13:30, 19:00 y 21:30; en 12:00, 17:00 y 20:00 de la costa este de EE. UU., hora de Madrid 18:00, 23:00 y 02:00); se bajará el ritmo al tener seguidores; manda rosendo/agenda.json.
