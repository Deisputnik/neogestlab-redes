# El Jambo en GitHub Actions · receta del estudio (29/11/2026, sin Base44)

Fuente de verdad del formato: `equipo/DIRECTIVA_VIGENTE.md` y `equipo/serie_jambo.md`. Este archivo es solo la receta técnica.
El episodio pasa de guion a mp4 renderizado y subido SOLO con Actions: ninguna sesión de Claude, ningún PC, ni Base44 (sin deploy, sin `upload_app_asset`, sin sandbox).

## Cadena (todo automático; la lanza el Controlador)
1. **Guion** → `guionista_gemini.yml` deja `equipo/guiones_gemini/pendientes/*.json` (el Controlador lo lanza si hay < 8).
2. **Montaje** → `herramientas/montar_episodio.py` (R6 del Controlador, sin LLM): crea `cola/<NNN>_jambo_<slug>/` con `guion.json` (con `giro` y `recuerdo`), `eps.json`, `post.json` (`cuando` en el siguiente hueco libre, `renderizado:false`, `motor:"estudio-actions"`) y mueve el guion a `procesados/`. Pasa `pre_entrega.py`; con ERRORES lo descarta con el motivo.
3. **Render** → `render_episodios.yml` (R7): `herramientas/estudio/gen_episodios.py` (eps.json → spec) + `render/estudio/` (Chrome sin pantalla + Mediabunny, máster −14 LUFS, pico < −1 dB) → mp4 y versión corta a la release «render» → `post.json`: `video_externo`, `tiktok.video_corto`, `motor_voz`, `_duracion_s`.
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

## Otras herramientas
- Promos de app y datos: `render_piezas.yml` (HyperFrames, `cola/<id>/spec.json`, `render/orquestar.mjs`). `gen_promos.py` (promos con clips de la Biblioteca de Base44) NO está portado al motor de Actions.
- Motor del estudio: `render/estudio/` (copia de `src/studio/*` de Neogest Studio sin el SDK de Base44; los clips, música y logo siguen en la CDN pública `media.base44.com`).
