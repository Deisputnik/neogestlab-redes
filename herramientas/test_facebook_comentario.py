#!/usr/bin/env python3
"""Tests de facebook.comentar_primero: sin permiso de comentarios, el enlace pasa a la descripción (20/12/2026)."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
import facebook  # noqa: E402

POST = {"app": "gestion-integral-7d", "texto": "Cuando algo.\nPide tu prueba gratuita\n#a"}
ERR403 = RuntimeError('Facebook HTTP 403: (#200) The permission(s) pages_manage_engagement are not available.')


class ComentarioSinPermiso(unittest.TestCase):
    def test_detecta_error_de_permiso(self):
        self.assertTrue(facebook.sin_permiso_comentar(ERR403))
        self.assertFalse(facebook.sin_permiso_comentar(RuntimeError("timeout")))

    def test_comentario_ok(self):
        with mock.patch.object(facebook, "graph", return_value={}) as g:
            self.assertEqual(facebook.comentar_primero("123", POST), "publicado")
            self.assertEqual(g.call_count, 1)

    def test_sin_permiso_va_a_descripcion(self):
        llamadas = []

        def falso(ruta, metodo="GET", **p):
            llamadas.append((ruta, p))
            if ruta.endswith("/comments"):
                raise ERR403
            return {}
        with mock.patch.object(facebook, "graph", side_effect=falso):
            self.assertEqual(facebook.comentar_primero("123", POST), "en_descripcion")
        ruta, p = llamadas[-1]
        self.assertEqual(ruta, "123")
        self.assertIn("src=facebook", p["description"])

    def test_otro_error_sigue_siendo_error(self):
        with mock.patch.object(facebook, "graph", side_effect=RuntimeError("HTTP 500")):
            self.assertTrue(facebook.comentar_primero("123", POST).startswith("error:"))


if __name__ == "__main__":
    unittest.main()
