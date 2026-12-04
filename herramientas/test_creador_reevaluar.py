#!/usr/bin/env python3
"""Pruebas de creador_api.invalidar_veredictos_obsoletos (04/12/2026). Sin red, sin API.
Ejecutar:  python3 -m unittest discover -s herramientas -p 'test_creador_reevaluar.py' -v"""
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import creador_api as C

ARREGLO = "2026-12-04T10:08:35Z Creador (API): título de YouTube acortado"


class Reevaluar(unittest.TestCase):
    def setUp(self):
        self.cola = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.cola, ignore_errors=True)

    def pieza(self, pid, cal, nota_creador):
        d = os.path.join(self.cola, pid)
        os.makedirs(d)
        with open(os.path.join(d, "post.json"), "w", encoding="utf-8") as f:
            json.dump({"tipo": "recorte", "renderizado": True, "_nota_creador": nota_creador}, f)
        if cal is not None:
            with open(os.path.join(d, "calidad.json"), "w", encoding="utf-8") as f:
                json.dump(cal, f)
        return os.path.join(d, "calidad.json")

    def test_rechazo_anterior_al_arreglo_se_borra(self):
        ruta = self.pieza("rec1", {"aprobado": False, "nota": 88, "fecha": "2026-12-03T18:41:01Z"}, "Generado por recortes.py\n" + ARREGLO)
        self.assertEqual(C.invalidar_veredictos_obsoletos(self.cola), ["rec1"])
        self.assertFalse(os.path.exists(ruta))

    def test_rechazo_posterior_al_arreglo_se_queda(self):
        ruta = self.pieza("rec2", {"aprobado": False, "nota": 84, "fecha": "2026-12-04T12:00:00Z"}, ARREGLO)
        self.assertEqual(C.invalidar_veredictos_obsoletos(self.cola), [])
        self.assertTrue(os.path.exists(ruta))

    def test_nunca_toca_aprobadas_ni_visto_bueno_del_dueno(self):
        a = self.pieza("a", {"aprobado": True, "nota": 93, "fecha": "2026-12-03T10:00:00Z"}, ARREGLO)
        b = self.pieza("b", {"aprobado": False, "aprobado_por": "dueño", "fecha": "2026-12-03T10:00:00Z"}, ARREGLO)
        self.assertEqual(C.invalidar_veredictos_obsoletos(self.cola), [])
        self.assertTrue(os.path.exists(a) and os.path.exists(b))

    def test_sin_arreglo_del_creador_no_se_toca(self):
        ruta = self.pieza("c", {"aprobado": False, "nota": 80, "fecha": "2026-12-03T10:00:00Z"}, "Montado por montar_episodio.py (sin LLM)")
        self.assertEqual(C.invalidar_veredictos_obsoletos(self.cola), [])
        self.assertTrue(os.path.exists(ruta))

    def test_tope_de_arreglos_corta_el_bucle(self):
        notas = "\n".join("2026-12-04T1%d:00:00Z Creador (API): otro arreglo" % i for i in range(C.MAX_REEVALUACIONES + 1))
        ruta = self.pieza("d", {"aprobado": False, "nota": 80, "fecha": "2026-12-03T10:00:00Z"}, notas)
        self.assertEqual(C.invalidar_veredictos_obsoletos(self.cola), [])
        self.assertTrue(os.path.exists(ruta))

    def test_pieza_sin_calidad_o_cola_ausente(self):
        self.pieza("e", None, ARREGLO)
        self.assertEqual(C.invalidar_veredictos_obsoletos(self.cola), [])
        self.assertEqual(C.invalidar_veredictos_obsoletos(os.path.join(self.cola, "no_existe")), [])


if __name__ == "__main__":
    unittest.main()
