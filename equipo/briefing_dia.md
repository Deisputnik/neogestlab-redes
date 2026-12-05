# Briefing del día · 05/12/2026 (Estratega de monetización; lo leen guionista_gemini.py y creador_api.py)
Fuentes: DIRECTIVA §0.9, aprendizaje_semana.md (05/12 15:57 UTC), hechos_verificados.json, atascos.md. Sin `equipo/revision_monetizacion.md` esta noche (no existe): el experimento y las correcciones salen de §0.9, §12 y atascos.

## (a) Ganchos de las 3 mejores piezas (se copia la ESTRUCTURA, nunca las frases)
1. Episodio «paquete entregado» (IG 18 vistas/h, YT 55): título = «Cuando <el sistema dice que ya está hecho> y tú no tienes nada». Estructura: promesa incumplida de algo cotidiano + culpable inesperado + pregunta de una palabra («¿Quién ha firmado…?»).
2. Recorte «salsas en la nevera» (YT 39/h): «Así empieza: cuando solo hay <objeto absurdo> en <sitio de casa>». Estructura: carencia visible desde el fotograma 0, sin explicar.
3. Recorte «cuñado y la cisterna» (IG 5,4/h): «Así empieza: cuando <alguien> arregla <cosa de casa>». Estructura: persona + arreglo que sale caro.
Común: situación doméstica o de dinero concreta en ≤ 10 palabras, humor negro, cero escaparate. Las promos de app rinden 0,05× la media en YT: la promo de las 13:40 arranca con una situación así (autónomo/pyme, datos ficticios) y la app lo resuelve en pantalla.

## (b) Enlace medible (app líder: gestion-integral-7d)
- Instagram: https://centro-de-contenido-apps-2f0a3cd6.base44.app/solicitar?app=gestion-integral-7d&src=instagram
- YouTube (solo en la descripción, nunca en el comentario fijado): …&src=youtube
- TikTok: …&src=tiktok
- Facebook: el enlace NO va en el texto; solo en el primer comentario (lo pone facebook.py) con …&src=facebook
- Pieza de humor sin app propia: su 3 s final es de gestion-integral-7d. Cada post.json guarda la app a la que lleva.

## (c) Cierre obligatorio
«Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso». Excepción Factura7D: «Pruébala gratis: 2 facturas al mes, sin permanencia». Prohibido «comenta X y te envío» y «palabra clave → DM».

## (d) Experimento de conversión de la semana (regla fijada ANTES del dato)
- Hipótesis: la promo de 13:40 con gancho de situación (estructura 1-3) trae más clics con `src` y solicitudes que la promo de escaparate de funciones.
- Brazo A: promo con situación en el fotograma 0 + la app lo resuelve. Brazo B: promo actual de funciones. Reparto alterno por orden de publicación.
- Decisión: con ≥ 3 promos por brazo, gana el brazo con más solicitudes en el Centro (con `src`); a igualdad o 0 solicitudes, el de más clics con `src`; nunca por vistas. Con < 3 por brazo el 12/12, se prolonga una semana.
- Aviso: `/solicitar` no registra clics (leads.json) y Buzzfy no lee DMs; hasta arreglarlo, la lectura es solo por SolicitudInfo y por visitas al perfil. Sin revisión del Supervisor que lo confirme: el Supervisor debe ratificarlo o cambiarlo esta noche.

## (e) Corregir hoy (atascos.md; todas «rechazada», rol Creador)
- 575, 572 y 574 (jambo): V8-R1, el gancho hablado del segundo cero es una proclama/anuncio de la escena. Reescribir la 1.ª réplica como acusación, misterio o situación concreta (modelo: estructura 1).
- 561: la réplica del Pintas salió ininteligible en ElevenLabs; rehacerla solo si queda margen del tope, si no, sustituir por texto más corto.
- rec564 (golpe3 y pregunta7): el recorte debe terminar en el remate o enseñanza de Neo y el audio debe empezar en el texto-gancho del fotograma 0.
- Solo funciones de hechos_verificados (gestion-integral-7d: presupuesto→pedido→albarán numerado→factura con IVA por línea, PDF, enlace de pago, cartera ABC). Nunca: Verifactu, agentes que actúan solos, contabilidad o impuestos, app nativa, ERP, plazos de cobro garantizados.
