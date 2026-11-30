# El Jambo en GitHub Actions · receta del estudio (29/11/2026, sin Base44)

Fuente de verdad del formato: `equipo/DIRECTIVA_VIGENTE.md` y `equipo/serie_jambo.md`. Este archivo es solo la receta técnica.
El episodio pasa de guion a mp4 renderizado y subido SOLO con Actions: ninguna sesión de Claude, ningún PC, ni Base44 (sin deploy, sin `upload_app_asset`, sin sandbox).

## Cadena (todo automático; la lanza el Controlador)
1. **Guion** → `guionista_gemini.yml` deja `equipo/guiones_gemini/pendientes/*.json` (el Controlador lo lanza si hay < 8).
2. **Montaje** → `herramientas/montar_episodio.py` (R6 del Controlador, sin LLM): crea `cola/<NNN>_jambo_<slug>/` con `guion.json` (con `giro` y `recuerdo`), `eps.json`, `post.json` (`cuando` en el siguiente hueco libre, `renderizado:false`, `motor:"estudio-actions"`) y mueve el guion a `procesados/`. Pasa `pre_entrega.py`; con ERRORES lo descarta con el motivo.
3. **Render** (en paralelo desde el 29/11/2026, ver abajo) → `render_episodios.yml` (R7): `herramientas/estudio/gen_episodios.py` (eps.json → spec) + `render/estudio/` (Chrome sin pantalla + Mediabunny, máster −14 LUFS, pico < −1 dB) → mp4 y versión corta a la release «render» → `post.json`: `video_externo`, `tiktok.video_corto`, `motor_voz`, `_duracion_s`.
4. **Ciclo** descarga `video_externo`, remasteriza y publica tras el visto bueno de Calidad. Piezas rechazadas o sin vídeo y vencidas las borra el Controlador (R9).
A mano: `gh workflow run render_episodios.yml -f pieza=<carpeta de cola/>`. En local: `cd render/estudio && npm ci && npx vite build`, y `python3 herramientas/estudio/gen_episodios.py eps.json /tmp/jb` + `node scripts/render.mjs /tmp/jb/<n>.json /tmp/jb/<n>.mp4 --final` (necesita Google Chrome y ffmpeg).

## Formato (lo que Calidad comprueba)
- **Duración real 45-70 s** (≈ 140-170 palabras en 10-11 réplicas); `render_episodios` anota `_duracion_s` en `post.json`.
- **Apertura en frío**: escena del gancho con `titulo_fijo` (≤ 10 palabras) en grande desde el fotograma 0 → casa por fuera 1,6 s sin texto → episodio en 2-3 estancias (`salon2`, `cocina2`, `portal`, `terraza`, `dormitorio`, `bar`, `calle`; nuevos 3D opcionales, imagen fija día/noche: `salon3d`, `cocina3d`, `dormitorio3d`, `bano3d`, `pasillo3d`, se regeneran con `node render/estudio/scripts/decorados3d.mjs`; el generador mete el plano de la casa entre ellas) → remate de Neo → **promo de empresa de 3 s** como último plano (logo 2026 + «Pide tu prueba gratuita»). Sin créditos de reparto, sin casa al cierre.
- **Subtítulos** palabra a palabra, logo 2026 y «By Neogest Lab»; música Pixabay «comedia» con ducking (rota por episodio); **−14 LUFS**, pico ≈ −1 dB, silencios ≤ 0,6 s.
- **Expresividad por `emo`** (`grita`, `enfado`, `sorpresa`, `ironia`, `chulea`, `cansado`, `susurra`, `miedo`, `llora`, `rie`, `seco`, `pregunta`, `normal`): `gen_episodios.py` parte cada réplica en frases y da a cada una su entonación; `p`, `a`, `plano`, `set`, `sello` y `risas` se copian tal cual del guion al `eps.json`.
- **Versión corta TikTok** (≤ 25 s: gancho + hasta 3 golpes + remate, sin casa ni promo): `gen_episodios.py` escribe `<NNN>_corto.json` y el workflow la sube sola.
- Voz que pase el control: cifras en letra, cero inglés, sin «IA» en la voz, ningún nombre propio como primera palabra de frase, nada de `equipo/voz_palabras_dificiles.json`, Jambo ≤ 10 palabras por réplica.

## Voces
- **Neo = ElevenLabs Johnny** con el secreto `ELEVENLABS_API_KEY`. Tope de episodios **23.000 caracteres/mes** (promos/datos con Martin 6.500, reserva 500; total 30.000), contado en `equipo/control/eleven_gasto.json` y limitado además por el saldo real (`user_read`, límite − 500); caché de frases por hash entre pasadas y reintentos (`render/eleven_gasto.mjs`, `render.mjs`).
- **Resto del reparto** (Rosa, Felipe, Sindy, Jambo, Conchaquetón): voces Gemini de `equipo/voz_gemini.json` en `cola/<id>/voces/<NNN>_voces.json` + `<NNN>_<i>.mp3` (`herramientas/voces_para_cola.py`, `motor_voz: "voz_disenada"`). Se guardan por episodio y guion en la release «voces» y solo se regeneran si cambia el texto; lote por hora de salida, una petición por personaje (≈5; 10/día por modelo × 2). Variable `CASA_VECTORIAL=1|2` cambia los planos de casa entre estancias por el set dibujado o los quita.
- **Regla del dueño: nunca otra voz.** edge-tts NO es respaldo. Sin clave, saldo, 401/429 o cuota de Gemini el episodio queda con `_espera_voz: "<motivo>"` (+ `_espera_voz_desde`) en `post.json`, sin subir `_intentos_render`; el orquestador pasa al siguiente y se reevalúa al cambiar el mes, el saldo, la clave o la cuota. El Controlador lo trata como pieza en espera (no dispara R7 ni R9 antes de su hora + 12 h) y ESTADO.md muestra el motivo.

## Render en paralelo (29/11/2026): 3 jobs
1. `voces` (un solo job): `voces_para_cola.py` (Gemini; rondas de reparación solo de lo que falta, hasta 12 tandas, 19 min, cuota 14/pasada y 20/día) → `preparar_listos.py`: para los episodios con voces completas genera a Neo con `render/estudio/scripts/pregenerar_neo.mjs` (misma caché, contador y presupuesto que `render.mjs`; la lógica común está en `eleven_neo.mjs`) y deja `/tmp/listos/<id>/{voces,eleven-cache}` (artefacto `listos`) y la salida `ids` (JSON).
2. `render` (matriz sobre `ids`, `max-parallel: 8`, `fail-fast: false`, un episodio por job): descarga `listos`, `NEO_PREGENERADO=1 node render/orquestar_episodios.mjs <id>` (render.mjs con `ELEVEN_SOLO_CACHE=1`: nunca paga ni toca el contador; frase sin pre-generar = el episodio espera) → mp4 a la release «render» y artefacto `claves-<id>`.
3. `guardar` (un solo job, `if: always()`): aplica los artefactos `claves-voces` y `claves-<id>` uno a uno sobre el main actual con `aplicar_claves_render.py` (8 reintentos; rama `rescate/` si falla) y mezcla los contadores por máximo.
- `episodios_pendientes.py`: una espera de Gemini se reintenta a los 12 min si queda cuota hoy (25 si no). R7 del Controlador también lanza si un episodio en espera de Gemini ya tiene sus voces completas en la release «voces».
- Tiempo estimado con 4 episodios: ~18 min por pasada antes y ~17 ahora; con un reintento de voces ~57 min antes y ~26 ahora (sin los 25 min de espera). Con 8 episodios ~24 min → ~18. Estimaciones no medidas.
- `render_piezas.yml` (promos/datos) NO se reparte: `voz.mjs` gasta ElevenLabs y apunta el contador dentro de cada job, y el contador se mezcla por máximo (en paralelo se perdería gasto); tampoco hay paso de voces previo que lo evite.

## Otras herramientas
- Promos de app y datos: `render_piezas.yml` (HyperFrames, `cola/<id>/spec.json`, `render/orquestar.mjs`). `gen_promos.py` (promos con clips de la Biblioteca de Base44) NO está portado al motor de Actions.
- Motor del estudio: `render/estudio/` (copia de `src/studio/*` de Neogest Studio sin el SDK de Base44; los clips, música y logo siguen en la CDN pública `media.base44.com`).

## Decorados 3D (30/11/2026)
- **Cómo se eligen**: el id de la estancia es el `set` de la escena del eps.json (`salon3d`, `cocina3d`, `dormitorio3d`, `bano3d`, `pasillo3d`; `gen_episodios.py` ya los acepta en `ESTANCIAS`). El motor (`render/estudio/src/studio/decorados3d.js`, `esNoche3d`) escoge `_dia` o `_noche`: 1.º `luz:"noche"|"dia"` en el fondo si viene; 2.º la hora de salida en Madrid (`hour`: noche de 20:00 a 06:59); 3.º `night`. Sin nada, día.
- **Calidad**: PNG de 1620×2880 (1,5×) para que el zoom de cámara (hasta ~1,8×) no pixele; el primer término (puf, zapatillas, cestas, alfombrillas, sombras de contacto, luz de ventana/charcos de lámpara) va horneado en el PNG. Los personajes son busto anclado abajo (pies al 97 % del alto) y no tapan el rótulo «NEOGEST LAB» de cada estancia.
- **Regenerar**: `cd render/estudio && npm ci && node scripts/decorados3d.mjs [id ...] [--modo dia|noche]` (Chrome + ffmpeg); luego `npx vite build` (render.mjs solo compila si no hay `dist/`).
- **Añadir otra estancia**: función `E.<id>` en `render/estudio/scripts/decorados3d/escenas.js`, id en `ESTANCIAS` de `decorados3d.mjs` y en `SETS_3D` de `src/studio/decorados3d.js`, regenerar, y añadirla a `ESTANCIAS` de `gen_episodios.py` y `guionista_gemini.py`.
- **Título de capítulo**: el motor pinta «CAPÍTULO N» + título en el plano de la casa (escena ≥ 1) si el spec trae `capitulo` y `titulo_capitulo` (o `scene.capitulo={n,titulo}`); `gen_episodios.py` debe copiarlos del eps.json al spec.
- **Risas**: si alguna escena del spec trae `risa`, la risa (sfx `risas`) solo suena/se pinta en las de `risa:true`; sin el campo en ninguna, comportamiento anterior. `gen_episodios.py` debe copiar `risa` del golpe a la escena.
