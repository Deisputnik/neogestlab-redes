"""Interruptor de los 6 al día (equipo/control/cadencia6.json) y rotación de 3 días."""
import datetime as dt
import json
from unittest import mock

import bucle45 as BU
import cadencia as CAD
import montar_episodio as M
import relevo as R


def _dia(activo):
    with open(CAD.RUTA, encoding="utf-8") as f:
        c = json.load(f)
    with mock.patch.object(CAD, "cfg", return_value={**c, "activo": activo}):
        ahora = dt.datetime(2027, 2, 1, 23, 30, tzinfo=dt.timezone.utc)
        ocup, horas = [], []
        for _ in range(6):
            t = M.siguiente_hueco(ahora, ocup)
            ocup.append(t)
            horas.append(M.madrid(t).strftime("%d %H:%M"))
        return horas, R.huecos_de_hoy(ahora)


def test_apagado_sigue_un_capitulo_al_dia():
    horas, _ = _dia(False)
    assert [h[-5:] for h in horas] == ["21:30"] * 6


def test_encendido_seis_el_mismo_dia():
    horas, (huecos, maximo) = _dia(True)
    assert [h[-5:] for h in horas] == ["09:10", "12:35", "15:00", "17:40", "20:10", "21:30"]
    assert len({h[:2] for h in horas}) == 1 and maximo == 11 and len(huecos) == 11


def test_viene_apagado():
    assert CAD.activa() is False


def test_nadie_mas_de_tres_dias_sin_salir():
    ep = {"slug": "a", "escenas": [{"h": h} for h in ("jambo", "rosa", "jambo", "neo", "jambo")]}
    hoy = dt.date.today()
    hechos = [((hoy - dt.timedelta(days=1)).isoformat(), set(BU.PERSONAJES) - {"sindy"}, frozenset({"padre"}))]
    assert "Sindy" in " ".join(BU.validar_tanda([ep], hechos=hechos)["a"])
