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

### Texto exacto sin IA y voz por línea (15/12/2026)
- Modo `literal` (en la app: «Mi texto exacto (sin IA)», solo en formato capítulo): las líneas del dueño son las escenas palabra por palabra; Gemini no interviene. Payload: `lineas: [{h, v, t, emo, vz}]`. No se añade ningún final: acaba cuando acaban las líneas.
- `vz` = voz elegida para esa línea (hombre, hombre_grave, mujer, mujer_joven, mujer_mayor y México/Argentina/Colombia/Chile). Solo suena en el borrador (edge-tts, gratis): `laboratorio/gen_borrador.py` la aplica a esa línea. El editor de escenas de un vídeo ya hecho también permite cambiarla por línea. Con voces elegidas el «definitivo» (ElevenLabs) queda desactivado.
- Probado el 15/12/2026 con las 13 voces en un episodio de 14 escenas (2 min 14 s en total, 88 s de render).

## Series propias con todos los personajes (15/12/2026)
- Toda serie propia dispone de TODOS los personajes de siempre (`ORIGINALES_SERIE` en `episodio.py`: Jambo, Rosa, Felipe, Sindy, Padre, Concha, Neo, con su dibujo y su voz) más los nuevos que cree el dueño en esa serie. Pausar o cambiar el rol de uno de siempre dentro de una serie viaja en `personajes` (con `nuevo: false`) y solo afecta a esa serie.
- Voces gratuitas del borrador para personajes nuevos y por línea: España (5), México, Argentina, Colombia y Chile (`VOCES_NUEVAS` en `gen_borrador.py`).
- Prueba: `labser00005` (Rosa, Felipe y Jambo + Manolo nuevo con voz mexicana, Sindy pausada): sin avisos, 36,9 s.

## Decorados con foto y decorado por escena (15/12/2026)
- La app sube la foto a Base44 (URL pública) y la guarda en `LabDecorado`; el payload lleva `decorados: [{slug,url}]` y cada escena/línea puede llevar `set` (`salon3d`, `cocina3d`… o `foto_<slug>`).
- `laboratorio/episodio.py::aplicar_decorados` valida los sets; `laboratorio/decorados_foto.py` descarga la foto (solo https y host base44), la recorta a 9:16 y la convierte a dibujo (OpenCV, gratis) en `render/estudio/dist/decorados3d/foto_<slug>_dia|noche.png`; un paso final borra esos PNG para que no entren en la caché.
- `gen_borrador.py` y `gen_definitivo.py` (nuevo) inyectan en memoria `parche_decorados.py` (admite `foto_*` y sube a 8 los cambios de estancia) sin tocar `herramientas/estudio/gen_episodios.py`.
- `isSet3d` del motor acepta `foto_<id>`. Probado con render real (labfoto00001).

## Prueba de voz por línea y cambios en bloque (15/12/2026)
- Botón «Oír» en cada escena: la app (`pedirVoz`) lanza `.github/workflows/laboratorio_voz.yml` (edge-tts gratis, ~40 s, workflow aparte que NO comparte cola con los renders) y `laboratorio/voz_prueba.py` genera la línea con la MISMA función de voz del borrador (`gen_episodios.py` sin modificar: voz del personaje o la elegida para la línea, emoción y ritmo por frases). El mp3 `voz_<id>.mp3` va a la release «laboratorio» y se borra a las 24 h; el id es un hash de (texto, personaje, emoción, voz), así que repetir la misma línea suena al instante.
- Solo suena la voz gratuita del borrador; la definitiva (ElevenLabs) no se puede oír sin gastar cuota.
- Panel «Cambiar en todas las escenas» (solo app): sustituir un personaje por otro, y poner voz, emoción o decorado en todas; no toca el final fijo de Jambo y Neo.
- `laboratorio/voces_lab.py`: tabla única de voces gratuitas (la usan gen_borrador.py y voz_prueba.py).

## Voz de ElevenLabs por personaje nuevo (15/12/2026)
- En la app: Personajes → crear/editar → «Voz de ElevenLabs (montaje final)». La lista sale de `laboratorio_voces_eleven.yml` (gratis; deja `voces_eleven.json` en la release `laboratorio`).
- Se guarda como `voz_eleven` en LabPersonaje → `personajes_extra[slug].voz_eleven` → `parche_decorados.py` la mete en `RE_CFG["voces"]` solo en el definitivo. `eleven_cuenta_extra.py` cambia de cuenta si la elegida no ve esa voz.
- Decorados de foto elegidos en Ajustes (`preset.set = foto_<slug>`) se imponen en `episodio.py` tras normalizar.

## Cara desde una foto (15/12/2026)
- App: Personajes → crear/editar → «Cara desde una foto». La foto se sube a Base44 (enlace público), `laboratorio_cara.yml` (OpenCV, gratis) mide piel, pelo, peinado, barba, bigote y gafas con `cara_lib.py` y rellena el editor de aspecto; deja `cara_<id>.json/.png` en la release (se borran a las 24 h).
- Opcional «Usar esta cara dibujada como cabeza»: guarda `aspecto.cara_url`. En el render, `cara_dibujo.py` (tras `decorados_foto.py`) deja `dist/caras/<slug>.png`; `characters.js` (`registrarPersonajes`/`precargarCaras`/`drawHuman`) pinta esa cabeza y abre la boca del motor al hablar. Solo personajes de `personajes_extra`: el flujo no se toca.
- OpenCV fijado a <5 (la 5 no trae cascadas Haar). Probado con render real (job pruebacara01).
