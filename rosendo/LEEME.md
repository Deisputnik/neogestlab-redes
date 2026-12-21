# Rosendo · canal de filosofía (proyecto aparte de Neogest Lab)

Reglas y datos: `equipo/biblia/11_otros_proyectos.md`.

## Plató 3D permanente (Blender, modelo propio, gratis)
No se regenera: se abre y se reutiliza.

- `3d/estancia.blend`: la biblioteca completa, con las cámaras guardadas `general`, `medio`, `primer_plano` y `lateral`.
- `3d/rosendo.blend`: el personaje, con los pivotes `Rosendo`, `Cabeza`, `Mandibula` y `BrazoGesto` para animarlo.
- Imagen: `pip install bpy` y `python3 3d/render.py <camara> <ancho> <muestras> <salida.png> [sin_rosendo]`.
- Arte del canal: `python3 3d/canal_arte.py <carpeta>`.
- Fuente de cada archivo: `3d/comun.py`, `3d/estancia.py`, `3d/modelo_rosendo.py`.
