"""Pruebas del fichero de ciclo de ElevenLabs (equipo/control/eleven_ciclo.json) y de la mezcla de contadores por ciclo (04/12/2026)."""
import json, os, sys, unittest

HERR = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(HERR)
sys.path.insert(0, HERR)
import aplicar_claves_render as A


class CicloElevenTest(unittest.TestCase):
    def test_fichero_de_ciclo_valido(self):
        c = json.load(open(os.path.join(RAIZ, "equipo", "control", "eleven_ciclo.json"), encoding="utf-8"))
        self.assertEqual(c["dia_renovacion"], 14)
        ac, nu = c["ciclos"]["2026-11-14"], c["ciclos"]["2026-12-14"]
        self.assertEqual(ac["total_plan"], 39756)
        self.assertEqual(ac["partida"]["gastado_en_cuenta"], 17458)
        self.assertLess(ac["partida"]["gastado_en_cuenta"], ac["total_plan"])
        self.assertEqual(nu["total_plan"], 121000)   # plan nuevo desde el 14/12/2026
        self.assertIsNone(nu["partida"])             # sin partida: saldo desconocido hasta leer la API
        self.assertGreater(c["reparto"]["episodios_por_dia"], 0)

    def test_contador_de_gasto_por_ciclo(self):
        g = json.load(open(os.path.join(RAIZ, "equipo", "control", "eleven_gasto.json"), encoding="utf-8"))
        self.assertRegex(g["ciclo"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertNotIn("mes", g)

    def test_mezcla_de_contadores_gana_el_ciclo_mas_reciente(self):
        viejo = {"ciclo": "2026-11-14", "episodios": 900, "promos": 10}
        nuevo = {"ciclo": "2026-12-14", "episodios": 5, "promos": 0}
        self.assertEqual(A.mezclar_contador(viejo, nuevo), nuevo)
        self.assertEqual(A.mezclar_contador(nuevo, viejo), nuevo)

    def test_mezcla_del_mismo_ciclo_toma_el_maximo_incluido_audicion(self):
        a = {"ciclo": "2026-11-14", "episodios": 100, "audicion": 0}
        b = {"ciclo": "2026-11-14", "episodios": 80, "audicion": 770}
        self.assertEqual(A.mezclar_contador(a, b), {"ciclo": "2026-11-14", "episodios": 100, "audicion": 770})


if __name__ == "__main__":
    unittest.main()
