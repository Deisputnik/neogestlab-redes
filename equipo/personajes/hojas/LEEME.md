# Hojas de modelo · personajes definitivos (31/12/2026, dibujo pulido «B»)

Orden del dueño (31/12/2026): el dibujo «B» es el definitivo («La B me gusta más, es muy profesional» · «Visto bueno a todo»). **No se redibujan sin orden suya.**

- La única fuente del dibujo es el código: `render/estudio/src/studio/dibujo3.js` (cuerpo, manos, caras, teléfono; usa piezas de `dibujo2.js`) y `characters.js` (colores y rasgos de cada uno).
- Cada `<personaje>.png` de esta carpeta es su hoja: de frente, contando algo, al teléfono, expresiones, bocas y el cuerpo según la emoción. Se generan con `cd render/estudio && node scripts/hojas_modelo.mjs`.
- `render/estudio/test/personajes_fijos.test.mjs` avisa si alguien cambia un personaje sin querer.
- Las hojas del dibujo anterior (30/12/2026) están en `../archivo_hojas_anterior/`.
- Volver al dibujo anterior: poner `"version": "nuevo"` en `equipo/control/dibujo.json` (pasos en `equipo/serie_jambo.md`).
