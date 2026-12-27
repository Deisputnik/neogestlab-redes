import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motor_crecimiento as mc  # noqa: E402


def test_compartir_pesa_mas():
    assert mc.puntos({"reach": 100, "shares": 2}) > mc.puntos({"reach": 100, "likes": 2})
    assert mc.puntos({"reach": 5, "shares": 9}) is None


def test_informe():
    posts = [{"caption": f"Video {i}\nx", "metricas": {"reach": 100, "likes": i}} for i in range(8)]
    t = mc.informe({"posts": posts})
    assert "«Video 7»" in t.split("\n")[0] and "«Video 0»" in t.split("\n")[1]
    assert mc.informe({"posts": posts[:2]}) == ""


def test_parte2(tmp_path):
    import json
    d = tmp_path / "publicados" / "1_jambo_a"
    d.mkdir(parents=True)
    (tmp_path / "equipo").mkdir()
    (d / "resultado.json").write_text(json.dumps({"media_id": "9"}))
    assert mc.parte2({"posts": [{"id": "9", "metricas": {"reach": 100, "likes": 3}}]}, str(tmp_path)) == ["1_jambo_a"]
