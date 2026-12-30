"""Llamadas por teléfono (orden del dueño 30/12/2026: nadie habla solo) y novia de Felipe."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coherencia as CO
import invitados as INV
import montar_episodio as M
import telefono as TEL


class Validador(unittest.TestCase):
    def test_llamada_sin_movil_se_rechaza(self):
        for t in ("¿Diga?", "¿Me oyes? Estoy en el portal.", "No cuelgues, que te lo explico.", "Te estoy llamando desde el bar.", "¿Mamá? ¿Un tío en tu bañera?"):
            self.assertTrue(TEL.validar([{"h": "rosa", "v": t}]), t)
            self.assertFalse(TEL.validar([{"h": "rosa", "t": t, "telefono": True}]), t)

    def test_frases_normales_no(self):
        escenas = [{"h": "rosa", "v": "¿Me das eso?"}, {"h": "felipe", "v": "Cada llamada tuya cuesta un euro."}, {"h": "neo", "v": "Quien dice «¿diga?» paga."}]
        self.assertEqual(TEL.validar(escenas), [])
        self.assertEqual(TEL.avisos(escenas), [])
        self.assertTrue(TEL.avisos([{"h": "rosa", "v": "Luego te llamo."}]))

    def test_respuesta(self):
        buena = {"h": "felipe", "v": "Dime, cariño.", "telefono": True, "responde": "Compra pan. Ahora.", "responde_voz": "novia", "p": ["felipe"]}
        self.assertEqual(TEL.validar([buena]), [])
        self.assertTrue(TEL.validar([{**buena, "telefono": False}]))
        self.assertTrue(TEL.validar([{**buena, "responde_voz": "robot"}]))
        self.assertTrue(TEL.validar([{**buena, "responde": "una " * 12}]))
        self.assertEqual(TEL.respuestas({"escenas": [buena]}), [(0, "Compra pan. Ahora.", "novia")])

    def test_campos_llegan_al_montaje_y_al_lector(self):
        for k in ("telefono", "responde", "responde_voz"):
            self.assertIn(k, M.CLAVES_ESCENA)
        ep = {"titulo_fijo": "x", "escenas": [{"h": "felipe", "e": "gag", "t": "Dime.", "telefono": True, "responde": "Compra pan."}]}
        self.assertIn("Compra pan.", CO.texto_ciego(ep))
        self.assertNotEqual(CO.huella(ep), CO.huella({**ep, "escenas": [{"h": "felipe", "e": "gag", "t": "Dime."}]}))


class Voces(unittest.TestCase):
    def test_no_usa_voces_del_reparto(self):
        for v in TEL.VOCES:
            c = TEL.candidatas(v, catalogo=["es-es-podcaster-5", "es-es-a-1", "es-es-b-2", "es-es-c-3"])
            self.assertNotIn("es-es-podcaster-5", c)
            self.assertGreaterEqual(len(c), 2)
        self.assertNotEqual(TEL.candidatas("novia", catalogo=["es-es-a-1", "es-es-b-2"])[0], TEL.candidatas("mujer", catalogo=["es-es-a-1", "es-es-b-2"])[0])

    def test_la_novia_espera_su_voz(self):
        ep = {"escenas": [{"h": "felipe", "v": "Hola."}, {"h": "novia", "v": "¡A comprar!", "p": ["novia", "felipe"]}]}
        self.assertEqual(INV.sin_voz_obligada(ep, set()), [1])
        self.assertEqual(INV.sin_voz_obligada(ep, {1}), [])
        self.assertEqual(INV.validar({**ep, "capitulo": 300}), [])


if __name__ == "__main__":
    unittest.main()
