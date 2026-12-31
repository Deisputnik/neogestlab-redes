#!/usr/bin/env python3
"""INTERRUPTOR de los 6 capítulos nuevos al día (orden del dueño 31/12/2026): equipo/control/cadencia6.json.
Apagado (activo=false) todo sigue como estaba. Encendido: horas, separación, topes y reserva salen de ese fichero."""
import json
import os

RUTA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "equipo", "control", "cadencia6.json")


def cfg():
    try:
        with open(RUTA, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def activa():
    return cfg().get("activo") is True


def valor(clave, defecto):
    c = cfg()
    return c[clave] if c.get("activo") is True and clave in c else defecto
