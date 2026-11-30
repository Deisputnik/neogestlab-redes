# Varias claves de Gemini (más voces al día, gratis)

Cada clave de Gemini (plan gratuito) tiene su propia cuota: 20 peticiones de voz al día (10 por modelo × 2 modelos; reinicio 09:00 de Madrid).
Con más claves, de otras cuentas de Google, la cuota diaria se multiplica. Las voces no cambian: mismo modelo y mismas voces con cualquier clave.

## Añadir una clave
1. Entra en <https://aistudio.google.com/apikey> con OTRA cuenta de Google (un proyecto distinto por clave) y pulsa «Crear clave de API».
2. En GitHub: repo → Settings → Secrets and variables → Actions → New repository secret.
3. Nombre `GEMINI_API_KEY_2` (la siguiente, `GEMINI_API_KEY_3`... hasta `GEMINI_API_KEY_10`) y pega la clave. No hace falta tocar nada más.
La clave de siempre sigue siendo `GEMINI_API_KEY`. Los secretos que no existan se ignoran; no hace falta rellenar los huecos en orden.
La clave nunca va en archivos, logs ni commits (el repo es público): solo en Secrets.

## Cómo funciona
- Se usa primero la 1, luego la 2... Con 429 (cuota agotada) se pasa a la siguiente clave con el MISMO modelo y la MISMA voz; la agotada se marca para hoy.
- Clave rechazada (401/403/«API key not valid»): se marca inválida hoy y se sigue con las demás.
- El episodio solo espera «gemini sin cuota hoy» (`_espera_voz`) cuando TODAS las claves presentes están agotadas o inválidas.
- Al añadir o cambiar una clave, `episodios_pendientes.py` la detecta y relanza las esperas sin aguardar los 12 min.
- Contador por clave en `equipo/control/gemini_gasto.json` (`claves: {"1": {...}, "2": {...}}`; solo números de hueco y una huella de 6 caracteres, nunca la clave).
  El formato antiguo (`fecha`, `peticiones`, `agotado`) se sigue escribiendo (suma de claves) y se lee como el hueco 1.
- El Guionista (texto) también rota claves ante un 429 (herramientas/gemini_claves.py, `Rotor`).

## Aviso: las voces diseñadas pertenecen a un proyecto
Las voces `voice_…` (Felipe, Sindy, Conchaquetón, Jambo, Neo) se diseñaron con la clave de siempre y NO está comprobado que otro proyecto pueda usarlas. Si Gemini no las deja usar desde otro proyecto,
la clave nueva recibe error de voz: no se cambia de voz, esa clave queda sin servir esa voz hoy (`sin_voz` en el contador) y se usa otra clave.
Para que una clave nueva sirva para todo el reparto, hay que re-crear las voces con ella (workflow de audición/«disenar») o comprobar que las ve.
Rosa usa `es-es-podcaster-5`, que parece una voz prediseñada (sin comprobar).

## Probar sin gastar cuota
`cd herramientas && python3 -m unittest test_gemini_claves -v` (todo simulado). Estado actual sin claves: `python3 herramientas/gemini_claves.py`.
