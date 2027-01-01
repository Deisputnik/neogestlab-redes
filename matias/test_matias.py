import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voz, monta
D = os.path.dirname(os.path.abspath(__file__))


def test_guiones_completos_y_cortos():
    for f in glob.glob(f"{D}/guiones/*.json"):
        g = json.load(open(f, encoding="utf-8"))
        assert len(g["gancho"]) == 2 and max(map(len, g["gancho"])) <= 20, f
        assert g["fuente"].startswith("https://www.incibe.es"), f
        assert len(" ".join(g["frases"])) <= 450, f
        assert len(g["titulo"]) <= 100 and "ficción" in g["descripcion"], f


def test_agenda_apunta_a_guiones():
    a = json.load(open(f"{D}/agenda.json", encoding="utf-8"))
    assert all(os.path.exists(f"{D}/guiones/{e['slug']}.json") for e in a["episodios"])


def test_palabras_desde_caracteres():
    al = {"characters": list("Hola, tú"), "character_start_times_seconds": [i / 10 for i in range(8)],
          "character_end_times_seconds": [(i + 1) / 10 for i in range(8)]}
    assert [p["w"] for p in voz.palabras(al)] == ["Hola,", "tú"]
