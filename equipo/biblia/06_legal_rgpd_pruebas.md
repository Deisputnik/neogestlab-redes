<!-- Categoría de la Biblia de Neogest Lab. Índice: BIBLIA_NEOGEST_LAB.md -->
## 6. Legal, RGPD y entornos de pruebas

### Titular y correo legal
Titular legal de las apps: **AJ Reparación y Mantenimiento, S.L.** (marca Neogest Lab; CIF B57677940, Plaça Miquel Riera i Perelló 10-A, Palma), con correo de privacidad **sat@ajreparacion.es**. Confirmado por el dueño el 6-12-2026 (el buzón existe y el número del domicilio es 10-A). AJ Sistema usa `rgpd@ajreparacion.es`. Pendientes del kit: datos del Registro Mercantil.

Uso real (dicho por el dueño, 6-12-2026): CajaSegura IA se usa solo de forma interna en el taller.

### Cierre obligatorio de cada trabajo (orden del dueño, 9-12-2026)
Al terminar cualquier app nueva o cualquier cambio en una app o en una web, y antes de darlo por acabado, se aplican y se comprueban todos los requisitos de Google Play, del RGPD y legales. No se entrega nada sin este repaso, y el informe final dice qué se comprobó y qué queda pendiente.

**RGPD y legales (toda app y toda web):**
- Los textos de «Textos legales exigibles» (abajo), con el titular y el correo legal de esta sección.
- Consentimiento con casilla, versión y fecha; cookies declaradas; exportar y eliminar los datos de la cuenta.
- Contrato de encargo si la app trata datos de terceros; proveedores de IA y de servicios declarados en la política.
- Fuentes servidas en local, sin llamadas a terceros que no estén declaradas.
- En comunicaciones: nunca escribir a quien no lo pidió (LSSI art. 21).

**Google Play (toda app que esté o pueda acabar en Android):** manda la política vigente del programa para desarrolladores, que cambia a menudo y se consulta en el momento: https://support.google.com/googleplay/android-developer/answer/18265346. Mínimos a comprobar:
- Política de privacidad válida, enlazada en la ficha de la tienda y dentro de la app.
- Sección «Seguridad de los datos» de Play Console rellenada y exacta, incluido lo que recojan librerías de terceros.
- Eliminación de la cuenta y de sus datos desde la propia app y desde una página web; bloquear la cuenta no vale.
- Solo los datos necesarios, con consentimiento, y siempre por conexión cifrada.
- Nivel de API objetivo vigente.
- Para la revisión: datos de la ficha exactos y una cuenta de demostración activa con su acceso.
- Si la app se dirige a menores, la política de Familias.
- Regla propia: en Android no se contrata ni se muestran precios dentro de la app.

Lo que no se pueda cumplir o dependa del dueño (cuenta de desarrollador, datos del Registro Mercantil, revisión de textos) se anota en los pendientes y se le pide con enlace directo.

### Textos legales exigibles
Cada app con datos personales: política de privacidad, aviso legal, política de cookies y casilla de aceptación con versión y fecha en el alta. Apps que tratan datos de terceros: contrato de encargo (art. 28). Apps con cuenta: exportar y eliminar datos. Montserrat servido en local (`@fontsource`), nunca Google Fonts remoto.

### Lista legal para toda app nueva (orden del dueño, 9-12-2026)
Se cumple en TODA app nueva o rehecha: textos legales, casillas, bajas y exportación de datos, cookies, proveedores y menores. **Detalle completo en `claude/biblia/08b_procedimientos_apps.md` (sección «Lista legal»); léelo antes de cerrar cualquier app.** Sin la lista cumplida no se da una app por acabada.

### Pendientes y riesgos abiertos
1. Condiciones de desistimiento del pago de presupuestos (`/aceptar-presupuesto`): redactables por Claude, con revisión del dueño.
2. Archivos subidos de Pastillero al Día (antes MEDICATOR) y Casa al Día (antes GH PLUS) no se pueden borrar al eliminar la cuenta (declarado en la política).
3. Páginas legales de CajaSegura IA y Secretario no públicas (uso interno).
4. Desactivar en Base44 el contador de visitas de neogestlab.com (cookie `base44_referrer_origin`).
5. El dueño debe revisar los textos redactados por Claude (contratos, plazos, baja de 7D).
6. **Seguridad:** IBAN en claro en 7D; PIN de 4 dígitos en Son Nasi; proxy `tuyaHlsProxy` abierto y carpeta `camera-proxy/` en CajaSegura IA (comprobar credenciales de cámaras); originales públicos de Gestoría7D siguen accesibles por enlace.
7. Son Nasi Gestión se despliega en la URL `aj-reparacion-gestion-copy`: comprobar que es la app prevista.

### AJ Sistema original intocable
**AjReparacion Gestión (698ebd645b1870b1a0a9be3b) no se toca nunca** (ni lectura ni escritura): uso real en el taller con datos sensibles. Única excepción documentada: su parte de web pública, y solo con autorización expresa del dueño para ese cambio concreto. Demos, capturas y versiones con marca, solo en **AJ Sistema DEMO, id 6ae702b32d473b8561ad5afb** (https://aj-reparacion-gestion-copy-61ad5afb.base44.app). No promocionar la DEMO.

### Entornos de pruebas (datos ficticios; acceso por enlace de inicio generado vía API de Base44)
| App | Entorno |
|---|---|
| Gestión Integral 7D | Empresa «Entorno de pruebas Neogest»; demo.7d.neogest@example.com (empleado); la licencia de prueba venció el 30-11-2026: renovarla antes de usarlo |
| Copiloto Pro GPS (antes GPS Andaluz / GPS Libre; 24-12-2026) | demo.gps.neogest@example.com (5 favoritos andaluces) |
| Studio Beats PRO | demo.beats.neogest@example.com (nivel 7) |
| AJ Sistema | App «AJ Sistema DEMO»; demo.ajsistema.neogest@example.com (admin); PIN y usuario de la demo en `claude/entornos-de-pruebas.md` |
| Pastillero al Día | Usuario ficticio «Carmen» |
| ajreparacion.com | No necesita: todo es público |
| Casa al Día | **Falta**: crear cuenta de pruebas requiere visto bueno del dueño |
| Neogest Oficios (antes Neogest Taller) | Demo en preparación |
| Factura7D, Gestoría7D, SaniFacil, Bandeja, Secretario, Neogest Studio, CajaSegura, Son Nasi | Sin entorno documentado |

### Casa al Día
Guarda finanzas personales (nóminas, embargos, préstamos): capturas solo desde una cuenta de pruebas con datos ficticios, nunca la cuenta real.

Fuentes: claude/contexto-neogest-lab.md; claude/entornos-de-pruebas.md; claude/auditoria-rgpd-2026-12-06.md; claude/auditoria-rgpd-correcciones-2026-12-06.md; claude/marca_2026_LEEME.md
