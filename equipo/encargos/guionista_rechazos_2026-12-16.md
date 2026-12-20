# Encargo: bajar el rechazo del Guionista Gemini (16/12/2026, visto bueno del dueño)

## Problema medido (15/12 17:00 → 16/12 07:00 UTC, `equipo/tablon.md`)
El Guionista guardó guiones en solo 2 de 6 pasadas; el resto los rechazó el validador. El prompt (`herramientas/guionista_gemini.py`) y las 2 rondas de corrección (`RONDAS_CORRECCION`) ya recogen las reglas, así que el fallo está en lo que devuelve el modelo, no en que falten reglas.

Dos familias de rechazo:
1. **Salida mal formada:** «sin slug, set inválido: None, moraleja con 0 palabras, falta titulo_fijo». Parece JSON vacío, truncado o con otra forma (envoltorio, lista de listas), no un guion flojo.
2. **Reglas de longitud:** moraleja de 10 palabras (6-9), gag de 15 (máx 14), sin golpe de risa antes de 36 palabras de voz.

## Qué hacer (en este orden, cambio mínimo)
1. Reproducir la familia 1: guardar la respuesta cruda de Gemini en el log de la pasada cuando un episodio llegue sin `slug`/`set` y ver qué es (modelo usado, `finishReason`, truncado por tope de tokens, envoltorio). Arreglar la causa (tope de tokens, normalizar el envoltorio, reintento del modelo siguiente de `MODELOS`).
2. Familia 2: extender el recorte rápido de `_solo_largo`/`_recortar_frases` a la moraleja (una sola llamada corta que la reescriba a 6-9 palabras) para no gastar ronda de corrección entera.
3. Prueba que falle antes y pase después; `ruff` y tests del repo en verde. No tocar topes del validador ni la directiva.
4. Anotar el antes/después (guardados/intentados por día) en `equipo/tablon.md`.

Restricción: solo herramientas gratuitas; Gemini ya es el motor desde la migración (sin API de Anthropic).
