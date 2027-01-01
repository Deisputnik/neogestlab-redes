# Flujo de Rosendo (sin PC y sin Claude para producir y publicar)

**REGLA DEL SEGUNDO UNO (orden del dueño, 01/01/2027; todos los canales, personajes y formatos).** En el primer segundo el espectador tiene que notar que el vídeo es para ÉL: lo primero que se lee en pantalla (gancho o título fijo) y/o la primera frase le hablan de tú o nombran su situación («Si tienes…», «A ti también te…», «Tu móvil…», «¿Te ha pasado…?»). En escenas de ficción, el título fijo lleva el «tú» aunque el diálogo sea entre personajes. Vale igual para posts, carruseles y promos. Un gancho que no se dirige a nadie no vale.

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

## Ritmo: 3 al día por canal (orden del dueño, 22/12/2026)

- Horas punta en `publica.py` (`HORAS`, hora de Madrid): es 13:30, 19:00, 21:30; en 02:00, 18:00, 23:00 (12:00, 17:00 y 20:00 de la costa este de EE. UU.). Todos los días.
- Se produce y programa con 3 días de antelación (`ANTELACION`). Subir cuesta 1 unidad de cuota de YouTube (límite propio de 100 al día): 6 al día caben de sobra.
- Los guiones los repone la tarea programada «Rosendo · guiones» hasta cubrir 7 días (21 por idioma).
- Al tener seguidores, bajar el ritmo: quitar horas de `HORAS`.

## Planos y movimiento suave (22/12/2026)
- 8 planos: primer_plano, medio, lateral, lateral_der, contrapicado, picado, ojos, general (cámaras en `3d/estancia.blend`; las 4 nuevas las añade `3d/camaras_extra.py`).
- Poses de un plano nuevo: workflow «Rosendo · renderizar poses de un plano» (`poses.yml`, dispara a mano con `camaras` separadas por comas; en paralelo, ~10 min) o `python rosendo/piloto/poses.py <camara>` en local (~17 min). Se bajan los artefactos a `rosendo/poses/`.
- `monta.py`: boca y cabeza continuas (interpolación por flujo óptico entre poses, sin dobles contornos), balanceo suave de cabeza que depende de la energía de la voz, cortes cada ~2,7 s con fundido de 0,32 s entre planos (zoom que sigue), movimiento de cámara «in/out/pan» y balanceo de mano. Los planos que falten en `poses/` se ignoran.

## Montaje v3 (22/12/2026): más planos, transiciones con sonido y gancho del segundo 0
- **Planos:** cortes cada ~2,6 s (v3 inicial: 2 s; ajustado a menos cortes a petición del dueño) y 7 movimientos de cámara (acercar, alejar, barrido lateral, empuje, diagonal, giro, órbita). Estela de movimiento en lo rápido.
- **Dibujo más suave:** `suave()` quita el ruido del render al cargar cada pose (NLM), sin perder contornos; warp bicúbico.
- **Transiciones** (una por corte, nunca dos iguales seguidas salvo el fundido): fundido 55 %, barrido de cámara 18 %, golpe de impacto 15 %, destello 12 %. Cada una lleva su efecto de sonido propio, sintetizado en `piloto/sfx.py` (sin muestras ajenas ni licencias).
- **Gancho del segundo 0:** impacto sonoro, destello en los primeros fotogramas, cámara que arranca encima de la cara y se abre, sacudida, color con más chispa y el titular que entra de golpe y queda fijo.
- **Métricas:** cada vídeo guarda `montaje` en `agenda.json` (v3 desde hoy; sin campo = v2). `estadisticas.json` lo incluye para comparar visitas y retención entre versiones.

## Montaje v4 y rehechos (orden del dueño, 24/12/2026: más material y ganar seguidores)
- **Apertura distinta en cada capítulo** (`piloto/apertura.py`): 7 planos y 5 colores de titular que rotan por orden de publicación. El fotograma 0 va limpio, sin destello, porque muchas redes lo usan de portada.
- **«Sígueme»** en los últimos segundos (`sigue` en el guion para cambiar el texto). Limitador al final de la mezcla: el golpe del segundo 0 distorsionaba.
- **Rehechos** (`segundas.py`, `rehechos.json`): 3 al día (09:30, 11:30 y 16:30) en Instagram, TikTok y Facebook, con historia. Se rehace cada episodio en español a los 2 días de salir: misma voz (coste 0) con otro titular, otro plano, otros cortes, música nueva (swing, tango o misterio) y un 6 % más de ritmo. En YouTube no: su tope de subidas es para los nuevos.
- **Al escribir guiones nuevos:** añadir en `rehechos.json` → `versiones` el titular (2 líneas de 18 letras como mucho) y el título de su segunda versión. Lo que ya funciona en una red se apunta en `funciona`; lo atado a una fecha, en `no`.
- **Fotos** (`fotos.py`, `fotos.json`; orden del dueño, 24/12/2026): 2 al día (08:15 y 15:00) en Instagram y Facebook, con historia. Resumen del vídeo en una frase con guasa y aplicado a hoy, con el autor nombrado. La imagen dice «La idea, de X. El chiste, de Rosendo»: nunca se presenta como cita literal. Hay 28, hasta el 07/01/2027: **con cada guion nuevo se añade su frase**.

## Qué funciona (revisión del 24/12/2026; muestras pequeñas, orientativo)
- **Corto:** en YouTube, Facebook y TikTok de Neogest Lab, lo de menos de 45 s es lo que más se ve por hora (3 a 7 veces la media, 3-7 vídeos por red); en Instagram, lo de más de 60 s queda por debajo de la mitad de la media. Rosendo: 30-42 s, no más.
- **Arranque:** mejor un lío ya en marcha que una pregunta abierta (diferencia pequeña).
- **Tema:** dinero, vecinos y fechas señaladas (derrama, pularda, jamón) son los mejores de El Jambo. En Rosendo gana «Tu propósito dura 3 días» (587 en TikTok; el resto, 190-254).
- **Fallo común:** casi nadie comparte, guarda ni comenta. Por eso el «Sígueme» y las fotos, que son lo más fácil de compartir.

## Dibujo y montaje v5 (24/12/2026, orden del dueño)
- **Dibujo:** `3d/acabado.py` suaviza el modelo al cargarlo (cráneo rehecho en fino, chaqueta sin bultos, puño limpio) y le pone **dos muelas más**, una a cada lado al fondo de la fila de arriba. Poses a 1080x1920 (antes 810 estirado), 128 muestras: ~70 min en paralelo con `poses.yml`.
- **Mano:** se mueve como pieza rígida (`piloto/mano.py` saca su silueta en cada plano). Si se repintan las poses de un plano o se añade uno, **ejecutar también `mano.py <camara>`**.
- **Libro:** la mano lo rodea por fuera de la tapa (`acabado._mano_libro`). Para retocar solo esa zona: `piloto/parche.py <camaras>` (1-2 min por plano) y subir `REMONTAR`.
- **Cadera** (`acabado._pelvis`): asoma bajo la chaqueta, que se corta a la altura de la cintura (`_chaqueta`).
- **Cinco poses de cabeza** por plano (la 3 y la 4, a medio giro) para que dientes y gafas no se vean dobles. Repintar todo: `poses.yml` con `camaras` = las 8 y `guardar` = si (~2 h; guarda y remonta solo).
- **Piernas** (orden del dueño, 24/12/2026): de hueso, cruzadas en postura cómoda y con zapatillas de cuadros de estar por casa (`acabado._piernas`; retoque con `parche.py piernas <camaras>`). Cada vídeo lleva al menos un plano general para que se le vea entero.
- **Subtítulos:** palabra a palabra, con fondo suave, en el hueco libre de cada plano (`SUBY` en `monta.py`): nunca sobre cara, manos ni libro.
- **Segundo 0:** cinco entradas distintas (`apertura.ENTRADAS`), que se cruzan con 7 planos y 5 colores.
- `medios.py` → `REMONTAR`: subir esa hora cuando cambie el dibujo, para rehacer lo que aún dé tiempo.

## Perfiles y portadas, montaje v6 (25/12/2026, orden del dueño: perfiles más profesionales)
- **Portada de cada vídeo** (`portada()` en `monta.py`, fotograma 0): autor, titular grande y la cara debajo, todo dentro del recorte 3:4 de la rejilla de Instagram y TikTok (y de 240 a 1680). Antes se cortaba la primera línea del titular.
- **Fotos:** renglones parejos, sin palabras sueltas (`fotos.parte`).
- **Perfiles:** foto, portadas y textos en `canal/textos.md`. Hechos: YouTube español e inglés, Instagram, TikTok y Facebook. En Instagram se activó guardar las historias en el archivo, para poder hacer destacadas.
- **Instalaciones en GitHub:** siempre con `herramientas/instalar_apt.sh` (tope de tiempo y reintentos); una instalación colgada paró los vídeos 55 minutos el 25/12.

## Acabado de calidad (25/12/2026, aprobado por el dueño)
- `3d/calidad.py` se aplica después de `acabado.aplica()` en `poses.py`, `mano.py` y `parche.py`: contraluces, hueso con poro, sombras de contacto, ojos y lentes, pana y cuero, suelo sin puntos, cielo degradado y dos apliques. `canal_arte.py` (banner) no lo usa.
- Las 8 cámaras se repintaron el 25/12 (run 51804443391, ~3 h). Los vídeos que salen a partir del 27/12 en Instagram, TikTok y Facebook se remontaron con ellas; lo ya subido o en cola conserva el dibujo anterior.
- Vuelta atrás: poses anteriores en la rama `respaldo-rosendo-antes-calidad`; `git revert 49168955`, `git checkout origin/respaldo-rosendo-antes-calidad -- rosendo/poses`, subir `REMONTAR` en `medios.py` y lanzar `rosendo_medios.yml`.

## Comentarios en canales grandes (29/12/2026, orden del dueño)
- `rosendo/comentar.py` (workflow `rosendo_comentarios.yml`, lo lanza el Reloj 5 veces por la tarde-noche): mira lo recién subido por 25 canales en español y 25 en inglés (`comentarios/cuentas_*.json`), redacta con Gemini un comentario con la voz de Rosendo, lo puntúa y, si pasa, lo publica con el permiso de cada canal. Solo YouTube.
- Topes en el código: 5 al día por canal de Rosendo, 1 por cuenta ajena y día, 1 por canal y pasada, 60 min como mínimo entre dos. Sin enlaces, menciones, «sígueme», tacos, política, religión, salud ni dinero.
- Interruptor: `comentarios/config.json` → `activo`. Parada sola de 7 días si YouTube rechaza o retiene un comentario (`comentarios/estado.json`). Registro: `comentarios/registro.json`.
- **Apagado hasta que los dos permisos incluyan `youtube.force-ssl`.** Para renovarlos: mismo método del apartado «Secretos», en <https://developers.google.com/oauthplayground>, con los alcances `https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/youtube.force-ssl`, una vez por canal; se pega cada uno en <https://github.com/Deisputnik/neogestlab-redes/settings/secrets/actions>. Después: ejecutar el workflow con `prueba` marcada y, si dice «permiso de comentar: SÍ» en los dos, poner `activo: true`.
- Pruebas: `python3 rosendo/comentarios/comprobar.py` (simuladas) y el workflow con `prueba` (no publica).
