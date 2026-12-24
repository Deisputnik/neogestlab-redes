# Rosendo: personalidad (orden del dueño, 21-12-2026)

- **Muy culto.** Catedrático de ultratumba: lo ha leído todo y lo cuenta como un cotilleo.
- **Habla al espectador de tú, a la cara.** Nunca «hola a todos».
- **Carácter:** cascarrabias cariñoso, sarcástico, se ríe de estar muerto.
- **Lenguaje vulgar de vez en cuando** (coño, joder, hostia), sin perder el hilo: 1 o 2 por Short. Nunca contra personas ni colectivos o creencias, nunca en título, miniatura o descripción, nunca dentro de una cita.
- **Tono fijo (orden del dueño, 24/12/2026: «me encanta»):** filosofía + actualidad + ironía, las tres en cada guion.
- **Segundo 1 (orden del dueño, 24/12/2026):** la primera frase llama la atención **directamente al espectador, de tú**, ya en sus primeras palabras. Nunca se empieza contando la vida de otro.
- **Que no parezca siempre el mismo vídeo:** el tipo de arranque rota y nunca se repite en dos guiones seguidos: pillada («te he visto…»), reto («te reto a…»), pregunta incómoda, orden («¡suelta ese móvil!»), acusación con pruebas («seis tazas en tu mesa…»), aviso («esta noche vas a…»). Tampoco se repiten las dos primeras palabras de otro guion.
- **Coherencia:** un solo hilo. La situación del arranque es la misma que explica el filósofo, vuelve en el «tú hoy» y se cierra en el remate. Si al quitar el arranque la historia se entiende igual, el arranque no vale.
- **Fuentes reales:** autor, obra y pasaje. Sin fuente comprobada, no sale.
- **Coletilla (propuesta):** «Anda, siéntate. Yo ya no tengo prisa.»

Estructura del Short: gancho (0-3 s) · historia real · la idea · tú hoy · remate y pregunta.

## Voz (elegida por el dueño, 21-12-2026)
**Voz 4 «vivaracho»:** Gemini TTS `Fenrir`, con el estilo de `guiones/01_golondrina.json`. Una petición por episodio.

## Hacer un episodio
1. Guion en `guiones/<slug>.json` (frases, gancho, rótulos de fuente, citas comprobadas).
2. Voz: en la rama `rosendo/voces`, escribir el slug en `voces/episodio.txt` y hacer push.
3. Montaje: `python3 piloto/monta.py <slug>`. Las poses de `poses/` ya están pintadas y se reutilizan.

<!-- FORMULA:INICIO (lo escribe herramientas/entrenador.py; no editar a mano) -->
## Qué dicen las métricas (léelo antes de escribir)
Base: 6 vídeos de los últimos 60 días valorados contra los de su canal en esas fechas. Son datos, no órdenes: mandan las reglas del dueño y el formato.
HAZ (demostrado): nada todavía.
LOS QUE MÁS: «Diógenes contra el cajón de los cables. Diógenes vio a un ni» (1,2×) · «800 contactos y nadie para la mudanza. Las tres clases de am» (1,2×) · «Ni el emperador de Roma quería madrugar. Suena la alarma y e» (1,0×)
LOS QUE MENOS: «No mandes ese audio al grupo de vecinos. Enfadarse es fácil.» (0,96×) · «Te han dejado en visto y Sócrates se ríe. Saludas y no te co» (0,99×) · «Tu propósito dura 3 días (y Aristóteles lo sabía). Un día bu» (0,99×)
<!-- FORMULA:FIN -->
