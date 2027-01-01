"""Primeros guiones de Matías. Cada uno: gancho (segundo 0), frases de voz, fuente y textos."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
PIE = "\n\nMatías es un personaje de ficción creado con IA.\n#estafas #inteligenciaartificial #ciberseguridad #shorts"
INCIBE_VOZ = "https://www.incibe.es/linea-de-ayuda-en-ciberseguridad/casos-reales/clonan-la-voz-de-su-hija-con-ia-para-intentar-estafar-una-usuaria-senior"
G = [
 ("01_voz_clonada", ["TU HIJO TE LLAMA", "¿SEGURO QUE ES ÉL?"], "Si tu hijo te llama pidiendo dinero, puede no ser él", INCIBE_VOZ, [
  "Si tu hijo te llama llorando y pide dinero, puede no ser él.",
  "Con un audio corto de una red social, una inteligencia artificial puede copiar una voz.",
  "Te llaman, hay una urgencia y te piden dinero ya.",
  "No pagues. Cuelga y llama tú al número de siempre.",
  "Y pactad hoy una palabra secreta en casa.",
  "Soy Matías. Sígueme y que no te la cuelen."]),
 ("02_numero_nuevo", ["¿TE HA ESCRITO", "TU «HIJO»?"], "Si te escriben «Mamá, este es mi número nuevo», para", "https://www.incibe.es/ciudadania/avisos", [
  "¿Te han escrito: mamá, este es mi número nuevo? ¡Para!",
  "Así empieza un timo muy repetido en WhatsApp.",
  "Primero te dan pena. Después te piden que pagues algo urgente.",
  "Antes de contestar, llama al número antiguo.",
  "Si no lo coge, pregunta algo que solo vosotros sepáis.",
  "Soy Matías. Reenvíalo a quien más lo necesite."]),
 ("03_sin_faltas", ["¿TE FÍAS SI ESTÁ", "BIEN ESCRITO?"], "Tú buscas faltas para cazar un timo: ya no basta", "https://www.incibe.es/ciudadania/avisos", [
  "¿Tú buscas faltas para cazar un timo? Ya no te sirve.",
  "La inteligencia artificial escribe mensajes perfectos.",
  "Mira otras tres cosas: quién lo envía, a dónde lleva el enlace y cuánta prisa te meten.",
  "Si dudas, no pulses.",
  "Entra tú en la web oficial escribiendo la dirección.",
  "Soy Matías. Sígueme para el próximo truco."]),
 ("04_palabra_clave", ["¿TU FAMILIA TIENE", "PALABRA SECRETA?"], "¿Tu familia tiene ya una palabra secreta contra las estafas?", INCIBE_VOZ, [
  "¿Tu familia tiene una palabra secreta? Te puede salvar.",
  "Elegid en casa una palabra secreta.",
  "Que no sea el nombre del perro ni nada que salga en vuestras redes.",
  "Si alguien llama pidiendo ayuda urgente, se la pides.",
  "Si no la sabe, cuelgas y compruebas por otro camino.",
  "Soy Matías. Cuéntaselo hoy a tu familia."]),
 ("05_que_no_contar", ["¿QUÉ LE CUENTAS", "TÚ A LA IA?"], "Si usas un chat de IA, no le escribas estas 4 cosas", "https://www.incibe.es/ciudadania", [
  "Si usas un chat de inteligencia artificial, no le escribas esto.",
  "Tus contraseñas.",
  "Tu DNI.",
  "Los datos de tu banco.",
  "Y datos médicos o privados de otra persona.",
  "Úsala para aprender y redactar, y cambia los nombres reales.",
  "Soy Matías. Sígueme para usarla bien."]),
]
for slug, gancho, titulo, fuente, frases in G:
    d = titulo + ".\n\nFuente: " + fuente + PIE
    json.dump({"slug": slug, "idioma": "es", "gancho": gancho, "titulo": titulo, "descripcion": d,
               "fuente": fuente, "frases": frases},
              open(os.path.join(D, "guiones", slug + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
agenda = os.path.join(D, "agenda.json")
if not os.path.exists(agenda):
    fechas = ["2027-01-04T13:30", "2027-01-04T19:00", "2027-01-05T13:30", "2027-01-05T19:00", "2027-01-06T13:30"]
    eps = []
    for (slug, *_), f in zip(G, fechas):
        g = json.load(open(os.path.join(D, "guiones", slug + ".json"), encoding="utf-8"))
        eps.append({"slug": slug, "idioma": "es", "fecha": f, "titulo": g["titulo"], "descripcion": g["descripcion"], "estado": "pendiente"})
    json.dump({"canales": {"es": "@matiastuexpertoia"}, "episodios": eps}, open(agenda, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
