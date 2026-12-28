<!-- Categoría de la Biblia de Neogest Lab. Índice: BIBLIA_NEOGEST_LAB.md -->
## 10. Pendientes y dudas abiertas

Puntos en los que las fuentes se contradicen o falta un dato. Hasta que se resuelvan, no se afirma nada sobre ellos sin comprobarlo.

1. **Qué app sirve ajreparacion.com.** El catálogo dice AJ Reparación web (6a28f87ed486ec55c40122d6); las correcciones RGPD dicen que la sirve la app original AJ Sistema. Comprobar el dominio en Base44 antes de tocar nada.
2. **ElevenLabs.** La clave de la cuenta ajreparcion (`ELEVENLABS_API_KEY_2`) responde 401 en las pasadas de render desde la noche del 20-12; funcionaba ese mismo día. Además, las instrucciones del proyecto siguen diciendo «voz Johnny» y «tope de 20.000 caracteres»: lo vigente es la categoría 7 (Martin Osborne narra, Johnny es solo Neo, dos cuentas).
3. **Cobro en Gestoría7D.** `hechos_verificados.json` dice «operativa con pagos (Stripe)»; la ficha y los precios, que faltan las claves y solo se pide el plan. No afirmar pago con tarjeta.
4. **Fichas desfasadas.** `claude/apps/factura7d-verifactu.md` (3 facturas; 5,90 y 12,90 €) y los topes del plan Gratis de `claude/apps/gestoria7d.md` no coinciden con el catálogo, que es el que vale.
5. **Neogest Recepcionista 24h.** La ficha dice sin precio aprobado (solo propuesta); la DIRECTIVA §5 permite «desde 150 € al mes». Confirmar. Sin confirmar tampoco si el proveedor permite la reventa.
6. **Apps sin inspeccionar ni ficha:** Secretario Taller (6b19ac6075bc19e8feb86780) y Laboratorio de Vídeo (6b2054cf582a289c0f62f3c8).
7. **Entornos de pruebas que faltan:** Casa al Día (requiere visto bueno del dueño), Factura7D, Gestoría7D, SaniFacil, Neogest Bandeja, Secretario, Neogest Studio; la licencia del entorno de 7D está vencida.
8. **Verificación visual del estilo 2026:** falta comprobar a ojo la mayoría de las apps, y en todas la vista móvil y el modo claro. Las capturas anteriores al 6-12-2026 hay que rehacerlas.
9. **Seguridad y RGPD abiertos:** ver «Pendientes y riesgos abiertos» de la sección 6.
10. **Sin URL pública documentada:** Insultator y AJ Sistema.
11. **Comisión sobre cada cobro** (Base44 o Stripe): pendiente de confirmar.
12. **SaniFacil:** funciones y dirección nuevas sin publicar. Cuando estén, actualizar su ficha (categoría 3b), `PlanesEstudio.jsx`, el Centro y los enlaces.
13. **Intro solo la primera vez:** aplicada en SaniFacil el 9-12-2026; pendiente de llevarla al kit (`intro-neogest.js`) y al resto de apps, publicando cada una y comprobando que carga. AJ Sistema original no se toca.
14. **Título de la serie:** el Jambo ahora se llama «el Nene»; sin decidir si «El Jambo que sabe» cambia (sale en vídeos, títulos y hashtags).
15. **Decorados fotorrealistas sin usar aún en los episodios:** están dados de alta en el motor pero el guionista todavía no los elige; falta decidir cuándo sustituyen a los 3D.
16. **Madre de Felipe:** falta que el montaje admita una voz por teléfono sin dibujo (voz ya diseñada). Ojo Pollo, Anfeta, Ruskis y el niño (mudo) quedaron de alta el 25/12/2026. **Niño del bloque:** sin voz (Google bloqueó la descripción).
17. **Copiloto Pro GPS:** nombre definitivo (sustituye al intermedio «GPS Lab Pro»). Los registros históricos (`estadisticas.json`, `leads.json`, `tablon.md`, piezas publicadas) y las direcciones internas (`/ir/gps-andaluz`, archivos `gps-andaluz-*`) conservan el nombre anterior a propósito, para no romper enlaces ya publicados. Pendiente: la pieza `publicados/807_gps_andaluz_novedades_v2_v2` ya está publicada y su `post.json` dice «GPS Andaluz».
18. **Mercado de YouTube (México, Argentina, Colombia) frente a promos de apps españolas:** regla aplicada el 19-12-2026; decidir el 02-01-2027 con vistas/h por formato si se mantiene y si se crea contenido propio para Latinoamérica (jerga neutra, apps genéricas).
19. **Vídeos de neogestlab.com y del Centro con la frase:** 14 `.srt` en `public/videos` la llevan y otros 2 dicen «Prueba gratis». Rehacerlos cuando Base44 vuelva a permitir editar (créditos de integración, previsiblemente desde el 24-12-2026).
20. **Pieza 809 (retenida en `revision/`):** lleva la frase en voz y tarjeta; no publicarla así.
21. **Instagram y TikTok:** la API no permite editar el pie ya publicado. 73 publicaciones de Instagram la llevan solo en el pie (vídeo sin la frase): quedan hasta que se decida editarlas a mano en la app o borrarlas. TikTok no se edita ni borra por API. Sin comprobar que el token de Meta permita borrar en Instagram.
22. **Sin comprobar si llevan la frase:** 801, 802, 805, 806, 711 y 715. La retirada los trata como «voz» y recorta solo si la oye.
23. **Factura7D:** regrabar el vídeo corto de la ficha y la voz del paso 1 de su demo (retirados el 24-12-2026 porque mencionaban QR y VERI*FACTU).
24. **Capturas de demostración de pantallas de dentro:** 43 siguen con el aspecto antiguo; hace falta sesión en entornos de pruebas.
25. **Capturas de Google Play de Casa al Día:** 8, con el nombre antiguo.
26. **Recortes y modos antiguos en Python:** con la norma visual, pero sin probar en vídeo completo.
27. **Cierre con la bola del mundo** (`cierre_mundo.mp4`): sigue con el aspecto antiguo; por rehacer.
28. **Decorados 2D:** sin revisar si llevan cartel de marca.
29. **«Te afecta» 820 a 824:** los cinco aprobados por Calidad (95) y con el control de audio limpio el 25-12-2026; desde el 27-12 salen como promos, martes y viernes a las 13:40. En el 824 la voz lleva un corte de 0,25 s («Afecta a fabricantes»): pasa el control, pero falta que el dueño lo escuche.
30. **Duda abierta para el dueño, la firma en el cierre:** la directiva de redes (formato «Promo de app») y la regla 11 del estándar de Calidad todavía dicen que la tarjeta de cierre lleva «By Neogest Lab»; el código y Calidad aplican desde el 22-12-2026 el cierre sin firma. Hay que dejar un solo criterio escrito.
31. **Vídeo 819 (mascotas):** conserva el cierre antiguo, con firma y subtítulo; aprobado por Calidad, no se ha tocado.
