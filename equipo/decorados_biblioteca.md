# Biblioteca de decorados (orden del dueño 19/12/2026: «una vez creados ya se guardan para reutilizar»)
Cada decorado se crea UNA vez y se reutiliza siempre; no se regenera para cada episodio.
- Fotorrealistas por IA (Gemini/Flow, cuenta darbish) con el salón 3D aprobado como referencia de estilo. Se encargan en `equipo/cola_gemini.md`.
- Todo fondo pasa por `herramientas/acabado_decorado.py` (grano fino, color cálido, viñeta y desenfoque de profundidad; mismo grano en todos) y se guarda como PNG 1620x2880 en `render/estudio/public/decorados3d/<id>_dia.png` y `<id>_noche.png`.
- Ids reservados: `salonreal` (muestra en curso), después `cocinareal`, `dormitorioreal`, `banoreal`, `pasilloreal`, `portalreal`. Se darán de alta en `SETS_3D` (render/estudio/src/studio/decorados3d.js) cuando existan sus dos PNG, sin tocar los decorados 3D actuales (reserva).
- Muestra primero (salón día/noche); si el dueño la aprueba, el resto de estancias.
