#!/usr/bin/env python3
"""Programa en Buffer los Shorts de Matías para Instagram, TikTok y Facebook: el mismo flujo que Rosendo.

Misma hora que YouTube (matias/agenda.json), historia 15 min después (TikTok no) y etiqueta de IA.
Los vídeos salen de la release «matias». Usa su propia clave de Buffer: nunca toca otras cuentas.

  BUFFER_API_KEY_MATIAS=… python3 matias/otras_redes.py [--simular]
"""
import importlib.util, os, sys, types
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(D), "rosendo"))
# Copia propia del módulo de Rosendo: así sus ajustes no cambian los de Rosendo.
_ficha = importlib.util.spec_from_file_location("redes_matias", os.path.join(os.path.dirname(D), "rosendo", "redes.py"))
base = importlib.util.module_from_spec(_ficha)
_ficha.loader.exec_module(base)

NOMBRES = ("matiasytuia", "matiastuexpertoenia")   # usuario de Instagram/TikTok y nombre de la página de Facebook


def es_nuestro(canal):
    n = (canal.get("name") or "").lower().replace("í", "i")
    return canal["service"] in base.REDES and "".join(c for c in n if c.isalnum()) in NOMBRES


def texto(e):
    return e["descripcion"].replace(" #shorts", "")[:2100]   # la descripción ya empieza por el título


base.RAIZ, base.RELEASE, base.CLAVES = D, "matias", ("BUFFER_API_KEY_MATIAS",)
base.es_nuestro, base.texto, base.DESDE = es_nuestro, texto, {}
base.fotos = types.SimpleNamespace(entradas=lambda agenda: [])   # las fotos con frase son de Rosendo

if __name__ == "__main__":
    if not os.environ.get("BUFFER_API_KEY_MATIAS", "").strip():
        print("::warning::Falta el secreto BUFFER_API_KEY_MATIAS: no se programa nada en Instagram, TikTok ni Facebook de Matías")
        sys.exit(0)
    sys.exit(base.main("--simular" in sys.argv))
