# Personajes nuevos: cómo activarlos (25/12/2026, rama `lab-dibujos`)
Dibujados en `render/estudio/src/studio/characters.js` (`ojopollo`, `anfeta`, `ruskis`, `nino`). Ningún guion puede usarlos todavía. La madre de Felipe no se dibuja.
Orden acordado: Ojo Pollo, Anfeta, Ruskis; después niño y madre. Uno a uno, con el visto bueno del dueño (dibujo y voz):
1. Dibujo: ya está en `main` (commit 77bcd601).
2. Voz: apuntar la elegida en `equipo/voz_gemini.json` → `voces.<id>` (muestras en la rama `voces/audicion-nuevos`, `laboratorio/audicion_nuevos/`; `resultado.json` dice id de voz y número de clave con la que se diseñó).
   Comprobar ANTES un render de prueba: la voz diseñada solo la ve la clave con la que se creó, y el motor de ElevenLabs no la tiene (un capítulo nunca mezcla motores).
3. Añadir el id a `PERSONAJES_VALIDOS` (`guionista_gemini.py`), `PERSONAJES` (`hilo_guion.py`), la lista de «h» del encargo (`guionista_claude.py`), `CARACTER` (`voces_gemini.py`) y su ficha en `equipo/guionista_claude/reparto.md` (quitarlo de «Solo se NOMBRAN»).
4. Cómo se hizo con el Inspector: `reparto_eleven.SOLO_ELEVEN`, `asegurar_voces_biblioteca.py` y `controlador.py` (solo si la voz es de ElevenLabs).
5. Madre de Felipe: falta que el montaje admita una voz sin dibujo (por teléfono); no está hecho.

## Voces diseñadas (todas con la clave 2)
ojopollo `voice_72ytyzypifvc` · anfeta `voice_cl2qfsdi3f48` · ruskis `voice_38yce22do3c7` · madre `voice_89tndxjhlevr` · niño: sin voz (Google bloqueó la descripción).
Ojo Pollo probado el 25/12/2026 por el camino diario (`voces_gemini.py` generar y cortar, clave 2, sin la clave 1): 18 de 18 palabras reconocidas.
