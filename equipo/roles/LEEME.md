# equipo/roles/ — prompts de API (no son sesiones de Claude)
Desde el 29/11/2026 no hay roles de sesión Claude. Quedan solo los archivos que un script de Actions lee como parte del prompt:
| Archivo | Lo lee | Para qué |
|---|---|---|
| `calidad.md` | `herramientas/calidad_api.py` (`calidad_api.yml`) | criterio de la puerta dura (nota ≥ 90) |
| `creador.md` | `herramientas/creador_api.py` (`creador_api.yml`) | arreglar solo el texto de piezas rechazadas |
| `comunidad.md` | `herramientas/comunidad_api.py` (`comunidad.yml`) | responder comentarios de Facebook y YouTube |
Manda siempre `equipo/DIRECTIVA_VIGENTE.md`. Si un script nuevo necesita un prompt largo, se añade aquí y se anota en esta tabla.

## Estratega (05/12/2026)
No es un prompt de API: es una tarea programada de Claude (Sonnet, 06:03 Madrid) que escribe `equipo/briefing_dia.md` (gancho de las 3 mejores piezas de la semana, enlace `src` por red, cierre obligatorio y experimento de conversión en curso). Lo leen `guionista_gemini.py` y `creador_api.py` (opcional: sin archivo, siguen igual). El «Supervisor de monetización» (23:12) comprueba por la noche que lo publicado lo cumple.
