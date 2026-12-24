<!-- Categoría de la Biblia de Neogest Lab. Índice: BIBLIA_NEOGEST_LAB.md -->
## 2. Imagen corporativa

### Logo 2026 (rige desde el 14-11-2026; manda sobre cualquier regla anterior)
- Composición: isotipo «N» futurista de circuitos (azul marino → turquesa, nodos verde lima) + «NEOGEST» (azul marino, o blanco en negativo) + «LAB» (turquesa) + «Sistemas Digitales, Automatización e IA a Medida». No redibujar nunca.
- URL permanente: https://media.base44.com/images/public/6ae5244d4e2b32702f0a3cd6/711454aae_neogestlab-logo-2026.webp
- Imagen para compartir: https://media.base44.com/images/public/6ae5244d4e2b32702f0a3cd6/f68e9a2c7_neogestlab-og-2026.jpg
- Versiones: fondo oscuro → negativo; fondo claro → color; tamaños pequeños e iconos de perfil → isotipo solo.
- La versión para fondo oscuro (texto claro) necesita placa #071226 sobre fondo claro.
- **Prohibido el logo antiguo «NL» neón** y la paleta azul/magenta/coral asociada: sustituir donde aparezca. En el repo de redes lo vigila `herramientas/comprobar_logo.py`. No usar el logo de Studio Beats PRO como referencia.

### Paleta 2026
| Color | Hex |
|---|---|
| Azul marino | #13305A |
| Turquesa digital | #12B8C8 |
| Verde inteligente | #8DC63F |
| Gris oscuro | #404040 |
| Fondo negativo (azul noche) | #071226 |
| Fondo claro | hsl(214 47% 97%) |

### Tipografía y firma
- **Montserrat** en todo, pesos 400/500/600/700/800. Web: `https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800&display=swap`; en las apps se sirve en local con `@fontsource` (ver sección 6).
- Firma exacta **«By Neogest Lab»** (B mayúscula, sin punto): pie, intro, «Acerca de» y cierre de posts y vídeos.

### Intro v3
`intro-neogest.js` del kit 2026: nombre de la app → logo con glitch, rayos, impacto y sonido de cortocircuito. Va en las apps (primera línea de `<body>`, con `data-nombre` y `data-acento`; acento #12B8C8). **No va en la home pública de neogestlab.com** (tapaba la web de ventas). En Neogest Studio se inyecta desde `RootComponent` y se salta /render, /_render, /api y /soporte-admin.
**Solo la primera vez (orden del dueño, 9-12-2026):** la intro completa se muestra la primera vez en cada aparato, o si hace más de 7 días que no se ve; en el resto de cargas se salta, para no retrasar el uso diario (tardaba de 6 a 9 segundos en cada carga). No se elimina: es marca de la casa. Rige para todas las apps; la lógica va dentro del propio `intro-neogest.js` del kit para que todas se comporten igual.

### Estilo gráfico unificado (orden del dueño, 6-12-2026)
Aplicado el 6-12-2026 en 12 apps: Gestión Integral 7D, MEDICATOR, Copiloto Pro GPS (antes GPS Andaluz / GPS Libre; 24-12-2026), GH PLUS · Gestión Hogar, Insultator, Factura7D Verifactu, SaniFacil, Centro de Contenido Apps, Studio Beats PRO, Neogest Studio, CajaSegura IA y Son Nasi Gestión. Gestoría7D, Secretario, Taller, Bandeja Autónoma y Patinete al Día ya lo cumplían.

**Estándar:** primario #13305A en claro y #12B8C8 en oscuro; verde #8DC63F para éxito; texto #404040; fondo oscuro #071226; Montserrat; radios 0.75rem; cabecera con logo 2026 (≈32 px) más nombre del producto; pie con «By Neogest Lab» y logo 2026; theme_color #13305A y background_color #071226. Modo oscuro con conmutador visible obligatorio en toda app.

| App | Matiz |
|---|---|
| MEDICATOR | Botones con turquesa #0B7F8F y verde #4E8A1E (contraste AA); tarjetas de 28 px y ancho 640 px por accesibilidad |
| GH PLUS | Escalas indigo/violet de Tailwind recoloreadas a rampa marino/turquesa |
| Insultator | Conserva colores de categoría (#ff6b4a, #ffc93c, #4cc9f0, #b69cff, #3ddc97) |
| Copiloto Pro GPS | Conserva colores de mapa, ruta y posición (verdes) |
| Gestión Integral 7D | No toca `MarcaEmpresa` de cada cliente ni el ámbar de «urgente» |
| Centro | `--nl-celeste/violeta` en turquesa; `--nl-magenta/coral` en verde |
| CajaSegura IA | Botón principal en degradado turquesa→verde, texto #071226; cartel PDF con logo 2026 |
| Son Nasi Gestión | Paletas violet/purple/indigo remapeadas a turquesa y marino; temas «Neogest Oscuro» y «Neogest Claro»; PDFs en marino |

### Producto vs empresa
Cada app mantiene su logo de producto (7D, Studio Beats PRO «S-B neón», GH PLUS) junto a la marca de empresa 2026.

### Iconos
- Corporativo: isotipo con resplandor turquesa sobre azul noche (`icono-*.png` del kit).
- Producto nuevo: cuadrado redondeado (rx 112 sobre 512), fondo #071226→#13305A, pictograma de línea (trazo 26 px) en degradado #12B8C8→#8DC63F, sin texto; 512 px PNG + 192 px WebP; generador `marca-kit/generar-iconos.cjs`.
- Las 18 apps del Centro usan el icono neón oscuro (`?v=2`; originales en `public/apps/originales/`).

### Kit público
https://flashy-seven-flow-pro.base44.app/marca-2026/ (alojado en 7D, `public/marca-2026/`): `neogest-lab-transparente.webp`, `neogest-lab-color.webp`, `neogest-lab.webp`, `neogest-simbolo.webp`, isotipos `nl2026-isotipo-*.png/.svg`, `icono-1024/512/192/180/48/32.png`, `og-neogest-lab.jpg`, `intro-neogest.js`, `rebrand.cjs`. Iconos de producto: https://centro-de-contenido-apps-2f0a3cd6.base44.app/marca-neogest/iconos/

### Excluidas a propósito
AJ Sistema original (intocable), ajreparacion.com (Barlow Condensed y acento ember, decisión del dueño), copias y pruebas.

### Sin verificar a ojo
El estilo 2026 se comprobó a ojo solo en Factura7D, SaniFacil, Insultator y la sección Planes del Centro (escritorio, oscuro); en el resto, solo build, lint y grep, y en ninguna la vista móvil ni el modo claro. Antes de grabar capturas, verificar cada app desplegada: las anteriores al 6-12-2026 muestran colores antiguos. Estado completo en `equipo/archivo/BIBLIA_archivo_2026-12-13.md`.

Fuentes: claude/contexto-neogest-lab.md; claude/imagen-corporativa.md; claude/marca_2026_LEEME.md
