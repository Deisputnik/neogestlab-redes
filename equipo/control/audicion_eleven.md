# Audición de voces de ElevenLabs (reparto principal del mes) · 04/12/2026

Órdenes del dueño (04/12/2026, noche): primero, gastar los créditos del ciclo hasta el día 14; después, con el plan subido a **121.000 créditos al mes desde la renovación del 14/12/2026** (clonación profesional, audio a 192 kbps): «pasamos todo a Eleven de momento durante un mes». Hasta el 14/12 sigue el ciclo de 39.756 (17.458 gastados a 04/12 ~19:00, quedaban 22.298) y se gasta ENTERO porque ya está pagado; si se agota antes, el dueño renueva por su cuenta y el sistema no compra nada: al llegar a 0 las piezas esperan. ElevenLabs pasa a ser la voz PRINCIPAL de todo el reparto durante un mes (hasta el **04/01/2027**, revisable) y Gemini queda de reserva. Se mantiene «no se compra saldo extra»: los créditos adicionales de pago por uso no se usan jamás. **Esto es solo la audición: el reparto nuevo NO está activo en los episodios.** Rosa, Felipe, Sindy, Concha y el Pintas siguen con sus voces de Gemini (`equipo/voz_gemini.json`) y Neo con Johnny hasta que el dueño oiga los mp3 y elija. Ningún capítulo sale con voces nuevas sin que las oiga antes.

Cómo se generó: workflow manual `audicion_eleven.yml` → `herramientas/audicion_eleven.py` (lista voces de la cuenta y de la biblioteca compartida de ElevenLabs, se queda con voces cuyo PROPIO acento es de España —peninsular, castellano o andaluz—, puntúa cada ficha frente a la descripción del personaje en `equipo/serie_jambo.md` §5 y `equipo/voz_gemini.json`, y genera con cada candidata la misma réplica real de los guiones 562/569/552; el Pintas con el mismo ceceo y alargue que ya hace el repo, solo en el texto del TTS). mp3 a 192 kbps si la API lo permite con este plan (la tabla dice el formato real). Los mp3 están en la release `audicion-eleven`. Coste ≈ 1.000 créditos (tope duro 1.500), apuntados en `equipo/control/eleven_gasto.json` (tipo `audicion`). La primera ejecución (12 muestras, 807 créditos) coló voces de acento no español y se repitió con el filtro corregido.

Para elegir: el dueño oye los mp3 y dice, por ejemplo, «Rosa la 2, Felipe la 1…»; si ninguna convence se repite la audición con otras candidatas (cada ronda ≈ 1.000 créditos).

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

## Diseño del cambio: ElevenLabs como voz principal un mes (NO implementado; se activa solo cuando el dueño elija voces)

**Reglas**
1. **Un capítulo va entero con un solo reparto**: o entero con ElevenLabs o entero con Gemini; nunca mezclado dentro del mismo capítulo. **Neo siempre es Johnny**, en los dos repartos.
2. **ElevenLabs manda hasta el 04/01/2027 (revisable)**; **Gemini es la reserva**: un capítulo pasa a Gemini entero solo si ElevenLabs no puede (saldo del plan agotado, 401/429, error de voz). Nunca edge-tts ni otra voz: si ninguno puede, el capítulo espera (`_espera_voz`).
3. **Elección por capítulo, al generar las voces** (`herramientas/voces_para_cola.py`): si `voz_gemini.json` → `eleven_principal.activo` es `true` y `node render/eleven_gasto.mjs puede episodios <coste del capítulo>` da 0 (éxito), el capítulo usa `motor_voz: "voz_eleven"` (todas las réplicas salvo Neo con las voces elegidas por el dueño en `eleven_principal.voces`); en otro caso, el reparto de Gemini como hasta ahora. La decisión se guarda en `post.json` y no cambia en los reintentos.
4. **Caché por hash**, igual que Neo: `eleven_<voz>_<sha1(voz+ajustes+texto)>.mp3` con `actions/cache`; una réplica = un archivo; los reintentos y la versión corta no gastan dos veces. Gasto en `eleven_gasto.json` (tipo `episodios`, prioridad 1: el reparto completo cuenta como episodio).
5. **Presupuesto**: la fuente de verdad es el saldo de la API (suscripción). Total por ciclo en `eleven_ciclo.json`: 39.756 hasta el 14/12 y 121.000 desde entonces. Freno duro al llegar al saldo del plan: ni pago por uso ni compra de saldo; a 0, el capítulo espera. Prioridad: 1 capítulos enteros (incluye Neo), 2 promos y demos (Martin), 3 audiciones.
6. **Texto**: mismo texto que Gemini (ortografía normal); el Pintas con ceceo y alargue solo en el texto del TTS; ElevenLabs no recibe `emo` como estilo: se cuida con `stability`/`style` (0,4 / 0,35, los de Neo) y puntuación. Salida mp3 a 192 kbps si el plan lo admite (con respaldo a 128).
7. **Activación**: un único interruptor `eleven_principal.activo` (por defecto `false`) y las voces elegidas por el dueño. Hasta entonces no existe ningún camino que use las voces de esta audición. Si el dueño no elige, no se activa.
8. **Calidad y control de audio**: los mismos controles (Whisper, silencios, LUFS) que con Gemini; un capítulo rechazado por voz se rehace con el mismo reparto, nunca mezclando. Pasado el mes (04/01/2027) se revisa: volver a Gemini o renovar la orden.

**Cuántos capítulos al día con reparto ElevenLabs para vaciar el ciclo actual antes del 14/12** (estimaciones; se recalcula cada día con el saldo real de la API)
- Saldo a 04/12 ~19:00: 39.756 − 17.458 = **22.298**; las dos audiciones gastan ≈ 1.800 (807 la primera, ≈ 1.000-1.100 la segunda) → ≈ **20.400** para el 05/12 (sin contar lo que Neo gaste mientras tanto; dato real = la API).
- Un capítulo entero con ElevenLabs ≈ 700 caracteres (569: 697); un capítulo con Gemini cuesta solo el Neo ≈ 138. Promos y demos ≈ 300/día. Días hasta la renovación desde el 05/12 a las 00:00: 9.
- Presupuesto diario = (S − promos × d) / d = (20.400 − 2.700) / 9 ≈ **1.970 créditos/día**.
- Con T capítulos/día en total, x con reparto ElevenLabs y T − x con Gemini: 700·x + 138·(T − x) = 1.970 → **x = (1.970 − 138·T) / 562**. A T = 6 (ritmo actual de Gemini) → **x ≈ 2 capítulos/día con ElevenLabs y 4 con Gemini**; sin Gemini (todo ElevenLabs): 1.970 / 700 ≈ **2,8 capítulos/día**; más de 2,8 al día con ElevenLabs no cabe en el saldo aunque se dejara de producir con Gemini.
- Fórmula general para cada día: `x_hoy = floor(((saldo_real − promos_por_dia·días_restantes) / días_restantes − 138·T) / 562)` (mínimo 0); el último día se gasta todo lo que quede en capítulos enteros de ElevenLabs. Cada día que tarde la activación sube la cifra: p. ej. con el mismo saldo y 6 días restantes (activando el 08/12), x ≈ 4 con T = 6.
- Desde el 14/12 (plan de 121.000 al mes, ≈ 112.000 tras promos y audiciones): ≈ 160 capítulos enteros al mes ≈ **5 al día** si se gasta el plan entero.
- **No comprobado**: que la cadena (Guionista → montaje → render → Calidad → publicación) y el ritmo acordado de la serie admitan 2-3 capítulos más al día con ElevenLabs en cuanto se aprueben las voces; si no caben, el sobrante se queda sin gastar antes que forzar la publicación (el dueño ha dicho que lo pagado debe gastarse, así que se avisaría en el informe).
