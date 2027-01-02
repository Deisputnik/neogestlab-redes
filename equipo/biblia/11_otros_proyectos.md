# 11 · Proyectos separados de Neogest Lab

Versión del 28-12-2026. Cada proyecto tiene sus cuentas, sus reglas y su cola: no se mezclan.

| Proyecto | Qué es | Canal y cuentas | Repo y archivos | Marca Neogest |
|---|---|---|---|---|
| Neogest Lab | Apps, webs y su publicidad (categorías 1 a 10) | @neogestlab | `Deisputnik/neogestlab-redes` | Sí |
| Moneybaby | Canal infantil | @moneybabykids | `Deisputnik/moneybaby` · biblia propia en el proyecto (`claude/moneybaby/`) | No |
| Rosendo | Filosofía aplicada a hoy | https://www.youtube.com/@filosofiaenloshuesos | `rosendo/` en este repo | No (propuesta) |
| Matías, tu experto en IA | Cómo no picar en estafas con IA | https://www.youtube.com/@MatiasTuExpertoIA | `matias/` en este repo | No |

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

### Redes de «Filosofía en los huesos» (orden del dueño, 22/12/2026)

- **Facebook:** https://www.facebook.com/profile.php?id=61597613082766 creada el 22/12/2026. Short 1 publicado; 2, 3 y 4 programados el 22/12 (13:30, 19:00 y 21:30) y 6 y 7 el 23/12 (13:30 y 19:00), a la vez que en YouTube. Etiqueta de IA activada. «Compartir siempre reels en historia» activado. También 5 publicaciones con imagen (presentación fijada arriba, Diógenes, Sócrates, Marco Aurelio y pregunta al público) y «Compartir siempre publicaciones en historia» activado.
- **TikTok:** https://www.tiktok.com/@filosofiaenloshuesos (22/12/2026). Es una cuenta anterior del dueño convertida por decisión suya; sus vídeos antiguos están en «Solo yo», sin borrar. El usuario no se puede volver a cambiar hasta el 21/01/2027.
- **Instagram:** https://www.instagram.com/filosofiaenloshuesos/ (creada el 22/12/2026, perfil de empresa, etiqueta «Perfil generado con IA»). Reel 1 publicado; 5 reels y sus 5 historias programados el 22 y 23/12. También las mismas 5 publicaciones con imagen y sus 5 historias.
- **Vía de publicación:** Buffer, plan gratis (3 canales, 10 programados por canal). TikTok conectado el 22/12/2026: vídeo 1 enviado y 5 programados el 22 y 23/12 (13:30, 19:00 y 21:30; 13:30 y 19:00), con la etiqueta de IA. Instagram conectado el 22/12/2026: publica reels e historias en automático (cada historia cuenta como una de las 10 programadas). Facebook, sin conectar a Buffer. En TikTok las historias no están automatizadas. Zernio cobra por cuenta conectada y queda descartado para Rosendo mientras la regla sea «solo gratis».
- **Automático (22/12/2026):** `rosendo/redes.py` (`rosendo_redes.yml`) programa en Buffer cada episodio en Instagram, TikTok y Facebook a la hora de YouTube, con su historia 15 min después (en TikTok, no), y repite lo que falle. Vídeos: release «rosendo». Desde el 23/12/2026 lo lanza `reloj.yml` (producción 08:20, 14:20 y 20:20; vídeos 09:00 y 15:00; redes 09:20, 15:20, 20:50 y 22:50), porque el cron propio no se dispara en este repo.
- **Más material (orden del dueño, 24/12/2026):** 6 vídeos al día en Instagram, TikTok y Facebook: 3 nuevos y 3 rehechos (los que no despegan, con otro titular, plano, música y ritmo, sin coste). Cada capítulo abre con plano y portada distintos y pide seguir la cuenta. Detalle en `rosendo/FLUJO.md`.
- **Dos cuentas de Buffer:** la primera lleva Instagram y TikTok (secreto `BUFFER_API_KEY_ROSENDO_2`, puesto el 22/12/2026); la segunda, Facebook (secreto `BUFFER_API_KEY_ROSENDO`, puesto el 22/12/2026) y tiene 2 canales gratuitos libres como vía de reserva.
- Toda publicación nueva sale también en la historia de su red (categoría 7).
- **Perfiles profesionales (orden del dueño, 25/12/2026):** foto de estudio (verde en español, granate en inglés), portadas nuevas con el lema «Sabios antiguos, líos de hoy» y textos con gancho. Aplicado en los dos canales de YouTube, Instagram, TikTok y Facebook. Instagram tiene la destacada «Rosendo dice». Cada vídeo lleva portada propia que se lee entera en la rejilla del perfil. Textos e imágenes: `rosendo/canal/`. **Banner de vídeo (25/12/2026):** hecho para los dos canales (Rosendo en su biblioteca mueve la cabeza y se ríe; verde en español, granate en inglés; `rosendo/canal/banner_video.py`), pero YouTube aún no ofrece esa opción en ellos (la está activando por canales): los dos están subidos como vídeos ocultos en alta calidad (2560x1440), «Rosendo en su biblioteca (alta calidad)» y «Rosendo in his library (high quality)», para elegirlos en Studio → Personalización → Banner → Vídeo cuando aparezca (los primeros, sin «alta calidad» en el nombre, ya no se usan). Moneybaby tiene el suyo en su repo (`video/banner_video.py`).
- **Más calidad de dibujo (orden del dueño, 25/12/2026):** personaje y plató mejorados (`rosendo/3d/calidad.py`) y poses repintadas; detalle y vuelta atrás en `rosendo/FLUJO.md`.

## Matías, tu experto en IA (orden del dueño, 01/01/2027)

- **Concepto:** un solo personaje, el colega de barrio que sabe de móviles. Lenguaje de la calle, casos reales (INCIBE / Guardia Civil) y qué hacer. 30-45 s, vertical. Personalidad: `matias/personalidad.md`; flujo: `matias/LEEME.md`.
- **Regla del segundo uno** y cierre en bucle; lema «Que no te la cuelen». Toda publicación va marcada como creada con IA.
- **Imagen y voz:** personaje `matias` en `render/estudio` (dibujo de Felipe retocado); voz gratuita de Gemini. Sin ElevenLabs.
- **Redes:** YouTube @MatiasTuExpertoIA, Instagram y TikTok @matiasytuia, página de Facebook «Matías, tu experto en IA» (id 61598282944595). Nunca publica en las cuentas de Neogest Lab ni de Rosendo.
- **Automático:** `matias.yml` (YouTube) y `matias_redes.yml` (Buffer), desde `reloj.yml`. Faltan los secretos `YOUTUBE_REFRESH_TOKEN_MATIAS` y `BUFFER_API_KEY_MATIAS` (los pone el dueño).
- **Estado 02/01/2027:** 5 vídeos nuevos. TikTok: 1 publicado y 4 programados (3 y 4/01). Instagram: 2 publicados, 3 a razón de uno al día. YouTube: siguen programados los 5 anteriores (4-6/01), pendientes de cambiar. Facebook: sin publicar.
