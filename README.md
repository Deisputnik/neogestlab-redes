# neogestlab-redes · redes de Neogest Lab

Sistema automático que produce y publica los vídeos de Neogest Lab en Instagram @neogestlab, Facebook Neogestlab, YouTube NeogestLab y TikTok @neogestlab. Todo corre en GitHub Actions: el PC del dueño puede estar apagado y no hay sesiones de Claude en el flujo.
**Manda `equipo/DIRECTIVA_VIGENTE.md`.** La serie de humor está en `equipo/serie_jambo.md`.

## Cómo funciona
```
reloj.yml (30 min) ─┬─► guionista_gemini ─► autocritica_gemini ─► guiones_gemini/pendientes/
controlador.yml ────┤                                   │
(15 min, push cola/)├─► voces_gemini ───────────────────┤
                    ├─► render (render_piezas / render de episodios, HyperFrames) ─► cola/<pieza>/ + release «cola»
                    ├─► calidad_api  (nota ≥ 90 → calidad.json)
                    └─► ciclo ─► publicar_gh.py ─► Instagram · Facebook · YouTube ─► redes_zernio ─► TikTok
                               └► relevo de huecos + reserva ─► borrado del vídeo tras publicar
comunidad / respuestas_chat: comentarios y chat · creador_api: arregla textos rechazados · guardia_marca: logo
```
El Controlador (`herramientas/controlador.py`) es determinista, sin modelo, y se encarga de que nada se quede parado.

## Si algo falla, mira en este orden
1. `equipo/control/ESTADO.md` (semáforo, piezas paradas, acciones del Controlador) y el panel `docs/index.html`.
2. `equipo/atascos.md` (cada pieza parada y su motivo).
3. Pestaña **Actions** del repo: el último workflow en rojo y su log.
4. `equipo/pendiente_usuario.md`: lo único que requiere al dueño.

## Carpetas
`cola/` piezas pendientes (solo JSON; el vídeo va en la release «cola») · `publicados/` solo `guion.json`, `post.json`, `resultado.json` y `calidad.json` · `revision/`, `errores/`, `descartados/` · `atrasos/` · `equipo/` directiva, biblia, plan, estándar de calidad, voces, control · `equipo/roles/` prompts de API · `herramientas/` scripts de los workflows · `docs/` panel.

## Secretos (Settings → Secrets and variables → Actions; el repo es público: nunca claves en archivos)
| Secreto | Lo usa | Lo aporta el dueño |
|---|---|---|
| `GITHUB_TOKEN` | todos los workflows | no (automático) |
| `GEMINI_API_KEY` (+ opcionales `GEMINI_API_KEY_2` … `_10`) | guionista, autocrítica, voces | sí; más claves = más cuota diaria (`herramientas/LEEME_claves_gemini.md`) |
| `ANTHROPIC_API_KEY` | calidad, comunidad, arreglo de textos | sí, una vez (100 $ de créditos) |
| `ELEVENLABS_API_KEY` | voz de promos y Neo | sí, una vez |
| `PAGE_TOKEN`, `FACEBOOK_PAGE_TOKEN` | Instagram y Facebook (Meta) | sí; caduca (código 190) y solo él lo renueva |
| `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`, `YOUTUBE_API_KEY` | YouTube (publicar y comentarios) | sí; si caducan, solo él las renueva |
| `ZERNIO_API_KEY` | TikTok en espejo | sí, una vez |
Lista actualizada con `grep -rho 'secrets\.[A-Z_]*' .github/workflows | sort -u`. Ciclo a mano: *Actions → Ciclo → Run workflow*.
