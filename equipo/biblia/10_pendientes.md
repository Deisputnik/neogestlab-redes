<!-- Categoría de la Biblia de Neogest Lab. Índice: BIBLIA_NEOGEST_LAB.md -->
## 10. Pendientes y dudas abiertas

Puntos en los que las fuentes se contradicen o falta un dato. Hasta que se resuelvan, no se afirma nada sobre ellos sin comprobarlo.

1. **Qué app sirve ajreparacion.com.** El catálogo dice AJ Reparación web (6a28f87ed486ec55c40122d6); las correcciones RGPD dicen que la sirve la app original AJ Sistema. Comprobar el dominio en Base44 antes de tocar nada.
2. **ElevenLabs en las instrucciones del proyecto.** Siguen diciendo «voz Johnny» y «tope de 20.000 caracteres». Lo vigente es lo de la directiva (sección 7): Martin Osborne narra, Johnny es solo Neo y hay dos cuentas (darbishf ≈ 20.000 créditos; ajreparcion, renovada el 12-12 con 30.000; saldo actual y clave en los secretos: sin dato) con su propio saldo. Corregir las instrucciones.
3. **Cobro en Gestoría7D.** El catálogo dice «operativa con pagos (webhook Stripe en código)»; su ficha, que faltan las claves y solo hay «Solicitar plan». No afirmar pago con tarjeta.
4. **Fichas desfasadas.** `claude/apps/factura7d-verifactu.md` (3 facturas; 5,90 y 12,90 €) y los topes del plan Gratis de `claude/apps/gestoria7d.md` no coinciden con el catálogo, que es el que vale.
5. **Recepcionista 24h.** Sin precio aprobado (solo propuesta) y sin confirmar si el proveedor permite la reventa.
6. **Secretario Taller** (6b19ac6075bc19e8feb86780): app nueva sin inspeccionar ni ficha.
7. **Entornos de pruebas que faltan:** GH PLUS (requiere visto bueno del dueño), Factura7D, Gestoría7D, APPCC Fácil, Bandeja Autónoma, Secretario, Neogest Studio; la licencia del entorno de 7D está vencida.
8. **Verificación visual del estilo 2026:** falta comprobar a ojo la mayoría de las apps, y en todas la vista móvil y el modo claro. Las capturas anteriores al 6-12-2026 hay que rehacerlas.
9. **Seguridad y RGPD abiertos:** ver «Pendientes y riesgos abiertos» de la sección 6.
10. **Sin URL pública documentada:** GPS Andaluz, MEDICATOR, GH PLUS, Insultator, Studio Beats PRO, Neogest Taller y AJ Sistema.
11. **Comisión sobre cada cobro** (Base44 o Stripe): pendiente de confirmar.
12. **SaniFacil (nuevo nombre de APPCC Fácil):** nombre, funciones, planes y dirección nuevos sin publicar. Cuando estén, actualizar su ficha (sección 3), los precios (sección 5), `PlanesEstudio.jsx`, el Centro y los enlaces.
13. **Intro solo la primera vez:** aplicada en SaniFacil el 9-12-2026; pendiente de llevarla al kit (`intro-neogest.js`) y al resto de apps, publicando cada una y comprobando que carga. AJ Sistema original no se toca.
14. **Título de la serie:** el Jambo ahora se llama «el Nene»; sin decidir si «El Jambo que sabe» cambia (sale en vídeos, títulos y hashtags).
15. **Decorados fotorrealistas sin usar aún en los episodios:** están dados de alta en el motor pero el guionista todavía no los elige; falta decidir cuándo sustituyen a los 3D.
16. **Voz y dibujo de los personajes nuevos** (vecino inspector, Ojo Pollo, Anfeta, Ruskis, niño, madre de Felipe): hasta que existan solo se citan.
17. **YouTube sin medir por API:** conectar YouTube a Buzzfy y dar el alcance `yt-analytics.readonly` al token (guía `equipo/youtube_analytics_alcance.md`); ambos pasos requieren que el dueño inicie sesión con la cuenta del canal.
18. **Mercado de YouTube (México, Argentina, Colombia) frente a promos de apps españolas:** regla aplicada el 19-12-2026; decidir el 02-01-2027 con vistas/h por formato si se mantiene y si se crea contenido propio para Latinoamérica (jerga neutra, apps genéricas).
