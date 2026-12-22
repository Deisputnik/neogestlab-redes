#!/usr/bin/env python3
"""Frases retiradas por el dueño (22/12/2026): «no quiero esa frase en ningún sitio». Función pura, sin dependencias.

`limpiar(texto, red)` cambia el cierre antiguo («Pide tu prueba gratuita…», «Solicita…», «Pruébala gratis: 2 facturas…») por
«Todo un mundo de apps, hecho para ti.» y el enlace de la web. Solo toca el cierre comercial: una historia que hable de una
«prueba gratis» trampa se queda como está. La usan los publicadores (red de seguridad) y herramientas/retirada_frase.py."""
import re

CIERRE = "Todo un mundo de apps, hecho para ti."
_CONDICIONES = r"(?:\s*[:,·.]?\s*sin tarjeta[^.→:\n]*?sin compromiso|\s*[:,·]?\s*sin tarjeta y sin compromiso)?"
_DESTINO = (r"(?P<destino>\s*[.:]?\s*(?:→|->)?\s*(?:(?P<url>https?://[^\s)»]+)"
            r"|enlace /solicitar del perfil(?: \(Neogest Lab\))?|enlace en el perfil))?")
FRASE = re.compile(
    r"(?:pide (?:ya )?tu prueba (?:gratuita|gratis)(?: de [A-ZÁÉÍÓÚ][^:→\n.]{1,45}(?=\s*[:→]))?" + _CONDICIONES +
    r"|prueba gratuita de [A-ZÁÉÍÓÚ][^:→\n.]{1,45}(?=\s*(?::\s*https?://|→))" + _CONDICIONES +
    r"|solicita(?: tu| una)? (?:información|demostración|demo|prueba)(?: gratuita| gratis)?" + _CONDICIONES +
    r"|pru[eé]bala gratis\s*:\s*(?:2|dos) facturas al mes(?:, sin permanencia)?)" + _DESTINO,
    re.I)


def tiene_frase(texto):
    return bool(FRASE.search(texto or ""))


def limpiar(texto, red=None):
    """Devuelve el texto sin la frase retirada; si no la lleva, lo devuelve idéntico."""
    if not tiene_frase(texto):
        return texto

    def cambio(m):
        url, destino = m.group("url"), (m.group("destino") or "")
        if url:
            punto = "." if url.endswith(".") else ""
            url = url.rstrip(".,;")
            app = re.search(r"[?&]app=([\w-]+)", url)
            src = red or (re.search(r"[?&]src=(\w+)", url) or [None, "web"])[1]
            return "%s https://neogestlab.com/?%ssrc=%s%s" % (CIERRE, "app=%s&" % app.group(1) if app else "", src, punto)
        if "perfil" in destino.lower():
            return CIERRE + " Enlace en el perfil"
        return CIERRE.rstrip(".")

    nuevo = FRASE.sub(cambio, texto)
    nuevo = re.sub(r"(hecho para ti)(?=\s*(\n|$))", r"\1.", nuevo)
    nuevo = re.sub(r"(hecho para ti)\.\.", r"\1.", nuevo)
    nuevo = re.sub(r"(hecho para ti)(?= (?:·|By |Web:))", r"\1.", nuevo)
    nuevo = re.sub(r"Enlace en el perfil(?=\s*(\n|$))", "Enlace en el perfil.", nuevo)
    return nuevo
