# Audición de voces de ElevenLabs (respaldo de personajes) · 04/12/2026

Orden del dueño (04/12/2026, noche): gastar los créditos de ElevenLabs del ciclo (se renuevan el 14 de diciembre, «no tiene que quedar un solo crédito») sin comprar saldo ni subir de plan. **Esto es solo una audición: el respaldo NO está activo en los episodios.** Rosa, Felipe, Sindy y el Pintas siguen con sus voces de Gemini (`equipo/voz_gemini.json`) y Neo con Johnny. Ningún capítulo sale con voces nuevas sin que el dueño las oiga y elija antes.

Cómo se generó: workflow manual `audicion_eleven.yml` → `herramientas/audicion_eleven.py` (lista voces de la cuenta y de la biblioteca compartida de ElevenLabs, se queda con español de España, puntúa cada ficha frente a la descripción del personaje en `equipo/serie_jambo.md` §5 y `equipo/voz_gemini.json`, y genera con cada candidata la misma réplica real de los guiones 562/569; el Pintas con el mismo ceceo y alargue que ya hace el repo, solo en el texto del TTS). Los mp3 están en la release `audicion-eleven`. Coste previsto ≈ 800-1.000 créditos (tope duro 1.500), apuntados en `equipo/control/eleven_gasto.json` (tipo `audicion`).

Para elegir: el dueño oye los mp3 y dice, por ejemplo, «Rosa la 2, Felipe la 1…»; si ninguna convence se repite la audición con otras candidatas (cada ronda ≈ 800-1.000 créditos).

## Tabla de la audición

<!-- TABLA -->
| Personaje | Candidata | Enlace directo al mp3 | ID de voz | Origen · acento · edad | ¿Enlace responde? |
|---|---|---|---|---|---|
| Rosa | 1 · Emma - Fierce, Intense & Eloquent | https://github.com/Deisputnik/neogestlab-redes/releases/download/audicion-eleven/rosa_1_emma-fierce-intense-eloquent.mp3 | `tbfu7H6JPPlpF9clW89V` | biblioteca · latin american · middle_aged | sí |
| Rosa | 2 · Kaisa - Strong and authoritative | https://github.com/Deisputnik/neogestlab-redes/releases/download/audicion-eleven/rosa_2_kaisa-strong-and-authoritative.mp3 | `2Yg0KQ858zsEJOsoPmT2` | biblioteca · standard · middle_aged | sí |
| Rosa | 3 · Sekar - Sassy and Dramatic | https://github.com/Deisputnik/neogestlab-redes/releases/download/audicion-eleven/rosa_3_sekar-sassy-and-dramatic.mp3 | `33CcLXrtC3da6JgG9rLB` | biblioteca · standard · middle_aged | sí |
| Felipe | 1 · David - Andalus Accent | https://github.com/Deisputnik/neogestlab-redes/releases/download/audicion-eleven/felipe_1_david-andalus-accent.mp3 | `LG5CpCuzWTE7pUsAnHo2` | biblioteca · peninsular · young | sí |
| Felipe | 2 · Pepe Joker - Spain Spanish | https://github.com/Deisputnik/neogestlab-redes/releases/download/audicion-eleven/felipe_2_pepe-joker-spain-spanish.mp3 | `VS8EG6AwAt596OVil44L` | biblioteca · peninsular · middle_aged | sí |
| Felipe | 3 · Charlie - Deep, Confident, Energetic | https://github.com/Deisputnik/neogestlab-redes/releases/download/audicion-eleven/felipe_3_charlie-deep-confident-energet.mp3 | `IKne3meq5aSn9XLyUdCD` | cuenta · australian · young | sí |
| Sindy | 1 · Corinna Core - Grounding & Honest | https://github.com/Deisputnik/neogestlab-redes/releases/download/audicion-eleven/sindy_1_corinna-core-grounding-honest.mp3 | `gVOibprogMfmHVVyo5r6` | biblioteca · standard · middle_aged | sí |
| Sindy | 2 · Elowen - Elf | https://github.com/Deisputnik/neogestlab-redes/releases/download/audicion-eleven/sindy_2_elowen-elf.mp3 | `3bMMFnv44fDwVPsFtKwZ` | biblioteca · british · young | sí |
| Sindy | 3 · Jade - Edgy and Nonchalant | https://github.com/Deisputnik/neogestlab-redes/releases/download/audicion-eleven/sindy_3_jade-edgy-and-nonchalant.mp3 | `FCYF8vBfwu11whOhvb94` | biblioteca · american · middle_aged | sí |
| Jambo (el Pintas) | 1 · Gaspar - Raspy, Grumpy Spanish Man | https://github.com/Deisputnik/neogestlab-redes/releases/download/audicion-eleven/jambo_1_gaspar-raspy-grumpy-spanish-ma.mp3 | `nMvZRihyU408YNgNXHuX` | biblioteca · peninsular · old | sí |
| Jambo (el Pintas) | 2 · Helmut - Clear, Warm and Powerful | https://github.com/Deisputnik/neogestlab-redes/releases/download/audicion-eleven/jambo_2_helmut-clear-warm-and-powerful.mp3 | `sAGvECw4aXyojkGBisG4` | biblioteca · andalusian · middle_aged | sí |
| Jambo (el Pintas) | 3 · Marcos Peralta - Andalusian Spanish | https://github.com/Deisputnik/neogestlab-redes/releases/download/audicion-eleven/jambo_3_marcos-peralta-andalusian-span.mp3 | `dncccyXjHgbGwM56DeeS` | biblioteca · andalusian · middle_aged | sí |

Réplicas de prueba (la misma para las tres candidatas de cada personaje; texto exacto enviado al TTS entre comillas):

- **Rosa** · cola/562_jambo_termostato_grados_congelados (Rosa, enfado) · «No me consta ningún radiador. Y si existe, es una herencia recibida.»
- **Felipe** · cola/562_jambo_termostato_grados_congelados (Felipe, chulea) · «Lo vi en un vídeo: el frío conserva. Por eso los pobres duramos tanto.»
- **Sindy** · cola/562_jambo_termostato_grados_congelados (Sindy, ironía) · «Yo ya no tirito, Felipe: vibro. Me llaman al móvil y ni lo noto.»
- **Jambo (el Pintas)** · cola/569_jambo_baliza_v16_coche (el Pintas, susurra) · «Vendo balizaz, colegaa. Cuarenta tengoo. Dame algo, por miz hijooz.» (ceceo y alargue solo en el texto del TTS; el guion dice «Vendo balizas, colega. Cuarenta tengo. Dame algo, por mis hijos.»)

Generada el 04/12/2026 17:57 UTC · caracteres gastados: 807 · saldo del ciclo antes: 22298 (api) · después: 22190 (api).
Voces vistas: 25 en la cuenta, 1157 en la biblioteca, 949 de español de España. Las candidatas de la biblioteca se han AÑADIDO a la cuenta (no gasta créditos) con el nombre `audicion-<personaje>-<voz>`; las que el dueño no elija se pueden quitar desde «Mis voces».
<!-- /TABLA -->

## Diseño del respaldo ElevenLabs (NO implementado; para cuando el dueño elija las voces)

**Reglas**
1. **Un capítulo va entero con un reparto**: o entero con el de Gemini o entero con el de ElevenLabs. Nunca mezclado dentro del mismo capítulo (las voces de Rosa, Felipe, Sindy y el Pintas no se alternan entre motores). **Neo siempre es Johnny**, en los dos repartos.
2. **Gemini manda**: ElevenLabs solo se usa para los capítulos que Gemini no pueda cubrir ese día (cuota de voz agotada: `_espera_voz` por cuota; hoy ≈ 6 capítulos al día, `voz_capacidad.py`). Un capítulo ya generado con Gemini no se rehace con ElevenLabs.
3. **Elección por capítulo, al renderizar**: en `herramientas/voces_para_cola.py`, si Gemini responde «sin cuota» para ese capítulo y `node render/eleven_gasto.mjs puede respaldo <coste>` da 0, el capítulo pasa a `motor_voz: "voz_eleven"` (todas sus réplicas, menos Neo, con ElevenLabs); en otro caso espera como hasta ahora. La decisión se guarda en `post.json` (`motor_voz`) y no cambia en reintentos.
4. **Caché por hash**, igual que Neo: `eleven_<voz>_<sha1(voz+ajustes+texto)>.mp3` con `actions/cache` (clave `eleven-respaldo-…`), una réplica = un archivo; ni los reintentos ni la versión corta de TikTok gastan dos veces. El gasto se apunta en `eleven_gasto.json` tipo `respaldo`.
5. **Presupuesto**: prioridad 3 (tras Neo y promos); solo gasta lo que sobre sobre el saldo real de la API (`render/eleven_gasto.mjs`, tipo `respaldo`, con la reserva de Neo y promos que se encoge a 0 el 13/12). Sin saldo, el capítulo espera con su motivo; no cambia a edge-tts ni a otra voz.
6. **Texto**: las réplicas de ElevenLabs van con el mismo texto que Gemini (guion en ortografía normal); el Pintas con ceceo y alargue solo en el texto del TTS; sin la emoción `emo` como estilo (ElevenLabs no la recibe como Gemini): se cuida con `stability`/`style` (0,4 / 0,35, los de Neo) y signos de puntuación.
7. **Activación**: un único interruptor en `equipo/voz_gemini.json` (`respaldo_eleven.activo`, por defecto `false`) y las 4 voces elegidas por el dueño (`respaldo_eleven.voces`). Hasta que el dueño lo apruebe, no existe ningún camino que use estas voces.
8. **Calidad y control de audio**: pasan por los mismos controles (Whisper, silencios, LUFS) que el reparto de Gemini; un capítulo rechazado por voz se rehace con el mismo reparto, nunca mezclando.

**Cuántos capítulos extra al día para dejar el saldo a cero el 13/12 por la noche** (estimaciones; se recalcula cada día con el saldo real de la API)

- Saldo a 04/12 ~19:00 (Madrid): 39.756 − 17.458 = **22.298** créditos. Renovación el 14/12: quedan ≈ 9,2 días hasta el 13/12 23:59.
- Neo en los capítulos de Gemini: ≈ 138 caracteres por capítulo × 6 al día ≈ 830/día → ≈ 7.600 hasta el 13/12.
- Promos y demos (Martin): previsión de `eleven_ciclo.json` 300/día → ≈ 2.800.
- Audición: ≈ 800-1.000 (el valor real queda en la tabla de arriba).
- **Sobrante para respaldo** ≈ 22.298 − 7.600 − 2.800 − 1.000 ≈ **10.900** créditos.
- Coste de un capítulo ENTERO con ElevenLabs ≈ 700 caracteres (capítulo 569: 697 caracteres de réplicas, de los que ≈170 son de Neo; la media de Neo es ≈ 138, el resto del reparto ≈ 520-560).
- **Capítulos extra** = sobrante / 700 ≈ 15-16 hasta el 13/12 → **≈ 1,7 al día**, es decir, 2 al día los primeros días y el resto el último día según el saldo.
- Fórmula diaria (para el cálculo automático): `extra_hoy = floor((saldo_real − 138·6·días_restantes − promos_por_dia·días_restantes) / (700 · días_restantes))`, con mínimo 0; el último día (`días_restantes ≤ 1`) se gasta todo lo que quede en capítulos enteros de ElevenLabs.
- **No comprobado**: que la cadena (Guionista → montaje → render → Calidad → publicación) pueda producir 1-2 capítulos más al día sin saturarse, y que los capítulos extra tengan hueco de publicación sin pisar la frecuencia acordada de la serie. Si no cabe, el sobrante se queda sin gastar antes que forzar la publicación.
