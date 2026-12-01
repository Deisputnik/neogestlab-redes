#!/usr/bin/env python3
"""Pruebas del validador v7 (guionista_gemini._validar): un guion bueno y varios malos."""
import copy, glob, json, os, sys, unittest
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import guionista_gemini as gg
import autocritica_gemini as ac

EJEMPLOS = sorted(glob.glob(os.path.join(os.path.dirname(AQUI), "equipo", "guiones_gemini", "ejemplos_v7", "*.json")))
DUROS = "veinte " + "duros"


def cargar(i=0):
    with open(EJEMPLOS[i], encoding="utf-8") as f:
        return json.load(f)


def con(ep, texto_en_escena, idx=2):
    ep = copy.deepcopy(ep)
    ep["escenas"][idx]["t"] = texto_en_escena
    return ep


class Validador(unittest.TestCase):
    def setUp(self):
        # 1/12/2026: los ejemplos son datos PROPIOS de la prueba. Lo que el repo ya ha usado de verdad (capítulo 2 y la pregunta q050 los usa el
        # pendiente 556; guiones en pendientes/ y procesados/) cambia cada día y no debe romper la prueba: se aísla el estado del repo.
        # Lo que se prueba aquí es la lógica del validador, no qué capítulos o preguntas quedan libres hoy.
        for p in (mock.patch.object(gg, "_capitulos_usados", return_value=set()),
                  mock.patch.object(gg, "_preguntas_usadas", return_value=set()),
                  mock.patch.object(gg, "_coletillas_recientes_por_personaje", return_value={})):
            p.start()
            self.addCleanup(p.stop)

    def test_capitulo_y_pregunta_ya_usados_siguen_rechazandose(self):
        """El aislamiento no debe esconder la regla: con el capítulo y la pregunta marcados como usados, el validador los rechaza."""
        ep = cargar()
        pq = gg._norm(ep["pregunta_existencial"]["texto"])
        with mock.patch.object(gg, "_capitulos_usados", return_value={ep["capitulo"]}), mock.patch.object(gg, "_preguntas_usadas", return_value={pq}):
            errs = " ".join(gg._validar(copy.deepcopy(ep)))
        self.assertIn("ya está usado", errs)
        self.assertIn("REPETIDA", errs)

    def test_hay_tres_ejemplos(self):
        self.assertGreaterEqual(len(EJEMPLOS), 3)

    def test_ejemplos_buenos_sin_errores(self):
        for i, f in enumerate(EJEMPLOS):
            self.assertEqual(gg._validar(cargar(i)), [], os.path.basename(f))

    def test_ejemplos_pasan_mecanica_autocritica(self):
        for i in range(len(EJEMPLOS)):
            self.assertEqual(ac._comprobaciones_mecanicas(cargar(i)), [])

    def _malo(self, ep, fragmento=None):
        errs = gg._validar(ep)
        self.assertTrue(errs, "debia fallar")
        if fragmento:
            self.assertTrue(any(fragmento.lower() in e.lower() for e in errs), errs)

    def test_sin_pregunta(self):
        ep = cargar(); ep.pop("pregunta_existencial"); self._malo(ep, "pregunta")

    def test_sin_caso_real(self):
        ep = cargar(); ep.pop("caso_real"); self._malo(ep, "caso")

    def test_sin_titulo_capitulo(self):
        ep = cargar(); ep.pop("titulo_capitulo"); self._malo(ep)

    def test_moraleja_en_voz(self):
        self._malo(con(cargar(), "Eso es una moraleja, Felipe, que lo sepas."), "moraleja")

    def test_partido_politico(self):
        self._malo(con(cargar(), "Eso lo votan los del PSOE, Felipe, y punto."))

    def test_coletilla_antigua(self):
        self._malo(con(cargar(), "Dame " + DUROS + ", tronco, que tengo hijos."))

    def test_jambo_nombrado(self):
        self._malo(con(cargar(), "Mira, Jambo, que viene Jambo por el pasillo.", 4))

    def test_golpe_sin_explicacion(self):
        ep = cargar(); ep["escenas"][1]["por_que_hace_gracia"] = "es gracioso"; self._malo(ep)

    def test_risa_cero_o_demasiadas(self):
        ep = cargar()
        for e in ep["escenas"]: e.pop("risa", None)
        self._malo(ep)
        ep = cargar()
        for e in ep["escenas"][:6]: e["risa"] = True
        self._malo(ep)

    def test_pregunta_larga(self):
        ep = cargar(); ep["pregunta_existencial"]["texto"] = " ".join(["si"] * 35) + "?"; self._malo(ep)

    def test_cuerpo_demasiado_largo(self):
        ep = cargar(); ep["escenas"][6]["t"] += " " + " ".join(["bueno"] * 30); self._malo(ep)

    def test_autocritica_detecta_legado_v7(self):
        ep = cargar(); ep.pop("caso_real")
        self.assertTrue(any("CASO REAL" in m for m in ac._comprobaciones_mecanicas(ep)))

    def test_autocritica_exime_guion_antiguo(self):
        self.assertEqual(ac._comprobaciones_v7({"generado": "2026-11-20T10:00:00Z", "escenas": []}), [])


if __name__ == "__main__":
    unittest.main()
