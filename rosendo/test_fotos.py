"""Fotos con frase: una vez cada una, en su hueco, y se publican como imagen (24/12/2026)."""
import datetime as dt
import json
import os
import re
import sys

R = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, R)
import fotos as F  # noqa: E402
import redes  # noqa: E402

AG = json.load(open(os.path.join(R, "agenda.json"), encoding="utf-8"))


def test_calendario():
    d, c = F.datos(), F.calendario()
    assert len(c) == len(d["fotos"]) == len({f["de"] for _, f in c}) == len({k for k, _ in c})
    assert all(dict((k, f["de"]) for k, f in c)[k] == v for k, v in d["fijas"].items())
    assert all(re.search(r"\\*.+\\*", f["frase"]) and f["autor"] for f in d["fotos"])


def test_se_programan_como_imagen_sin_tiktok():
    e = F.entradas(AG)
    ahora = dt.datetime.fromisoformat(e[0]["fecha"]).replace(tzinfo=redes.ZONA) - dt.timedelta(hours=1)
    p = redes.plan({"episodios": [], "fotos": e[:1]}, {"i": "instagram", "t": "tiktok", "f": "facebook"}, {"i": {}, "t": {}, "f": {}}, ahora, set())
    assert [(c, t) for _, c, t, _ in p] == [("i", "post"), ("f", "post"), ("i", "story"), ("f", "story")]
    x = redes.entrada(e[0], "i", "instagram", "post", ahora, "A")
    assert x["assets"] == [{"image": {"id": "A"}}] and x["metadata"]["instagram"]["type"] == "post"


def test_dibuja(tmp_path):
    from PIL import Image
    f = F.datos()["fotos"][0]
    assert Image.open(F.dibuja(f, False, str(tmp_path / "a.jpg"))).size == (1080, 1350)
    assert Image.open(F.dibuja(f, True, str(tmp_path / "b.jpg"))).size == (1080, 1920)
