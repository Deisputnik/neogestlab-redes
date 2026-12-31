"""Guionista por API (22/12/2026): sin red ni gasto; cliente simulado."""
import datetime as dt, json, os, sys, unittest
from types import SimpleNamespace as N
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calidad_gemini as CG
import guionista_claude as GC
import guionista_claude_api as A


class Cliente:
    def __init__(self, *resp):
        self.resp, self.llamadas = list(resp), []
        self.messages = self

    def create(self, **kw):
        self.llamadas.append(json.loads(json.dumps(kw, default=str)))
        t, fin = self.resp.pop(0)
        return N(content=[N(type="text", text=t)], stop_reason=fin)


def js(x):
    return "```json\n" + json.dumps(x) + "\n```"


def nota(slug, v=17):
    return {"slug": slug, **{c: v for c in A.CRITERIOS}, "fallos": "escena 3"}


class GuionistaApi(unittest.TestCase):
    def test_antes_de_enero_no_llama(self):
        c = Cliente()
        self.assertEqual(A.main(dt.date(2026, 12, 31), c), 0)
        self.assertEqual(c.llamadas, [])

    def test_sin_api_puesta_no_llama_ni_falla(self):
        c = Cliente()
        with mock.patch.object(A, "INTERRUPTOR", "/no/existe"):
            self.assertEqual(A.main(dt.date(2027, 1, 2), c), 0)
        self.assertEqual(c.llamadas, [])
        with mock.patch.object(A, "INTERRUPTOR", __file__), mock.patch.object(A, "escribir", side_effect=RuntimeError("sin crédito")):
            self.assertEqual(A.main(dt.date(2027, 1, 2), c), 0)

    def test_encargo_real_quita_los_pasos_de_archivos(self):
        with mock.patch.object(GC, "_en_espera", return_value=[]), mock.patch.object(GC, "capitulos_en_cola", return_value=[]):
            p = A.encargo()
        self.assertIn("ENCARGO: escribe", p)
        self.assertNotIn("/tmp/guiones.json", p)
        self.assertTrue(p.endswith(A.FINAL))

    def test_con_tres_capitulos_en_reserva_no_escribe(self):
        with mock.patch.object(GC, "_en_espera", return_value=["a"]), mock.patch.object(GC, "capitulos_en_cola", return_value=["b", "c"]), mock.patch.object(GC, "_parte2_pendiente", return_value=None):
            self.assertIsNone(A.encargo())

    def test_pausa_validador_critico_y_descarte(self):
        malo, bueno, flojo = {"slug": "a", "mal": 1}, {"slug": "a"}, {"slug": "b"}
        c = Cliente(("", "pause_turn"), (js([malo, flojo]), "end_turn"), (js([bueno, flojo]), "end_turn"),
                    (js([nota("a"), nota("b", 10)]), "end_turn"), (js([bueno, flojo]), "end_turn"), (js([nota("a"), nota("b", 10)]), "end_turn"),
                    (js([bueno, flojo]), "end_turn"), (js([nota("a"), nota("b", 10)]), "end_turn"))
        with mock.patch.object(A.BU, "activo", return_value=False), mock.patch.object(A, "encargo", return_value="E"), mock.patch.object(A.SK, "validar", side_effect=lambda e: ["mal"] if e.get("mal") else []), mock.patch.object(GC, "validar_gancho", return_value=[]):
            ok, fuera = A.escribir(c)
        self.assertEqual([e["slug"] for e in ok], ["a"])
        self.assertIn("crítico", fuera["b"])
        self.assertEqual(c.resp, [])
        self.assertEqual(len(c.llamadas[3]["messages"]), 1)   # el crítico no ve la conversación del guionista

    def test_liston_del_critico(self):
        self.assertTrue(A.pasa(nota("a", 15)))
        self.assertTrue(A.pasa({**nota("a", 13), "se_entiende": 15, "remate": 15}))   # 82 de 120: desde el 30/12 basta con 80
        self.assertFalse(A.pasa({**nota("a", 18), "remate": 14}))
        self.assertFalse(A.pasa({}))

    def test_calidad_vuelve_a_anthropic_en_enero(self):
        self.assertEqual(CG.leer_modo(hoy=dt.date(2026, 12, 31)), "forzar")
        self.assertEqual(CG.leer_modo(hoy=dt.date(2027, 1, 1)), "auto")


if __name__ == "__main__":
    unittest.main()
