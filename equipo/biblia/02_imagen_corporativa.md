<!-- Categoría de la Biblia de Neogest Lab. Índice: BIBLIA_NEOGEST_LAB.md -->
## 2. Imagen corporativa

### Logo 2026 (rige desde el 14-11-2026; manda sobre cualquier regla anterior)
- Composición: isotipo «N» futurista de circuitos (azul marino → turquesa, nodos verde lima) + «NEOGEST» (azul marino, o blanco en negativo) + «LAB» (turquesa) + «Sistemas Digitales, Automatización e IA a Medida». No redibujar nunca.
- URL permanente: https://media.base44.com/images/public/6ae5244d4e2b32702f0a3cd6/711454aae_neogestlab-logo-2026.webp
- Imagen para compartir: https://media.base44.com/images/public/6ae5244d4e2b32702f0a3cd6/f68e9a2c7_neogestlab-og-2026.jpg
- Versiones: fondo oscuro → negativo; fondo claro → color; tamaños pequeños e iconos de perfil → isotipo solo.
- La versión para fondo oscuro (texto claro) necesita placa #071226 sobre fondo claro.
- **Prohibido el logo antiguo «NL» neón** y la paleta azul/magenta/coral asociada: sustituir donde aparezca. En el repo de redes lo vigila `herramientas/comprobar_logo.py`. No usar el logo de Studio Beats PRO como referencia.

### Lenguaje visual «oscuro pero propio» (24-12-2026; manda sobre lo que contradiga en este documento)

Decidido por el dueño el 24-12-2026 tras ver sus apps: «son todas iguales visualmente, no resaltan por nuestra marca, se nota que siguen un patrón de IA». Eligió: estilo **oscuro pero propio**, **solo colores Neogest**, en **portadas y por dentro**. Vio los dos pilotos publicados y dijo: «Sí, a todas».

#### Qué se elimina (el molde de IA)

- Texto en degradado, fondos con brillos o manchas de luz, sombras con resplandor, cristal translúcido.
- Botones y etiquetas en píldora.
- Rejillas de tarjetas con icono de línea y tres palabras.
- Antetítulos en versalitas con rayita, frases de plantilla («Todo lo que necesitas…», «Potencia tu…»).
- Iconos decorativos que no informan.

#### Firma común (lo que comparten todas las apps)

1. **Paleta, solo esta:** fondo #071226 macizo; marino #13305A para placas y superficies; turquesa #12B8C8 para la acción principal y las pistas; verde #8DC63F solo para «hecho/correcto» y un dato destacado; texto blanco y gris claro con contraste AA. Rojo y ámbar solo como estados (error, aviso), nunca decoración.
2. **Montserrat** como única familia. Títulos 800/900, muy grandes, interletrado apretado, color plano.
3. **El circuito de la «N» como estructura**, no como adorno: pistas finas (1-2 px) turquesa con nodos redondos que salen del isotipo de la cabecera y recorren la página uniendo secciones. Cada título cuelga de un nodo. Los pasos numerados son nodos de una misma pista. Sobrio y preciso, como una placa de circuito impreso; sin animaciones llamativas.
4. **Placas, no tarjetas:** superficies planas marino, esquinas de 6 px, un filo de pista y un nodo en una esquina. Sin sombra.
5. **Botones rectangulares macizos** (6 px). Principal: turquesa con texto oscuro. Secundario: borde de pista. Foco turquesa bien visible.
6. **Isotipo «N» de circuitos + «By Neogest Lab»** pequeño en cabecera y en el pie, siempre en el mismo sitio. Prohibido el logo antiguo «NL» neón. El isotipo «N» va siempre plano (sin cuadrado de fondo ni brillo), también en la intro de las apps. Cada app usa su propio icono como logo de plataforma.
7. **Interior:** el mismo lenguaje en el armazón común (cabecera, menú como pista con nodos, placas, tablas, formularios, estados vacíos) a través de los tokens del tema y los componentes compartidos. Los documentos imprimibles (facturas, partes, hojas) siguen en blanco.

#### Lo propio de cada app

Cada app se distingue por su **composición y su contenido**, no por el color:

- La portada **es el producto**: el componente real o un ejemplo fiel con datos inventados y marcados como «Ejemplo». Nunca una rejilla de iconos.
- Un titular con la voz de quien la usa, concreto, sin frases de plantilla.
- La pista dibuja el recorrido propio de esa app (del mensaje al veredicto, de la llamada a la factura…).
- Cero invención: solo funciones y precios que existen en el código. En Android no se muestran planes ni precios. La frase «Pide tu prueba gratuita» está retirada.

#### Referencias ya publicadas (leer su código y reutilizar)

- **Neogest Oficios** — app 6b11f24b09248d4f5a943bd2: `src/index.css`, `tailwind.config.js`, `src/components/Marca*`, `src/components/landing/{LandingPage,ParteEjemplo}`, `src/components/Layout*`, `src/components/auth/AuthLayout*`.
- **Ojo al Timo** — app 6b2d0296806c84cfc69dc917: `src/index.css`, `tailwind.config.js`, `Marco`, `piezas`, `routes/index`.

Los dos deben verse hermanos de cualquier app nueva: mismas pistas, nodos, placas y botones. Copia los valores (grosores, radios, tamaños de nodo) en vez de inventar otros.

#### Límites de cada encargo

- Solo capa visual: CSS, clases y marcado. Nada de rutas, entidades, funciones de servidor, lógica, textos legales ni claves de almacenamiento.
- Móvil primero: correcto a 360 px, sin cortes ni desbordes. Letra grande en apps para mayores.
- Sin fuentes ni imágenes de servidores externos.
- Pantallas de acceso en español.
- No quitar la intro de marca; comprobar que no choca.
- Punto de restauración antes y después; lint y build; «compila» no es «probado»: decir qué se vio y qué no.

#### Dónde está aplicado

- Aplicado y publicado el 24-12-2026 en: Ojo al Timo, Neogest Oficios, Neogest Bandeja, Gestoría7D, Gestión Integral 7D, Factura7D, Pastillero al Día, Casa al Día, Studio Beats PRO, Beats Studio, Insultator, Patinete al Día, SaniFacil, CajaSegura IA, Copiloto Pro GPS, Neogest Studio, Neogest Redes y la web neogestlab.com.
- No aplicado a propósito: AjReparacion Gestión, Son Nasi Gestión y AJ Sistema DEMO (debe seguir fiel al original para demos y capturas).
- Pendiente: llevar el mismo lenguaje a las plantillas de vídeo del equipo de redes (solo se rehízo la promo 818 de Ojo al Timo). Hecho el 24-12-2026 (categoría 7).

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
- Corporativo: desde el 24-12-2026 el isotipo «N» va siempre plano, sin cuadrado de fondo ni brillo, también en la intro (los `icono-*.png` anteriores del kit llevan resplandor turquesa sobre azul noche).
- Cada app usa su propio icono como logo de plataforma; la carpeta `marca-planeta` de Neogest Studio ya no es la fuente de los iconos.
- Desde el 24-12-2026 las apps llevan icono plano de la misma familia: fondo #071226, símbolo en trazo de circuito turquesa con nodos y un acento verde. Los iconos que pinta la web están en `public/apps/<slug>.webp` de la web.

### Kit público
https://flashy-seven-flow-pro.base44.app/marca-2026/ (alojado en 7D, `public/marca-2026/`): `neogest-lab-transparente.webp`, `neogest-lab-color.webp`, `neogest-lab.webp`, `neogest-simbolo.webp`, isotipos `nl2026-isotipo-*.png/.svg`, `icono-1024/512/192/180/48/32.png`, `og-neogest-lab.jpg`, `intro-neogest.js`, `rebrand.cjs`. Iconos de producto: https://centro-de-contenido-apps-2f0a3cd6.base44.app/marca-neogest/iconos/

### Excluidas a propósito
AJ Sistema original (intocable), ajreparacion.com (Barlow Condensed y acento ember, decisión del dueño), copias y pruebas.

### Sin verificar a ojo
El estilo 2026 se comprobó a ojo solo en Factura7D, SaniFacil, Insultator y la sección Planes del Centro (escritorio, oscuro); en el resto, solo build, lint y grep, y en ninguna la vista móvil ni el modo claro. Antes de grabar capturas, verificar cada app desplegada: las anteriores al 6-12-2026 muestran colores antiguos. Estado completo en `equipo/archivo/BIBLIA_archivo_2026-12-13.md`.

Fuentes: claude/contexto-neogest-lab.md; claude/imagen-corporativa.md; claude/marca_2026_LEEME.md
