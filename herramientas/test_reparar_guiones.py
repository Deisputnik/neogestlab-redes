import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reparar_guiones as R


def escribe(carpeta, nombre, **extra):
    ep = {"slug": "x", "set": "s", "capitulo": 170, "_guion_v9": True, "escenas": [{"e": "gancho", "h": "rosa", "t": "a"}],
          "_autocritica_calidad": {"riesgo_rechazo": True, "motivos": ["RISA: gancho"], "arreglo_sugerido": "pregunta"}}
    ep.update(extra)
    ruta = os.path.join(carpeta, nombre)
    json.dump(ep, open(ruta, "w"))
    return ruta


class Reparar(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.rev = os.path.join(self.t.name, "revisar"); self.pen = os.path.join(self.t.name, "pendientes")
        os.makedirs(self.rev); os.makedirs(self.pen)
        R.PENDIENTES = self.pen

    def tearDown(self):
        self.t.cleanup()

    def test_candidatos_nuevos_primero_y_filtra(self):
        escribe(self.rev, "2026-12-13_b.json"); escribe(self.rev, "2026-12-12_a.json")
        escribe(self.rev, "2026-12-11_viejo.json"); escribe(self.rev, "2026-12-13_ya.json", _reparaciones=2)
        escribe(self.rev, "2026-12-13_sq.json", formato="sabias_que"); escribe(self.rev, "2026-12-13_v8.json", _guion_v9=False)
        self.assertEqual([os.path.basename(r) for r in R.candidatos(self.rev)], ["2026-12-13_b.json", "2026-12-12_a.json"])

    def test_reparado_pasa_a_pendientes_y_sale_de_revisar(self):
        ruta = escribe(self.rev, "2026-12-13_b.json")
        nuevo = {"slug": "otro", "escenas": [{"e": "gancho", "h": "padre", "t": "¿Quién?"}]}
        res = R.reparar_uno(ruta, llamar_gemini=lambda p: [nuevo], evaluar=lambda ep: (False, [], {"arreglo_sugerido": "", "fuente": "t"}), validar=lambda ep: [], capitulos_usados=lambda: set(), siguiente_capitulo=lambda: 999)
        self.assertEqual(res, "reparado")
        self.assertFalse(os.path.exists(ruta))
        d = json.load(open(os.path.join(self.pen, "2026-12-13_b.json")))
        self.assertEqual(d["slug"], "x")            # slug, set y capitulo no cambian
        self.assertEqual(d["capitulo"], 170)
        self.assertFalse(d["_autocritica_calidad"]["riesgo_rechazo"])
        self.assertTrue(d["_reparado_de_revisar"])

    def test_si_sigue_mal_se_queda_en_revisar_con_contador(self):
        ruta = escribe(self.rev, "2026-12-13_b.json")
        res = R.reparar_uno(ruta, llamar_gemini=lambda p: [{"escenas": []}], evaluar=lambda ep: (True, ["RISA: x"], {}), validar=lambda ep: [], capitulos_usados=lambda: set(), siguiente_capitulo=lambda: 999)
        self.assertEqual(res, "sigue_mal")
        d = json.load(open(ruta))
        self.assertEqual(d["_reparaciones"], 1)
        self.assertTrue(d["_autocritica_calidad"]["riesgo_rechazo"])
        self.assertEqual(os.listdir(self.pen), [])

    def test_el_validador_tumba_sin_llamar_a_la_autocritica(self):
        ruta = escribe(self.rev, "2026-12-13_b.json")
        def no_debe_llamarse(ep): raise AssertionError("no")
        res = R.reparar_uno(ruta, llamar_gemini=lambda p: [{"escenas": []}], evaluar=no_debe_llamarse, validar=lambda ep: ["PADRE: falta"], capitulos_usados=lambda: set(), siguiente_capitulo=lambda: 999)
        self.assertEqual(res, "sigue_mal")

    def test_sin_respuesta_cuenta_intento(self):
        ruta = escribe(self.rev, "2026-12-13_b.json")
        self.assertEqual(R.reparar_uno(ruta, llamar_gemini=lambda p: None), "sin_respuesta")
        self.assertEqual(json.load(open(ruta))["_reparaciones"], 1)

    def test_la_correccion_recibe_motivos_y_arreglo(self):
        ruta = escribe(self.rev, "2026-12-13_b.json"); visto = []
        R.reparar_uno(ruta, llamar_gemini=lambda p: visto.append(p) or None)
        self.assertIn("RISA: gancho", visto[0]); self.assertIn("ARREGLO SUGERIDO", visto[0]); self.assertNotIn("_autocritica_calidad", visto[0])


    def test_el_original_no_cuenta_como_otro_guion_y_se_restaura_si_falla(self):
        ruta = escribe(self.rev, "2026-12-13_b.json")
        vistos = []
        def validar(ep):
            vistos.append(sorted(os.listdir(self.rev)))   # durante la validación el original está apartado
            return ["X"]
        R.reparar_uno(ruta, llamar_gemini=lambda p: [{"escenas": []}], validar=validar, capitulos_usados=lambda: set(), siguiente_capitulo=lambda: 999)
        self.assertEqual(vistos[0], ["2026-12-13_b.json.reparando"])
        self.assertTrue(os.path.exists(ruta))

    def test_capitulo_tomado_por_otro_guion_recibe_el_siguiente(self):
        ruta = escribe(self.rev, "2026-12-13_b.json")
        R.reparar_uno(ruta, llamar_gemini=lambda p: [{"escenas": []}], evaluar=lambda ep: (False, [], {}), validar=lambda ep: [],
                      capitulos_usados=lambda: {170}, siguiente_capitulo=lambda: 175)
        self.assertEqual(json.load(open(os.path.join(self.pen, "2026-12-13_b.json")))["capitulo"], 175)

    def test_pregunta_propia_no_cuenta_como_repetida(self):
        ruta = escribe(self.rev, "2026-12-13_b.json", pregunta_final={"texto": "¿Quién soy?"})
        pf = {"escenas": [], "pregunta_final": {"texto": "¿quién  soy?"}}
        res = R.reparar_uno(ruta, llamar_gemini=lambda p: [pf], evaluar=lambda ep: (False, [], {}),
                            validar=lambda ep: ["pregunta_final repetida: x"], capitulos_usados=lambda: set(), siguiente_capitulo=lambda: 999)
        self.assertEqual(res, "reparado")


class MontajePadre(unittest.TestCase):
    def test_padre_primero(self):
        import montar_episodio as M
        self.assertTrue(M.guion_con_padre({"escenas": [{"h": "rosa"}, {"h": "padre"}]}))
        self.assertFalse(M.guion_con_padre({"escenas": [{"h": "rosa"}]}))
        self.assertFalse(M.guion_con_padre(None))


if __name__ == "__main__":
    unittest.main()
