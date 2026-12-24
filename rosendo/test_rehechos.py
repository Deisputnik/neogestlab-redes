"""Segundas versiones: tres al día, sin repetir episodio ni hora, y respetando lo que ya funciona (24/12/2026)."""
import datetime as dt
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

R = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [R, os.path.join(R, "piloto")]
import apertura  # noqa: E402
import segundas as H  # noqa: E402

Z = ZoneInfo("Europe/Madrid")
D = {"funciona": {"01_a": ["tiktok"]}, "no": ["03_c"], "versiones": {"01_a": {"gancho": ["x"], "titulo": "Nuevo"}}}


def agenda():
    return {"episodios": [{"slug": s, "idioma": i, "fecha": f, "estado": e, "titulo": "T", "descripcion": "d"} for s, i, f, e in (
        ("01_a", "es", "2026-12-21T19:00", "programado"), ("01_a_en", "en", "2026-12-21T19:00", "programado"),
        ("02_b", "es", "2026-12-22T13:30", "programado"), ("03_c", "es", "2026-12-22T19:00", "programado"),
        ("04_d", "es", "2026-12-24T19:00", "programado"), ("05_e", "es", "2026-12-23T19:00", "pendiente"))]}


def test_plan_estable_y_sin_repetir():
    a, t = agenda(), dt.datetime(2026, 12, 24, 1, tzinfo=Z)
    n = H.planifica(a, t, d=D)
    assert [(r["de"], r["fecha"]) for r in n] == [("01_a", "2026-12-24T09:30"), ("02_b", "2026-12-24T11:30"), ("04_d", "2026-12-26T09:30")]
    assert n[0]["redes"] == ["instagram", "facebook"] and n[0]["titulo"] == "Nuevo" and n[1]["titulo"] == "T"
    assert H.planifica(a, t, d=D) == []


def test_nunca_programa_en_el_pasado():
    assert all(r["fecha"] > "2026-12-24T12:00" for r in H.planifica(agenda(), dt.datetime(2026, 12, 24, 10, tzinfo=Z), d=D))


def test_datos_y_plano_distinto_del_original():
    d, ag = H.datos(), os.path.join(R, "agenda.json")
    eps = {e["slug"] for e in json.load(open(ag, encoding="utf-8"))["episodios"]}
    assert set(d["versiones"]) | set(d["no"]) | set(d["funciona"]) <= eps
    for s, v in d["versiones"].items():
        assert len(v["titulo"]) <= 100 and all(len(re.sub(r"\\*", "", x)) <= 18 for x in v["gancho"]), s
        nuevo = apertura.elige(s + "_r1", ag, apertura.CAMARAS)[0]
        assert nuevo not in ("primer_plano", apertura.elige(s, ag, apertura.CAMARAS)[0]), s


def test_publica_carga_este_modulo():
    import publica  # noqa: F401  (añade herramientas/ a la ruta: ahí hay otro rehechos.py)
    assert __import__("segundas").planifica is H.planifica


def test_solo_se_remonta_lo_viejo_con_tiempo():
    import datetime as dt
    import medios as M
    t = dt.datetime(2026, 12, 24, 14, tzinfo=M.P.ZONA)
    a = {"episodios": [{"slug": "a", "fecha": "2026-12-27T13:30"}, {"slug": "b", "fecha": "2026-12-25T13:30"}, {"slug": "c", "fecha": "2026-12-27T13:30"}]}
    assert M.viejos(a, t, {"a.mp4": "2026-12-23T10:00:00Z", "b.mp4": "2026-12-23T10:00:00Z", "c.mp4": "2099-01-01T00:00:00Z"}) == {"a.mp4"}
