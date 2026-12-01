#!/usr/bin/env python3
"""Pruebas de la guardia de regresión de calidad (guardia_calidad.py). Sin red, sin API.
Incluye la comprobación REAL sobre los episodios publicados del repo: si un cambio de estándar o de comprobaciones habría bloqueado un
episodio que ya salió bien con nota ≥ 90, esta prueba falla en el PR (pruebas.yml, y guardia_calidad.yml al tocar calidad_api.py,
estandar_calidad.md, version_guion.py o autocritica_gemini.py).
Ejecutar:  python3 -m unittest discover -s herramientas -p 'test_guardia_calidad.py' -v"""
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import guardia_calidad as G
import guionista_gemini as gg
import version_guion as vg


class Real(unittest.TestCase):
    def test_los_episodios_publicados_con_nota_90_no_se_habrian_bloqueado(self):
        ms, por_pieza, estandar = G.ejecutar()
        self.assertGreaterEqual(len(ms), 2, "faltan episodios publicados con nota ≥ 90 para comparar")
        for pid, fallos in por_pieza.items():
            self.assertEqual(fallos, [], f"{pid}: el estándar o las comprobaciones actuales lo habrían bloqueado")
        self.assertEqual(estandar, [])

    def test_sabotaje_corte_v7_adelantado_se_detecta(self):
        """Si alguien adelanta el corte v7 y las piezas antiguas pasan a «v7», la guardia lo ve."""
        with mock.patch.object(vg, "V7_CORTE", "2026-11-01T00:00:00Z"):
            _, por_pieza, _ = G.ejecutar()
        self.assertTrue(any(f for f in por_pieza.values()))

    def test_sabotaje_limite_de_palabras_se_detecta(self):
        with mock.patch.object(gg, "MAX_PALABRAS_VOZ", 90):
            _, por_pieza, _ = G.ejecutar()
        self.assertTrue(all(any("palabras de voz" in x for x in f) for f in por_pieza.values()))

    def test_sabotaje_politica_que_rechaza_antiguos_se_detecta(self):
        original = vg.politica_version

        def mala(datos, guion, faltas, intentos):
            return "ok", dict(datos), ""   # el rechazo V1-V7 de una pieza antigua ya no se reintenta
        with mock.patch.object(vg, "politica_version", mala):
            m = G.muestras(n=1)[0]
            f = G.comprobar(m)
        self.assertTrue(any("ya no se reintenta" in x for x in f))
        self.assertIs(vg.politica_version, original)


class Estandar(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)

    def escribir(self, texto):
        ruta = os.path.join(self.d, "estandar.md")
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(texto)
        return ruta

    def test_el_estandar_real_cumple(self):
        self.assertEqual(G.comprobar_estandar(), [])

    def test_estandar_sin_ambito_ni_nota_minima(self):
        f = G.comprobar_estandar(self.escribir("# Estándar\n\nVersión 12 (nuevo).\nBloqueos V1-V7 para todos."))
        self.assertTrue(any("nota mínima" in x for x in f))
        self.assertTrue(any("ámbito" in x for x in f))

    def test_estandar_ausente(self):
        self.assertTrue(G.comprobar_estandar(os.path.join(self.d, "no_existe.md")))


class Muestras(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)

    def pieza(self, pid, nota=91, aprobado=True, con_eps=True, extra_cal=None, tipo="reel", guion=True):
        d = os.path.join(self.d, pid)
        os.makedirs(d)
        cal = {"aprobado": aprobado, "nota": nota}
        cal.update(extra_cal or {})
        for nombre, obj in (("calidad.json", cal), ("post.json", {"tipo": tipo})) + ((("guion.json", {"escenas": []}),) if guion else ()):
            with open(os.path.join(d, nombre), "w", encoding="utf-8") as f:
                json.dump(obj, f)
        if con_eps:
            with open(os.path.join(d, "eps.json"), "w", encoding="utf-8") as f:
                json.dump([{}], f)

    def test_elige_los_mas_recientes_aprobados_con_nota_90_y_prefiere_los_que_tienen_eps(self):
        self.pieza("540_jambo_a", con_eps=False)
        self.pieza("541_jambo_b")
        self.pieza("542_jambo_c")
        self.pieza("543_jambo_nota_baja", nota=89)
        self.pieza("544_jambo_rechazada", aprobado=False, nota=95)
        self.pieza("545_jambo_dueno", extra_cal={"aprobado_por": "dueño"})
        self.pieza("546_promo_app")
        self.pieza("547_jambo_recorte", tipo="recorte")
        self.pieza("548_jambo_sin_guion", guion=False)
        self.assertEqual([m["pid"] for m in G.muestras(self.d, 3)], ["542_jambo_c", "541_jambo_b", "540_jambo_a"])
        self.assertEqual([m["pid"] for m in G.muestras(self.d, 2)], ["542_jambo_c", "541_jambo_b"])

    def test_sin_muestras_suficientes_el_main_falla(self):
        self.pieza("540_jambo_a")
        self.assertEqual(G.main(["--publicados", self.d]), 1)


if __name__ == "__main__":
    unittest.main()
