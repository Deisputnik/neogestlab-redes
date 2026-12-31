import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coherencia as CO
import formato_serie as FS

EP = {"_historia": True, "titulo_fijo": "CUANDO PASA ALGO", "set": "salon3d", "premisa_una_frase": "SECRETO-DEL-AUTOR", "giro": "g",
      "escenas": [{"e": "gancho", "h": "jambo", "t": "¿Tú también?", "por_que_hace_gracia": "SECRETO-DEL-AUTOR"}, {"e": "remate", "h": "rosa", "t": "Yo también."}]}
BIEN = {"se_entiende": True, "replicas_sueltas": [], "remate_cierra": True, "falta_en_pantalla": [], "fuera_de_rol": [], "golpe_funciona": True}
VOCES = {"letras": {"A": "jambo", "B": "rosa"}, "suenan_distinto": True}


def responde(lectura, coincide=True, voces=VOCES):
    return lambda p: json.dumps({"grado": "igual" if coincide else "otra"} if p.startswith("El autor") else voces if p.startswith("Guion de") else lectura)


class TestCoherencia(unittest.TestCase):
    def test_el_lector_no_ve_las_explicaciones_del_autor(self):
        self.assertNotIn("SECRETO-DEL-AUTOR", CO.prompt_lector(EP))

    def test_cada_fallo_rechaza(self):
        self.assertTrue(CO.evaluar(EP, responde(BIEN))["aprobado"])
        self.assertFalse(CO.evaluar(EP, responde(BIEN, coincide=False))["aprobado"])
        for campo, valor in (("se_entiende", False), ("replicas_sueltas", [2, 3]), ("remate_cierra", False), ("fuera_de_rol", ["Rosa manda"])):
            self.assertFalse(CO.evaluar(EP, responde({**BIEN, campo: valor}))["aprobado"], campo)
        self.assertFalse(CO.evaluar(EP, responde({}))["aprobado"])
        aviso = CO.evaluar(EP, responde({**BIEN, "replicas_sueltas": [2], "falta_en_pantalla": ["bombilla"]}))
        self.assertTrue(aviso["aprobado"])
        self.assertEqual(len(aviso["avisos"]), 2)

    def test_sin_gracia_o_voces_iguales_rechaza(self):
        import bucle45 as BU
        with mock.patch.object(BU, "horas_de_espera", return_value=6):   # el dueño lee cada guion: las voces solo avisan
            v = CO.evaluar(EP, responde(BIEN, voces={**VOCES, "suenan_distinto": False}))
            self.assertTrue(v["aprobado"])
            self.assertTrue(any(a.startswith("voces:") for a in v["avisos"]))
        sin = mock.patch.object(BU, "horas_de_espera", return_value=0)
        sin.start()
        self.addCleanup(sin.stop)
        self.assertFalse(CO.evaluar(EP, responde({**BIEN, "golpe_funciona": False}))["aprobado"])
        self.assertFalse(CO.evaluar(EP, responde(BIEN, voces={**VOCES, "suenan_distinto": False}))["aprobado"])
        self.assertFalse(CO.evaluar(EP, responde(BIEN, voces={"letras": {"A": "rosa", "B": "jambo"}, "suenan_distinto": True}))["aprobado"])
        self.assertNotIn("jambo:", CO.prompt_voces(EP).split("Estos son")[0])

    def test_el_capitulo_que_pasa_de_45_s_vuelve_al_guionista(self):
        ahora = CO.dt.datetime(2027, 1, 1, tzinfo=CO.dt.timezone.utc)
        with tempfile.TemporaryDirectory() as d:
            for pid, dur, cuando in (("700_jambo_a", 50.3, "2027-01-05T21:30:00+01:00"), ("701_jambo_b", 44.0, "2027-01-06T21:30:00+01:00"),
                                     ("702_jambo_c", 50.0, "2027-01-01T21:30:00+01:00")):
                os.makedirs(os.path.join(d, "cola", pid))
                json.dump({"_duracion_s": dur, "cuando": cuando}, open(os.path.join(d, "cola", pid, "post.json"), "w"))
                json.dump({**EP, "capitulo": 1, "slug": pid}, open(os.path.join(d, "cola", pid, "guion.json"), "w"))
            self.assertEqual(CO.devolver_largos(ahora, d), ["700_jambo_a"])
            self.assertEqual(sorted(os.listdir(os.path.join(d, "cola"))), ["701_jambo_b", "702_jambo_c"])
            self.assertEqual(len(os.listdir(os.path.join(d, "equipo", "guiones_gemini", "descartados"))), 1)

    def test_un_guion_retocado_vuelve_a_pasar(self):
        ep = {**EP, "_coherencia": CO.evaluar(EP, responde(BIEN))}
        self.assertTrue(CO.aprobado(ep))
        ep["escenas"] = ep["escenas"][:1]
        self.assertFalse(CO.aprobado(ep))

    def test_pendientes_sella_descarta_y_espera(self):
        with tempfile.TemporaryDirectory() as d:
            pend, desc = os.path.join(d, "p"), os.path.join(d, "d")
            os.makedirs(pend)
            ruta = os.path.join(pend, "a.json")
            json.dump(EP, open(ruta, "w"))

            def caido(p):
                raise CO.SinVeredicto("caído")

            with mock.patch.object(CO, "PENDIENTES", pend), mock.patch.object(CO, "DESCARTADOS", desc):
                self.assertEqual(CO.revisar_pendientes(caido), 0)
                self.assertFalse(CO.aprobado(json.load(open(ruta))))
                CO.revisar_pendientes(responde({**BIEN, "remate_cierra": False}))
                self.assertFalse(os.path.exists(ruta))
                self.assertIn("coherencia", json.load(open(os.path.join(desc, "a.json")))["_motivo_descarte"])

    def test_si_un_modelo_se_cuelga_pasa_al_siguiente(self):
        import cliente_gemini as CG
        llamados = []

        def http(modelo, clave, body):
            llamados.append(modelo)
            if modelo == CO.MODELOS_LECTOR[0]:
                raise TimeoutError("colgado")
            return {"candidates": [{"content": {"parts": [{"text": "{}"}]}}]}

        with mock.patch.object(CG, "_rotando", lambda m, b, h: h(m, "k", b)):
            preguntar = CO._gemini(http)
            preguntar("a")
            preguntar("b")
        self.assertEqual(llamados, [CO.MODELOS_LECTOR[0], CO.MODELOS_LECTOR[1], CO.MODELOS_LECTOR[1]])

    def test_la_version_corta_conserva_el_giro_y_el_final(self):
        golpes = ["g1", "g2", "giro", "g4", "g5", "g6"]
        self.assertEqual(FS.golpes_corto(golpes, ["giro"], lambda s: 3, 10), ["giro", "g5", "g6"])
        self.assertEqual(FS.golpes_corto(golpes, [], lambda s: 3, 7), ["g5", "g6"])

    def test_la_memoria_entra_en_el_encargo(self):
        self.assertIn("marioneta", CO.bloque_memoria())


if __name__ == "__main__":
    unittest.main()
