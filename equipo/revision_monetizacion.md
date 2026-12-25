# Revisión de monetización · 25/12/2026 (Supervisor)

## Medido (25/12 ~22:30 UTC; Zernio, Base44 `Clic` y `SolicitudInfo` del Centro de Contenido Apps)
- **Instagram @neogestlab, 18–25/12 (insights de cuenta de Zernio, datos con hasta 48 h de retraso):** alcance 5.391, vistas 7.017, **visitas al perfil 14 (0,26 % del alcance), toques de enlace 0, clics a web 0**. Periodo anterior, 10–17/12: alcance 6.612, vistas 8.838, visitas al perfil 19, toques 0, clics 0. Cuatro semanas de lectura y ningún toque de enlace.
- **Seguidores:** Instagram 1.597 (0 desde ayer; plano). TikTok 123 (0 hoy, +4 en 7 días). YouTube: **no medido** (Buzzfy no tiene conectada la cuenta de YouTube). Buzzfy además rechaza hoy el login de Instagram (`ig_weekly_summary` falla); no hace falta para medir, Zernio cubre perfil y toques.
- **Instagram hoy (UTC, vistas a las 21:48 de la última sincronización):** 6 reels. 07:40 Jambo 124; 11:12 «¿Sabías que?» 140; **13:11 promo Ojo al Timo 38**; 14:55 Jambo 140; **16:32 promo Copiloto Pro GPS 35**; 17:13 Jambo 120 (publicado hace 4 h). Más una story sin texto a las 07:43 (5 vistas; no cuenta). Mediana de los últimos 24 reels: 124.
- **Clic desde la revisión de ayer (24/12 22:15 → 25/12 22:15 UTC): 43 filas, 0 internas.** `solicitar_vista` con `utm`: 1 (`secretario`, `bio`, 20:01). `demo_vista`: 4 (1 `bio` a las 10:25; 3 directas a las 00:00–00:12). `solicitar_vista` directas a `/solicitar`: 3 (00:01–00:19), emparejadas con las `demo_vista` directas de la misma hora: patrón de recorrido automático, no orgánico. `inicio_vista`: 27 directas, 3 de `youtube` (11:10–11:26) y 3 de `facebook`. Origen `bio` sin `utm`: 2 (`bandeja-autonoma`, `neogest-taller`). **`src=instagram`: 0 filas hoy.**
- **`src=bio` acumulado desde el 06/12 (día 20): 42 filas con `utm=bio`.** Descontadas: 4 de la ráfaga del 06/12 08:05–08:06, 2 internas, 14 del recorrido del 18/12 y 11 del recorrido del 24/12 04:32–04:43 → **11 posibles reales** (9 de ayer + 2 de hoy), **solo 2 de gestion-integral-7d (07/12 y 09/12)**. Hoy: 0 nuevas de gestion-integral-7d.
- **SolicitudInfo: 4 en total, la última el 22/11; 0 nuevas. Euros confirmados: 0** (solo los confirma el dueño). Pruebas gratuitas de Gestión Integral 7D y DMs: no medidos (no hay registro accesible).

## Incumple la directiva
1. **Embudo perfil → clic sin conversión:** 14 visitas al perfil y 0 toques de enlace en 8 días, y 0 en el periodo anterior.
2. **Las dos promos de hoy abren con pregunta, no con «Cuando…»** («¿Te piden pagar por un paquete retenido?», «¿Tu GPS te cuenta la historia de Sevilla?»). §0.9 manda copiar el gancho de las 3 mejores de la semana (todas «Cuando…»); la propia directiva dice que las promos con pregunta no cuentan como «Cuando…». Rinden 38 y 35 vistas frente a una mediana de 124 (las dos suman 13 promos seguidas por debajo de la mediana).
3. **Dos promos en el mismo día** (13:11 y 16:32): la cadencia es una promo de app al día en el hueco de 13:40; la de 16:32 ocupó un hueco de Jambo. No he podido comprobar desde aquí por qué (relevo o reprogramación).
4. **Medida contaminada:** el recorrido directo demo + solicitar de las 00:00–00:19 entra en `Clic` con `interno=false` (igual que los del 18/12, 24/12 04:32 y 24/12 09:16). Ya está en el PR 102.
5. Siguen abiertos los PR 94, 95, 97, 98 y 102 (pendientes del dueño; ninguno fusionado).

## Cumple
- Cierre vigente en los 6 reels de hoy: «Todo un mundo de apps, hecho para ti. Enlace en el perfil.»; **sin URL en el pie** (comprobado en el texto publicado por Zernio) y sin «pide tu prueba gratuita», «solicita» ni «dos facturas al mes».
- Ganchos «Cuando…» en los 3 Jambo y «¿Sabías que…?» en el de curiosidad.
- Las funciones de las dos promos coinciden con `hechos_verificados.json` (Ojo al Timo: «Indicios claros de estafa» / «Dudoso» / «Sin indicios conocidos», gratuita sin cuenta, 017; Copiloto Pro GPS: guía turístico, viaje en directo, avisos de radares y tráfico).

## Corregido hoy
- `equipo/revision_monetizacion.md` y `equipo/leads.json` (línea del 25/12) a main.
- `equipo/pendiente_usuario.md`: una línea nueva (reconectar Instagram en Buzzfy) en la rama del PR 102, sin fusionar.
- Aviso de acceso: `add_repo` no existe como herramienta en esta ejecución (buscada por nombre exacto, igual que en las anteriores); se usó el clon ya presente.
- No he tocado el productor de promos (el gancho con pregunta es una decisión de contenido ya abierta con el dueño desde el 23/12); queda anotado arriba para el 29/12.

## Experimento de conversión · semana 23–29/12 (sin cambios de regla; hoy día 3)
**Línea base:** 18–25/12: visitas al perfil 14 de 5.391 de alcance (0,26 %), toques de enlace 0, 0 `solicitar_vista` con `src=bio` de gestion-integral-7d fuera de ráfagas e internas en el periodo. No puedo comprobar desde aquí si la primera línea de la bio ya cambió (PR 95 sigue abierto).
**Regla (escrita el 22/12, antes de ver el dato):** la primera línea de la bio pasa a «Todo un mundo de apps, hecho para ti.» con el enlace `https://neogestlab.com/solicitar?app=gestion-integral-7d&src=bio` (acción del dueño, PR 95). El 29/12 se mantiene si hay **≥ 1 toque de enlace o visitas al perfil ≥ 0,5 % del alcance semanal** y **≥ 1 `solicitar_vista` con `src=bio` de gestion-integral-7d** fuera de ráfagas e internas. Si no, se descarta y el 30/12 se aplica el siguiente: dejar de publicar promos como reel propio (§12.3) y que la app con mejor tasa de solicitud entre como 3 s finales en los reels que ya superan 120 vistas.
**Estado a 25/12:** 0,26 % de visitas (umbral 0,5 %), 0 toques, 0 `bio` nuevas de gestion-integral-7d (hoy solo una `solicitar_vista` de secretario y una `demo_vista`, sin solicitud enviada). Con 2 visitas reales de gestion-integral-7d en 20 días la muestra es mínima: orientativo, no estadístico. Se decide el 29/12 con Zernio y `Clic`.
