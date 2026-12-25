import json
import os
import re
import shutil
import tempfile
import unittest

import decorados_reales as DR
import montar_episodio as M

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def fondo(set_, hora=17):
    return {"type": "set", "set": set_, "hour": hora, "night": hora >= 21}


class Decorados(unittest.TestCase):
    def test_capitulo_nuevo_usa_foto_con_respaldo(self):
        sc = [{"background": fondo("salon2")}]
        DR.aplicar({"decorados": "real"}, sc)
        self.assertEqual((sc[0]["background"]["set"], sc[0]["background"]["respaldo"]), ("salonreal", "salon2"))

    def test_sin_marca_no_cambia(self):
        sc = [{"background": fondo("salon2")}]
        DR.aplicar({}, sc)
        self.assertEqual(sc[0]["background"], fondo("salon2"))

    def test_falta_la_foto_se_queda_el_dibujo(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(DR.fondo_real(fondo("cocina3d"), d), fondo("cocina3d"))
            open(os.path.join(d, "cocinareal_dia.jpg"), "w").close()   # vacía = rota
            self.assertEqual(DR.fondo_real(fondo("cocina3d"), d), fondo("cocina3d"))

    def test_calle_de_noche_en_dibujo(self):
        self.assertEqual(DR.fondo_real(fondo("calle", 22)), fondo("calle", 22))
        self.assertEqual(DR.fondo_real(fondo("calle", 12))["set"], "callereal")

    def test_resto_de_noche_en_foto_y_otros_sin_tocar(self):
        for s in ("salon3d", "cocina2", "dormitorio3d", "bano3d", "pasillo3d", "portal"):
            self.assertTrue(DR.fondo_real(fondo(s, 22))["set"].endswith("real"), s)
        for s in ("bar", "terraza", "casa"):
            self.assertEqual(DR.fondo_real(fondo(s)), fondo(s))
        self.assertEqual(DR.fondo_real({"type": "gradient"}), {"type": "gradient"})

    def test_fotos_dadas_de_alta_en_el_motor(self):
        js = open(os.path.join(RAIZ, "render", "estudio", "src", "studio", "decorados3d.js"), encoding="utf-8").read()
        for real in set(DR.REALES.values()):
            self.assertIn('["%s",' % real, js)
            self.assertTrue(os.path.getsize(os.path.join(DR.CARPETA, real + "_dia.jpg")), real)

    def test_solo_marcan_los_capitulos_del_jambo(self):
        g = {"set": "salon3d", "moraleja": "x", "titulo_fijo": "y"}
        self.assertEqual(M.construir_eps(g, [], "999_jambo_x")[0]["decorados"], "real")
        self.assertNotIn("decorados", M.construir_eps(g, [], "999_sabias_que_x")[0])


if __name__ == "__main__":
    unittest.main()
