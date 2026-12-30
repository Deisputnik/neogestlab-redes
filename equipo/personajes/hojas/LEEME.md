# Hojas de modelo · personajes definitivos (30/12/2026)

Orden del dueño: «dibújalo lo mejor posible y ya los tenemos guardados para siempre». **No se redibujan sin orden suya.**

- La única fuente del dibujo es el código: `render/estudio/src/studio/dibujo2.js` (cuerpo, manos, piernas, cara, teléfono) y `characters.js` (colores y rasgos de cada uno).
- Cada `<personaje>.png` de esta carpeta es su hoja: de frente, tres cuartos, al teléfono, expresiones, bocas y manos. Se generan con `cd render/estudio && node scripts/hojas_modelo.mjs`.
- `render/estudio/test/personajes_fijos.test.mjs` avisa si alguien cambia un personaje sin querer.
- Volver al dibujo anterior: poner `"version": "clasico"` en `equipo/control/dibujo.json`.
