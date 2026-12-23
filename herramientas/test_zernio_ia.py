#!/usr/bin/env python3
"""TikTok vía Zernio declara siempre el contenido generado por IA (23/12/2026)."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import redes_zernio as Z  # noqa: E402


class IA(unittest.TestCase):
    def _crear(self, respuestas):
        cuerpos = []

        def pedir(metodo, ruta, clave, cuerpo=None):
            cuerpos.append(dict(cuerpo))
            r = respuestas[len(cuerpos) - 1]
            if isinstance(r, Exception):
                raise r
            return r
        with mock.patch.object(Z, "_pedir", side_effect=pedir):
            return Z.crear_post("k", "a", "t", "c", "u"), cuerpos

    def test_se_declara_la_ia(self):
        pid, c = self._crear([{"id": "1"}])
        self.assertIs(c[0]["tiktokSettings"]["video_made_with_ai"], True)

    def test_si_rechaza_los_ajustes_sale_sin_ellos(self):
        pid, c = self._crear([RuntimeError("Zernio POST /posts: HTTP 400 — x"), {"id": "2"}])
        self.assertEqual((pid, "tiktokSettings" in c[1]), ("2", False))

    def test_otro_error_no_repite(self):
        with self.assertRaises(RuntimeError):
            self._crear([RuntimeError("Zernio POST /posts: HTTP 500 — x")])


if __name__ == "__main__":
    unittest.main()
