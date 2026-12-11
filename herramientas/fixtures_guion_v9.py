"""Guion de ejemplo v9 para las pruebas (11/12/2026): cumple TODAS las comprobaciones del Guionista y de la autocrítica.
Es un guion de prueba escrito a mano, no una pieza del repo: `guion_v9(capitulo, guino)` devuelve una copia nueva cada vez."""
import copy

BASE = {
    "slug": "garaje_luz_fantasma", "set": "salon3d", "hora": 19, "_guion_v9": True,
    "moraleja": "Quien te alquila el garaje, te cobra la luz.",
    "recuerdo": None,
    "titulo_fijo": "CUANDO TE COBRAN LA LUZ DE UN GARAJE FANTASMA",
    "premisa_una_frase": "Rosa recibe una factura de cien euros de luz de un garaje que nadie recuerda tener y busca al culpable de pagarla.",
    "gancho_tipo": "pregunta_abierta", "promesa": "¿De quién es el garaje que gasta la luz?",
    "giro": "Parecía un garaje de nadie y Felipe se lo alquiló al Pintas para su congelador.",
    "marca": False, "nombre_completo_dicho": "felipe", "ambito": "dinero_de_casa",
    "por_que_funcionara": "Cobro que nadie contrató con culpable inesperado, como los más vistos de YouTube.",
    "chiste_base": "Te llega la factura de un garaje que no tienes y resulta que lo alquiló el cuñado.",
    "resumen": "Rosa recibe una factura de luz de un garaje ajeno; Neo descubre que Felipe se lo alquiló al Pintas y que ella paga los cien euros.",
    "capitulo": 902, "titulo_capitulo": "El garaje con luz propia",
    "avance_siguiente": "El Pintas ya busca otro garaje con enchufe",
    "caso_real": {"tipo_fuente": "nota de prensa de una asociación de consumidores", "resumen": "Una factura de luz llega a nombre de una persona por un local que no usa y que otra persona tenía alquilado."},
    "coletillas": {"jambo": "Dame algo, por mis hijos"},
    "gancho_favorito": "¿Eres más de Rosa que cobra o de Felipe que alquila?",
    "golpes_humor_negro": [
        {"escena": 3, "frase": "Ese congelador cena mejor que nosotros.", "por_que_incomoda": "Se acepta como normal que un aparato coma mejor que ellos."},
        {"escena": 9, "frase": "Rosa pagó los cien.", "por_que_incomoda": "La víctima de la factura acaba pagando todo sin que nadie se disculpe."},
    ],
    "siembra": {"palabra": "garaje"},
    "memoria_nueva": [],
    "pregunta_final": {"id": "", "tema": "congelador", "texto": "¿Un congelador apagado ahorra o solo descansa?", "respuesta_neo": "Sin créditos de uso."},
    "escenas": [
        {"e": "gancho", "h": "rosa", "emo": "sorpresa", "t": "¡Cien euros de luz! ¿De qué garaje?", "p": ["rosa", "felipe"], "plano": "general"},
        {"e": "gag", "h": "felipe", "emo": "chulea", "t": "Ese garaje es de Sindy. Seguro.", "p": ["felipe", "rosa"],
         "por_que_hace_gracia": "Felipe sentencia con seguridad total a quién culpar sin saber nada del garaje."},
        {"e": "gag", "h": "sindy", "emo": "ironia", "t": "Yo no tengo garaje. Ese congelador cena mejor que nosotros.", "p": ["sindy", "felipe"], "risa": True,
         "por_que_hace_gracia": "Comparación imposible: un congelador que come mejor que los personajes, dicho con frialdad."},
        {"e": "gag", "h": "rosa", "emo": "enfado", "set": "cocina2", "t": "Alguien enchufa algo en ese garaje. ¡Y a mi nombre!", "p": ["rosa", "sindy"],
         "por_que_hace_gracia": "Rosa se indigna solo cuando algo sale a su nombre, no por el dinero en sí."},
        {"e": "gag", "h": "jambo", "emo": "cansado", "t": "¡Qué pasa, loco! Vendo helados de la abuela. Dame algo, por mis hijos.", "p": ["jambo"], "plano": "primerplano",
         "por_que_hace_gracia": "El Pintas ofrece un negocio absurdo en mitad de la bronca sin que nadie se lo haya pedido."},
        {"e": "gag", "h": "felipe", "emo": "sorpresa", "giro": True, "risa": True, "t": "Yo alquilé el garaje al Pintas para amortizar la luz.", "p": ["felipe", "rosa"],
         "por_que_hace_gracia": "El cuñado que acusaba a otra es el que alquiló el garaje y presume de que lo amortiza."},
        {"e": "gag", "h": "jambo", "emo": "grita", "t": "¡Pero qué dices, loco! ¡Qué pasa, loco! Pagaba Felipe.", "p": ["jambo"],
         "por_que_hace_gracia": "El Pintas se desentiende con descaro de la deuda que él mismo generó."},
        {"e": "gag", "h": "sindy", "emo": "grita", "t": "¡Felipe Lotas vende helados con tu luz, Rosa! ¡Que lo resuelva el Neo!", "p": ["sindy", "rosa"],
         "por_que_hace_gracia": "Sindy resume el negocio entero en una frase y se lo echa en cara a Rosa."},
        {"e": "remate", "h": "neo", "emo": "seco", "t": "Dato: el garaje gasta cien euros de luz. Felipe cobró cuarenta al Pintas. Rosa pagó los cien.", "p": ["neo", "rosa"], "plano": "primerplano",
         "por_que_hace_gracia": "Tres cifras en tres tiempos: el que acusó cobra, el que vende no paga y quien paga todo es Rosa."},
        {"e": "cierre", "h": "neo", "emo": "normal", "t": "Quien te alquila el garaje, te cobra la luz."},
    ],
}


def guion_v9(capitulo=902, guino=None):
    """Copia del guion de prueba. `guino`: (ISO, texto del guiño que sustituye la réplica 2 de Felipe) o None."""
    g = copy.deepcopy(BASE)
    g["capitulo"] = capitulo
    if guino:
        iso, texto = guino
        g["guino_pais"] = iso
        g["escenas"][1]["t"] = texto
    return g
