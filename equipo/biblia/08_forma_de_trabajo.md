<!-- Categoría de la Biblia de Neogest Lab. Índice: BIBLIA_NEOGEST_LAB.md -->
## 8. Forma de trabajo

### Autonomía
- Claude hace todo lo que pueda por sí mismo (clics, navegación, configuración), en automático y sin preguntas, y entrega siempre un informe de lo hecho.
- Al dueño se le pide, uno a uno, solo lo que Claude no pueda hacer: claves, decisiones y acciones manuales. Cada petición lleva el enlace directo para hacerla.
- Las credenciales (contraseñas, claves de API, tokens) las introduce siempre el dueño; Claude nunca las teclea.
- Lo técnico se le explica en lenguaje llano, sin siglas. El dueño no usa la terminal.
- Los equipos de agentes comparten entre ellos lo que ya tienen en vez de volver a pedírselo al dueño.

### Base44
- Los cambios se hacen editando el código por MCP. **Nunca el builder ni el chat de IA de Base44** (no se gastan créditos de mensajes; el MCP sí gasta créditos de integración, ver abajo).
- Flujo (skill `base44-trabajo-seguro`): inspeccionar → punto de restauración → cambio mínimo → build y lint → repaso de Google Play, RGPD y legales (sección 6, «Cierre obligatorio de cada trabajo») → publicar → abrir la app desplegada y comprobar que carga → resumen.
- **Publicar siempre al terminar cada cambio, sin preguntar** (`POST /api/apps/{app_id}/deploy` con `execute_api`; si responde «App changed while publishing», reintentar).
- En el sandbox del Centro: agrupar el trabajo en pocos comandos, escribir en /tmp antes de copiar a /app y, si dice «busy saving», esperar y reintentar.
- Toda app nueva nace con: marca 2026 (sección 2), textos legales (sección 6), soporte por tickets y, si tiene planes, la política de la sección 5.

- **Créditos de Base44 (medido el 24-12-2026).** Trabajar por el MCP no gasta créditos de mensajes (el constructor y el chat de IA siguen prohibidos), pero **sí gasta créditos de integración**: cada operación sobre una app (leer un archivo, ejecutar un comando, crear un punto de restauración, consultar el estado o los esquemas) consume de media unos 0,3 créditos. Medición: 12 operaciones = 3,75 créditos en una app de pruebas; sin operar, 0. Es una sola medición.
- El plan Builder tiene 10.000 créditos de integración al mes y renueva el día 24. El 24-12-2026, primer día del ciclo, una jornada de obras en 25 apps gastó unos 1.250. Si los créditos se agotan, Base44 cancela los flujos programados de todas las apps hasta la renovación (ocurrió del 23-12 al 24-12-2026).
- **Funciones backend:** guardar una función backend no siempre la despliega. Comprobado el 24-12-2026 en una app: hasta que se publicó, la versión publicada siguió con el código anterior. Tras cambiar una función, publica y comprueba el resultado en la app publicada.
- Por eso, en cualquier sesión que toque apps de Base44:
  1. Agrupa lecturas y comandos; no explores a ciegas ni releas lo ya leído.
  2. No lances agentes que relean una app entera por MCP si no es imprescindible.
  3. Las obras grandes, mejor justo después de la renovación del día 24.
  4. Antes de una tanda grande, mira el consumo: Base44 → menú del espacio → Configuración → «Uso de créditos» (desglosa por app, por día y por miembro).

### Procedimiento para crear o rehacer una app (orden del dueño, 9-12-2026; validado con SaniFacil)
Por fases y en serie, un agente por fase: 1 uso, 1B diseño y marca, 2 funciones, 3 avisos y automatismos (lo de pago apagado), 4 planes y seguridad (Opus), repaso de textos, 5 revisión visual y tutorial, 6 publicar y actualizar la Biblia. «Compila» no es «probado». **Detalle en `claude/biblia/08b_procedimientos_apps.md` (sección «Procedimiento»).**

### Buenas prácticas al construir (orden del dueño, 9-12-2026)
Detalle en `claude/biblia/08b_procedimientos_apps.md` (sección «Buenas prácticas»): léelo antes de escribir código de una app.

### Specify (Spec Kit) para los proyectos (orden del dueño, 19-12-2026)
- A partir del 19-12-2026 los proyectos se llevan con **Specify** (GitHub Spec Kit, desarrollo guiado por especificaciones). Está instalado en el ordenador del dueño (Zorin OS 18.2) con `uv tool install specify-cli --from git+https://github.com/github/spec-kit.git`; versión instalada: 1.5.2.dev0.
- Para empezar un proyecto: `specify init <nombre>`, o `specify init --here --integration claude` dentro de una carpeta que ya existe. Comprobar la instalación: `specify version`.
- Claude ejecuta Specify por sí mismo; el dueño no usa la terminal (regla de Autonomía).

### Modelos y tokens
- Lo mecánico en Haiku; redactar, evaluar y programar en Sonnet; Opus solo si Sonnet no basta.
- **Fable solo para desatascar la producción y publicación de vídeos** cuando queden vídeos sin publicar o haya embudo. En cualquier otro caso, nunca. Los vídeos los produce el sistema de GitHub, no Claude: esa excepción es para reparar el sistema cuando se atasca.
- Delegar en agentes con el modelo más barato que resuelva la tarea, leer solo lo necesario y dejar siempre un 10 % de reserva del límite semanal (se renueva los viernes a las 16:00).

### Nube y repositorio
- Todo corre en la nube: nada depende del ordenador del dueño. Excepciones: la cola de Gemini, que se procesa cuando su PC está encendido, y los comentarios de Instagram, que corren en su PC de 17 a 20 h.
- Para escribir en `Deisputnik/neogestlab-redes`: llamar antes a `add_repo` con acceso de escritura y usar las herramientas de GitHub por MCP; ante un 401 o 403, repetir `add_repo` y reintentar una vez. No se dice que el acceso está resuelto sin un push que haya funcionado. Vía alternativa: el editor web de GitHub.
- **GitHub desde las sesiones:** las peticiones de cambios se abren y se fusionan por la API REST (`gh api repos/<dueño>/<repo>/pulls ...`); `gh pr create` no funciona en las sesiones. Los flujos se lanzan con `gh workflow run ... --ref <rama>`.

### Gasto
- Solo herramientas y canales gratuitos. Única excepción de pago: ElevenLabs. En redes, desde el 14-12-2026 y hasta el 1-1-2027 la API de Anthropic está sin acceso: Calidad, Rescate de guion, Creador y Comunidad usan Gemini (gratis).
- Publicidad de pago solo si el dueño lo pide: tope 30 €/mes desde el mes 3 y solo para amplificar vídeos que ya funcionan.
- Los audios generados se guardan y se reutilizan; no se genera dos veces lo mismo.

### Skills de la cuenta
`biblia-neogest-lab` · `neogest-marca` · `posts-apps-neogest` · `base44-trabajo-seguro` · `enrutador-modelos` · `diseno-grafico-neogest` · `paletas-temas-neogest` · `laboratorio-ideas-neogest` · `hyperframes`.

Fuentes: instrucciones del proyecto Neogest Lab Corporativo; claude/contexto-neogest-lab.md; órdenes del dueño registradas hasta el 21-12-2026.
