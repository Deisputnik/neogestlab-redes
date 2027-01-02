import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voz, monta
D = os.path.dirname(os.path.abspath(__file__))


def test_guiones_completos_y_cortos():
    for f in glob.glob(f"{D}/guiones/*.json"):
        g = json.load(open(f, encoding="utf-8"))
        assert len(g["gancho"]) == 2 and max(map(len, g["gancho"])) <= 20, f
        assert g["fuente"].startswith("https://www.incibe.es"), f
        assert len(" ".join(g["frases"])) <= 620, f   # unos 40 s: casos reales contados como historia (orden 02/01/2027)
        assert len(g["titulo"]) <= 100 and "ficción" in g["descripcion"], f


def test_agenda_apunta_a_guiones():
    a = json.load(open(f"{D}/agenda.json", encoding="utf-8"))
    assert all(os.path.exists(f"{D}/guiones/{e['slug']}.json") for e in a["episodios"])


def test_alinea_rellena_lo_no_oido():
    oidas = [{"w": "Hola,", "a": 0.0, "b": 0.4}, {"w": "sí", "a": 1.0, "b": 1.2}]
    p, parecido = voz.alinea(["Hola, tú sí"], oidas)
    assert [x["w"] for x in p] == ["Hola,", "tú", "sí"] and p[1]["a"] == 0.4 and p[1]["b"] == 1.0 and parecido > 0.6
