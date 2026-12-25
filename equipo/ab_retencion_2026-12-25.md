# A/B de retención: hueco tras la primera frase (desde el 25/12/2026)

**Hipótesis (NO demostrada).** En YouTube la audiencia aguanta hasta el segundo 4 y cae entre el 4 y el 8. Tras la primera frase hay un silencio de voz de 0,5-1 s; puede que ahí se vaya gente. Punto de partida: 50 % de la audiencia perdida en 9,6 s.

**De dónde sale el hueco.** Margen del audio de ElevenLabs (`eleven_neo.mjs`, +0,15 s y la cola real de la voz) + `pad` 0,35 s de la escena (`gen_episodios.py`) + `offset` 0,05 s de la réplica siguiente.

**Cambio (uno solo).** Capítulos del Jambo **pares = B**: ese silencio queda en 0,2 s (`render/estudio/scripts/ab_pausa.mjs`, medido sobre el audio real, umbral -40 dB). **Impares = A**: sin cambios. Lo ya renderizado, promos, recortes y «¿Sabías que?» no se tocan. La versión corta del mismo episodio sigue su variante. Si la primera escena lleva risa o la segunda no tiene voz, el episodio queda fuera (no se cuenta).

**Cómo se mide.** `post.json` → `ab_pausa` ("A"/"B") y `ab_hueco_s` (medido) → `datos/aprendizaje.json` y `datos/retencion.json`. `retencion.py` resume A contra B (`ab_pausa` en el JSON y sección en `equipo/retencion_semana.md`): retención a 8 s y segundo en que se pierde el 50 %, con N por variante. No concluir hasta **8 episodios medidos por variante**. Con N así de pequeño el resultado es orientativo: tema y gancho pesan mucho.

**Apagar.** `equipo/control/ab_pausa.json` → `"activo": false` (todos vuelven a A desde el siguiente render).

**Revertir.** Revertir el commit de la PR `ab-retencion-2026-12-25`. Si gana B, decidir aparte si pasa a ser el comportamiento fijo.
