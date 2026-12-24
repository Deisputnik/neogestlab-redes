"""Cada capítulo de Rosendo abre distinto de los cercanos (24/12/2026)."""
import json
import os
import sys

R = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(R, "piloto"))
import apertura as A  # noqa: E402


def test_siete_seguidos_distintos():
    ag = os.path.join(R, "agenda.json")
    for idioma in ("es", "en"):
        eps = sorted((e["fecha"], e["slug"]) for e in json.load(open(ag, encoding="utf-8"))["episodios"] if e["idioma"] == idioma)
        s = [A.elige(x, ag, A.CAMARAS) for _, x in eps]
        assert all(len({c for c, _ in s[i:i + 7]}) == 7 for i in range(len(s) - 6))
        assert len(set(s[:35])) == len(s[:35])


def test_fuera_de_agenda_y_sin_planos():
    assert A.elige("99_nada", "/no/existe", ["medio"])[0] == "medio"
    assert A.elige("99_nada", "/no/existe", [])[0] is None


def test_la_entrada_tambien_cambia():
    ag = os.path.join(R, "agenda.json")
    eps = sorted((e["fecha"], e["slug"]) for e in json.load(open(ag, encoding="utf-8"))["episodios"] if e["idioma"] == "es")
    s = [A.entrada(x, ag) for _, x in eps]
    assert all(a != b for a, b in zip(s, s[1:])) and set(s) == set(A.ENTRADAS) == set(A.SONIDO)
