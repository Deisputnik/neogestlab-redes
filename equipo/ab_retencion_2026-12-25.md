# A/B de retención: hueco tras la primera frase (desde el 25/12/2026)

**Hipótesis (NO demostrada).** En YouTube la audiencia aguanta hasta el segundo 4 y cae entre el 4 y el 8. Tras la primera frase hay un silencio de voz de 0,5-1 s; puede que ahí se vaya gente. Punto de partida: 50 % de la audiencia perdida en 9,6 s.

**De dónde sale el hueco.** Margen del audio de ElevenLabs (`eleven_neo.mjs`, +0,15 s y la cola real de la voz) + `pad` 0,35 s de la escena (`gen_episodios.py`) + `offset` 0,05 s de la réplica siguiente.

**Cambio (uno solo).** Capítulos del Jambo **pares = B**: ese silencio queda en 0,2 s (`render/estudio/scripts/ab_pausa.mjs`, medido sobre el audio real, umbral -40 dB). **Impares = A**: sin cambios. Lo ya renderizado, promos, recortes y «¿Sabías que?» no se tocan. La versión corta del mismo episodio sigue su variante. Si la primera escena lleva risa o la segunda no tiene voz, el episodio queda fuera (no se cuenta).

**Cómo se mide.** `post.json` → `ab_pausa` ("A"/"B") y `ab_hueco_s` (medido) → `datos/aprendizaje.json` y `datos/retencion.json`. `retencion.py` resume A contra B (`ab_pausa` en el JSON y sección en `equipo/retencion_semana.md`): retención a 8 s y segundo en que se pierde el 50 %, con N por variante. No concluir hasta **8 episodios medidos por variante**. Con N así de pequeño el resultado es orientativo: tema y gancho pesan mucho.

**Apagar.** `equipo/control/ab_pausa.json` → `"activo": false` (todos vuelven a A desde el siguiente render).

**Revertir.** Revertir el commit de la PR `ab-retencion-2026-12-25`. Si gana B, decidir aparte si pasa a ser el comportamiento fijo.

## Seguimiento 31/12/2026
- **Salud de B: correcta.** 7 episodios B renderizados con voz real (687, 693, 695, 698, 699, 700, 706; hueco medido 0,2 s): `control_audio.json` aprobado y sin bloqueos, la primera frase aparece íntegra en la transcripción de Whisper, y Calidad los aprueba (93-96). Ninguno rechazado por el audio del arranque; la prueba no frena renders. Interruptor: `activo: true`.
- **Medidas: A n=0, B n=0** (mínimo 8 por variante). Solo hay 2 piezas de la prueba publicadas (681 = A, 685 = B); las otras 11 siguen en `cola/`.
- **Bloqueo para medir:** `datos/retencion.json` usa la foto de YouTube Studio del 19/12 (anterior al inicio de la prueba) porque faltan los secretos `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET` y `YOUTUBE_REFRESH_TOKEN`. Sin ellos ninguna pieza A/B tendrá curva y la prueba no puede decidirse. Hace falta que el dueño los reponga, o una foto nueva de YouTube Studio con las piezas publicadas.

## Seguimiento 02/01/2027
- **Bloqueo de datos resuelto:** `datos/retencion.json` (01/01) ya usa la API de YouTube Analytics (74 vídeos con curva); dejan de hacer falta los secretos o la foto de Studio.
- **Medidas (≥200 visualizaciones y curva): A n=1** (retención a 8 s 64,8 %, 50 % perdido en 12,0 s), **B n=0**. Mínimo: 8 por variante; sin decisión posible. B publicada: solo la 685 (sin curva/visualizaciones suficientes aún); las otras 7 B renderizadas siguen en `revision/`, sin publicar.
- **Salud de B:** sin renders B nuevos desde el 31/12 (siguen los 7 ya comprobados, hueco 0,2 s, sin rechazos por audio del arranque). La prueba no frena renders. Interruptor: `activo: true`.
- **Siguiente hipótesis:** no se abre ninguna hasta cerrar esta (solo una prueba activa) ni hasta tener datos de ≥8 piezas por variante para comparar mejores/peores.

