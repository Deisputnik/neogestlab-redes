# Biblioteca de decorados (orden del dueño 19/12/2026: «una vez creados ya se guardan para reutilizar»)
Cada decorado se crea UNA vez y se reutiliza siempre; no se regenera para cada episodio.
- Fotorrealistas por IA (Gemini/Flow, cuenta darbish) con el salón 3D aprobado como referencia de estilo. Se encargan en `equipo/cola_gemini.md`.
- Todo fondo pasa por `herramientas/acabado_decorado.py` (grano fino, color cálido, viñeta y desenfoque de profundidad; mismo grano en todos) y se guarda como PNG 1620x2880 en `render/estudio/public/decorados3d/<id>_dia.png` y `<id>_noche.png`.
- Los fotorrealistas se guardan en **JPG** (`<id>_dia.jpg`, `<id>_noche.jpg`, ~1 MB): el motor los carga solo si el id acaba en «real».
- Hechos y dados de alta en `SETS_3D` (19/12/2026): `salonreal`, `cocinareal`, `dormitorioreal`, `banoreal` (día y noche). Generados con vidIQ (gpt_image_2_6, 12 créditos por imagen, créditos gratuitos) y pasados por el acabado común.
- Pendientes (se generan con los créditos diarios gratuitos de vidIQ, 20 al día): `pasilloreal_noche` (el día ya está guardado), `portalreal_dia` y `portalreal_noche`. Se dan de alta en `SETS_3D` cuando existan su día y su noche.
- Los decorados 3D de dibujo siguen como reserva. Cada decorado se hace UNA vez y se guarda para siempre: no se regenera para cada episodio.
- 25/12/2026 · **Activados** en los capítulos nuevos (orden del dueño). `pasilloreal`, `portalreal` y `callereal` dados de alta en `SETS_3D`; el portal va reencuadrado (zoom 1,22 anclado abajo) y aclarado. Falta `callereal_noche` (de noche, dibujo). El desenfoque y el 5 % de oscurecido los pone el motor al cargar.
