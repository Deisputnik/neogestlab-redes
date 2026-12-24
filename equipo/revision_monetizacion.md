# Revisión de monetización · 24/12/2026 (Supervisor)

## Medido (24/12 ~22:30 UTC; `estadisticas.json` con datos de Instagram de las 19:05 UTC; Zernio; Base44 `Clic` y `SolicitudInfo` del Centro de Contenido Apps)
- **Instagram @neogestlab (Zernio, datos con hasta 48 h de retraso), 17–24/12:** alcance 5.228, vistas 6.810, **visitas al perfil 13 (0,25 % del alcance), toques de enlace 0, clics a web 0**. Periodo anterior de la misma longitud (09–16/12): alcance 6.344, vistas 8.555, visitas al perfil 21, toques 0. Tres semanas de lectura y ningún toque de enlace.
- **Seguidores:** Instagram 1.597 (0 desde ayer; plano). TikTok 123 (0 desde ayer, +4 en 9 días; Zernio). YouTube: **no medido hoy** (el límite global de consultas públicas de Buzzfy está agotado; `yt_channel` sigue sin conexión del dueño).
- **Instagram hoy (UTC, vistas a las 19:05):** 6 reels. 07:36 episodio 184; 10:12 episodio 113; **11:12 «¿Sabías que?» 12** (a las 8 h; el resto de su tipo ronda 100–140: sin causa comprobable desde aquí); **12:51 promo GH PLUS · Gestión Hogar 9** (6 h); 14:55 episodio 121; 17:16 episodio 83 (1,8 h). Mediana de los últimos 30 reels: 124.
- **Promos de app, acumulado:** 11 publicaciones por debajo de la mediana (las 10 anteriores + la de hoy).
- **Clic desde la revisión de ayer (23/12 22:15 → 24/12 22:15 UTC):**
  - `solicitar_vista` no internas: 24. De ellas, **11 son un recorrido multi-app con `utm=bio` hoy 04:32–04:43** (10 `solicitar_vista` + 1 `demo_vista`, una por app en 11 minutos, el mismo patrón del 18/12), **6 directas de gestion-integral-7d en 5 minutos (09:16–09:21)**, 2 de pruebas (`qa` 13:48 y directa 13:49) y 1 `solicitar` con `utm=demo` a las 04:45. Ninguna cuenta como orgánica.
  - Posibles reales: `aj-reparacion-web` con `bio` (10:13), `demo_vista` con `bio` (13:12), **1 `solicitar_vista` de gestion-integral-7d con `src=instagram` (18:11)** y **3 `solicitar_vista` de secretario con `src=instagram` (18:56, 18:58 y 19:13) más una `demo_vista` `instagram` (19:19)**: una visita con aspecto de persona real que miró el formulario del Secretario tres veces y la demo, sin enviar solicitud.
  - Además, ráfagas de `utm=youtube` (11:11, 12:51–12:59 y 13:31) y una de `facebook` (12:52) tras publicar, y visitas directas a la portada.
- **`src=bio` acumulado desde el 06/12 (día 19): 40 filas.** Descontadas: 4 de la ráfaga del 06/12 08:05–08:06, 2 internas, 14 del recorrido del 18/12 y 11 del recorrido de hoy → **9 posibles reales** (7 de ayer + las 2 de hoy), **solo 2 de gestion-integral-7d (07/12 y 09/12)**. Hoy: 0 nuevas de gestion-integral-7d fuera de ráfaga. Otras fuentes de hoy (desde las 11:11 UTC): `instagram` 6 filas, `youtube` en ráfagas, `facebook` 2.
- **SolicitudInfo: 4 en total, la última el 22/11; 0 nuevas. Euros confirmados: 0** (solo los confirma el dueño). Pruebas gratuitas de Gestión Integral 7D y DMs: no medidos (no hay registro accesible).

## Incumple la directiva
1. **Embudo perfil → clic sin conversión:** 13 visitas al perfil y 0 toques de enlace en 8 días, y 0 en el periodo anterior. El enlace de la bio no ha traído a nadie medible.
2. **Las promos de app siguen sin tirar:** la de GH PLUS de hoy, 9 vistas frente a una mediana de 124 (cumple el gancho «Cuando…», el pie sin URL y con «Enlace en el perfil.»; el fallo es de rendimiento, no de forma). Va en la decisión del dueño ya abierta (`pendiente_usuario.md`, 23/12).
3. **Medida contaminada, tercer día seguido:** los recorridos multi-app (18/12 y 24/12 04:32–04:43), las 6 directas de las 09:16 y las pruebas `qa` entran en `Clic` con `interno=false`. No los genera ningún script del repo (comprobado por búsqueda), así que el arreglo es de la app (marcar `interno` o filtrar ráfagas), no de este repo.
4. **Texto de precios de Gestión Integral 7D:** la promo del 23/12 (813v2) publica «Desde 15 € por usuario y mes… 19 € en mensual», que están autorizados por la orden del 08/12 (`hechos_verificados.json`), pero §3 de la directiva dice «sin precios de Gestión Integral 7D… hasta que el dueño decida». Las dos fuentes se contradicen; decisión del dueño en `pendiente_usuario.md`.
5. **La frase retirada sigue en lo ya publicado en Instagram** (el pie de un reel no se edita después; `retirada_frase.py` solo corrige YouTube y Facebook). Lo nuevo sale limpio.
6. Siguen abiertos: PR 94 (811), PR 95 (bio y permisos), PR 97 (desatascar 666 y 667), PR 98 (Buzzfy y promos del 22/12).

## Cumple
- Cierre vigente (orden del dueño del 22/12: «Pide tu prueba gratuita» queda retirada de todo; la directiva §3 manda sobre el texto antiguo de esta tarea): «Todo un mundo de apps, hecho para ti. Enlace en el perfil.» y sin URL en el pie en los 6 reels de hoy (comprobado en `estadisticas.json`).
- Ganchos «Cuando…» en los 4 episodios y la promo de hoy; «¿Sabías que…?» en el de curiosidad.
- El PR 99 (`pie_instagram` convierte el dominio desnudo en «Enlace en el perfil.») está fusionado.

## Corregido hoy
- `equipo/revision_monetizacion.md` y `equipo/leads.json` (línea del 24/12) a main.
- Rama `supervisor/2026-12-24-pendiente` con **PR sin fusionar**: dos líneas nuevas en `pendiente_usuario.md` (ráfagas sin marcar en `Clic` y contradicción de precios).
- Aviso de acceso: `add_repo` no existe como herramienta en esta ejecución (buscada por nombre exacto y por palabra, igual que ayer); se usó el clon ya presente.

## Experimento de conversión · semana 23–29/12 (sin cambios de regla; hoy día 2)
**Línea base:** 17–24/12: visitas al perfil 13 de 5.228 de alcance (0,25 %), toques de enlace 0, 0 `solicitar_vista` con `src=bio` de gestion-integral-7d fuera de ráfagas e internas en el periodo. No puedo comprobar desde aquí si la primera línea de la bio ya cambió (PR 95 sigue abierto).
**Regla (escrita el 22/12, antes de ver el dato):** la primera línea de la bio pasa a «Todo un mundo de apps, hecho para ti.» con el enlace `https://neogestlab.com/solicitar?app=gestion-integral-7d&src=bio` (acción del dueño, PR 95). El 29/12 se mantiene si hay **≥ 1 toque de enlace o visitas al perfil ≥ 0,5 % del alcance semanal** y **≥ 1 `solicitar_vista` con `src=bio` de gestion-integral-7d** fuera de ráfagas e internas. Si no, se descarta y el 30/12 se aplica el siguiente: dejar de publicar promos como reel propio (§12.3) y que la app con mejor tasa de solicitud entre como 3 s finales en los reels que ya superan 120 vistas.
**Estado a 24/12:** 0,25 % de visitas (umbral 0,5 %), 0 toques, 0 `bio` nuevas de gestion-integral-7d. La lectura de Zernio funciona (perfil y toques), así que el 29/12 se decide con ella; el filtro de `Clic` descuenta los dos recorridos conocidos. Con 2 visitas reales de gestion-integral-7d en 19 días la muestra es mínima: orientativo, no estadístico.
