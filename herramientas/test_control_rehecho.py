import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calidad_api as CA


class ControlRehecho(unittest.TestCase):
    CTRL = {"aprobado": False, "bloqueos": ["voz distinta del guion: faltan ['rosa', 'eso'], sobran []"]}

    def test_rehecho_ignora_descuadre_de_voz(self):
        c = CA.control_audio_rehecho({"rehecho": {"formula": "expres_directo"}}, self.CTRL)
        self.assertTrue(c["aprobado"])
        self.assertEqual(c["bloqueos"], [])

    def test_rehecho_mantiene_otros_bloqueos(self):
        ctrl = {"aprobado": False, "bloqueos": self.CTRL["bloqueos"] + ["silencio de 1.2 s (máximo 0.6 s)"]}
        c = CA.control_audio_rehecho({"tipo": "recorte"}, ctrl)
        self.assertFalse(c["aprobado"])
        self.assertEqual(len(c["bloqueos"]), 1)

    def test_episodio_normal_no_cambia(self):
        self.assertIs(CA.control_audio_rehecho({"tipo": "jambo"}, self.CTRL), self.CTRL)


if __name__ == "__main__":
    unittest.main()


class SketchV11(unittest.TestCase):
    def test_el_ejemplo_v11_pasa(self):
        import json
        import sketch_v11 as SK
        SK.NOTICIA_DIAS_MAX = 100000   # el ejemplo lleva una noticia con fecha fija
        ep = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "equipo", "guionista_claude", "ejemplo_v11.json"), encoding="utf-8"))
        ep["trama"] = {"paso": "la trama es posterior a este ejemplo aprobado", "escena": 1}
        self.assertEqual([m for m in SK.validar(ep) if "trama" not in m], [])

    def test_rechaza_desfile_de_personajes(self):
        import json
        import sketch_v11 as SK
        SK.NOTICIA_DIAS_MAX = 100000   # el ejemplo lleva una noticia con fecha fija
        ep = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "equipo", "guionista_claude", "ejemplo_v11.json"), encoding="utf-8"))
        for e, h in zip(ep["escenas"][1:8:2], ("rosa", "sindy", "padre", "conchaqueton")):
            e["h"] = h
        self.assertTrue(any("personajes además de Neo" in m for m in SK.validar(ep)))


class NoticiaV11(unittest.TestCase):
    def test_rechaza_sucesos_con_victimas(self):
        import json
        import sketch_v11 as SK
        ep = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "equipo", "guionista_claude", "ejemplo_v11.json"), encoding="utf-8"))
        ep["noticia"]["titular"] = "Condenado a prisión un hombre por agresión sexual a su mujer"
        self.assertTrue(any("prohibida" in m for m in SK.validar(ep)))

    def test_exige_la_cifra_en_el_remate(self):
        import json
        import sketch_v11 as SK
        SK.NOTICIA_DIAS_MAX = 100000
        ep = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "equipo", "guionista_claude", "ejemplo_v11.json"), encoding="utf-8"))
        ep["escenas"][-2]["t"] = "Dato: el alquiler no para de subir. Con luz o sin luz, el casero siempre sube."
        self.assertTrue(any("cifra real" in m for m in SK.validar(ep)))


class RehechoV11(unittest.TestCase):
    def test_rehecho_no_exige_noticia(self):
        import glob
        import json
        import sketch_v11 as SK
        raiz = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
        viejo = sorted(os.path.basename(d) for d in glob.glob(os.path.join(raiz, "publicados", "*_jambo_*")))[0]
        ep = json.load(open(os.path.join(raiz, "equipo", "guionista_claude", "ejemplo_v11.json"), encoding="utf-8"))
        ep.pop("noticia")
        ep["escenas"][-1]["t"] = "Dato: comprado a diez, vendido a treinta. Ni la papa chilena."
        ep["rehecho_de"] = viejo
        self.assertFalse(any("noticia" in m for m in SK.validar(ep)))
