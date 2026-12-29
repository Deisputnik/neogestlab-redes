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
Base: 115 vídeos de los últimos 60 días valorados contra los de su canal en esas fechas. Son datos, no órdenes: mandan las reglas del dueño y el formato.
HAZ (demostrado): nada todavía.
PISTAS (sin demostrar; úsalas para desempatar):
- más: Pensador «Aristóteles»: 2,9 veces las visitas del resto (6 vídeos frente a 27).
- más: Arranque «pulla al espectador»: 2,3 veces las visitas del resto (6 vídeos frente a 27).
- menos: Arranque «historia en marcha»: 0,57 veces las visitas del resto (22 vídeos frente a 11).
PRUEBA EN MARCHA: Con arranque «pulla al espectador» se ve más de lo normal. Al menos 1 de cada 2 guiones nuevos debe llevar arranque «pulla al espectador» (valor interno: pulla al espectador). Van 2 de 6.
LOS QUE MÁS: «Ya no te sabes ni un teléfono (y Platón lo vio venir). La es» (8,0×) · «800 contacts and nobody to carry your couch» (8,0×) · «Tu propósito dura 3 días (y Aristóteles lo sabía)» (6,0×)
LOS QUE MENOS: «Te están robando la tarde: aviso de Séneca. Guardamos nuestr» (0,12×) · «Kant contra las estrellitas de las reseñas. La pereza y la c» (0,12×) · «¿A que no aguantas cinco minutos sin móvil? Toda la desgraci» (0,12×)
AL LEER LOS GUIONES (hipótesis de una IA, sin medir):
- acierto: Arrancar interpelando al espectador con un problema físico cotidiano y concreto, como la mudanza del sofá en el vídeo de los contactos.
- acierto: Usar llamadas de atención agresivas y directas en la primera frase para enganchar inmediatamente, como la apelación al gimnasio en el vídeo del propósito.
- acierto: Conectar una tensión moderna urgente con la cita filosófica justo tras el gancho inicial, como al frenar el audio en el vídeo del mensaje.
- error que no hay que repetir: Publicar resúmenes esquemáticos con citas bibliográficas en lugar de un guion narrado, como ocurre en las versiones peor valoradas del propósito de enero.
- error que no hay que repetir: Enredarse en discusiones internas y reflexiones largas antes de lanzar la enseñanza principal, como se observa en el guion sobre Marco Aurelio y madrugar.
- idea: Probar aperturas que detengan en seco una acción cotidiana impulsiva mediante una orden directa, imitando el patrón del vídeo de la nota de voz.
- idea: Introducir la filosofía moral partiendo de dilemas de conveniencia material entre amigos, replicando la estructura del guion de los contactos y el sofá.
<!-- FORMULA:FIN -->
