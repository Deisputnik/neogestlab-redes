#!/usr/bin/env python3
"""A/B del hueco tras la primera frase (25/12/2026). Sin red. Los tiempos se prueban en render/estudio/test/ab_pausa.test.mjs."""
import json, os, subprocess, sys, tempfile, unittest
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import aplicar_claves_render as AC
import aprendizaje as ap
import formato_serie as FS
import retencion as rt

SI = {"activo": True}


class Asignacion(unittest.TestCase):
    def test_paridad(self):
        self.assertEqual([FS.ab_pausa("673_jambo_x", c, SI) for c in (213, 214, 215, 216)], ["A", "B", "A", "B"])

    def test_fuera_de_la_prueba(self):
        self.assertIsNone(FS.ab_pausa("678_sabias_que_x", 214, SI))
        self.assertIsNone(FS.ab_pausa("rec578_ex1_x", 214, SI))
        self.assertIsNone(FS.ab_pausa("673_jambo_x", None, SI))
        self.assertIsNone(FS.ab_pausa("673_jambo_x", 214, {"activo": False}))
        self.assertEqual(FS.ab_pausa_config("/no/existe.json"), {})


class Registro(unittest.TestCase):
    def test_llega_a_los_rasgos_de_aprendizaje(self):
        self.assertEqual(ap.rasgos_pieza("673_jambo_x", {}, {"ab_pausa": "B"}, {})["ab_pausa"], "B")
        self.assertIsNone(ap.rasgos_pieza("673_jambo_x", {}, {}, {})["ab_pausa"])

    def test_sobrevive_al_guardado_del_render(self):
        self.assertIn("ab_pausa", AC.CLAVES)
        self.assertIn("ab_hueco_s", AC.CLAVES)

    def test_resumen_a_contra_b(self):
        def p(v, ret):
            return {"rasgos": {"ab_pausa": v}, "m": {"duracion_s": 40}, "curva": [[0.1, 1.0], [0.2, ret], [0.3, 0.3]]}
        r = rt.resumen_ab([p("A", 0.6), p("B", 0.8), p(None, 0.9)], minimo=1)
        self.assertEqual((r["A"]["n"], r["A"]["ret_8s"], r["B"]["n"], r["B"]["ret_8s"], r["listo"]), (1, 60.0, 1, 80.0, True))
        self.assertAlmostEqual(r["A"]["t50_s"], 9.3, 1)
        self.assertFalse(rt.resumen_ab([p("A", 0.6)], minimo=8)["listo"])


if __name__ == "__main__":
    unittest.main()
